%% Genera y prueba  observer_rlc_simscape.slx  - RLC en Simscape Electrical con observador de orden completo discreto
% Segun los apuntes del 20-oct-2026 (clase 6, observadores):
%   planta: fuente V(t) -> R -> L -> sensor de corriente -> C (a tierra), con sensor de voltaje en C   [Simscape Electrical]
%   medicion: PS-Simulink -> (+ ruido, Random Number) -> ADC (retenedor de orden cero, T = 2 ms)
%   observador: bloque MATLAB Function "fcn observador" con  x_est(k+1) = G x_est(k) + H u(k) + Ke' (y(k) - C x_est(k))
%   la planta trabaja con R*0.9, L*1.5, C*1.1 (modelo imperfecto), el observador con los valores nominales.
% Requiere Simulink + Simscape + Simscape Electrical (+ Control System Toolbox para acker; si falta, se calcula a mano).
% Uso:  run('crear_observer_rlc_simscape.m')   -> crea el .slx, lo simula, imprime las comprobaciones y guarda figs/.

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end
mdl = 'observer_rlc_simscape';
load_system('ee_lib'); load_system('nesl_utility'); load_system('simulink');

%% 1) Parametros (van al Model Workspace del .slx: se pueden cambiar sin tocar los bloques)
R0 = 20;  L0 = 0.1;  C0 = 220e-6;                       % valores nominales (los que "conoce" el observador)
Rf = 0.9; Lf = 1.5;  Cf = 1.1;                          % factores de la planta real: R*0.9, L*1.5, C*1.1  (1 = sin diferencia)
Vdc = 10;                                               % escalon de la fuente (V)
T = 2e-3;                                               % tiempo de muestreo (s)  (fs = 500 Hz, ver apuntes: 5 fmax < fs < 10 fmax)
sigv = 0.05;                                            % ruido de medicion en vc (V, desviacion estandar)
Xe0 = [-0.5; 0.15];                                     % estado inicial del observador [vc; i] (distinto del real = [0; 0])
Cobs = [1 0];                                           % se mide vc
A = [0 1/C0; -1/L0 -R0/L0];  B = [0; 1/L0];
M = expm([A B; zeros(1,3)]*T);  Gd = M(1:2,1:2);  Hd = M(1:2,3);       % discretizacion exacta (ZOH) = c2d
zobs = [0.5+0.6j, 0.5-0.6j];                                            % polos deseados del error de estimacion (discretos)
if exist('acker','file'), Ke = acker(Gd', Cobs', zobs);                 % Ke fila 1x2; el codigo usa Ke'
else, Ke = ([0 1] * ([Cobs' Gd'*Cobs'] \ polyvalm(real(poly(zobs)), Gd'))); end
fprintf('G = [%.4f %.4f; %.4f %.4f],  H = [%.4f; %.4f],  Ke = [%.4f %.4f]\n', Gd', Hd, Ke);
fprintf('polos del error: eig(G - Ke''C) = %s   (planta nominal: %s)\n', mat2str(eig(Gd - Ke'*Cobs).', 4), mat2str(eig(Gd).', 4));

%% 2) Modelo
if bdIsLoaded(mdl), close_system(mdl, 0); end
new_system(mdl); load_system(mdl);
mws = get_param(mdl, 'ModelWorkspace');
vars = {'R0',R0,'L0',L0,'C0',C0,'Rf',Rf,'Lf',Lf,'Cf',Cf,'Vdc',Vdc,'T',T,'sigv',sigv,'Xe0',Xe0,'Cobs',Cobs,'Gd',Gd,'Hd',Hd,'Ke',Ke};
for k = 1:2:numel(vars), assignin(mws, vars{k}, vars{k+1}); end

fp = @(lib, n) find_system(lib, 'Name', n);
bDC = fp('ee_lib','DC Voltage Source'); bR = fp('ee_lib','Resistor'); bL = fp('ee_lib','Inductor'); bC = fp('ee_lib','Capacitor');
bGND = fp('ee_lib','Electrical Reference'); bVS = fp('ee_lib','Voltage Sensor'); bCS = fp('ee_lib','Current Sensor');
bSol = fp('nesl_utility','Solver Configuration'); bPS = fp('nesl_utility','PS-Simulink Converter');

% ---- Simscape Electrical: la planta
add_block(bDC{1},  [mdl '/Fuente V(t)'],       'Position', [250 520 290 580], 'Orientation', 'down');  set_param([mdl '/Fuente V(t)'], 'DC', 'Vdc');
add_block(bR{1},   [mdl '/R'],                 'Position', [350 400 400 430]);                          set_param([mdl '/R'], 'R', 'R0*Rf');
add_block(bL{1},   [mdl '/L'],                 'Position', [470 400 520 430]);                          set_param([mdl '/L'], 'l', 'L0*Lf');
add_block(bCS{1},  [mdl '/Sensor de corriente'], 'Position', [590 395 650 445]);
add_block(bC{1},   [mdl '/C'],                 'Position', [740 520 780 580], 'Orientation', 'down');  set_param([mdl '/C'], 'c', 'C0*Cf');
add_block(bVS{1},  [mdl '/Sensor de voltaje C'], 'Position', [820 450 880 500], 'Orientation', 'right');
add_block(bVS{1},  [mdl '/Sensor de voltaje V'], 'Position', [140 450 200 500], 'Orientation', 'right');
add_block(bGND{1}, [mdl '/Referencia electrica'], 'Position', [250 700 290 730]);
add_block(bSol{1}, [mdl '/Solver Configuration'], 'Position', [60 640 120 690]);

% ---- conversores PS -> Simulink
add_block(bPS{1}, [mdl '/PS-Simulink i(t)'],  'Position', [720 395 760 425]);
add_block(bPS{1}, [mdl '/PS-Simulink vc(t)'], 'Position', [920 445 960 475]);
add_block(bPS{1}, [mdl '/PS-Simulink V(t)'],  'Position', [60 360 100 390]);

% ---- medicion: ruido + ADC (retenedor de orden cero)
add_block('simulink/Sources/Random Number', [mdl '/Ruido'],  'Position', [1000 380 1050 410]);  set_param([mdl '/Ruido'], 'Mean','0','Variance','sigv^2','Seed','7','SampleTime','T');
add_block('simulink/Math Operations/Sum',   [mdl '/Sum'],   'Position', [1080 440 1110 470]);  set_param([mdl '/Sum'], 'Inputs', '++');
add_block('simulink/Discrete/Zero-Order Hold', [mdl '/ADC'],  'Position', [1150 440 1210 470]); set_param([mdl '/ADC'],  'SampleTime', 'T');
add_block('simulink/Discrete/Zero-Order Hold', [mdl '/ADC1'], 'Position', [150 300 210 330]);   set_param([mdl '/ADC1'], 'SampleTime', 'T');
add_block('simulink/Signal Routing/Mux', [mdl '/Mux'], 'Position', [1260 300 1270 360]);        set_param([mdl '/Mux'], 'Inputs', '2');

% ---- observador (MATLAB Function con parametros del Model Workspace)
blkF = [mdl '/fcn observador'];
add_block('simulink/User-Defined Functions/MATLAB Function', blkF, 'Position', [1320 290 1440 370]);
codigo = sprintf([ ...
 'function Xest = fcn(z)\n' ...
 '%% Observador de orden completo (tiempo discreto):  x_est(k+1) = G x_est(k) + H u(k) + Ke'' (y(k) - C x_est(k))\n' ...
 '%% z = [y_k; u_k]  (y_k: vc medido con ruido y muestreado;  u_k: voltaje de la fuente muestreado)\n' ...
 'persistent xe\n' ...
 'if isempty(xe)\n' ...
 '    xe = Xe0;                  %% estado inicial del observador (distinto del real)\n' ...
 'end\n' ...
 'yk = z(1);\n' ...
 'uk = z(2);\n' ...
 'Xest = xe;                     %% x_est(k) = [vc_est; i_est] en este instante (antes de usar y(k))\n' ...
 'xe = Gd*xe + Hd*uk + Ke''*(yk - Cobs*xe);   %% pasa a x_est(k+1)\n']);
rt = sfroot;  ch = rt.find('-isa', 'Stateflow.EMChart', 'Path', blkF);
ch.Script = codigo;
for nm = {'Gd','Hd','Ke','Cobs','Xe0'}
    d = Stateflow.Data(ch);  d.Name = nm{1};  d.Scope = 'Parameter';
end
add_block('simulink/Signal Routing/Demux', [mdl '/Demux'], 'Position', [1480 305 1485 355]); set_param([mdl '/Demux'], 'Outputs', '2');

% ---- visores y registros
add_block('simulink/Sinks/Scope', [mdl '/Scope vc'], 'Position', [1560 200 1600 270]);       set_param([mdl '/Scope vc'], 'NumInputPorts', '3');
add_block('simulink/Sinks/Scope', [mdl '/Scope i'],  'Position', [1560 560 1600 610]);       set_param([mdl '/Scope i'],  'NumInputPorts', '2');
add_block('simulink/Sinks/XY Graph', [mdl '/XY estimado'], 'Position', [1560 330 1620 390]);
add_block('simulink/Sinks/XY Graph', [mdl '/XY real'],     'Position', [1560 430 1620 490]);
logs = {'log_vc','log_i','log_u','log_vm','log_est'};
for k = 1:numel(logs)
    add_block('simulink/Sinks/To Workspace', [mdl '/' logs{k}], 'Position', [1300 560+45*k 1360 590+45*k]);
    set_param([mdl '/' logs{k}], 'VariableName', logs{k}, 'SaveFormat', 'Timeseries');
end

%% 3) Conexiones
pt = @(b) get_param([mdl '/' b], 'PortHandles');
% red electrica (LConn1 = +, RConn1 = salida PS / terminal siguiente; sensores: LConn1 = +, RConn(1) = salida, RConn(2) = -)
Fu = pt('Fuente V(t)'); R_ = pt('R'); L_ = pt('L'); CS = pt('Sensor de corriente'); C_ = pt('C');
VC = pt('Sensor de voltaje C'); VV = pt('Sensor de voltaje V'); GN = pt('Referencia electrica'); SO = pt('Solver Configuration');
cn = @(a, b) add_line(mdl, a, b, 'autorouting', 'smart');
cn(Fu.LConn(1), R_.LConn(1));            % + de la fuente -> R
cn(R_.RConn(1), L_.LConn(1));            % R -> L
cn(L_.RConn(1), CS.LConn(1));            % L -> sensor de corriente (+)
cn(CS.RConn(2), C_.LConn(1));            % sensor de corriente (-) -> C
cn(C_.RConn(1), GN.LConn(1));            % C -> tierra
cn(Fu.RConn(1), GN.LConn(1));            % - de la fuente -> tierra
cn(GN.LConn(1), SO.RConn(1));            % solver
cn(VC.LConn(1), C_.LConn(1));            % sensor de voltaje C: (+) en el nodo de C
cn(VC.RConn(2), GN.LConn(1));            % sensor de voltaje C: (-) a tierra
cn(VV.LConn(1), Fu.LConn(1));            % sensor de voltaje de la fuente: (+)
cn(VV.RConn(2), GN.LConn(1));            % sensor de voltaje de la fuente: (-)
% PS -> Simulink
P1 = pt('PS-Simulink i(t)'); P2 = pt('PS-Simulink vc(t)'); P3 = pt('PS-Simulink V(t)');
cn(CS.RConn(1), P1.LConn(1)); cn(VC.RConn(1), P2.LConn(1)); cn(VV.RConn(1), P3.LConn(1));
% senales
Rn = pt('Ruido'); Su = pt('Sum'); A1 = pt('ADC'); A2 = pt('ADC1'); Mx = pt('Mux'); Fn = pt('fcn observador'); Dm = pt('Demux');
cn(P2.Outport(1), Su.Inport(1)); cn(Rn.Outport(1), Su.Inport(2)); cn(Su.Outport(1), A1.Inport(1));
cn(P3.Outport(1), A2.Inport(1));
cn(A1.Outport(1), Mx.Inport(1)); cn(A2.Outport(1), Mx.Inport(2));
cn(Mx.Outport(1), Fn.Inport(1)); cn(Fn.Outport(1), Dm.Inport(1));
S1 = pt('Scope vc'); S2 = pt('Scope i'); XE = pt('XY estimado'); XR = pt('XY real');
cn(P2.Outport(1), S1.Inport(1)); cn(A1.Outport(1), S1.Inport(2)); cn(Dm.Outport(1), S1.Inport(3));
cn(P1.Outport(1), S2.Inport(1)); cn(Dm.Outport(2), S2.Inport(2));
cn(Dm.Outport(1), XE.Inport(1)); cn(Dm.Outport(2), XE.Inport(2));
cn(P2.Outport(1), XR.Inport(1)); cn(P1.Outport(1), XR.Inport(2));
L1 = pt('log_vc'); L2 = pt('log_i'); L3 = pt('log_u'); L4 = pt('log_vm'); L5 = pt('log_est');
cn(P2.Outport(1), L1.Inport(1)); cn(P1.Outport(1), L2.Inport(1)); cn(A2.Outport(1), L3.Inport(1)); cn(A1.Outport(1), L4.Inport(1)); cn(Fn.Outport(1), L5.Inport(1));

set_param(mdl, 'StopTime', '0.1', 'Solver', 'VariableStepAuto', 'MaxStep', 'T/4');
add_block('built-in/Note', [mdl '/Nota'], 'Position', [60 20 700 100]);
set_param([mdl '/Nota'], 'Text', sprintf(['RLC en Simscape Electrical + observador de orden completo discreto (T = 2 ms)\n' ...
    'Planta: R*0.9, L*1.5, C*1.1 (Rf, Lf, Cf en el Model Workspace; poner 1 para modelo exacto).  Observador con valores nominales y Ke = acker(G'', C'', [0.5+0.6j 0.5-0.6j]).\n' ...
    'Generado por crear_observer_rlc_simscape.m']));
save_system(mdl, fullfile(carpeta, [mdl '.slx']));
fprintf('Modelo guardado: %s\n', fullfile(carpeta, [mdl '.slx']));

%% 4) Simulaciones y comprobaciones
fprintf('\n--- Simulacion A: planta exacta (Rf=Lf=Cf=1), sin ruido: debe coincidir con el modelo de estado de las lecciones ---\n');
assignin(mws,'Rf',1); assignin(mws,'Lf',1); assignin(mws,'Cf',1); assignin(mws,'sigv',0);
outA = sim(mdl);
tA = outA.log_vc.Time;  vcA = squeeze(outA.log_vc.Data);  iA = squeeze(outA.log_i.Data);
Ac = [0 1/C0; -1/L0 -R0/L0];  xref = zeros(2, numel(tA));
for k = 1:numel(tA), xref(:,k) = Ac \ ((expm(Ac*tA(k)) - eye(2))*B*Vdc); end
fprintf('Simscape contra solucion exacta e^(At): max |vc| = %.2e V, max |i| = %.2e A (vc final %.4f V, pico %.3f V)\n', max(abs(vcA - xref(1,:)')), max(abs(iA - xref(2,:)')), vcA(end), max(vcA));

fprintf('\n--- Simulacion B: planta con R*0.9, L*1.5, C*1.1 y ruido sigma = %.2f V (la de los apuntes) ---\n', sigv);
assignin(mws,'Rf',Rf); assignin(mws,'Lf',Lf); assignin(mws,'Cf',Cf); assignin(mws,'sigv',sigv);
outB = sim(mdl);
[tB, vcB, iB, vmB, estB] = extraer(outB);
fprintf('error inicial del observador: |vc_est - vc| = %.3f V, |i_est - i| = %.3f A\n', abs(estB(1,1)-vcB(1)), abs(estB(2,1)-iB(1)));
k20 = find(tB >= 0.03, 1);
fprintf('error despues de 30 ms (RMS): vc %.4f V, i %.4f A   (ruido de medicion %.2f V)\n', rms(estB(1,k20:end)'-vcB(k20:end)), rms(estB(2,k20:end)'-iB(k20:end)), sigv);

fprintf('\n--- Simulacion C: planta exacta y con ruido (para separar el efecto del modelo imperfecto) ---\n');
assignin(mws,'Rf',1); assignin(mws,'Lf',1); assignin(mws,'Cf',1);
outC = sim(mdl);
[tC, vcC, iC, vmC, estC] = extraer(outC);
fprintf('error despues de 30 ms (RMS): vc %.4f V, i %.4f A\n', rms(estC(1,k20:end)'-vcC(k20:end)), rms(estC(2,k20:end)'-iC(k20:end)));

%% 5) Figura
figure('Position', [40 40 1250 800]);
subplot(2,2,1); hold on; grid on
plot(tB, vcB, 'b', 'LineWidth', 2); stairs(tB, vmB, 'Color', [0.7 0.7 0.7]); plot(tB, estB(1,:), 'r--', 'LineWidth', 1.8);
legend('v_c real (planta con R*0.9, L*1.5, C*1.1)', 'medicion con ruido (ADC)', 'v_c estimada', 'Location', 'southeast'); xlabel('t (s)'); ylabel('V'); title('Voltaje del capacitor')
subplot(2,2,2); hold on; grid on
plot(tB, iB, 'b', 'LineWidth', 2); plot(tB, estB(2,:), 'r--', 'LineWidth', 1.8);
legend('i real', 'i estimada (no se mide)'); xlabel('t (s)'); ylabel('A'); title('Corriente: el observador la reconstruye desde v_c')
subplot(2,2,3); hold on; grid on
plot(tB, estB(1,:)-vcB', 'r', 'LineWidth', 1.6); plot(tC, estC(1,:)-vcC', 'k', 'LineWidth', 1.2);
plot(tB, 100*(estB(2,:)-iB'), 'm', 'LineWidth', 1.6); plot(tC, 100*(estC(2,:)-iC'), 'Color', [0.5 0 0.5], 'LineStyle', ':', 'LineWidth', 1.4);
legend('e_{vc}, planta imperfecta', 'e_{vc}, planta exacta', 'e_i \times 100, planta imperfecta', 'e_i \times 100, planta exacta'); xlabel('t (s)'); ylabel('error (V  o  A\times100)'); title('Error de estimacion')
subplot(2,2,4); hold on; grid on
plot(vcB, iB, 'b', 'LineWidth', 2); plot(estB(1,:), estB(2,:), 'r--', 'LineWidth', 1.6); plot(estB(1,1), estB(2,1), 'ro', 'MarkerFaceColor', 'r'); plot(0, 0, 'bo', 'MarkerFaceColor', 'b');
legend('real', 'estimado', 'inicio del estimado', 'inicio real'); xlabel('v_c (V)'); ylabel('i (A)'); title('Plano de fase')
print(gcf, fullfile(carpeta, 'figs', 'observer_rlc_simscape.png'), '-dpng', '-r110');

%% 6) Captura del diagrama
try
    open_system(mdl);  print(['-s' mdl], '-dpng', '-r100', fullfile(carpeta, 'figs', 'observer_rlc_diagrama.png'));  close_system(mdl, 0);
catch e, fprintf('(no se pudo capturar el diagrama: %s)\n', e.message); end

%% ---------------- local ----------------
function [t, vc, ic, vm, est] = extraer(out)
t = out.log_vc.Time;  vc = squeeze(out.log_vc.Data);  ic = squeeze(out.log_i.Data);
vm = interp1(out.log_vm.Time, squeeze(out.log_vm.Data), t, 'previous', 'extrap');
est = interp1(out.log_est.Time, squeeze(out.log_est.Data)', t, 'previous', 'extrap')';
if size(est,1) ~= 2, est = est'; end
end
