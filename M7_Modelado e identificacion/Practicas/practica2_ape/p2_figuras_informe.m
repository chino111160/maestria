% Practica 2 APE - figuras y numeros del informe, a partir de los datos ya medidos.
% No necesita el equipo: usa epc_p2_estatico.mat, epc_p2_sinFreno.mat, epc_p2_conFreno.mat
% y (para el avance del proyecto) ../practica1_ape/epc_p1_sinVent.mat o la copia local.
% Requiere System Identification Toolbox y Signal Processing Toolbox.
% Guarda las figuras en la carpeta figs/ y escribe los numeros en pantalla.

carpeta = fileparts(mfilename('fullpath'));
cd(carpeta);
if ~exist('figs', 'dir'), mkdir('figs'); end
addpath(carpeta);
res = 200;                                     % resolucion de las figuras (ppp)
az = [0 0.447 0.741]; ro = [0.85 0.325 0.098]; ve = [0.466 0.674 0.188]; gr = [0.5 0.5 0.5];

%% 1. Caracterizacion estatica --------------------------------------------------------
e = load('epc_p2_estatico.mat');                 % Vs, wss, p, Vlin, VlinSup
Varr = -e.p(2)/e.p(1);
idx = e.Vs >= e.Vlin & e.Vs <= e.VlinSup;
f = figure('Position', [100 100 640 400]); hold on; grid on
patch([0 0.5 0.5 0], [0 0 170 170], gr, 'FaceAlpha', 0.18, 'EdgeColor', 'none');
patch([e.Vlin e.VlinSup e.VlinSup e.Vlin], [0 0 170 170], ve, 'FaceAlpha', 0.12, 'EdgeColor', 'none');
plot(e.Vs, e.wss, 'o-', 'Color', az, 'LineWidth', 1.4, 'MarkerFaceColor', az);
Vf = linspace(Varr, e.VlinSup, 20);
plot(Vf, polyval(e.p, Vf), '--', 'Color', ro, 'LineWidth', 1.8);
text(0.05, 160, 'zona muerta', 'FontSize', 10); text(1.3, 20, 'región lineal', 'FontSize', 10);
xlabel('Voltaje aplicado (V)'); ylabel('Velocidad del motor (rad/s)'); ylim([0 170]); xlim([0 5])
legend({'', '', 'medido', 'recta de la región lineal'}, 'Location', 'southeast');
exportgraphics(f, 'figs/p2_fig1_estatica.png', 'Resolution', res); close(f);
fprintf('ESTATICA: pendiente %.2f rad/s/V, arranque extrapolado %.2f V, w(3 V)=%.1f, w(3.25 V)=%.1f, w(5 V)=%.1f\n', ...
    e.p(1), Varr, e.wss(e.Vs==3), e.wss(e.Vs==3.25), e.wss(e.Vs==5));

%% 2. Escalon: senal cruda y velocidad ---------------------------------------------------
s = load('epc_p2_sinFreno.mat');  c = load('epc_p2_conFreno.mat');
fsA = s.fsAdq;  y = s.y(:);
i0 = round(2.000*fsA);  iz = i0:i0+59;           % 6 ms de senal cruda
f = figure('Position', [100 100 640 520]);
subplot(2,1,1); plot((iz-1)/fsA*1000, y(iz), 'o-', 'Color', az, 'MarkerSize', 4, 'MarkerFaceColor', az); grid on
xlabel('tiempo (ms)'); ylabel('señal del encoder (V)'); title('Señal cruda del encoder (6 ms)')
subplot(2,1,2); plot(s.tw, s.w, 'Color', az, 'LineWidth', 1.2); grid on; hold on
xline(0.5, '--', 'escalón 1 → 3 V', 'Color', ro, 'LabelVerticalAlignment', 'bottom');
xlabel('tiempo (s)'); ylabel('velocidad (rad/s)'); title('Velocidad calculada (ventana de 20 ms)')
exportgraphics(f, 'figs/p2_fig2_escalon.png', 'Resolution', res); close(f);
w1 = mean(s.w(s.tw>0.2 & s.tw<0.5)); w2 = mean(s.w(s.tw>1.5 & s.tw<2.4));
k = find(s.tw>0.5 & movmean(s.w,3) >= w1+0.632*(w2-w1), 1);
fprintf('ESCALON: w antes %.1f, w despues %.1f rad/s ; 63%% a los %.3f s ; frecuencia de pulsos %.0f Hz (%.1f muestras por pulso a %d Hz)\n', ...
    w1, w2, s.tw(k)-0.5, w2*s.ppr/(2*pi), fsA/(w2*s.ppr/(2*pi)), fsA);

