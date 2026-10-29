%% Genera y prueba  control_observador_rlc_simscape.slx  - lazo cerrado: control por realimentacion de estados + observador
% Continua observer_rlc_simscape.slx: ahora la entrada u de la planta la CALCULA un controlador digital (T = 2 ms)
%        u(k)        = sat( Nbar*r - Kc*x_est(k) )
%        x_est(k+1)  = G x_est(k) + H u(k) + Ke'*( y(k) - C x_est(k) )
% - planta: Simscape Electrical, fuente de voltaje controlada, con R*0.9, L*1.5, C*1.1 (modelo imperfecto) y ruido de 0.05 V en vc
% - Kc coloca los polos del controlador (acker sobre G,H);  Ke los del observador (acker sobre G',C').  Principio de separacion.
% - el estado estimado vive en un bloque Unit Delay: asi u(k) solo depende de x_est(k) y no hay lazo algebraico
% Requiere Simulink + Simscape + Simscape Electrical.   Uso: run('crear_control_observador_rlc.m')

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
mdl = 'control_observador_rlc_simscape';
load_system('ee_lib'); load_system('fl_lib'); load_system('nesl_utility'); load_system('simulink');

%% 1) Parametros y diseño (discreto, T = 2 ms)
R0 = 20;  L0 = 0.1;  C0 = 220e-6;  Rf = 0.9;  Lf = 1.5;  Cf = 1.1;
T = 2e-3;  sigv = 0.05;  Vref = 10;  umax = 30;
Cobs = [1 0];  Xe0 = [-0.5; 0.15];
A = [0 1/C0; -1/L0 -R0/L0];  B = [0; 1/L0];
M = expm([A B; zeros(1,3)]*T);  Gd = M(1:2,1:2);  Hd = M(1:2,3);
zobs = [0.5+0.6j, 0.5-0.6j];                          % polos del observador (discretos)
zc   = exp([-100+100j, -100-100j]*T);                  % polos del controlador: continuos -100 +- 100j -> z = e^(sT); mas lentos que los del observador
if exist('acker','file')
    Ke = acker(Gd', Cobs', zobs);  Kc = acker(Gd, Hd, zc);
else
    Ke = [0 1]/[Cobs' Gd'*Cobs'] * polyvalm(real(poly(zobs)), Gd');   % Ackermann a mano (dual)
    Kc = [0 1]/[Hd Gd*Hd] * polyvalm(real(poly(zc)), Gd);
end
Nbar = 1 / (Cobs * ((eye(2) - Gd + Hd*Kc) \ Hd));    % ganancia 1 en continua
fprintf('Kc = [%.4f %.4f],  Nbar = %.4f,  Ke = [%.4f %.4f]\n', Kc, Nbar, Ke);
fprintf('|z| del controlador = %.3f ; |z| del observador = %.3f (el observador debe ser mas rapido: |z| menor)\n', abs(zc(1)), abs(zobs(1)));

