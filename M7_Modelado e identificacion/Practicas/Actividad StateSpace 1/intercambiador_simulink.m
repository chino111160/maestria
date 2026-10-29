%% Actividad No. 1 de 04_StateSpace - Intercambiador de calor: 2 entradas (valvula de vapor y de agua), 1 salida (temperatura)
%   Gs(s) = 2e-5 / (s^2 + 0.004299 s + 2e-5)      (apertura de la valvula de vapor [%]  ->  temperatura [C])
%   Gw(s) = 13e-5 / (s^2 + 0.004299 s + 2e-5)     (apertura de la valvula de agua  [%]  ->  temperatura [C])
% Este script hace las tres cosas que pide la actividad:
%   1) representacion en espacio de estados
%   2) modelo de Simulink en lazo abierto y prueba con un escalon en CADA entrada
%   3) control que regula la temperatura a cualquier referencia usando LAS DOS valvulas a la vez
% Variables en DESVIACION respecto al punto de operacion (temperatura y aperturas nominales).
% Requiere MATLAB + Simulink (no usa mas toolboxes para disenar; Control System Toolbox solo para comprobar).

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
cd(carpeta);
if ~exist('figs','dir'), mkdir('figs'); end

%% 1) ESPACIO DE ESTADOS
a1 = 0.004299;  a0 = 2e-5;  bs = 2e-5;  bw = 13e-5;
% estados: x1 = temperatura y,  x2 = dy/dt.   Las dos entradas entran en el mismo punto (mismo denominador)
A = [0 1; -a0 -a1];   B = [0 0; bs bw];   C = [1 0];   D = [0 0];
fprintf('1) ESPACIO DE ESTADOS\n   A = [0 1; -2e-5 -0.004299],  B = [0 0; 2e-5 13e-5],  C = [1 0],  D = [0 0]\n');
polos = eig(A);
fprintf('   polos = %s  (estable, constante de tiempo ~%.0f s, oscila con periodo ~%.0f s)\n', mat2str(polos.', 4), 1/abs(real(polos(1))), 2*pi/abs(imag(polos(1))));
fprintf('   ganancia en continua: vapor %.2f C por %%,  agua %.2f C por %%  (la valvula de agua es 6.5 veces mas "potente")\n', bs/a0, bw/a0);
% comprobacion contra las funciones de transferencia dadas, en varias frecuencias
w = [0.001 0.003 0.01 0.05];  err = 0;
for k = 1:numel(w)
    s = 1i*w(k);  H = C * ((s*eye(2) - A) \ B);
    err = max([err, abs(H(1) - bs/(s^2 + a1*s + a0)), abs(H(2) - bw/(s^2 + a1*s + a0))]);
end
fprintf('   C(sI-A)^-1 B comparado con Gs y Gw dadas: diferencia maxima = %.1e\n\n', err);

%% DISENO del control (el mismo diseno se usa en el modelo de Simulink)
% Las dos valvulas empujan el mismo estado, asi que se disena UNA fuerza equivalente  u_eq = bs*us + bw*uw
% y luego se REPARTE entre las dos valvulas (lambda = fraccion que aporta la valvula de agua).
% Ley: u_eq = ki*xi - k1*x1 - k2*x2   con  dxi/dt = r - y   (accion integral: elimina el error en regimen)
polos_lc = [-0.008+0.006i, -0.008-0.006i, -0.012];             % polos deseados de lazo cerrado (zeta = 0.8, wn = 0.01)
c = real(poly(polos_lc));                                       % s^3 + c(2) s^2 + c(3) s + c(4)
k2 = c(2) - a1;   k1 = c(3) - a0;   ki = c(4);
Kx = [k1 k2];
% observador de orden completo (solo se mide la temperatura): polos mas rapidos
polos_ob = [-0.03+0.02i, -0.03-0.02i];
co = real(poly(polos_ob));
l1 = co(2) - a1;   l2 = co(3) - a0 - a1*l1;   L = [l1; l2];
lambda = 0.5;                                                   % mitad del "esfuerzo" por cada valvula
alloc = [(1-lambda)/bs; lambda/bw];                             % [us; uw] = alloc * u_eq
lim = 50;                                                       % apertura maxima: +-50 % alrededor del punto de operacion
fprintf('3) DISENO: polos de lazo cerrado %s, observador %s\n', mat2str(polos_lc.', 3), mat2str(polos_ob.', 3));
fprintf('   ki = %.3g, k1 = %.3g, k2 = %.3g;  L = [%.4f; %.6f];  reparto: vapor %.0f %%, agua %.0f %% del esfuerzo\n', ki, k1, k2, l1, l2, 100*(1-lambda), 100*lambda);
Aa = [0 -1 0; 0 0 1; 0 -a0 -a1];  Ba = [0; 0; 1];  Kaug = [-ki k1 k2];
fprintf('   comprobacion de polos de lazo cerrado: %s\n\n', mat2str(sort(eig(Aa - Ba*Kaug)).', 3));

%% 2) Simulink en LAZO ABIERTO: un escalon en cada entrada
mdl_ab = 'Intercambiador_lazo_abierto';
if bdIsLoaded(mdl_ab), close_system(mdl_ab, 0); end
if exist([mdl_ab '.slx'], 'file'), delete([mdl_ab '.slx']); end
new_system(mdl_ab);  open_system(mdl_ab);
add_block('simulink/Sources/Step', [mdl_ab '/Escalon vapor'],  'Time', '100',  'Before', '0', 'After', '1', 'Position', [40 40 80 70]);
add_block('simulink/Sources/Step', [mdl_ab '/Escalon agua'],   'Time', '3000', 'Before', '0', 'After', '1', 'Position', [40 120 80 150]);
add_block('simulink/Signal Routing/Mux', [mdl_ab '/Mux'], 'Inputs', '2', 'Position', [130 70 135 130]);
add_block('simulink/Continuous/State-Space', [mdl_ab '/Intercambiador'], 'A', mat2str(A,10), 'B', mat2str(B,10), 'C', mat2str(C,10), 'D', mat2str(D,10), 'Position', [190 70 290 130]);
add_block('simulink/Sinks/Scope', [mdl_ab '/Temperatura'], 'Position', [350 85 380 115]);
add_block('simulink/Sinks/To Workspace', [mdl_ab '/y_ab'], 'VariableName', 'y_ab', 'SaveFormat', 'Array', 'Position', [350 140 410 170]);
add_line(mdl_ab, 'Escalon vapor/1', 'Mux/1');  add_line(mdl_ab, 'Escalon agua/1', 'Mux/2');
add_line(mdl_ab, 'Mux/1', 'Intercambiador/1');
add_line(mdl_ab, 'Intercambiador/1', 'Temperatura/1');  add_line(mdl_ab, 'Intercambiador/1', 'y_ab/1');
try, Simulink.BlockDiagram.arrangeSystem(mdl_ab); catch, end
save_system(mdl_ab, fullfile(carpeta, mdl_ab));
try, print(['-s' mdl_ab], '-dpng', '-r110', fullfile('figs', 'diagrama_lazo_abierto.png')); catch, end
out_ab = sim(mdl_ab, 'StopTime', '6000');
t_ab = out_ab.tout;  y_ab = out_ab.y_ab;
y_vapor = interp1(t_ab, y_ab, 2900);  y_final = y_ab(end);
fprintf('2) LAZO ABIERTO (Simulink): escalon de 1 %% en el vapor a t = 100 s y de 1 %% en el agua a t = 3000 s\n');
fprintf('   temperatura antes del segundo escalon (t = 2900 s) = %.3f C  (teoria 1.00: ganancia del vapor)\n', y_vapor);
fprintf('   temperatura final = %.3f C  (teoria 1 + 6.5 = 7.50)\n\n', y_final);

%% 3) Simulink en LAZO CERRADO: las dos valvulas a la vez
mdl = 'Intercambiador_control';
if bdIsLoaded(mdl), close_system(mdl, 0); end
if exist([mdl '.slx'], 'file'), delete([mdl '.slx']); end
new_system(mdl);  open_system(mdl);
add_block('simulink/Sources/Step', [mdl '/Referencia 1'], 'Time', '100',  'Before', '0', 'After', '10',  'Position', [20 30 60 60]);
add_block('simulink/Sources/Step', [mdl '/Referencia 2'], 'Time', '3000', 'Before', '0', 'After', '-15', 'Position', [20 80 60 110]);
add_block('simulink/Math Operations/Sum', [mdl '/Sumar referencias'], 'Inputs', '++', 'Position', [100 45 120 95]);
add_block('simulink/Math Operations/Sum', [mdl '/Error'], 'Inputs', '+-', 'Position', [160 55 180 85]);
add_block('simulink/Continuous/Integrator', [mdl '/Integrador'], 'Position', [210 55 240 85]);
add_block('simulink/Math Operations/Gain', [mdl '/ki'], 'Gain', num2str(ki,10), 'Position', [270 55 310 85]);
add_block('simulink/Math Operations/Gain', [mdl '/Kx'], 'Gain', mat2str(Kx,10), 'Multiplication', 'Matrix(K*u)', 'Position', [270 160 310 190]);
add_block('simulink/Math Operations/Sum', [mdl '/Esfuerzo equivalente'], 'Inputs', '+-', 'Position', [350 90 370 130]);
add_block('simulink/Math Operations/Gain', [mdl '/Reparto vapor-agua'], 'Gain', mat2str(alloc,10), 'Multiplication', 'Matrix(K*u)', 'Position', [400 95 460 125]);
add_block('simulink/Discontinuities/Saturation', [mdl '/Limite valvulas'], 'UpperLimit', num2str(lim), 'LowerLimit', num2str(-lim), 'Position', [490 95 520 125]);
add_block('simulink/Continuous/State-Space', [mdl '/Intercambiador'], 'A', mat2str(A,10), 'B', mat2str(B,10), 'C', mat2str(C,10), 'D', mat2str(D,10), 'Position', [560 90 660 130]);
add_block('simulink/Math Operations/Gain', [mdl '/Esfuerzo aplicado'], 'Gain', mat2str([bs bw],10), 'Multiplication', 'Matrix(K*u)', 'Position', [560 230 620 260]);
add_block('simulink/Signal Routing/Mux', [mdl '/Mux obs'], 'Inputs', '2', 'Position', [400 215 405 275]);
add_block('simulink/Continuous/State-Space', [mdl '/Observador'], 'A', mat2str(A - L*C,10), 'B', mat2str([[0;1] L],10), 'C', 'eye(2)', 'D', 'zeros(2,2)', 'Position', [270 210 370 280]);
add_block('simulink/Sinks/Scope', [mdl '/Temperatura y referencia'], 'NumInputPorts', '2', 'Position', [730 60 760 110]);
add_block('simulink/Sinks/Scope', [mdl '/Aperturas de valvulas'], 'Position', [730 140 760 170]);
add_block('simulink/Sinks/To Workspace', [mdl '/y_sim'], 'VariableName', 'y_sim', 'SaveFormat', 'Array', 'Position', [730 190 790 215]);
add_block('simulink/Sinks/To Workspace', [mdl '/r_sim'], 'VariableName', 'r_sim', 'SaveFormat', 'Array', 'Position', [150 5 210 25]);
add_block('simulink/Sinks/To Workspace', [mdl '/u_sim'], 'VariableName', 'u_sim', 'SaveFormat', 'Array', 'Position', [730 235 790 260]);
add_block('simulink/Sinks/To Workspace', [mdl '/xh_sim'], 'VariableName', 'xh_sim', 'SaveFormat', 'Array', 'Position', [150 300 210 325]);
% conexiones
add_line(mdl, 'Referencia 1/1', 'Sumar referencias/1');  add_line(mdl, 'Referencia 2/1', 'Sumar referencias/2');
add_line(mdl, 'Sumar referencias/1', 'Error/1');
add_line(mdl, 'Error/1', 'Integrador/1');  add_line(mdl, 'Integrador/1', 'ki/1');
add_line(mdl, 'ki/1', 'Esfuerzo equivalente/1');
add_line(mdl, 'Kx/1', 'Esfuerzo equivalente/2');
add_line(mdl, 'Esfuerzo equivalente/1', 'Reparto vapor-agua/1');
add_line(mdl, 'Reparto vapor-agua/1', 'Limite valvulas/1');
add_line(mdl, 'Limite valvulas/1', 'Intercambiador/1');
add_line(mdl, 'Intercambiador/1', 'Error/2');
add_line(mdl, 'Limite valvulas/1', 'Esfuerzo aplicado/1');
add_line(mdl, 'Esfuerzo aplicado/1', 'Mux obs/1');  add_line(mdl, 'Intercambiador/1', 'Mux obs/2');
add_line(mdl, 'Mux obs/1', 'Observador/1');
add_line(mdl, 'Observador/1', 'Kx/1');
add_line(mdl, 'Sumar referencias/1', 'Temperatura y referencia/1');  add_line(mdl, 'Intercambiador/1', 'Temperatura y referencia/2');
add_line(mdl, 'Limite valvulas/1', 'Aperturas de valvulas/1');
add_line(mdl, 'Intercambiador/1', 'y_sim/1');  add_line(mdl, 'Sumar referencias/1', 'r_sim/1');
add_line(mdl, 'Limite valvulas/1', 'u_sim/1');  add_line(mdl, 'Observador/1', 'xh_sim/1');
try, Simulink.BlockDiagram.arrangeSystem(mdl); catch, end
save_system(mdl, fullfile(carpeta, mdl));
try, print(['-s' mdl], '-dpng', '-r110', fullfile('figs', 'diagrama_lazo_cerrado.png')); catch, end
out = sim(mdl, 'StopTime', '5500');
t = out.tout;  y = out.y_sim;  r = out.r_sim;  u = squeeze(out.u_sim);  if size(u,1) == 2, u = u.'; end
% resultados del seguimiento
i1 = (t > 2900 & t <= 3000);  i2 = (t > 5400);
fprintf('3) LAZO CERRADO (Simulink), referencia: +10 C a t = 100 s, y luego -15 C a t = 3000 s (queda en -5 C)\n');
fprintf('   temperatura en t ~ 3000 s = %.3f C (ref 10),  al final = %.3f C (ref -5):  error en regimen = %.1e y %.1e C\n', mean(y(i1)), mean(y(i2)), abs(mean(y(i1)) - 10), abs(mean(y(i2)) + 5));
j = (t >= 100 & t < 3000);
fprintf('   primer escalon: sobreimpulso = %.1f %%, valor maximo = %.2f C\n', 100*(max(y(j)) - 10)/10, max(y(j)));
ts = t(find(abs(y(j) - 10) > 0.2, 1, 'last') + find(j, 1) - 1);
fprintf('   tiempo de establecimiento (+-2 %%) ~ %.0f s despues del escalon\n', ts - 100);
fprintf('   aperturas maximas (desviacion): vapor %.2f %%, agua %.2f %%  (limite +-%d %%)\n', max(abs(u(:,1))), max(abs(u(:,2))), lim);
fprintf('   en regimen (referencia 10): vapor %.2f %%, agua %.2f %%  ->  efecto = %.2f*1 + %.2f*6.5 = %.2f C\n', mean(u(i1,1)), mean(u(i1,2)), mean(u(i1,1)), mean(u(i1,2)), mean(u(i1,1)) + 6.5*mean(u(i1,2)));

%% Figura
figure('Position', [100 100 950 780]);
subplot(3,1,1); plot(t_ab, y_ab, 'LineWidth', 1.5); grid on; ylabel('temperatura [C]'); title('Lazo abierto: escalon de 1 % en el vapor (t = 100) y de 1 % en el agua (t = 3000)');
subplot(3,1,2); plot(t, r, 'k--', t, y, 'b', 'LineWidth', 1.5); grid on; ylabel('temperatura [C]'); legend('referencia', 'salida'); title('Lazo cerrado: las dos valvulas controlan la temperatura');
subplot(3,1,3); plot(t, u(:,1), 'r', t, u(:,2), 'g', 'LineWidth', 1.5); grid on; xlabel('t [s]'); ylabel('apertura [%]'); legend('vapor', 'agua'); title('Aperturas de las dos valvulas (desviacion)');
exportgraphics(gcf, fullfile('figs', 'intercambiador_simulacion.png'), 'Resolution', 130);