%% 3. Periodograma ---------------------------------------------------------------------
Ts = s.ventana;  yw = detrend(s.w(:));  N = numel(yw);
[pxx, fr] = periodogram(yw, [], [], 1/Ts);
f = figure('Position', [100 100 640 380]);
semilogx(fr(2:end), 10*log10(pxx(2:end)), 'Color', az, 'LineWidth', 1.4); grid on
xlabel('frecuencia (Hz)'); ylabel('potencia (dB)'); title('Periodograma de la velocidad (sin tendencia)')
exportgraphics(f, 'figs/p2_fig3_periodograma.png', 'Resolution', res); close(f);
pot = cumsum(pxx)/sum(pxx);
fprintf('PERIODOGRAMA: 90%% de la potencia por debajo de %.2f Hz ; 99%% por debajo de %.2f Hz ; piso por encima de 5 Hz: %.1f dB\n', ...
    fr(find(pot>=0.90,1)), fr(find(pot>=0.99,1)), mean(10*log10(pxx(fr>5))));

%% 4. Orden por AIC --------------------------------------------------------------------
r = ajustar_ar_arma(s.w, Ts, 8, 2);
z = r.z;  aicAR = zeros(1,10);
for n = 1:10, aicAR(n) = aic(ar(z, n, 'yw')); end
[~, nOpt] = min(aicAR);
f = figure('Position', [100 100 640 360]);
plot(1:10, aicAR, 'o-', 'Color', az, 'LineWidth', 1.4, 'MarkerFaceColor', az); grid on; hold on
plot(nOpt, aicAR(nOpt), 'o', 'Color', ro, 'MarkerSize', 12, 'LineWidth', 2);
xlabel('orden del modelo AR'); ylabel('AIC (menor es mejor)'); title(sprintf('Elección del orden (mínimo en n = %d)', nOpt))
exportgraphics(f, 'figs/p2_fig4_aic.png', 'Resolution', res); close(f);
fprintf('AIC: %s -> minimo en n=%d\n', mat2str(aicAR, 6), nOpt);
m1 = ar(z, 1, 'yw'); [~, fit1] = compare(z, m1, 1);
fprintf('AR(1): polo %.4f, FIT 1 paso %.1f%%, tau %.3f s\n', roots(m1.A), fit1, -Ts/log(roots(m1.A)));

%% 5. Comparacion AR / ARMA ---------------------------------------------------------------
yAR = predict(r.mAR, z, 1);  yARMA = predict(r.mARMA, z, 1);
t = (0:N-1)'*Ts;
f = figure('Position', [100 100 640 420]);
plot(t, z.y, 'k', 'LineWidth', 1.2); hold on
plot(t, yAR.y, '--', 'Color', az, 'LineWidth', 1.3); plot(t, yARMA.y, ':', 'Color', ro, 'LineWidth', 1.8); grid on
xlabel('tiempo (s)'); ylabel('velocidad sin tendencia (rad/s)'); xlim([0.3 3])
legend({'datos', sprintf('AR(8)  FIT %.1f %%', r.fitAR1), sprintf('ARMA(8,2)  FIT %.1f %%', r.fitARMA1)}, 'Location', 'southeast');
title('Predicción a un paso')
exportgraphics(f, 'figs/p2_fig5_prediccion.png', 'Resolution', res); close(f);
fprintf('FIT sin freno: AR(8) %.1f / %.1f ; ARMA(8,2) %.1f / %.1f (1 paso / 10 pasos)\n', r.fitAR1, r.fitAR10, r.fitARMA1, r.fitARMA10);
pAR = r.polosAR; [~, ii] = max(real(pAR(abs(imag(pAR))<1e-6))); pd = max(real(pAR(abs(imag(pAR))<1e-6)));
pAm = r.polosARMA; [~, jj] = max(abs(pAm));
fprintf('Polo AR dominante %.4f -> tau %.3f s ; ARMA polo mayor |p|=%.4f -> tau %.3f s\n', pd, -Ts/log(pd), abs(pAm(jj)), -Ts/log(abs(pAm(jj))));
fprintf('Polos AR  : %s\nPolos ARMA: %s\n', mat2str(round(sort(pAR,'ComparisonMethod','abs'),4)), mat2str(round(sort(pAm,'ComparisonMethod','abs'),4)));

