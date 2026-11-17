% PROYECTO FINAL M7 - Validacion consolidada del modelo del motor DC del EPC
% Compara cinco modelos del motor (ARX [1 1 1], [1 1 0], [1 2 0], [2 2 0] y el de espacio de estados de 2 estados
% de la Practica 4) ajustados SOLO con la PRBS de identificacion de la Practica 3 y evaluados en tres conjuntos:
%   - identificacion (la PRBS con que se ajustan),
%   - validacion (otra PRBS tomada el mismo dia, Practica 3),
%   - fresca (otra PRBS tomada despues, Practica 5; nunca usada para ajustar ni sintonizar).
% Corre SIN el equipo con los datos ya medidos. Genera figs/pf_fig_validacion.png. Necesita System Identification Toolbox.
clear; clc; close all;
carpeta = fileparts(mfilename('fullpath'));  figs = fullfile(carpeta, 'figs');
if ~exist(figs, 'dir'), mkdir(figs); end
p5 = fullfile(carpeta, '..', 'practica5_ape');  addpath(fullfile(carpeta, '..', 'practica4_ape'));
M = p4_modelo_motor();  Ts = M.Ts;                          % alinea, quita el punto de trabajo (PRBS) y ajusta el modelo de estados
F = load(fullfile(p5, 'epc_p5_fresco.mat'));
[wF, uF] = p3_alinear(F.yF, F.uF, F.fsAdq, F.ppr, F.Ts, M.delta);
zI = iddata(M.wi, M.ui, Ts);  zV = iddata(M.wv, M.uv, Ts);  zF = iddata(wF - M.w0, uF - M.u0, Ts);
fprintf('Datos: identificacion %d ventanas, validacion %d, fresca %d (Ts = %g s, desfase de lectura %d muestras)\n', numel(M.wi), numel(M.wv), numel(wF), Ts, M.delta);
fprintf('Medias de w: identificacion %.1f, validacion %.1f, fresca %.1f rad/s\n\n', M.w0, mean(M.wv)+M.w0, mean(wF));

est = {'ARX [1 1 1] (manual)', arx(zI, [1 1 1]);
       'ARX [1 1 0]',          arx(zI, [1 1 0]);
       'ARX [1 2 0]',          arx(zI, [1 2 0]);
       'ARX [2 2 0]',          arx(zI, [2 2 0]);
       'Estados (2 estados)',  M.sysID};
L = 20;  nm = size(est,1);
T = zeros(nm, 10);
fprintf('%-22s %2s | FIT sim: ident  valid  fresca | 1 paso: valid fresca | Ljung-Box Q: valid fresca | rho1 fresca | ganancia\n', 'modelo', 'p');
for j = 1:nm
    m = est{j,2};
    [~, a] = compare(zI, m, Inf);  [~, b] = compare(zV, m, Inf);  [~, c] = compare(zF, m, Inf);
    [~, b1] = compare(zV, m, 1);   [~, c1] = compare(zF, m, 1);
    ev = resid(zV, m).OutputData;  ef = resid(zF, m).OutputData;
    [~, Qv] = blancura(ev(:) - mean(ev), L);  [rf, Qf] = blancura(ef(:) - mean(ef), L);
    g = dcgain(m);
    T(j,:) = [nparams(m) a b c b1 c1 Qv Qf rf(1) g];
    fprintf('%-22s %2d |        %6.1f %6.1f %6.1f |      %6.1f %6.1f |        %7.1f %7.1f |   %+.3f    | %6.1f\n', est{j,1}, T(j,:));
end
fprintf('\nLimite de Ljung-Box con 20 retardos: 31.41 (la prueba se hizo con los residuos a un paso)\n');
fprintf('Referencias: pendiente estatica 138.5 rad/s/V ; ganancia del salto 2->3 V (Practica 4) = +139 rad/s por V\n');

%% Residuos del modelo recomendado ([1 2 0]) sobre los datos frescos, y figura
m = est{3,2};  ef = resid(zF, m).OutputData;  ef = ef(:) - mean(ef);
[rf, Qf, exc] = blancura(ef, L);  band = 1.96/sqrt(numel(ef));
fprintf('\nARX [1 2 0] en datos frescos: residuo desv = %.2f rad/s ; Q = %.1f ; fuera de +-%.3f: %d de 20 ; rho(1) = %+.3f\n', std(ef), Qf, band, exc, rf(1));
ys = sim(m, zF.InputData);
fig = figure('Position', [100 100 950 700]);
subplot(2,1,1); t = (0:numel(wF)-1)'*Ts;
plot(t, wF, 'k', 'LineWidth', 1); hold on; plot(t, ys + M.w0, 'r', 'LineWidth', 1.2);
ysE = sim(M.sysID, zF.InputData);  plot(t, ysE + M.w0, 'b--', 'LineWidth', 1.1);
grid on; xlabel('t (s)'); ylabel('w (rad/s)'); xlim([0 10]);
legend('medido (datos frescos)', 'ARX [1 2 0]', 'modelo de estados', 'Location', 'southeast'); title('Datos frescos: simulacion solo con el voltaje');
subplot(2,1,2); bar(categorical(est(:,1), est(:,1)), T(:,2:4)); grid on; ylabel('FIT en simulacion (%)'); ylim([0 100]);
legend('identificacion', 'validacion', 'fresca', 'Location', 'southoutside', 'Orientation', 'horizontal'); title('Acierto de cada modelo en los tres conjuntos');
exportgraphics(fig, fullfile(figs, 'pf_fig_validacion.png'), 'Resolution', 150);
save(fullfile(carpeta, 'pf_resultados.mat'), 'T');

function [r, Q, exc] = blancura(e, L)
    n = numel(e);  r0 = sum(e.^2);  r = zeros(L,1);
    for k = 1:L, r(k) = sum(e(1+k:end).*e(1:end-k))/r0; end
    Q = n*(n+2)*sum(r.^2./(n-(1:L)'));
    exc = sum(abs(r) > 1.96/sqrt(n));
end
