% PROYECTO FINAL - FILTRO DE KALMAN AUMENTADO EN LINEA sobre el motor DC del EPC (todo con terminales digitales).
% Mismas conexiones que pf_prueba_de_vida: DIO 1 -> MOTOR DC IN ; ENCODER MDC -> DIO 0 ; DGND (y AGND) -> GND (EPC).
% Requiere pf_modelo_parametros.mat (lo crea pf_modelo_analisis).
%
% MODELO. El modelo identificado es  y(k) = a y(k-1) + b0 u(k) + b1 u(k-1) + c  (y = velocidad media del periodo k, u = ciclo
% de trabajo aplicado durante ese mismo periodo). En variables de desviacion respecto al punto de operacion (u0, y0) el
% termino c desaparece. Con el estado x(k) = y(k) - b0 u(k) se escribe en espacio de estados con alimentacion directa:
%     x(k+1) = a x(k) + B u(k),  B = a b0 + b1 ;      y(k) = x(k) + b0 u(k)
% La carga (freno) es una perturbacion equivalente en la entrada, u -> u + d, con d(k+1) = d(k) + wd (caminata aleatoria):
%     [x;d](k+1) = Ga [x;d](k) + Ha u(k) + w,   Ga = [a B; 0 1],  Ha = [B; 0],   y(k) = Ca [x;d](k) + b0 u(k) + v,  Ca = [1 b0]
% Observabilidad: det [Ca; Ca Ga] = b0 + b1 = K (1-a) distinto de cero (la ganancia estatica no es nula).
%
% COVARIANZAS (criterio explicito):
%   R  = varianza de la velocidad en un registro a velocidad constante (fase 1, 14 s a u0), comparada con la varianza
%        teorica de cuantizacion (kppr/Ts)^2/12.
%   qx = varianza del residuo de prediccion a 1 paso de la identificacion menos la parte debida al ruido de medicion,
%        (1+a^2) R   (el residuo e(k) = v(k) - a v(k-1) + w(k-1) tiene varianza (1+a^2) R + qx).
%   qd = (Dmax/3)^2/nsub : la caminata aleatoria de d puede moverse Dmax = 0.4 (en ciclo de trabajo) en nsub = 4 muestras a 3 sigma.
%   Estos valores iniciales se revisan despues con NIS y blancura (pf_kalman_analisis).
%
% FASES: 1) registro en regimen estacionario para y0 y R ; 2) escenario de 60 s con el KF en linea, muestra a muestra:
%   0-8 s: u0 | 8-24 s: 50 % (freno SUAVE de 12 a 16 s) | 24-36 s: 30 % | 36-60 s: 45 % (freno FUERTE de 44 a 49 s).
% El script avisa en pantalla cuando aplicar y soltar el freno. Aplicalo poco a poco y NO detengas el motor.
% Registra tiempos del lazo (Ts media y dispersion, tiempo de calculo del filtro). Guarda pf_kalman_datos.mat.
% Seguridad: fuente de 12 V al final y desconectarla primero. Termina siempre con la salida en 0.
daqreset; clear; clc;
p = load('pf_modelo_parametros.mat');
d = daq("ni");
addoutput(d, "myDAQ1", "port0/line1", "Digital");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
Ts = p.Tpwm;  kppr = 2*pi/36;                  % periodo [s] y rad por pulso del encoder (36 pulsos por vuelta)
a = p.a;  b0 = p.b0*kppr;  b1 = p.b1*kppr;     % b0, b1 en rad/s por unidad de ciclo de trabajo
u0 = mean(p.niveles);                          % punto de operacion
B  = a*b0 + b1;
Ga = [a B; 0 1];  Ha = [B; 0];  Ca = [1 b0];
assert(rank([Ca; Ca*Ga]) == 2, 'Modelo aumentado no observable');
write(d, 0);
input('Salida en 0. Conecta la fuente de 12 V del EPC y pulsa Enter... ', 's');

%% Fase 1: regimen estacionario a u0 -> y0 y R
N1 = round(14/Ts);  nsk = round(3/Ts);
fprintf('Fase 1: registro a velocidad constante (14 s), no toques el motor...\n');
cr = zeros(1, N1+1);  tr = zeros(1, N1+1);
cr(1) = read(d, "OutputFormat", "Matrix");  t0 = tic;
for k = 1:N1
    pwm_periodo(d, u0, (k-1)*Ts, t0, Ts);
    while toc(t0) < k*Ts, end
    cr(k+1) = read(d, "OutputFormat", "Matrix");  tr(k+1) = toc(t0);
