%% Leccion 2 - Senales y tiempo discreto: muestreo, notacion y ruido
% Parte 1: de una senal continua a una lista de numeros (muestreo, Ts, el indice k)
% Parte 2: el peligro de muestrear lento (aliasing) -> el pico "de 40 Hz" de tu Practica 1
% Parte 3: el ruido: media y varianza, y por que mas datos dan mejores estimaciones
% Parte 4: tus datos reales de la valvula
% Solo MATLAB base.

clear; clc; close all
rng(1);

%% PARTE 1: muestrear = medir cada Ts segundos
f0 = 2;                                  % la senal real es una sinusoide de 2 Hz
Ts = 0.05;                               % medimos cada 0.05 s  ->  fs = 1/Ts = 20 muestras por segundo
k  = (0:39)';                            % indice de la muestra: 0, 1, 2, ...
t_k = k * Ts;                            % instante de cada muestra: t = k*Ts
x_k = sin(2*pi*f0*t_k);                  % la lista de numeros que "ve" el computador
fprintf('PARTE 1: Ts = %.2f s (fs = %d Hz). Primeras muestras:\n', Ts, 1/Ts);
fprintf('   k    :'); fprintf(' %6d', k(1:6)); fprintf('\n');
fprintf('   t=k*Ts:'); fprintf(' %6.2f', t_k(1:6)); fprintf('\n');
fprintf('   x[k] :'); fprintf(' %6.3f', x_k(1:6)); fprintf('\n');
fprintf('   "x[k-1]" de la muestra k=3 es x[2] = %.3f (el valor de ANTES)\n\n', x_k(3));

%% PARTE 2: aliasing (muestrear demasiado lento)
% Una sinusoide de 9 Hz muestreada a 10 Hz es INDISTINGUIBLE de una de 1 Hz (con signo cambiado)
fs = 10;  kk = (0:49)';
s9 = sin(2*pi*9*kk/fs);
s1 = sin(2*pi*1*kk/fs);
fprintf('PARTE 2: 9 Hz muestreada a %d Hz\n', fs);
fprintf('   max |sin(9 Hz) - (-sin(1 Hz))| = %.1e   -> son los mismos numeros\n', max(abs(s9 + s1)));
% tu Practica 1: ruido de red de 60 Hz muestreado a 100 Hz
fs2 = 100;  k2 = (0:199)';
r60 = sin(2*pi*60*k2/fs2);
r40 = sin(2*pi*40*k2/fs2);
fprintf('   60 Hz muestreada a %d Hz = -(40 Hz): diferencia max = %.1e   (el pico de 40 Hz de la Practica 1)\n', fs2, max(abs(r60 + r40)));
fprintf('   Regla: se necesita fs > 2*f_max. Para ver 60 Hz hacen falta mas de 120 muestras/s.\n\n');

%% PARTE 3: el ruido - media y varianza
fprintf('PARTE 3: ruido con media 0 y desviacion 1 (lo ideal: media 0, varianza 1)\n');
fprintf('     N       media    varianza  desviacion\n');
for N = [10 100 10000]
    e = randn(N,1);
    m  = sum(e)/N;                         % media muestral: sumar y dividir
    v  = sum((e - m).^2)/N;                % varianza muestral: promedio de las distancias al cuadrado a la media
    fprintf('  %6d   %8.4f  %8.4f  %8.4f\n', N, m, v, sqrt(v));
end
e = randn(10000,1);
fprintf('  Fraccion de datos dentro de +-1 desviacion: %.1f %%  (teoria: 68.3 %%)\n', 100*mean(abs(e) < 1));
fprintf('  Fraccion de datos dentro de +-2 desviaciones: %.1f %%  (teoria: 95.4 %%)\n\n', 100*mean(abs(e) < 2));

%% PARTE 4: tus datos reales (la valvula)
ruta = fullfile(fileparts(mfilename('fullpath')), '..', 'Practicas', 'Valve', 'valve_id_matlab', 'data', 'valveProp.csv');
M = readmatrix(ruta);
u = M(:,1);  q = M(:,2);  Tv = 1;
fprintf('PARTE 4: valvula: %d muestras, Ts = %d s -> dura %d s\n', numel(u), Tv, (numel(u)-1)*Tv);
fprintf('   voltaje u : media = %.3f V, varianza = %.3f\n', mean(u), var(u,1));
fprintf('   flujo q   : media = %.3f l/min, varianza = %.3f\n', mean(q), var(q,1));
fprintf('   (la varianza grande NO es ruido: el voltaje cambia a escalones y la salida lo sigue)\n');

%% Figura
figure('Position', [100 100 1000 700]);
tc = linspace(0, 2, 400);
subplot(2,2,1); plot(tc, sin(2*pi*f0*tc), 'Color', [0.7 0.7 0.7]); hold on; stem(t_k, x_k, 'filled', 'MarkerSize', 4); grid on
xlabel('t [s]'); title('1: senal continua y sus muestras (Ts = 0.05 s)');
subplot(2,2,2); tt = linspace(0, 5, 1000); plot(tt, sin(2*pi*9*tt), 'Color', [0.8 0.8 0.8]); hold on
plot(tt, -sin(2*pi*1*tt), 'r'); stem(kk/fs, s9, 'filled'); xlim([0 2]); grid on
legend('9 Hz', '-(1 Hz)', 'muestras a 10 Hz'); xlabel('t [s]'); title('2: aliasing: las muestras no distinguen 9 Hz de 1 Hz');
subplot(2,2,3); plot(randn(100,1)); grid on; xlabel('k'); title('3: ruido blanco (100 muestras)');
subplot(2,2,4); histogram(e, 40); grid on; title('3: histograma de 10000 muestras de ruido');