% Principio de separacion (modelo exacto): sistema aumentado [x; e], e = x - x_est
Gcl = [Gd - Hd*Kc,  Hd*Kc;  zeros(2),  Gd - Ke'*Cobs];
fprintf('autovalores del sistema completo      = %s\n', mat2str(sort(eig(Gcl)).', 4));
fprintf('union (control) U (observador)        = %s\n\n', mat2str(sort([eig(Gd-Hd*Kc); eig(Gd-Ke'*Cobs)]).', 4));

%% 2) Modelo
if bdIsLoaded(mdl), close_system(mdl, 0); end
new_system(mdl); load_system(mdl);
mws = get_param(mdl, 'ModelWorkspace');
vars = {'R0',R0,'L0',L0,'C0',C0,'Rf',Rf,'Lf',Lf,'Cf',Cf,'T',T,'sigv',sigv,'Vref',Vref,'umax',umax, ...
        'Xe0',Xe0,'Cobs',Cobs,'Gd',Gd,'Hd',Hd,'Ke',Ke,'Kc',Kc,'Nbar',Nbar};
for k = 1:2:numel(vars), assignin(mws, vars{k}, vars{k+1}); end
fp = @(lib, n) find_system(lib, 'Name', n);
bCVS = fp('fl_lib','Controlled Voltage Source'); bR = fp('ee_lib','Resistor'); bL = fp('ee_lib','Inductor'); bC = fp('ee_lib','Capacitor');
bGND = fp('ee_lib','Electrical Reference'); bVS = fp('ee_lib','Voltage Sensor'); bCS = fp('ee_lib','Current Sensor');
bSol = fp('nesl_utility','Solver Configuration'); bPS = fp('nesl_utility','PS-Simulink Converter'); bSP = fp('nesl_utility','Simulink-PS Converter');

% ---- planta (Simscape Electrical)
add_block(bCVS{1}, [mdl '/Fuente controlada'],  'Position', [250 520 290 580], 'Orientation', 'down');
add_block(bR{1},   [mdl '/R'],                  'Position', [350 400 400 430]);  set_param([mdl '/R'], 'R', 'R0*Rf');
add_block(bL{1},   [mdl '/L'],                  'Position', [470 400 520 430]);  set_param([mdl '/L'], 'l', 'L0*Lf');
add_block(bCS{1},  [mdl '/Sensor de corriente'], 'Position', [590 395 650 445]);
add_block(bC{1},   [mdl '/C'],                  'Position', [740 520 780 580], 'Orientation', 'down'); set_param([mdl '/C'], 'c', 'C0*Cf');
add_block(bVS{1},  [mdl '/Sensor de voltaje C'], 'Position', [820 450 880 500]);
add_block(bGND{1}, [mdl '/Referencia electrica'], 'Position', [250 700 290 730]);
add_block(bSol{1}, [mdl '/Solver Configuration'], 'Position', [60 640 120 690]);
add_block(bSP{1},  [mdl '/Simulink-PS u'],       'Position', [120 540 160 570]);
add_block(bPS{1},  [mdl '/PS-Simulink i(t)'],    'Position', [720 395 760 425]);
add_block(bPS{1},  [mdl '/PS-Simulink vc(t)'],   'Position', [920 445 960 475]);

% ---- medicion
add_block('simulink/Sources/Random Number', [mdl '/Ruido'], 'Position', [1000 380 1050 410]); set_param([mdl '/Ruido'], 'Mean','0','Variance','sigv^2','Seed','7','SampleTime','T');
add_block('simulink/Math Operations/Sum',   [mdl '/Sum'],   'Position', [1080 440 1110 470]); set_param([mdl '/Sum'], 'Inputs', '++');
add_block('simulink/Discrete/Zero-Order Hold', [mdl '/ADC'], 'Position', [1150 440 1210 470]); set_param([mdl '/ADC'], 'SampleTime', 'T');
add_block('simulink/Sources/Constant', [mdl '/Referencia r'], 'Position', [1150 300 1210 330]); set_param([mdl '/Referencia r'], 'Value', 'Vref', 'SampleTime', 'T');

% ---- controlador + observador (dos funciones sin memoria; el estado vive en el Unit Delay)
add_block('simulink/Discrete/Unit Delay', [mdl '/x_est(k)'], 'Position', [1500 520 1560 560]);
set_param([mdl '/x_est(k)'], 'InitialCondition', 'Xe0', 'SampleTime', 'T');
bCtl = [mdl '/controlador'];  bObs = [mdl '/observador'];
add_block('simulink/User-Defined Functions/MATLAB Function', bCtl, 'Position', [1320 280 1440 340]);
add_block('simulink/User-Defined Functions/MATLAB Function', bObs, 'Position', [1320 500 1440 600]);
rt = sfroot;
ch = rt.find('-isa', 'Stateflow.EMChart', 'Path', bCtl);
ch.Script = sprintf([ ...
 'function u = fcn(xe, r)\n' ...
 '%% Control por realimentacion de estados con el estado ESTIMADO:  u = Nbar*r - Kc*x_est  (saturado)\n' ...
 'u = Nbar*r - Kc*xe;\n' ...
 'u = min(max(u, -umax), umax);\n']);
for nm = {'Kc','Nbar','umax'}, d = Stateflow.Data(ch); d.Name = nm{1}; d.Scope = 'Parameter'; end
ch = rt.find('-isa', 'Stateflow.EMChart', 'Path', bObs);
ch.Script = sprintf([ ...
 'function xn = fcn(xe, u, y)\n' ...
 '%% Observador de orden completo:  x_est(k+1) = G x_est(k) + H u(k) + Ke'' (y(k) - C x_est(k))\n' ...
 'xn = Gd*xe + Hd*u + Ke''*(y - Cobs*xe);\n']);
for nm = {'Gd','Hd','Ke','Cobs'}, d = Stateflow.Data(ch); d.Name = nm{1}; d.Scope = 'Parameter'; end

add_block('simulink/Signal Routing/Demux', [mdl '/Demux x'], 'Position', [1620 520 1625 560]); set_param([mdl '/Demux x'], 'Outputs', '2');
add_block('simulink/Sinks/Scope', [mdl '/Scope vc'], 'Position', [1700 200 1740 270]); set_param([mdl '/Scope vc'], 'NumInputPorts', '3');
add_block('simulink/Sinks/Scope', [mdl '/Scope u'],  'Position', [1700 300 1740 340]);
add_block('simulink/Sinks/Scope', [mdl '/Scope i'],  'Position', [1700 560 1740 610]); set_param([mdl '/Scope i'], 'NumInputPorts', '2');
logs = {'log_vc','log_i','log_u','log_vm','log_est'};
for k = 1:numel(logs)
    add_block('simulink/Sinks/To Workspace', [mdl '/' logs{k}], 'Position', [1300 640+45*k 1360 670+45*k]);
    set_param([mdl '/' logs{k}], 'VariableName', logs{k}, 'SaveFormat', 'Timeseries');
end

%% 3) Conexiones
pt = @(b) get_param([mdl '/' b], 'PortHandles');
Fu = pt('Fuente controlada'); R_ = pt('R'); L_ = pt('L'); CS = pt('Sensor de corriente'); C_ = pt('C');
VC = pt('Sensor de voltaje C'); GN = pt('Referencia electrica'); SO = pt('Solver Configuration'); SP = pt('Simulink-PS u');
cn = @(a, b) add_line(mdl, a, b, 'autorouting', 'smart');
% fuente controlada: LConn(1) = +, RConn(2) = -, RConn(1) = entrada de control (comprobado por simulacion)
cn(Fu.LConn(1), R_.LConn(1)); cn(R_.RConn(1), L_.LConn(1)); cn(L_.RConn(1), CS.LConn(1)); cn(CS.RConn(2), C_.LConn(1));
cn(C_.RConn(1), GN.LConn(1)); cn(Fu.RConn(2), GN.LConn(1)); cn(GN.LConn(1), SO.RConn(1));
cn(VC.LConn(1), C_.LConn(1)); cn(VC.RConn(2), GN.LConn(1)); cn(SP.RConn(1), Fu.RConn(1));
P1 = pt('PS-Simulink i(t)'); P2 = pt('PS-Simulink vc(t)');
cn(CS.RConn(1), P1.LConn(1)); cn(VC.RConn(1), P2.LConn(1));
Rn = pt('Ruido'); Su = pt('Sum'); AD = pt('ADC'); Rr = pt('Referencia r'); UD = pt('x_est(k)'); Ct = pt('controlador'); Ob = pt('observador'); Dx = pt('Demux x');
cn(P2.Outport(1), Su.Inport(1)); cn(Rn.Outport(1), Su.Inport(2)); cn(Su.Outport(1), AD.Inport(1));
cn(UD.Outport(1), Ct.Inport(1)); cn(Rr.Outport(1), Ct.Inport(2));            % controlador: xe, r
cn(Ct.Outport(1), SP.Inport(1));                                              % u -> fuente controlada
cn(UD.Outport(1), Ob.Inport(1)); cn(Ct.Outport(1), Ob.Inport(2)); cn(AD.Outport(1), Ob.Inport(3));   % observador: xe, u, y
cn(Ob.Outport(1), UD.Inport(1));                                              % x_est(k+1) -> Unit Delay
cn(UD.Outport(1), Dx.Inport(1));
S1 = pt('Scope vc'); S2 = pt('Scope u'); S3 = pt('Scope i');
cn(P2.Outport(1), S1.Inport(1)); cn(Rr.Outport(1), S1.Inport(2)); cn(Dx.Outport(1), S1.Inport(3));
cn(Ct.Outport(1), S2.Inport(1)); cn(P1.Outport(1), S3.Inport(1)); cn(Dx.Outport(2), S3.Inport(2));
L1 = pt('log_vc'); L2 = pt('log_i'); L3 = pt('log_u'); L4 = pt('log_vm'); L5 = pt('log_est');
cn(P2.Outport(1), L1.Inport(1)); cn(P1.Outport(1), L2.Inport(1)); cn(Ct.Outport(1), L3.Inport(1)); cn(AD.Outport(1), L4.Inport(1)); cn(UD.Outport(1), L5.Inport(1));
set_param(mdl, 'StopTime', '0.15', 'Solver', 'VariableStepAuto', 'MaxStep', 'T/4');
add_block('built-in/Note', [mdl '/Nota'], 'Position', [60 20 700 90]);
set_param([mdl '/Nota'], 'Text', sprintf(['Lazo cerrado: u = Nbar*r - Kc*x_est (T = 2 ms) con observador de orden completo; x_est(k) esta en el Unit Delay.\n' ...
    'Kc = acker(G,H,exp([-100+-100j]T)), Ke = acker(G'',C'',[0.5+-0.6j]).  Planta con R*0.9, L*1.5, C*1.1 (Rf, Lf, Cf en el Model Workspace).\n' ...
    'Generado por crear_control_observador_rlc.m']));
save_system(mdl, fullfile(carpeta, [mdl '.slx']));
fprintf('Modelo guardado: %s\n\n', fullfile(carpeta, [mdl '.slx']));

%% 4) Simulaciones: lazo abierto (u = Vref) y lazo cerrado con observador, con la planta imperfecta y ruido
casos = {'lazo abierto (u = Vref)', [0 0], 1; 'control con estado ESTIMADO', Kc, Nbar};
RES = cell(1,2);
for q = 1:2
    assignin(mws, 'Kc', casos{q,2}); assignin(mws, 'Nbar', casos{q,3});
    out = sim(mdl);
    t = out.log_vc.Time;  vc = squeeze(out.log_vc.Data);  ic = squeeze(out.log_i.Data);
    tu = out.log_u.Time;  u = squeeze(out.log_u.Data);
    te = out.log_est.Time; est = squeeze(out.log_est.Data); if size(est,1) ~= numel(te), est = est'; end
    RES{q} = struct('t',t,'vc',vc,'i',ic,'tu',tu,'u',u,'te',te,'est',est);
    Mp = 100*(max(vc)/Vref - 1);  ka = find(abs(vc - Vref) > 0.02*Vref, 1, 'last');  ta = t(min(ka+1, numel(t)));
    fprintf('%-30s sobreimpulso %5.1f %%, asentamiento (2%%) %.1f ms, |u| max %.1f V, vc final %.3f V\n', casos{q,1}, Mp, 1e3*ta, max(abs(u)), vc(end));
end
assignin(mws, 'Kc', Kc); assignin(mws, 'Nbar', Nbar);
r2 = RES{2};  vcm = interp1(r2.t, r2.vc, r2.te);  im = interp1(r2.t, r2.i, r2.te);
k30 = find(r2.te >= 0.03, 1);
fprintf('Lazo cerrado: error RMS de estimacion tras 30 ms: vc %.3f V, i %.4f A\n', rms(r2.est(k30:end,1) - vcm(k30:end)), rms(r2.est(k30:end,2) - im(k30:end)));

%% 5) Comparacion con el control por realimentacion del estado REAL (modelo discreto exacto de la planta imperfecta, sin ruido)
Ap = [0 1/(C0*Cf); -1/(L0*Lf) -(R0*Rf)/(L0*Lf)];  Bp = [0; 1/(L0*Lf)];
Mp_ = expm([Ap Bp; zeros(1,3)]*T);  Gp = Mp_(1:2,1:2);  Hp = Mp_(1:2,3);
N = round(0.15/T);  xr = zeros(2,N+1);  xo = zeros(2,N+1);  xh = Xe0;  ur_ = zeros(1,N);
for k = 1:N
    ur_(k) = min(max(Nbar*Vref - Kc*xr(:,k), -umax), umax);       % control con estado real
    xr(:,k+1) = Gp*xr(:,k) + Hp*ur_(k);
    uo = min(max(Nbar*Vref - Kc*xh, -umax), umax);                % control con estado estimado (sin ruido)
    xo(:,k+1) = Gp*xo(:,k) + Hp*uo;
    xh = Gd*xh + Hd*uo + Ke'*(xo(1,k) - Cobs*xh);
end
tg = (0:N)*T;
fprintf('\nPlanta imperfecta, sin ruido (modelo discreto): sobreimpulso con estado real %.1f %%, con estimado %.1f %%; max |vc_real - vc_estimado| = %.3f V\n', ...
    100*(max(xr(1,:))/Vref-1), 100*(max(xo(1,:))/Vref-1), max(abs(xr(1,:) - xo(1,:))));
% y con la planta exacta: la unica diferencia es el error inicial del observador, que se apaga con los polos del observador
xr2 = zeros(2,N+1);  xo2 = zeros(2,N+1);  xh = Xe0;
for k = 1:N
    xr2(:,k+1) = Gd*xr2(:,k) + Hd*min(max(Nbar*Vref - Kc*xr2(:,k), -umax), umax);
    uo = min(max(Nbar*Vref - Kc*xh, -umax), umax);
    xo2(:,k+1) = Gd*xo2(:,k) + Hd*uo;  xh = Gd*xh + Hd*uo + Ke'*(xo2(1,k) - Cobs*xh);
end
fprintf('Planta exacta, sin ruido: max |vc_real - vc_estimado| = %.3f V, y desde el paso 15 (30 ms) = %.1e V\n', max(abs(xr2(1,:) - xo2(1,:))), max(abs(xr2(1,16:end) - xo2(1,16:end))));
% Simscape contra el mismo lazo discreto (planta exacta, sin ruido) para validar el modelo .slx
assignin(mws, 'Rf', 1); assignin(mws, 'Lf', 1); assignin(mws, 'Cf', 1); assignin(mws, 'sigv', 0);
outE = sim(mdl);  tE = outE.log_vc.Time;  vcE = squeeze(outE.log_vc.Data);
fprintf('Simscape (planta exacta, sin ruido) contra el lazo discreto en MATLAB: max |vc(kT)| = %.2e V\n', max(abs(interp1(tE, vcE, tg) - xo2(1,:))));

%% 6) Figura
figure('Position', [40 40 1250 800]);
col = {[0.5 0.5 0.5], [0.85 0.33 0.1]};
subplot(2,2,1); hold on; grid on
for q = 1:2, plot(RES{q}.t, RES{q}.vc, 'Color', col{q}, 'LineWidth', 2); end
yline(Vref, 'k:'); legend(casos(:,1), 'Location', 'southeast'); xlabel('t (s)'); ylabel('v_c (V)'); title('Voltaje del capacitor (planta R*0.9, L*1.5, C*1.1 + ruido)')
subplot(2,2,2); hold on; grid on
for q = 1:2, stairs(RES{q}.tu, RES{q}.u, 'Color', col{q}, 'LineWidth', 1.6); end
legend(casos(:,1)); xlabel('t (s)'); ylabel('u (V)'); title('Senal de control u(k)')
subplot(2,2,3); hold on; grid on
plot(RES{2}.t, RES{2}.i, 'b', 'LineWidth', 2); plot(RES{2}.te, RES{2}.est(:,2), 'r--', 'LineWidth', 1.8);
legend('i real', 'i estimada'); xlabel('t (s)'); ylabel('A'); title('Corriente en el lazo cerrado (no se mide: la estima el observador)')
subplot(2,2,4); hold on; grid on
plot(tg, xr(1,:), 'Color', [0 0.45 0.74], 'LineWidth', 2); plot(tg, xo(1,:), 'Color', [0.85 0.33 0.1], 'LineWidth', 1.6, 'LineStyle', '--');
legend('control con estado real', 'control con estado estimado'); xlabel('t (s)'); ylabel('v_c (V)'); title('Principio de separacion (sin ruido, planta imperfecta)')
print(gcf, fullfile(carpeta, 'figs', 'control_observador_rlc.png'), '-dpng', '-r110');
try
    open_system(mdl);  print(['-s' mdl], '-dpng', '-r100', fullfile(carpeta, 'figs', 'control_observador_rlc_diagrama.png'));  close_system(mdl, 0);
catch e, fprintf('(no se pudo capturar el diagrama: %s)\n', e.message); end