end
yr = diff(cr)*kppr ./ diff(tr);                % rad/s
y0 = mean(yr(nsk+1:end));  R = var(yr(nsk+1:end));
Rcuant = (kppr/Ts)^2/12;
fprintf('  y0 = %.1f rad/s,  R = %.3f (rad/s)^2  (cuantizacion teorica %.3f, cociente %.1f)\n', y0, R, Rcuant, R/Rcuant);

%% Covarianzas
vare = (p.rmse1*kppr)^2;                       % residuo de prediccion a 1 paso de la identificacion
qx = max(vare - (1+a^2)*R, 0.1*R);
Dmax = 0.4;  nsub = 4;  qd = (Dmax/3)^2/nsub;
Q = diag([qx qd]);
fprintf('  Q = diag(qx = %.3f, qd = %.2e),  R = %.3f\n', qx, qd, R);

%% Fase 2: escenario de 60 s con el Kalman en linea
N = round(60/Ts);
s = @(t) round(t/Ts);                          % segundos -> indice de muestra
u = u0*ones(1, N);
u(s(8)+1:s(24)) = 0.50;  u(s(24)+1:s(36)) = 0.30;  u(s(36)+1:N) = 0.45;
freno = [12 16; 44 49];                        % ventanas de freno [s]: suave y fuerte
fprintf('Fase 2: escenario de 60 s. Aplica el freno cuando el script lo indique.\n');
xh = [0; 0];  P = diag([R, 0.01]);
reg = zeros(N, 10);                            % [t u y yhat dhat nu S NIS tcalc cnt]
cnt_prev = read(d, "OutputFormat", "Matrix");  tk_prev = 0;  t0 = tic;
for k = 1:N
    if k == s(12)+1, fprintf('   >>> APLICA EL FRENO SUAVE poco a poco\n'); end
    if k == s(16)+1, fprintf('   >>> SUELTA EL FRENO\n'); end
    if k == s(44)+1, fprintf('   >>> APLICA EL FRENO FUERTE poco a poco (sin detener el motor)\n'); end
    if k == s(49)+1, fprintf('   >>> SUELTA EL FRENO\n'); end
    pwm_periodo(d, u(k), (k-1)*Ts, t0, Ts);       % aplica u(k) durante el periodo k
    while toc(t0) < k*Ts, end
    cnt = read(d, "OutputFormat", "Matrix");  tk = toc(t0);
    y = (cnt - cnt_prev)*kppr/(tk - tk_prev) - y0;   % velocidad media del periodo (desviacion)
    cnt_prev = cnt;  tk_prev = tk;
    ud = u(k) - u0;
    % correccion
    nu = y - (Ca*xh + b0*ud);                  % innovacion
    S = Ca*P*Ca' + R;  K = P*Ca'/S;
    xh = xh + K*nu;
    P = (eye(2) - K*Ca)*P*(eye(2) - K*Ca)' + K*R*K';
    yhat = Ca*xh + b0*ud;  dhat = xh(2);
    % prediccion
    xh = Ga*xh + Ha*ud;  P = Ga*P*Ga' + Q;
    reg(k, :) = [tk, u(k), y + y0, yhat + y0, dhat, nu, S, nu^2/S, toc(t0) - tk, cnt];
end
write(d, 0);
dt = diff([0; reg(:, 1)]);
fprintf('Listo. Desconecta los 12 V.\n');
fprintf('Periodo de lazo: media %.4f s, desviacion %.4f s, maximo %.4f s (nominal %.3f s)\n', mean(dt), std(dt), max(dt), Ts);
fprintf('Tiempo de calculo del filtro: media %.2f ms, maximo %.2f ms\n', 1e3*mean(reg(:, 9)), 1e3*max(reg(:, 9)));
fprintf('NIS medio = %.2f (esperado ~1), K final = [%.3f %.3f]\n', mean(reg(:, 8)), K);
save('pf_kalman_datos.mat', 'Ts', 'kppr', 'u0', 'y0', 'R', 'Q', 'a', 'b0', 'b1', 'u', 'reg', 'freno', 'yr', 'tr', 'Rcuant');

function pwm_periodo(d, u, ti, t0, Ts)
    % Espera el inicio del periodo (ti) y aplica el ciclo de trabajo u dentro del periodo.
    while toc(t0) < ti, end
    if u > 0, write(d, 1); end
    if u < 1
        while toc(t0) < ti + u*Ts, end
        write(d, 0);
    end
end

function apagar(d)
    try, write(d, 0); catch, end
end
