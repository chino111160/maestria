% Practica 1 APE - figuras y numeros del informe, a partir de los datos ya medidos.
% No necesita el equipo: usa epc_p1_sinVent.mat, epc_p1_conVent.mat y valveProp.txt.
% Requiere Signal Processing Toolbox. Guarda las figuras en figs/ e imprime los numeros.

carpeta = fileparts(mfilename('fullpath'));
cd(carpeta);
if ~exist('figs', 'dir'), mkdir('figs'); end
res = 200;
az = [0 0.447 0.741]; ro = [0.85 0.325 0.098]; gr = [0.5 0.5 0.5];
s = load('epc_p1_sinVent.mat');  c = load('epc_p1_conVent.mat');
fs = s.fs;

% valveProp.txt: junto a la carpeta de practicas (../../) o dentro de esta carpeta
if exist(fullfile(carpeta, 'valveProp.txt'), 'file'), fA = fullfile(carpeta, 'valveProp.txt');
else, fA = fullfile(carpeta, '..', '..', 'valveProp.txt'); end
A = load(fA);  yA = A(:,3);                     % columna 3 = flujo (la 1 es el voltaje de control)

%% Fig 1 - Parte A (valvula, flujo) ---------------------------------------------------------
LA = 40;  [rA, lagA] = acfc(detrend(yA, 1), LA);  bA = 1.96/sqrt(numel(yA));
f = figure('Position', [100 100 640 620]);
subplot(3,1,1); plot(0:numel(yA)-1, yA, 'Color', az); grid on; xlabel('tiempo (s)'); ylabel('flujo (l/min)'); title('Flujo de la válvula (ejemplo)')
subplot(3,1,2); stem(lagA, rA, 'filled', 'Color', az); hold on; yline([bA -bA], '--', 'Color', ro); grid on
xlabel('desfase (s)'); ylabel('ACF'); title('Autocorrelación (sin tendencia) y banda del 95 %')
subplot(3,1,3); [p, fr] = periodogram(detrend(yA,1), [], [], 1); plot(fr(2:end), 10*log10(p(2:end)), 'Color', az); grid on; ylim([-60 20])
xlabel('frecuencia (Hz)'); ylabel('potencia (dB)'); title('Periodograma')
exportgraphics(f, 'figs/p1_fig1_ejemplo.png', 'Resolution', res); close(f);
fprintf('PARTE A: N=%d media %.4f var cruda %.5f var sin tend %.5f ; ACF fuera de banda (rez 1-40): %d ; banda %.3f\n', ...
    numel(yA), mean(yA), var(yA), var(detrend(yA,1)), sum(abs(rA(lagA>0))>bA), bA);

%% Fig 2 - Respuesta completa sin ventilador ---------------------------------------------------
T = s.Tc(:);  t = (0:numel(T)-1)'/fs;
f = figure('Position', [100 100 640 380]); plot(t, T, 'Color', az); grid on; hold on
xline(60, '--', 'LED se apaga', 'Color', ro, 'LabelVerticalAlignment', 'bottom');
xline(150, ':', 'tramo de 30 s', 'Color', gr, 'LabelVerticalAlignment', 'bottom');
xlabel('tiempo (s)'); ylabel('temperatura (°C)'); title('Planta térmica: calentamiento (60 s) y enfriamiento (120 s)')
exportgraphics(f, 'figs/p1_fig2_respuesta.png', 'Resolution', res); close(f);
[Tmax, im] = max(T);
fprintf('RESPUESTA sin ventilador: T0=%.2f ; T(60 s)=%.2f ; maximo %.2f a los %.1f s ; T(120 s)=%.2f ; T(180 s)=%.2f\n', ...
    mean(T(1:200)), mean(T(5900:6100)), Tmax, (im-1)/fs, mean(T(11900:12100)), mean(T(end-100:end)));

fprintf('REGISTRO COMPLETO (180 s): media %.2f ; var %.2f ; desv %.2f ; media 0-60 s %.2f ; media 60-120 s %.2f ; media 120-180 s %.2f\n', mean(T), var(T), std(T), mean(T(1:6000)), mean(T(6001:12000)), mean(T(12001:end)));