%% 6. Residuos (blancura) --------------------------------------------------------------
band = 1.96/sqrt(N);  L = 20;
mods = {r.mAR, r.mARMA};  nom = {'AR(8)', 'ARMA(8,2)'};  npar = [8 10];
chi = [21.026 18.307];                           % chi-cuadrado 95 % con (20 - parametros) grados de libertad
f = figure('Position', [100 100 700 340]);
for q = 1:2
    ee = pe(mods{q}, z); ee = ee.y - mean(ee.y);
    ac = zeros(L+1,1); for kk = 0:L, ac(kk+1) = sum(ee(1:N-kk).*ee(1+kk:N))/sum(ee.^2); end
    Q = N*(N+2)*sum(ac(2:end).^2 ./ (N-(1:L)'));
    subplot(1,2,q); stem(1:L, ac(2:end), 'filled', 'Color', az); hold on
    yline(band, '--', 'Color', ro); yline(-band, '--', 'Color', ro); grid on; ylim([-0.4 0.4])
    xlabel('desfase (pasos de 20 ms)'); title(sprintf('%s: Q = %.1f', nom{q}, Q))
    if q == 1, ylabel('autocorrelación del residuo'); end
    fprintf('RESIDUOS %s: banda +-%.3f ; fuera de banda %d de %d ; Q=%.1f (limite %.1f)\n', nom{q}, band, sum(abs(ac(2:end))>band), L, Q, chi(q));
end
exportgraphics(f, 'figs/p2_fig6_residuos.png', 'Resolution', res); close(f);

%% 7. Reto del freno ----------------------------------------------------------------------
rc = ajustar_ar_arma(c.w, c.ventana, 8, 2);
th = linspace(0, 2*pi, 200);
f = figure('Position', [100 100 700 640]);
subplot(2,1,1); plot(s.tw, s.w, 'Color', az, 'LineWidth', 1.2); hold on; plot(c.tw, c.w, 'Color', ro, 'LineWidth', 1.2); grid on
xlabel('tiempo (s)'); ylabel('velocidad (rad/s)'); legend({'sin freno', 'con freno'}, 'Location', 'southwest'); title('Escalón 1 → 3 V con y sin freno')
subplot(2,1,2); plot(cos(th), sin(th), 'k-'); hold on; axis equal; grid on
plot(real(r.polosAR), imag(r.polosAR), 'x', 'Color', az, 'MarkerSize', 10, 'LineWidth', 1.8)
plot(real(rc.polosAR), imag(rc.polosAR), 'o', 'Color', ro, 'MarkerSize', 8, 'LineWidth', 1.6)
xlabel('parte real'); ylabel('parte imaginaria'); xlim([-1.15 1.15]); ylim([-1.15 1.15])
legend({'círculo unitario', 'sin freno', 'con freno'}, 'Location', 'eastoutside'); title('Polos del AR(8) (z)')
exportgraphics(f, 'figs/p2_fig7_reto.png', 'Resolution', res); close(f);
poRC = rc.polosAR; pdc = max(real(poRC(abs(imag(poRC))<1e-6)));
fprintf('RETO con freno: AR %.1f/%.1f ; ARMA %.1f/%.1f ; polo real dominante AR %.4f (tau %.3f s)\n', rc.fitAR1, rc.fitAR10, rc.fitARMA1, rc.fitARMA10, pdc, -c.ventana/log(pdc));
wc = c.w(:); tc = c.tw(:);
fprintf('Freno: w medio 2.0-3.0 s = %.0f ; 4.5-5.0 s = %.0f rad/s ; minimo %.0f rad/s\n', mean(wc(tc>2&tc<3)), mean(wc(tc>4.5)), min(wc(tc>3)));

%% 8. Avance del proyecto (datos de la Practica 1) -------------------------------------------
if exist(fullfile(carpeta, 'epc_p1_sinVent.mat'), 'file')
    a = load(fullfile(carpeta, 'epc_p1_sinVent.mat'), 'Tc', 'fs');
else
    a = load(fullfile(carpeta, '..', 'practica1_ape', 'epc_p1_sinVent.mat'), 'Tc', 'fs');
end
x0 = a.Tc(end-30*a.fs+1:end);  fsT = a.fs;
nOut = sum(isoutlier(x0, 'movmedian', fsT));
x1 = filloutliers(x0, 'linear', 'movmedian', fsT);
tT = (0:numel(x1)-1)'/fsT;
tend = polyval(polyfit(tT, x1, 2), tT);
xd = detrend(x1, 2);  ne = round(0.7*numel(xd));  TsT = 1/fsT;
ze = iddata(xd(1:ne), [], TsT);  zv = iddata(xd(ne+1:end), [], TsT);
aT = zeros(1,6); for na = 1:6, aT(na) = aic(ar(ze, na, 'yw')); end
[~, nA] = min(aT);
aM = inf(4,3); for na = 1:4, for nc = 1:3, aM(na,nc) = aic(armax(ze, [na nc])); end, end
[~, im] = min(aM(:)); [nM, cM] = ind2sub(size(aM), im);
mA = ar(ze, nA, 'yw');  mM = armax(ze, [nM cM]);
[~, fA] = compare(zv, mA, 1);  [~, fM] = compare(zv, mM, 1);
ev = pe(mM, zv); ev = ev.y - mean(ev.y); Nv = numel(ev); acv = zeros(21,1);
for kk = 0:20, acv(kk+1) = sum(ev(1:Nv-kk).*ev(1+kk:Nv))/sum(ev.^2); end
bandv = 1.96/sqrt(Nv);
f = figure('Position', [100 100 700 560]);
subplot(2,1,1); plot(tT, x0, 'Color', gr); hold on; plot(tT, tend, 'Color', ro, 'LineWidth', 1.8); grid on
xlabel('tiempo (s)'); ylabel('temperatura (°C)'); legend({'datos medidos', 'tendencia cuadrática'}, 'Location', 'northeast'); title('Últimos 30 s del enfriamiento (Práctica 1)')
subplot(2,1,2); tv = tT(ne+1:end); plot(tv, zv.y, 'k'); hold on
yv1 = predict(mA, zv, 1); yv2 = predict(mM, zv, 1);
plot(tv, yv1.y, '--', 'Color', az, 'LineWidth', 1.4); plot(tv, yv2.y, ':', 'Color', ro, 'LineWidth', 1.8); grid on
xlabel('tiempo (s)'); ylabel('temperatura sin tendencia (°C)'); title('Datos de validación y predicción a un paso')
legend({'datos', sprintf('AR(%d) FIT %.1f %%', nA, fA), sprintf('ARMA(%d,%d) FIT %.1f %%', nM, cM, fM)}, 'Location', 'northeast');
exportgraphics(f, 'figs/p2_fig8_avance.png', 'Resolution', res); close(f);
fprintf('AVANCE: %d atipicos de %d ; estimacion %d / validacion %d datos ; AR(%d) y ARMA(%d,%d) ; FIT valid. %.1f / %.1f ; residuos ARMA fuera de banda %d de 20 (banda +-%.3f)\n', ...
    nOut, numel(x0), ne, numel(xd)-ne, nA, nM, cM, fA, fM, sum(abs(acv(2:end))>bandv), bandv);
fprintf('AVANCE: media %.3f C, desv. cruda %.4f, desv. sin tendencia %.4f ; rango de la tendencia %.3f C\n', mean(x1), std(x1), std(xd), max(tend)-min(tend));
disp('Figuras guardadas en figs/');
