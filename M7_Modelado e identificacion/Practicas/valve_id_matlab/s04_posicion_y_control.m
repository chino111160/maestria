%% =======================================================================
%  Inciso 5 - Servomecanismo: modelo de la POSICION DE LA VALVULA y diseno
%             de un esquema de control en lazo cerrado.
%
%  Se repiten los pasos 1, 3 y 4 usando la posicion como respuesta, y con el
%  modelo identificado se sintoniza un PID.
%
%  Esquema de control:
%
%   x_ref --->(+)---> [ PID ] ---> u [V] ---> [ sat 0-10 V ] ---> [ Valvula ] ---+---> x [rad]
%              ^ -                                                              |
%              +------------------- sensor de posicion ------------------------+
% ========================================================================
clear; clc;

aqui = fileparts(mfilename('fullpath'));
addpath(aqui);
if ~exist(fullfile(aqui, 'figs'), 'dir'), mkdir(fullfile(aqui, 'figs')); end

RUTA = fullfile(aqui, 'data', 'valveProp.xlsx');
Ts   = 1.0;

datos = valveid.cargar_datos(RUTA, Ts);
t = datos.t;  u = datos.u;  x = datos.x;

%% =======================================================================
%  (1) y (3)  Identificacion grafica de la posicion
% ========================================================================
N_ESCALON = 3;
VENTANA   = 5;          % la posicion es una senal limpia: ventana pequena

idx   = valveid.indices_escalon(u);
info  = valveid.analizar_escalon(t, u, x, idx(N_ESCALON), VENTANA);
mods  = valveid.modelos_fopdt(info, 'posicion');
lista = {mods.Miller, mods.Analitico, mods.ZN};

fprintf('\n=== Analisis grafico del escalon (posicion de la valvula) ===\n');
fprintf('Escalon en t = %.0f s   (u: %.0f V -> %.0f V)\n', info.t_esc, info.u0, info.u1);
fprintf('x0 = %.4f rad,  xinf = %.4f rad,  K = %.4f rad/V\n', info.y0, info.yinf, info.K);
fprintf('t(28.3%%) = %.2f s,  t(63.2%%) = %.2f s,  pendiente maxima = %.4f rad/s\n', ...
        info.t283, info.t632, info.pendiente);

fprintf('\n=== Modelos FOPDT de la posicion ===\n');
for i = 1:numel(lista)
    m = lista{i};
    fprintf('  %-16s K = %.4f   tau = %.3f s   theta = %.3f s\n', m.metodo, m.K, m.tau, m.theta);
    fprintf('      %s\n', valveid.tf_continua(m));
end

%% =======================================================================
%  (4)  Validacion grafica con la serie completa
% ========================================================================
fprintf('\n=== Validacion sobre la serie completa (posicion) ===\n');
T = valveid.tabla_metricas(lista, x, u, Ts);

fig = figure('Name', 'Validacion - posicion', 'Position', [80 80 1050 700]);
subplot(4,1,1:3); hold on; grid on;
plot(t, x, 'Color', [0.55 0.55 0.55], 'LineWidth', 1.4);
colores = {[0 0.35 0.85], [0.10 0.60 0.25], [0.85 0.15 0.15]};
etiq    = {'Real'};
for i = 1:numel(lista)
    plot(t, valveid.simular(lista{i}, u, Ts), 'Color', colores{i}, 'LineWidth', 1.8);
    etiq{end+1} = lista{i}.metodo; %#ok<SAGROW>
end
ylabel('Posicion [rad]'); title('Validacion del modelo - posicion de la valvula');
legend(etiq, 'Location', 'southeast');

subplot(4,1,4);
stairs(t, u, 'Color', [0.80 0.30 0.25], 'LineWidth', 1.5); grid on;
ylabel('Voltaje [V]'); xlabel('Tiempo [s]'); ylim([0 8]);

print(fig, '-dpng', '-r150', fullfile(aqui, 'figs', '04_validacion_posicion.png'));

