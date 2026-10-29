%% Repaso M7 - Bloque A8: Practicas APE 1 y 2 con TUS datos reales del EPC (25-sep-2026)
% Practica 1: serie de temperatura real -> media, varianza, autocorrelacion, "ruido" vs "deriva".
% Practica 2: motor DC -> curva voltaje-velocidad (zona muerta y region lineal).
% No necesita ningun toolbox (la autocorrelacion y el periodograma se calculan a mano).

clear; clc; close all
aqui = fileparts(mfilename('fullpath'));
p1 = fullfile(aqui, '..', 'Practicas', 'practica1_ape');
p2 = fullfile(aqui, '..', 'Practicas', 'practica2_ape');

%% ------------------------- PRACTICA 1 --------------------------------
load(fullfile(p1, 'epc_p1_sinVent.mat'), 'Tc', 'fs');     % temperatura medida (C), muestreada a fs = 100 Hz
fprintf('PRACTICA 1: %d muestras a %g Hz = %.0f s (LED 60 s y enfriamiento 120 s)\n', numel(Tc), fs, numel(Tc)/fs);

% Nos quedamos con los ULTIMOS 30 s del enfriamiento (ya sin el transitorio grande)
N   = 30*fs;
seg = Tc(end-N+1:end);
t   = (0:N-1)' / fs;

% Quitar la tendencia: ajustar una recta y restarla
c_rec = polyfit(t, seg, 1);
seg_sin = seg - polyval(c_rec, t);
fprintf('  media = %.2f C\n', mean(seg));
fprintf('  varianza CRUDA = %.4f      varianza SIN tendencia = %.4f   (cociente = %.0f veces)\n', ...
        var(seg), var(seg_sin), var(seg)/var(seg_sin));
fprintf('  -> casi toda la "variacion" cruda era la planta enfriandose, no ruido del sensor.\n');

% Autocorrelacion (a mano) y banda del 95 %
L = 40;
acf = @(s) arrayfun(@(k) sum(s(1+k:end).*s(1:end-k)) / sum(s.^2), 0:L);
a_cruda = acf(seg - mean(seg));
a_sin   = acf(seg_sin - mean(seg_sin));
banda   = 1.96 / sqrt(N);
fprintf('  ACF en el rezago 1: cruda = %.3f, sin tendencia = %.3f  (banda +-%.3f)\n\n', a_cruda(2), a_sin(2), banda);

% Periodograma (a mano, con la FFT)
S = abs(fft(seg_sin - mean(seg_sin))).^2 / N;
f = (0:N-1)' * fs / N;

%% ------------------------- PRACTICA 2 --------------------------------
load(fullfile(p2, 'epc_p2_estatico.mat'), 'Vs', 'wss');   % voltaje aplicado y velocidad en regimen permanente
[wmax, i] = max(wss);
fprintf('PRACTICA 2: barrido de %.2f V a %.2f V (%d puntos)\n', Vs(1), Vs(end), numel(Vs));
fprintf('  velocidad maxima = %.1f rad/s a %.2f V\n', wmax, Vs(i));
zona_muerta = Vs(find(wss > 0.05*wmax, 1));
fprintf('  primer voltaje con velocidad > 5%% del maximo = %.2f V (zona muerta antes)\n', zona_muerta);
lin = Vs >= 0.6 & Vs <= 3.25;                              % region lineal elegida
p = polyfit(Vs(lin), wss(lin), 1);
fprintf('  region lineal 0.6 a 3.25 V: pendiente = %.2f rad/s por V\n', p(1));
fprintf('  la recta cruza cero (velocidad 0) en V = %.2f  (voltaje de arranque)\n', -p(2)/p(1));

%% Figura
figure('Position', [100 100 1000 650]);
subplot(2,2,1); plot((0:numel(Tc)-1)/fs, Tc, 'LineWidth', 1); grid on
xlabel('t [s]'); ylabel('Temperatura [C]'); title('P1: respuesta completa de la planta termica');
subplot(2,2,2); plot(t, seg, 'b', t, polyval(c_rec, t), 'r--'); grid on
xlabel('t [s]'); title('P1: ultimos 30 s y su tendencia (recta)');
subplot(2,2,3); stem(0:L, a_cruda, 'b'); hold on; stem(0:L, a_sin, 'r'); yline(banda, 'k--'); yline(-banda, 'k--');
grid on; legend('cruda', 'sin tendencia'); xlabel('rezago'); title('P1: autocorrelacion');
subplot(2,2,4); plot(Vs, wss, 'o-'); hold on; plot(Vs(lin), polyval(p, Vs(lin)), 'r', 'LineWidth', 2); grid on
xlabel('Voltaje [V]'); ylabel('Velocidad [rad/s]'); title('P2: curva voltaje-velocidad del motor');
