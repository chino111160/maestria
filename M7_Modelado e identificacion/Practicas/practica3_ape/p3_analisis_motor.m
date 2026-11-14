% PRACTICA 3 APE - Partes B y Reto: ajuste ARX del motor con PRBS, validacion cruzada y comparacion con escalon
% Lee los registros de p3_adquisicion.m. Con sufijo = '_SIM' usa el ensayo general simulado.
% Imprime todos los numeros del informe y guarda las figuras en figs/.
clear; clc; close all;
sufijo = '';                                      % '' = datos reales del motor ; '_SIM' = ensayo general simulado
carpeta = fileparts(mfilename('fullpath'));
carpetaFigs = fullfile(carpeta, 'figs');  if ~exist(carpetaFigs, 'dir'), mkdir(carpetaFigs); end
P = load(fullfile(carpeta, ['epc_p3_prbs' sufijo '.mat']));
E = load(fullfile(carpeta, ['epc_p3_escalon' sufijo '.mat']));
Ts = P.Ts;  N = numel(P.uI);  t = (0:N-1)'*Ts;
%% Alineacion de la lectura con la salida (la lectura de ai1 arranca tarde: ver p3_alinear.m)
wI_sin = P.wI;  uI_sin = P.uI;                 % sin alinear (solo para la figura de la alineacion)
if isfield(P, 'yI')
    [P.wI, P.uI, dI] = p3_alinear(P.yI, P.uI, P.fsAdq, P.ppr, Ts);
    [P.wV, P.uV, dV] = p3_alinear(P.yV, P.uV, P.fsAdq, P.ppr, Ts);
    [E.wE, E.uE, dE] = p3_alinear(E.yE, E.uE, P.fsAdq, P.ppr, Ts, dI);     % escalon: mismo desfase del equipo
    M = min([numel(P.wI), numel(P.wV), numel(E.wE)]);                       % mismo largo en los tres registros
    P.wI = P.wI(1:M); P.uI = P.uI(1:M); P.wV = P.wV(1:M); P.uV = P.uV(1:M); E.wE = E.wE(1:M); E.uE = E.uE(1:M);
    N = M;  t = (0:N-1)'*Ts;
    fprintf('Desfase de la lectura respecto a la salida: ident %d muestras (%.1f ms), valid %d (%.1f ms), escalon (usa el de ident) %d ; %d ventanas por registro tras alinear\n', ...
        dI, 1000*dI/P.fsAdq, dV, 1000*dV/P.fsAdq, dE, M);
else
    fprintf('AVISO: este archivo no trae la senal cruda; no se pudo alinear la lectura con la salida.\n');
end
fprintf('=== %s ===\n', ['Datos ' ifelse(isempty(sufijo), 'REALES', 'SIMULADOS (ensayo general)')]);
fprintf('Ts = %.3f s, %d ventanas por registro; niveles PRBS %.1f / %.1f V\n', Ts, N, P.Vbajo, P.Valto);

%% 0) Datos: quitar el promedio de cada registro (el modelo describe cambios alrededor del punto de operacion)
quitar = @(x) x(:) - mean(x(:));
uI = quitar(P.uI);  wI = quitar(P.wI);
uV = quitar(P.uV);  wV = quitar(P.wV);
uE = quitar(E.uE);  wE = quitar(E.wE);
fprintf('Promedios: PRBS ident u = %.3f V, w = %.1f rad/s ; PRBS valid u = %.3f V, w = %.1f rad/s ; escalon u = %.3f V, w = %.1f rad/s\n', ...
    mean(P.uI), mean(P.wI), mean(P.uV), mean(P.wV), mean(E.uE), mean(E.wE));
fprintf('Sincronia: corr(u,w) a retardo 0 = %.3f, retardo +1 = %.3f, retardo -1 = %.3f (el maximo cerca de 0/+1 indica u(k) alineado con w(k))\n', ...
    corr_lag(uI, wI, 0), corr_lag(uI, wI, 1), corr_lag(uI, wI, -1));

