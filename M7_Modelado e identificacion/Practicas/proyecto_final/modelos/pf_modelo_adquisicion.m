% PROYECTO FINAL - MODELO DEL MOTOR: ADQUISICION (todo con terminales digitales, SIN freno).
% Mismas conexiones que pf_prueba_de_vida: DIO 1 -> MOTOR DC IN ; ENCODER MDC -> DIO 0 ; DGND (y AGND) -> GND (EPC).
% Entrada = ciclo de trabajo u (0 a 1) del PWM por software en DIO 1 (Tpwm = 50 ms). Salida = pulsos/s del encoder.
% En cada periodo del PWM se lee el contador de hardware (EdgeCount): una muestra de velocidad cada Tpwm.
% Tres experimentos seguidos (unos 110 s en total), NO TOCAR EL MOTOR:
%   A) Barrido estatico: escalones de 3 s en 13 niveles de ciclo de trabajo (de 5 a 100 %).
%   B) Identificacion: secuencia binaria pseudoaleatoria (PRBS) entre dos niveles, 255 bits de 3 muestras.
%   C) Validacion: otra PRBS distinta (otra semilla y bit de 5 muestras), para validar con datos independientes.
% Guarda todo en pf_modelo_datos.mat. Termina siempre con la salida en 0.
% Seguridad: fuente de 12 V al final y desconectarla primero; sin freno durante este script.
daqreset; clear; clc;
d = daq("ni");
addoutput(d, "myDAQ1", "port0/line1", "Digital");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
Tpwm   = 0.05;                                 % periodo del PWM = periodo de muestreo nominal [s]
niveles = [0.25 0.50];                         % niveles bajo y alto de la PRBS (ciclo de trabajo)
nivA   = [0.05 0.10 0.15 0.20 0.25 0.30 0.40 0.50 0.60 0.70 0.80 0.90 1.00];
nA     = 60;                                   % muestras por escalon del barrido (3 s)
write(d, 0);
input('Salida en 0. Conecta la fuente de 12 V del EPC y pulsa Enter... ', 's');

% ---- A) barrido estatico
uA = repelem(nivA, nA);
fprintf('A) Barrido estatico (%d s)...\n', round(numel(uA)*Tpwm));
[cA, tA] = perfil(d, uA, Tpwm);

% ---- B) identificacion: PRBS de 255 bits, 3 muestras por bit
bitsB = prbs255(ones(1, 8));
uB = [repmat(niveles(2), 1, 20), niveles(1) + diff(niveles)*repelem(bitsB, 3)];   % 1 s de acomodo + PRBS
fprintf('B) Identificacion PRBS (%d s)...\n', round(numel(uB)*Tpwm));
[cB, tB] = perfil(d, uB, Tpwm);

% ---- C) validacion: otra semilla, 5 muestras por bit, 600 muestras
bitsC = prbs255([1 0 1 1 0 0 1 0]);
bitsC5 = repelem(bitsC, 5);
uC = [repmat(niveles(2), 1, 20), niveles(1) + diff(niveles)*bitsC5(1:600)];
fprintf('C) Validacion PRBS (%d s)...\n', round(numel(uC)*Tpwm));
[cC, tC] = perfil(d, uC, Tpwm);

write(d, 0);
save('pf_modelo_datos.mat', 'Tpwm', 'niveles', 'nivA', 'nA', 'uA', 'cA', 'tA', 'uB', 'cB', 'tB', 'uC', 'cC', 'tC');
fprintf('Listo. Datos guardados en pf_modelo_datos.mat. Desconecta los 12 V.\n');
dts = [diff(tA) diff(tB) diff(tC)];
fprintf('Ts real: media %.4f s, desviacion %.4f s (nominal %.3f s)\n', mean(dts), std(dts), Tpwm);

function [c, tc] = perfil(d, u, Tpwm)
    % Aplica el ciclo de trabajo u(k) durante el periodo k y lee el contador al final de cada periodo.
    % c(k) = cuenta acumulada y tc(k) = instante (s) al final del periodo k-1 (c(1) = inicio).
    N = numel(u);  c = zeros(1, N+1);  tc = zeros(1, N+1);
    c(1) = read(d, "OutputFormat", "Matrix");
    t0 = tic;  tc(1) = 0;
    for k = 1:N
        ti = (k-1)*Tpwm;
        while toc(t0) < ti, end
        if u(k) > 0, write(d, 1); end
        if u(k) < 1
            while toc(t0) < ti + u(k)*Tpwm, end
            write(d, 0);
        end
        while toc(t0) < k*Tpwm, end
        c(k+1) = read(d, "OutputFormat", "Matrix");
        tc(k+1) = toc(t0);
    end
end

function bits = prbs255(reg)
    % Secuencia binaria pseudoaleatoria de periodo 255 (registro de 8 bits, polinomio x^8+x^6+x^5+x^4+1).
    bits = zeros(1, 255);
    for k = 1:255
        bits(k) = reg(8);
        nuevo = xor(xor(reg(8), reg(6)), xor(reg(5), reg(4)));
        reg = [nuevo reg(1:7)];
    end
end

function apagar(d)
    try, write(d, 0); catch, end
end