%% =======================================================================
%  (5)  Diseno del control en lazo cerrado
% ========================================================================
[~, ibest] = max(T(:, 5));                 % columna 5 = FIT %
modelo = lista{ibest};
fprintf('\nModelo de diseno: %s  (FIT = %.2f %%)\n', modelo.metodo, T(ibest, 5));
fprintf('  %s\n', valveid.tf_continua(modelo));

reglas = {'IMC_PID', 'IMC_PI', 'ZN_PID', 'ZN_PI', 'CC_PID'};
ctrls  = cell(size(reglas));
fprintf('\n=== Sintonizacion del controlador ===\n');
for i = 1:numel(reglas)
    ctrls{i} = valveid.sintonizar(modelo, reglas{i});
    fprintf('  %-18s Kc = %7.3f   Ti = %6.2f s   Td = %5.2f s\n', ...
            ctrls{i}.regla, ctrls{i}.Kc, ctrls{i}.Ti, ctrls{i}.Td);
end

% --- Perfil de referencia de posicion -----------------------------------
n   = 360;
tc  = (0:n-1)' * Ts;
ref = repmat(modelo.y0, n, 1);
ref(11:120)  = 4.0;        % rad
ref(121:230) = 5.5;
ref(231:end) = 2.5;

UMIN = 0.0;   UMAX = 10.0;                  % limites fisicos del actuador [V]
TRAMO = 11:120;                             % tramo usado para los indices

fprintf('\n=== Desempeno en lazo cerrado (escalon de %.2f -> 4.00 rad) ===\n', modelo.y0);
fprintf('+--------------------+---------+---------+---------+----------+----------+---------+\n');
fprintf('| Sintonia           |   Kc    | Ti [s]  | Td [s]  |  OS [%%]  | ts2%% [s] |   IAE   |\n');
fprintf('+--------------------+---------+---------+---------+----------+----------+---------+\n');

sims = cell(size(ctrls));
IAEs = zeros(size(ctrls));
for i = 1:numel(ctrls)
    sims{i} = valveid.simular_lazo_cerrado(modelo, ctrls{i}, ref, Ts, UMIN, UMAX);
    ind     = valveid.indices_desempeno(tc(TRAMO), sims{i}.y(TRAMO), 4.0);
    IAEs(i) = ind.IAE;
    fprintf('| %-18s | %7.3f | %7.2f | %7.2f | %8.1f | %8.0f | %7.1f |\n', ...
            ctrls{i}.regla, ctrls{i}.Kc, ctrls{i}.Ti, ctrls{i}.Td, ...
            ind.sobreimpulso, ind.t_estab, ind.IAE);
end
fprintf('+--------------------+---------+---------+---------+----------+----------+---------+\n');

%% --- Comparacion grafica del lazo cerrado -------------------------------
fig2 = figure('Name', 'Lazo cerrado', 'Position', [80 80 1050 760]);
colores = {[0 0.35 0.85], [0.10 0.60 0.25], [0.85 0.15 0.15], ...
           [0.95 0.60 0.10], [0.45 0.15 0.65]};

subplot(5,1,1:3); hold on; grid on;
plot(tc, ref, 'k--', 'LineWidth', 2);
etiq = {'Referencia'};
for i = 1:numel(sims)
    plot(tc, sims{i}.y, 'Color', colores{i}, 'LineWidth', 1.8);
    etiq{end+1} = ctrls{i}.regla; %#ok<SAGROW>
end
ylabel('Posicion [rad]'); title('Control en lazo cerrado de la posicion');
legend(etiq, 'Location', 'southeast');

subplot(5,1,4:5); hold on; grid on;
for i = 1:numel(sims)
    plot(tc, sims{i}.u, 'Color', colores{i}, 'LineWidth', 1.3);
end
plot([tc(1) tc(end)], [UMIN UMIN], ':', 'Color', [0.6 0.6 0.6]);
plot([tc(1) tc(end)], [UMAX UMAX], ':', 'Color', [0.6 0.6 0.6]);
ylabel('Voltaje [V]'); xlabel('Tiempo [s]'); title('Senal de control');