%% 1) Modelo del manual: ARX [1 1 1] con LS por lotes (mi codigo) y con arx de MATLAB
na = 1; nb = 1; nk = 1;
[Phi, yv, k0] = arx_regresores(wI, uI, na, nb, nk);
th = ls_por_lotes(Phi, yv);
zI = iddata(wI, uI, Ts);  zV = iddata(wV, uV, Ts);
m_tb = arx(zI, [na nb nk]);
th_tb = [m_tb.A(2:end), m_tb.B(nk+1:end)]';
fprintf('\n--- ARX [1 1 1] (PRBS, ident) ---\n');
fprintf('LS propio : a1 = %8.5f  b1 = %8.5f\n', th);
fprintf('arx MATLAB: a1 = %8.5f  b1 = %8.5f   (dif = %.1e)\n', th_tb, norm(th - th_tb));
res = yv - Phi*th;  s2 = sum(res.^2)/(numel(yv) - numel(th));
cov_th = s2*inv(Phi'*Phi);  ee = sqrt(diag(cov_th));
fprintf('Error estandar (1 sigma): a1 +-%.5f  b1 +-%.5f ; desv. del residuo = %.2f rad/s\n', ee, sqrt(s2));
polo = -th(1);  tauM = -Ts/log(polo);  gDC = th(2)/(1 + th(1));
fprintf('Polo = %.4f  -> tau = %.4f s ; ganancia DC = b1/(1+a1) = %.2f rad/s por V\n', polo, tauM, gDC);

%% 2) Validacion cruzada (PRBS independiente, NO usada en el ajuste)
yfr = simular_arx(th, uV, wV(1:k0-1), na, nb, nk);                 % simulacion libre
fitLibre = ajuste_fit(wV(k0:end), yfr(k0:end));
[Phv, yvv] = arx_regresores(wV, uV, na, nb, nk);
fit1 = ajuste_fit(yvv, Phv*th);                                    % prediccion a un paso
[~, fit_tb] = compare(zV, m_tb);  fit_tb = fit_tb(1);
fprintf('\nValidacion (PRBS independiente): FIT simulacion libre = %.2f %% (compare: %.2f %%) ; FIT 1 paso = %.2f %%\n', fitLibre, fit_tb, fit1);
fitAjuste = ajuste_fit(yv, Phi*th);
fprintf('Sobre los datos de AJUSTE (1 paso) = %.2f %%  (no cuenta como validacion)\n', fitAjuste);
rv = yvv - Phv*th;
nc = 30;  ac = acf_simple(rv, nc);  lim = 1.96/sqrt(numel(rv));
xc = zeros(nc+1,1);  for j = 0:nc, xc(j+1) = corr_lag(uV(k0:end), rv, j); end
fprintf('Residuos de validacion: autocorrelacion fuera de +-%.3f: %d de %d retardos ; correl. con la entrada fuera: %d de %d\n', ...
    lim, sum(abs(ac(2:end)) > lim), nc, sum(abs(xc) > lim), nc+1);

%% 3) Modelos alternativos
cand = [1 1 1; 1 1 0; 1 2 0; 2 2 1; 2 2 0];
fprintf('\n--- Comparacion de estructuras ARX (ident con PRBS ident, FIT con PRBS de validacion) ---\n');
fprintf('  [na nb nk]   FIT libre   FIT 1 paso   AIC(ident)\n');
for q = 1:size(cand,1)
    a = cand(q,1); b = cand(q,2); c = cand(q,3);
    [Pq, yq, kq] = arx_regresores(wI, uI, a, b, c);
    tq = ls_por_lotes(Pq, yq);
    yfq = simular_arx(tq, uV, wV(1:kq-1), a, b, c);
    [Pqv, yqv] = arx_regresores(wV, uV, a, b, c);
    nn = numel(yq);  aicq = nn*log(sum((yq - Pq*tq).^2)/nn) + 2*numel(tq);
    fprintf('  [%d %d %d]      %7.2f     %7.2f      %9.1f\n', a, b, c, ajuste_fit(wV(kq:end), yfq(kq:end)), ajuste_fit(yqv, Pqv*tq), aicq);