%% Fig 3 - Tramo estacionario (ultimos 30 s) ------------------------------------------------------
N = 30*fs;  seg = T(end-N+1:end);  tt = (0:N-1)'/fs;
d1 = detrend(seg, 1);  d2 = detrend(seg, 2);  L = 40;  b = 1.96/sqrt(N);
[r1, lg] = acfc(d1, L);  [r2, ~] = acfc(d2, L);
f = figure('Position', [100 100 700 600]);
subplot(2,2,[1 2]); plot(tt, seg, 'Color', gr); hold on; plot(tt, seg - d2, 'Color', ro, 'LineWidth', 1.6); grid on
xlabel('tiempo (s)'); ylabel('temperatura (°C)'); title('Últimos 30 s del enfriamiento'); legend({'datos', 'tendencia (2.º grado)'})
subplot(2,2,3); stem(lg(lg>0), r1(lg>0), 'filled', 'Color', az, 'MarkerSize', 3); hold on; yline([b -b], '--', 'Color', ro); grid on; ylim([-0.3 0.4])
xlabel('desfase (muestras)'); ylabel('ACF'); title('Sin tendencia lineal')
subplot(2,2,4); stem(lg(lg>0), r2(lg>0), 'filled', 'Color', az, 'MarkerSize', 3); hold on; yline([b -b], '--', 'Color', ro); grid on; ylim([-0.3 0.4])
xlabel('desfase (muestras)'); title('Sin tendencia de 2.º grado')
exportgraphics(f, 'figs/p1_fig3_tramo.png', 'Resolution', res); close(f);
[p2, fr2] = periodogram(d2, [], [], fs);
f = figure('Position', [100 100 640 320]); plot(fr2(2:end), 10*log10(p2(2:end)), 'Color', az); grid on; ylim([-80 -10])
xlabel('frecuencia (Hz)'); ylabel('potencia (dB)'); title('Periodograma del tramo (sin tendencia de 2.º grado)')
exportgraphics(f, 'figs/p1_fig3b_periodograma.png', 'Resolution', res); close(f);
[~, ipk] = max(p2(fr2 > 1)); frp = fr2(fr2 > 1);
dv = diff(unique(seg));
fprintf('TRAMO: media %.3f ; var cruda %.5f ; var sin tend (1) %.5f ; (2) %.5f ; deriva %.3f C ; desv. (2) %.4f C\n', ...
    mean(seg), var(seg), var(d1), var(d2), seg(1)-seg(end), std(d2));
fprintf('TRAMO: ACF rez 1..5 lineal %s ; cuadratica %s ; fuera de banda (40) lineal %d cuadratica %d ; banda %.3f\n', ...
    mat2str(r1(lg>=1 & lg<=5)', 3), mat2str(r2(lg>=1 & lg<=5)', 3), sum(abs(r1(lg>0))>b), sum(abs(r2(lg>0))>b), b);
fprintf('TRAMO: paso del ADC %.4f C (%d valores distintos) ; desv/paso = %.2f ; pico mayor del periodograma (>1 Hz): %.1f Hz ; piso medio %.1f dB ; ', ...
    min(dv), numel(unique(seg)), std(d2)/min(dv), frp(ipk), mean(10*log10(p2(fr2>5))));
fprintf('potencia por debajo de 1 Hz: %.0f %%\n', 100*sum(p2(fr2<=1))/sum(p2));

