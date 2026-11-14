% PRACTICA 3 APE - Parte B: adquisicion del motor DC con entrada PRBS (NI myDAQ + EPC)
% Se guardan TRES registros, cada uno de 1023 ventanas de Ts = 20 ms (20.5 s):
%   1) PRBS de identificacion     -> epc_p3_prbs.mat     (variables uI, wI)
%   2) PRBS de validacion (otra secuencia, independiente) -> misma .mat (uV, wV)
%   3) Escalon simple (para el Reto) -> epc_p3_escalon.mat (uE, wE)
% Cableado igual que la Practica 2: ao0 -> motor (0-5 V amplificado a 0-12 V), encoder -> ai1.
%
% SINCRONIA: el voltaje se escribe y el encoder se lee con readwrite (mismo reloj, misma llamada),
% asi que la muestra 1 de la salida y la de la entrada son del mismo instante. El voltaje de la
% ventana k se mantiene constante durante los 20 ms y la velocidad w(k) se calcula con los pulsos
% de esa MISMA ventana: u(k) y w(k) quedan alineados por construccion.
%
% REGION LINEAL: en la Practica 2 el motor arranca ~0.44 V y es casi lineal de 0.6 a 3.25 V.
% La PRBS salta entre Vbajo = 1 V y Valto = 3 V (centro 2 V, +-1 V): ambos dentro de la region lineal.
% NO subir de 3.25 V (la curva se tuerce) ni bajar de 0.6 V (zona muerta: el motor no se mueve).

Vbajo = 1;  Valto = 3;           % niveles de la PRBS [V]
% fsAdq = 20 kHz (no 10 kHz): a 3 V el encoder da ~2300 pulsos/s y a 10 kHz quedan solo ~4 muestras
% por pulso (se vio en el laboratorio del 14-nov: los pulsos salen con anchos irregulares y se pierden).
Ts = 0.02;  fsAdq = 20000;  ppr = 36;
N = 1023;                        % ventanas por registro (periodo completo de la PRBS de 10 bits)
nVent = round(Ts*fsAdq);         % muestras de adquisicion por ventana (200)
tPrevia = 3;                     % s de calentamiento antes de cada registro (motor ya girando)

if exist('d', 'var'), clear d; end     % liberar hardware de una corrida anterior interrumpida
d = daq("ni");  d.Rate = fsAdq;
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d,  "myDAQ1", "ai1", "Voltage");

% ---- secuencias de entrada (nivel por ventana) ----
sI = prbs_lfsr(N, 10, 7, 1);      % identificacion
sV = prbs_lfsr(N, 10, 3, 345);    % validacion: otra secuencia (otra toma y otra semilla)
sE = [-ones(100,1); ones(N-100,1)];   % escalon: 100 ventanas (2 s) en Vbajo y luego Valto
nivel = @(s) Vbajo + (Valto - Vbajo)*(s + 1)/2;
uI = nivel(sI);  uV = nivel(sV);  uE = nivel(sE);

try
    wI = registrar(d, uI, nVent, fsAdq, ppr, Ts, tPrevia, 'PRBS de identificacion');
    wV = registrar(d, uV, nVent, fsAdq, ppr, Ts, tPrevia, 'PRBS de validacion');
    wE = registrar(d, uE, nVent, fsAdq, ppr, Ts, tPrevia, 'escalon (Reto)');
catch ME
    try, readwrite(d, zeros(round(0.2*fsAdq),1)); catch, end
    rethrow(ME)
end
readwrite(d, zeros(round(0.2*fsAdq),1));         % motor a 0 V

save('epc_p3_prbs.mat',    'uI', 'wI', 'uV', 'wV', 'Ts', 'fsAdq', 'ppr', 'Vbajo', 'Valto');
save('epc_p3_escalon.mat', 'uE', 'wE', 'Ts', 'fsAdq', 'ppr', 'Vbajo', 'Valto');
fprintf('Guardado epc_p3_prbs.mat y epc_p3_escalon.mat\n');

figure;
t = (0:N-1)'*Ts;
subplot(3,1,1); stairs(t, uI); ylabel('u (V)'); grid on; title('PRBS de identificacion y respuesta'); xlim([0 5])
subplot(3,1,2); plot(t, wI);   ylabel('w (rad/s)'); grid on; xlim([0 5])
subplot(3,1,3); plot(t, wE);   ylabel('w (rad/s)'); xlabel('t (s)'); grid on; title('Respuesta al escalon (Reto)')

function w = registrar(d, u, nVent, fsAdq, ppr, Ts, tPrevia, texto)
% Lleva el motor al voltaje medio, avisa y registra una secuencia u (un nivel por ventana).
    uMedio = mean(u);
    readwrite(d, uMedio*ones(round(tPrevia*fsAdq),1));      % motor estabilizado (se descarta)
    fprintf('Registrando: %s (%.1f s)...\n', texto, numel(u)*Ts);
    uRapida = repelem(u, nVent);
    y = readwrite(d, uRapida, "OutputFormat", "Matrix");
    w = velocidad_encoder(y, fsAdq, ppr, Ts);
    w = w(:);
    if numel(w) ~= numel(u)
        error('Se esperaban %d ventanas y salieron %d', numel(u), numel(w));
    end
end