print(fig2, '-dpng', '-r150', fullfile(aqui, 'figs', '05_lazo_cerrado.png'));

%% --- Sintonia recomendada, con detalle ----------------------------------
[~, jbest] = min(IAEs);
c_best = ctrls{jbest};
s_best = sims{jbest};
ind    = valveid.indices_desempeno(tc(TRAMO), s_best.y(TRAMO), 4.0);

fprintf('\n=== Sintonia recomendada: %s ===\n', c_best.regla);
fprintf('  Kc = %.4f   Ti = %.3f s   Td = %.3f s\n', c_best.Kc, c_best.Ti, c_best.Td);
fprintf('  Sobreimpulso %.1f %%,  ts(2%%) = %.0f s,  error final = %.4f rad\n', ...
        ind.sobreimpulso, ind.t_estab, ind.ess);
fprintf(['\n  Ley de control discreta implementada (PID ISA, filtro derivativo N = 10,\n' ...
         '  derivada sobre la medida y anti-windup por back-calculation):\n\n' ...
         '     e(k) = x_ref(k) - x(k)\n' ...
         '     D(k) = ( Tf*D(k-1) - Kc*Td*(x(k) - x(k-1)) ) / (Tf + Ts),  Tf = Td/N\n' ...
         '     v(k) = u0 + Kc*e(k) + I(k-1) + D(k)            (salida sin saturar)\n' ...
         '     u(k) = sat( v(k), 0 V, 10 V )\n' ...
         '     I(k) = I(k-1) + Kc*Ts/Ti*e(k) + (Ts/Tt)*( u(k) - v(k) )   <- anti-windup\n']);

fig3 = figure('Name', 'Lazo cerrado - mejor sintonia', 'Position', [120 120 950 680]);
subplot(3,1,1:2); hold on; grid on;
plot(tc, ref, 'k--', 'LineWidth', 2);
plot(tc, s_best.y, 'Color', [0.20 0.45 0.70], 'LineWidth', 2.2);
ylabel('Posicion [rad]'); title(sprintf('Respuesta con %s', c_best.regla));
legend({'Referencia', 'Posicion controlada'}, 'Location', 'southeast');

subplot(3,1,3); hold on; grid on;
plot(tc, s_best.u, 'Color', [0.80 0.30 0.25], 'LineWidth', 1.8);
plot([tc(1) tc(end)], [UMIN UMIN], ':', 'Color', [0.6 0.6 0.6]);
plot([tc(1) tc(end)], [UMAX UMAX], ':', 'Color', [0.6 0.6 0.6]);
ylabel('Voltaje [V]'); xlabel('Tiempo [s]');

print(fig3, '-dpng', '-r150', fullfile(aqui, 'figs', '06_lazo_cerrado_mejor.png'));

fprintf(['\n-> figuras: figs/04_validacion_posicion.png, figs/05_lazo_cerrado.png,\n' ...
         '            figs/06_lazo_cerrado_mejor.png\n\n' ...
         'Nota fisica importante:\n' ...
         '  La posicion sube con pendiente casi constante (~0.18 rad/s) sin importar\n' ...
         '  el tamano del escalon: es una limitacion de velocidad (slew rate) del\n' ...
         '  servomecanismo, no una dinamica lineal de primer orden. Por eso el metodo\n' ...
         '  de la tangente (ZN) sobreestima tau. El FOPDT sirve para disenar el PID,\n' ...
         '  pero conviene mencionarlo en el informe y no exigirle al lazo cerrado mas\n' ...
         '  velocidad de la que el actuador puede entregar.\n']);

%% --- OPCIONAL: si tienes Control System Toolbox -------------------------
% G = valveid.fopdt_tf(modelo);
% C = pid(c_best.Kc, c_best.Kc/c_best.Ti, c_best.Kc*c_best.Td, c_best.Td/10, Ts);
% figure; step(feedback(C*G, 1), 0:Ts:120); grid on
% figure; margin(C*G)