%% Fig 4 - Reto: ventilador ----------------------------------------------------------------------------
Tc2 = c.Tc(:);  t2 = (0:numel(Tc2)-1)'/fs;
sinV = Tc2(90*fs+1:120*fs);  conV = Tc2(150*fs+1:180*fs);
sD = detrend(sinV, 2);  cD = detrend(conV, 2);
% constante de tiempo: y = a + b exp(-t/tau), a libre; ventana de 120 s sin ventilador (registro sin ventilador) y 60 s con
[tauSin, aSin, bSin] = ajustar_tau(T(60*fs+1:180*fs), fs);
[tauCon, aCon, bCon] = ajustar_tau(Tc2(120*fs+1:180*fs), fs);
tauSin60 = ajustar_tau(Tc2(60*fs+1:120*fs), fs);
ambiente = mean(T(1:200));
tauSinF = ajustar_tau_fijo(T(60*fs+1:180*fs), fs, ambiente);
tauConF = ajustar_tau_fijo(Tc2(120*fs+1:180*fs), fs, ambiente);
f = figure('Position', [100 100 700 620]);
subplot(2,1,1); plot(t2, Tc2, 'Color', az); grid on; hold on
tf = (0:60*fs-1)'/fs; plot(120+tf, aCon + bCon*exp(-tf/tauCon), '--', 'Color', ro, 'LineWidth', 1.8);
xline([60 120], ':', 'Color', gr); text(61, 30, 'LED se apaga', 'FontSize', 9); text(98, 29, 'ventilador >>', 'FontSize', 9);
xlabel('tiempo (s)'); ylabel('temperatura (°C)'); title('Registro con ventilador en los últimos 60 s'); legend({'datos', sprintf('ajuste con ventilador, \\tau = %.1f s', tauCon)}, 'Location', 'northeast')
subplot(2,1,2); [pa, fa] = periodogram(sD, [], [], fs); [pb, ~] = periodogram(cD, [], [], fs);
plot(fa(2:end), 10*log10(pa(2:end)), 'Color', az); hold on; plot(fa(2:end), 10*log10(pb(2:end)), 'Color', ro); grid on; ylim([-80 -10])
xlabel('frecuencia (Hz)'); ylabel('potencia (dB)'); title('Periodogramas (sin tendencia de 2.º grado)'); legend({'sin ventilador (90-120 s)', 'con ventilador (150-180 s)'})
exportgraphics(f, 'figs/p1_fig4_reto.png', 'Resolution', res); close(f);
fprintf('RETO: sin vent. media %.2f var cruda %.4f var sin tend(2) %.5f (1: %.5f) ; con vent. media %.2f var cruda %.4f var sin tend(2) %.5f (1: %.5f)\n', ...
    mean(sinV), var(sinV), var(sD), var(detrend(sinV,1)), mean(conV), var(conV), var(cD), var(detrend(conV,1)));
fprintf('RETO tau: sin vent. (120 s, a libre) %.1f s ; (60 s, a libre) %.1f s ; a fijo en ambiente %.1f C: %.1f s ; con vent. a libre %.1f s ; a fijo %.1f s\n', ...
    tauSin, tauSin60, ambiente, tauSinF, tauCon, tauConF);
fprintf('RETO: cociente sin/con a libre %.1f ; a fijo %.1f ; temperatura al inicio del registro con ventilador %.1f C ; a 120 s %.1f ; a 180 s %.1f\n', ...
    tauSin/tauCon, tauSinF/tauConF, mean(Tc2(1:200)), mean(Tc2(11900:12100)), mean(Tc2(end-100:end)));
fprintf('RETO: fuera de la banda ACF? fin. Tc2 maximo %.2f\n', max(Tc2));
disp('Figuras guardadas en figs/');

%% funciones ---------------------------------------------------------------------------------------------
function [r, lag] = acfc(x, L)
    x = x(:) - mean(x);  n = numel(x);  r = zeros(2*L+1, 1);  lag = (-L:L)';
    for k = 0:L
        v = sum(x(1:n-k).*x(1+k:n))/sum(x.^2);  r(L+1+k) = v;  r(L+1-k) = v;
    end
    r = r(lag >= 0);  lag = lag(lag >= 0);
end
function [tau, a, b] = ajustar_tau(yy, fs)
    % y(t) = a + b*exp(-t/tau); para cada tau, a y b salen por minimos cuadrados lineales
    yy = yy(:);  tt = (0:numel(yy)-1)'/fs;
    sse = @(tau) sum((yy - [ones(size(tt)) exp(-tt/tau)] * ([ones(size(tt)) exp(-tt/tau)] \ yy)).^2);
    tau = fminbnd(sse, 0.5, 20*tt(end));
    X = [ones(size(tt)) exp(-tt/tau)];  cf = X \ yy;  a = cf(1);  b = cf(2);
end
function tau = ajustar_tau_fijo(yy, fs, a)
    % igual, pero con la temperatura final a = temperatura ambiente conocida (solo se ajustan b y tau)
    yy = yy(:) - a;  tt = (0:numel(yy)-1)'/fs;
    sse = @(tau) sum((yy - exp(-tt/tau) * (exp(-tt/tau) \ yy)).^2);
    tau = fminbnd(sse, 0.5, 5000);
end