end

%% 4) RLS sobre los datos reales
[thR1, hR1]   = rls_recursivo(Phi, yv, 1.00, 1e4*eye(2), [0;0]);
[thR99, hR99] = rls_recursivo(Phi, yv, 0.99, 1e4*eye(2), [0;0]);
fprintf('\nRLS lambda=1   : a1 = %8.5f  b1 = %8.5f  (dif con LS %.1e)\n', thR1, norm(thR1 - th));
fprintf('RLS lambda=0.99: a1 = %8.5f  b1 = %8.5f  (dif con LS %.1e) ; ultimos 300: desv. a1 %.4f, b1 %.4f\n', thR99, norm(thR99 - th), std(hR99(end-299:end,1)), std(hR99(end-299:end,2)));
kc = find(vecnorm(hR1 - th', 2, 2)/norm(th) > 0.05, 1, 'last');  if isempty(kc), kc = 0; end
fprintf('RLS lambda=1 queda dentro del 5 %% de LS desde la muestra %d (t = %.2f s)\n', kc+1, (kc+k0)*Ts);

%% 5) RETO: escalon contra PRBS
[PhE, yE, kE] = arx_regresores(wE, uE, na, nb, nk);
thE = ls_por_lotes(PhE, yE);
resE = yE - PhE*thE;  s2E = sum(resE.^2)/(numel(yE) - 2);  eeE = sqrt(diag(s2E*inv(PhE'*PhE)));
yfE = simular_arx(thE, uV, wV(1:kE-1), na, nb, nk);
fitLibreE = ajuste_fit(wV(kE:end), yfE(kE:end));
fit1E = ajuste_fit(yvv, Phv*thE);
cPRBS = cond(Phi'*Phi);  cStep = cond(PhE'*PhE);
sv_P = svd(Phi'*Phi);  sv_E = svd(PhE'*PhE);
fprintf('\n--- RETO: escalon vs PRBS (mismo ARX [1 1 1]) ---\n');
fprintf('PRBS   : a1 = %8.5f  b1 = %8.5f  ; error estandar +-%.5f / +-%.5f ; cond(Phi''Phi) = %.3g\n', th, ee, cPRBS);
fprintf('Escalon: a1 = %8.5f  b1 = %8.5f  ; error estandar +-%.5f / +-%.5f ; cond(Phi''Phi) = %.3g\n', thE, eeE, cStep);
fprintf('Validacion con la PRBS independiente: FIT libre PRBS = %.2f %%, escalon = %.2f %% ; FIT 1 paso PRBS = %.2f %%, escalon = %.2f %%\n', ...
    fitLibre, fitLibreE, fit1, fit1E);
poloE = -thE(1);  gE = thE(2)/(1 + thE(1));
fprintf('Escalon: polo = %.4f (tau %.4f s), ganancia DC = %.2f ; PRBS: polo = %.4f (tau %.4f s), ganancia DC = %.2f\n', ...
    poloE, -Ts/log(abs(poloE)), gE, polo, tauM, gDC);
% rango efectivo: cuantos valores singulares de Phi'Phi son mayores que 1e-6 del mayor
fprintf('Valores singulares de Phi''Phi: PRBS = [%.3g %.3g], escalon = [%.3g %.3g]\n', sv_P, sv_E);
% sensibilidad al ruido: repetir el ajuste con escalon agregando ruido de la medida del encoder (1 paso = 8.7 rad/s)
rng(7);  nrep = 200;  thS = zeros(nrep,2);  thP = zeros(nrep,2);
q = 2*pi/E.ppr/Ts;  % escalon de cuantizacion de la velocidad [rad/s]
for r = 1:nrep
    nz = q*(rand(N,1) - 0.5);
    [Pa, ya] = arx_regresores(wE + nz, uE, na, nb, nk);   thS(r,:) = ls_por_lotes(Pa, ya)';
    [Pb, yb] = arx_regresores(wI + nz, uI, na, nb, nk);   thP(r,:) = ls_por_lotes(Pb, yb)';
end
fprintf('Repitiendo con ruido de cuantizacion extra (%d corridas): desv. de a1 y b1 -> PRBS [%.4f %.4f], escalon [%.4f %.4f] ; sesgo medio de a1 -> PRBS %.4f, escalon %.4f\n', ...
    nrep, std(thP), std(thS), mean(thP(:,1)) - th(1), mean(thS(:,1)) - thE(1));

%% 6) Modelo recomendado ARX [1 2 0] (y el Reto repetido con esa misma estructura)
% La velocidad de cada ventana se promedia sobre el mismo tramo en que se aplica u(k), asi que u(k) ya
% actua en w(k) (retardo 0) y ademas u(k-1) sigue influyendo: eso es [1 2 0], no el [1 1 1] del manual.
n2 = [1 2 0];
[Ph2, y2, k2] = arx_regresores(wI, uI, n2(1), n2(2), n2(3));
th2 = ls_por_lotes(Ph2, y2);
s22 = sum((y2 - Ph2*th2).^2)/(numel(y2) - numel(th2));  ee2 = sqrt(diag(s22*inv(Ph2'*Ph2)));
yfr2 = simular_arx(th2, uV, wV(1:k2-1), n2(1), n2(2), n2(3));
fitLibre2 = ajuste_fit(wV(k2:end), yfr2(k2:end));
[Phv2, yvv2] = arx_regresores(wV, uV, n2(1), n2(2), n2(3));
fit12 = ajuste_fit(yvv2, Phv2*th2);
polo2 = -th2(1);  tau2 = -Ts/log(polo2);  gDC2 = (th2(2) + th2(3))/(1 + th2(1));
rv2 = yvv2 - Phv2*th2;  ac2 = acf_simple(rv2, nc);  lim2 = 1.96/sqrt(numel(rv2));
fprintf('\n--- ARX [1 2 0] (recomendado) ---\n');
fprintf('a1 = %8.5f  b1 = %8.4f  b2 = %8.4f ; error estandar +-%.5f / +-%.4f / +-%.4f ; desv. del residuo = %.2f rad/s\n', th2, ee2, sqrt(s22));
fprintf('Polo = %.4f -> tau = %.4f s ; ganancia DC = (b1+b2)/(1+a1) = %.2f rad/s por V\n', polo2, tau2, gDC2);
fprintf('Validacion: FIT libre = %.2f %% ; FIT 1 paso = %.2f %% ; residuo: autocorrelacion fuera de +-%.3f: %d de %d retardos\n', ...
    fitLibre2, fit12, lim2, sum(abs(ac2(2:end)) > lim2), nc);
[PhE2, yE2, kE2] = arx_regresores(wE, uE, n2(1), n2(2), n2(3));
thE2 = ls_por_lotes(PhE2, yE2);
yfE2 = simular_arx(thE2, uV, wV(1:kE2-1), n2(1), n2(2), n2(3));
fitLibreE2 = ajuste_fit(wV(kE2:end), yfE2(kE2:end));
fit1E2 = ajuste_fit(yvv2, Phv2*thE2);
cPRBS2 = cond(Ph2'*Ph2);  cStep2 = cond(PhE2'*PhE2);
fprintf('Reto con [1 2 0]: PRBS  a1 = %7.4f b1 = %7.3f b2 = %7.3f cond = %.3g FIT libre %.2f %% (1 paso %.2f %%)\n', th2, cPRBS2, fitLibre2, fit12);
fprintf('                  Escal a1 = %7.4f b1 = %7.3f b2 = %7.3f cond = %.3g FIT libre %.2f %% (1 paso %.2f %%) ; ganancia DC escalon = %.2f\n', ...
    thE2, cStep2, fitLibreE2, fit1E2, (thE2(2) + thE2(3))/(1 + thE2(1)));
fprintf('Referencia: pendiente estatica 138.5 rad/s/V (14-nov) ; ganancia del salto 1->3 V = %.1f rad/s/V ; promedio de w en la PRBS = %.1f rad/s (la recta estatica daria %.1f)\n', ...
    (mean(E.wE(end-200:end)) - mean(E.wE(max(1,find(E.uE > 2, 1) - 30):find(E.uE > 2, 1) - 1)))/2, mean(P.wI), 138.51*(mean(P.uI) - 0.42));

%% Figuras
estilo = {'LineWidth', 1.2};
% F1: alineacion (correlacion entre u(k) y w(k+L), antes y despues de alinear)
f = figure('Position', [100 100 700 300]);
Ls = -6:6;  rs = zeros(size(Ls));  ra = rs;
for q = 1:numel(Ls)
    rs(q) = corr_lag(quitar(uI_sin), quitar(wI_sin), Ls(q));  ra(q) = corr_lag(uI, wI, Ls(q));
end
bar(Ls, [rs(:) ra(:)]); grid on; xlabel('retardo L (ventanas): u(k) con w(k+L)'); ylabel('correlacion');
legend('sin alinear', 'alineada', 'Location', 'northeast'); title('Alineacion de la lectura con la salida');
exportgraphics(f, fullfile(carpetaFigs, 'p3_fig1_alineacion.png'), 'Resolution', 200);
% F2: PRBS y respuesta (sincronia)
f = figure('Position', [100 100 700 420]);
ax1 = subplot(2,1,1); stairs(t, P.uI, estilo{:}); ylabel('u (V)'); grid on; xlim([0 4]); ylim([0 4]); title('Entrada PRBS y velocidad del motor');
ax2 = subplot(2,1,2); plot(t, P.wI, estilo{:}); ylabel('w (rad/s)'); xlabel('t (s)'); grid on; xlim([0 4]);
linkaxes([ax1 ax2], 'x');
exportgraphics(f, fullfile(carpetaFigs, 'p3_fig2_prbs.png'), 'Resolution', 200);
% F3: validacion
f = figure('Position', [100 100 700 380]);
plot(t, wV + mean(P.wV), 'Color', [0.2 0.2 0.2], estilo{:}); hold on; plot(t, yfr + mean(P.wV), 'Color', [0.1 0.4 0.8], estilo{:});
plot(t, yfr2 + mean(P.wV), 'Color', [0.85 0.2 0.1], estilo{:});
xlim([0 6]); grid on; xlabel('t (s)'); ylabel('w (rad/s)');
legend('motor (medido)', sprintf('ARX [1 1 1] (FIT %.1f %%)', fitLibre), sprintf('ARX [1 2 0] (FIT %.1f %%)', fitLibre2), 'Location', 'best'); title('Validacion con una PRBS independiente');
exportgraphics(f, fullfile(carpetaFigs, 'p3_fig3_validacion.png'), 'Resolution', 200);
% F4: RLS vs LS
f = figure('Position', [100 100 700 360]);
kk = (k0:N)'*Ts;
subplot(1,2,1); plot(kk, hR1(:,1), kk, hR99(:,1), estilo{:}); yline(th(1), '--k'); grid on; xlabel('t (s)'); ylabel('a_1'); title('Parametro a_1');
legend('\lambda = 1', '\lambda = 0.99', 'LS por lotes', 'Location', 'best');
subplot(1,2,2); plot(kk, hR1(:,2), kk, hR99(:,2), estilo{:}); yline(th(2), '--k'); grid on; xlabel('t (s)'); ylabel('b_1'); title('Parametro b_1');
exportgraphics(f, fullfile(carpetaFigs, 'p3_fig4_rls_motor.png'), 'Resolution', 200);
% F5: Reto
f = figure('Position', [100 100 900 360]);
subplot(1,2,1);
plot(t, wV + mean(P.wV), 'Color', [0.2 0.2 0.2], estilo{:}); hold on;
plot(t, yfr + mean(P.wV), 'Color', [0.85 0.2 0.1], estilo{:}); plot(t, yfE + mean(P.wV), 'Color', [0.1 0.4 0.8], estilo{:});
xlim([0 4]); grid on; xlabel('t (s)'); ylabel('w (rad/s)');
legend('medido', sprintf('PRBS (%.1f %%)', fitLibre), sprintf('escalon (%.1f %%)', fitLibreE), 'Location', 'best'); title('Validacion: PRBS vs escalon');
subplot(1,2,2);
semilogy([1 2], sv_P, 'o-', [1 2], sv_E, 's-', estilo{:}); grid on; xticks([1 2]); xticklabels({'mayor', 'menor'});
ylabel('valores singulares de \Phi^T\Phi'); legend('PRBS', 'escalon', 'Location', 'southwest'); title('Informacion en los datos');
exportgraphics(f, fullfile(carpetaFigs, 'p3_fig5_reto.png'), 'Resolution', 200);
% F6: residuos
f = figure('Position', [100 100 700 330]);
xc2 = zeros(nc+1,1);  for j = 0:nc, xc2(j+1) = corr_lag(uV(k2:end), rv2, j); end
fprintf('Modelo [1 2 0]: residuo vs entrada fuera de +-%.3f: %d de %d retardos ; autocorrelacion del residuo en el retardo 1 = %.3f\n', lim2, sum(abs(xc2) > lim2), nc+1, ac2(2));
subplot(1,2,1); stem(0:nc, ac2, 'filled', 'MarkerSize', 3); hold on; yline(lim2, '--r'); yline(-lim2, '--r'); grid on; xlabel('retardo'); title('Autocorrelacion del residuo [1 2 0]');
subplot(1,2,2); stem(0:nc, xc2, 'filled', 'MarkerSize', 3); hold on; yline(lim2, '--r'); yline(-lim2, '--r'); grid on; xlabel('retardo'); title('Residuo vs entrada [1 2 0]');
exportgraphics(f, fullfile(carpetaFigs, 'p3_fig6_residuos.png'), 'Resolution', 200);

save(fullfile(carpeta, ['p3_resultados' sufijo '.mat']), 'th', 'thE', 'ee', 'eeE', 'fitLibre', 'fit1', 'fitLibreE', 'fit1E', 'cPRBS', 'cStep', 'polo', 'tauM', 'gDC', 'th2', 'thE2', 'ee2', 'fitLibre2', 'fit12', 'fitLibreE2', 'fit1E2', 'cPRBS2', 'cStep2', 'polo2', 'tau2', 'gDC2', 'dI');

function r = corr_lag(u, y, lag)
% correlacion (coeficiente) entre u(k) e y(k+lag)
    u = u(:); y = y(:);
    if lag >= 0, a = u(1:end-lag); b = y(1+lag:end); else, a = u(1-lag:end); b = y(1:end+lag); end
    r = sum((a - mean(a)).*(b - mean(b)))/sqrt(sum((a - mean(a)).^2)*sum((b - mean(b)).^2));
end
function ac = acf_simple(x, nlag)
    x = x(:) - mean(x);  ac = zeros(nlag+1, 1);
    for j = 0:nlag, ac(j+1) = sum(x(1:end-j).*x(1+j:end))/sum(x.^2); end
end
function s = ifelse(c, a, b)
    if c, s = a; else, s = b; end
end
