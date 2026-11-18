% PROYECTO FINAL - FILTRO DE KALMAN AUMENTADO EN LINEA sobre el motor DC del EPC (todo con terminales digitales).
% Mismas conexiones que pf_prueba_de_vida: DIO 1 -> MOTOR DC IN ; ENCODER MDC -> DIO 0 ; DGND (y AGND) -> GND (EPC).
% Requiere pf_modelo_parametros.mat (lo crea pf_modelo_analisis).
%
% MODELO. El modelo identificado es  y(k) = a y(k-1) + b0 u(k) + b1 u(k-1) + c  (y = velocidad media del periodo k, u = ciclo
% de trabajo aplicado durante ese mismo periodo). En variables de desviacion respecto al punto de operacion (u0, y0) el
% termino c desaparece. Con x(k) = y(k) - b0 u(k):   x(k+1) = a x(k) + B u(k),  B = a b0 + b1,   y(k) = x(k) + b0 u(k).
% La carga (freno) es una perturbacion equivalente en la entrada, u -> u + d, con d(k+1) = d(k) + wd (caminata aleatoria).
% MEDICION. Se mide el ANGULO acumulado del eje, th(k) = (cuenta acumulada)*kppr, no la velocidad: el ruido de la velocidad
% obtenida por diferencias de cuentas es un ruido diferenciado (autocorrelacion -0.5 en el retardo 1, no blanco), mientras que
% el ruido sobre el angulo es blanco. Con th(k) = th(k-1) + Ts (y0 + x(k) + b0 (u(k) + d(k))) el estado aumentado es
%     xi(k) = [th(k); x(k); d(k)],   xi(k) = F xi(k-1) + G1 u(k-1) + G2 u(k) + Gam [wx; wd] + [Ts y0; 0; 0],   z(k) = th(k) + v
%     F = [1 Ts a Ts(B+b0); 0 a B; 0 0 1],  G1 = [Ts B; B; 0],  G2 = [Ts b0; 0; 0],  Gam = [Ts Ts b0; 1 0; 0 1],  H = [1 0 0]
% Observabilidad: rank [H; HF; HF^2] = 3 (det = Ts^2 a (b0+b1), distinto de cero porque a > 0 y la ganancia estatica (b0+b1)/(1-a) no es nula).
% Estimacion de la velocidad media del periodo k:  yhat(k) = y0 + x(k|k) + b0 (u(k) + d(k|k)).
%
% COVARIANZAS (criterio explicito):
%   R(k) = Rq + sigt2 v(k)^2 : cuantizacion del angulo, Rq = kppr^2/12, mas el jitter del instante de lectura, que crece con
%        la velocidad v. sigt2 se mide en el registro a velocidad constante (fase 1): Rth = var(segundas diferencias del
%        angulo)/6 (un ajuste polinomico del angulo absorbe las variaciones lentas de la velocidad y sobreestima R unas 50
%        veces), y sigt2 = (Rth - Rq)/y0^2.
%   qx = fqx * max(varianza del residuo de identificacion - (1+a^2) Rv, 0.1 Rv)  (Rv = varianza de la velocidad medida en fase 1).
%   qd = fqd * (Dmax/3)^2/nsub : d puede moverse Dmax = 0.4 (ciclo de trabajo) en nsub = 4 muestras a 3 sigma.
%   fqx = 1, fqd = 0.1: factores hallados por consistencia de la innovacion al re-filtrar el registro del 18-nov con la R
%   corregida (NIS = 1.04 dentro del intervalo); la nueva corrida los valida con datos nuevos (pf_kalman_analisis).
%
% FASES: 1) registro en regimen estacionario (14 s a u0) para y0 y R ; 2) escenario de 60 s con el KF en linea, muestra a muestra:
%   0-8 s: u0 | 8-24 s: 50 % (freno SUAVE de 12 a 16 s) | 24-36 s: 30 % | 36-60 s: 45 % (freno FUERTE de 44 a 49 s).
% Durante los frenos el script muestra la velocidad como % de la esperada sin freno: objetivo SUAVE ~75 %, FUERTE ~50 %.
% Aplica el freno poco a poco y NO detengas el motor. Registra Ts media y dispersion y el tiempo de calculo del filtro.
% Guarda pf_kalman_datos.mat. Seguridad: fuente de 12 V al final y desconectarla primero. Termina siempre con la salida en 0.
daqreset; clear; clc;
f_par = 'pf_modelo_parametros.mat';
aqui = fileparts(mfilename('fullpath'));
cand = {f_par, fullfile(aqui, f_par), fullfile(aqui, 'modelos', f_par), fullfile(aqui, '..', 'modelos', f_par), fullfile('modelos', f_par)};
ok_par = find(cellfun(@isfile, cand), 1);
assert(~isempty(ok_par), 'No encuentro pf_modelo_parametros.mat (lo crea pf_modelo_analisis, carpeta modelos)');
p = load(cand{ok_par});
d = daq("ni");
addoutput(d, "myDAQ1", "port0/line1", "Digital");
addinput(d, "myDAQ1", "ctr0", "EdgeCount");
limpiar = onCleanup(@() apagar(d));
Ts = p.Tpwm;  kppr = 2*pi/36;                  % periodo [s] y rad por pulso del encoder (36 pulsos por vuelta)
a = p.a;  b0 = p.b0*kppr;  b1 = p.b1*kppr;     % b0, b1 en rad/s por unidad de ciclo de trabajo
Kdc = p.K*kppr;                                % ganancia dinamica [rad/s por unidad de ciclo]
u0 = mean(p.niveles);                          % punto de operacion
B  = a*b0 + b1;
F   = [1 Ts*a Ts*(B+b0); 0 a B; 0 0 1];
G1  = [Ts*B; B; 0];  G2 = [Ts*b0; 0; 0];  Gam = [Ts Ts*b0; 1 0; 0 1];  H = [1 0 0];
assert(rank([H; H*F; H*F^2]) == 3, 'Modelo aumentado no observable');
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
yr = diff(cr)*kppr ./ diff(tr);                % velocidad en rad/s
y0 = mean(yr(nsk+1:end));  Rv = var(yr(nsk+1:end));
dth = diff(cr)*kppr;                           % incrementos de angulo por periodo [rad]
d2 = diff(dth(nsk+1:end));                     % segundas diferencias: th(k) - 2 th(k-1) + th(k-2), var = 6 R para ruido blanco R
Rth = var(d2)/6;                               % varianza del ruido sobre el angulo (robusta a variaciones lentas de velocidad)
Rq = kppr^2/12;  sigt2 = max(Rth - Rq, 0)/y0^2;
fprintf('  y0 = %.1f rad/s ; ruido de la velocidad (referencia): %.3f (rad/s)^2\n', y0, Rv);
fprintf('  ruido sobre el angulo: R = %.4f rad^2 (cuantizacion teorica %.4f, cociente %.1f) ; jitter de lectura sigma = %.2f ms\n', ...
    Rth, Rq, Rth/Rq, 1e3*sqrt(sigt2));

%% Covarianzas
vare = (p.rmse1*kppr)^2;                       % residuo de prediccion a 1 paso de la identificacion
fqx = 1.0;  fqd = 0.1;
qx = fqx*max(vare - (1+a^2)*Rv, 0.1*Rv);
Dmax = 0.4;  nsub = 4;  qd = fqd*(Dmax/3)^2/nsub;
Q = diag([qx qd]);  Qxi = Gam*Q*Gam';
fprintf('  Q = diag(qx = %.3f, qd = %.2e)\n', qx, qd);

%% Fase 2: escenario de 60 s con el Kalman en linea
N = round(60/Ts);
s = @(t) round(t/Ts);                          % segundos -> indice de muestra
u = u0*ones(1, N);
u(s(8)+1:s(24)) = 0.50;  u(s(24)+1:s(36)) = 0.30;  u(s(36)+1:N) = 0.45;
freno = [12 16; 44 49];  objetivo = [75 50];   % ventanas de freno [s] y velocidad objetivo [% de la esperada]
fprintf('Fase 2: escenario de 60 s. Aplica el freno cuando el script lo indique.\n');
xh = [0; 0; 0];  P = diag([Rth, Rv, 0.01]);
reg = zeros(N, 10);                            % [t u y_cruda yhat dhat nu S NIS tcalc cnt]
cnt0 = read(d, "OutputFormat", "Matrix");  cnt_prev = cnt0;  tk_prev = 0;  ud_prev = 0;  t0 = tic;
for k = 1:N
    if k == s(9)+1,  fprintf('   (prepara la mano: freno SUAVE en 3 s)\n'); end
    if k == s(12)+1, fprintf('   >>> APLICA EL FRENO SUAVE muy poco a poco: la velocidad debe bajar a ~%d %% y quedarse ahi\n', objetivo(1)); end
    if k == s(16)+1, fprintf('   >>> SUELTA EL FRENO\n'); end
    if k == s(41)+1, fprintf('   (prepara la mano: freno FUERTE en 3 s)\n'); end
    if k == s(44)+1, fprintf('   >>> APLICA EL FRENO FUERTE poco a poco: la velocidad debe bajar a ~%d %% (sin detener el motor)\n', objetivo(2)); end
    if k == s(49)+1, fprintf('   >>> SUELTA EL FRENO\n'); end
    pwm_periodo(d, u(k), (k-1)*Ts, t0, Ts);    % aplica u(k) durante el periodo k
    while toc(t0) < k*Ts, end
    cnt = read(d, "OutputFormat", "Matrix");  tk = toc(t0);
    z = (cnt - cnt0)*kppr;                     % angulo acumulado medido
    ud = u(k) - u0;
    % prediccion
    xp = F*xh + G1*ud_prev + G2*ud + [Ts*y0; 0; 0];
    Pp = F*P*F' + Qxi;
    % correccion
    vk = y0 + xp(2) + b0*(ud + xp(3));         % velocidad esperada del periodo -> ruido del angulo
    Rk = Rq + sigt2*vk^2;
    nu = z - xp(1);  S = Pp(1, 1) + Rk;  K = Pp(:, 1)/S;
    xh = xp + K*nu;
    P = (eye(3) - K*H)*Pp*(eye(3) - K*H)' + K*Rk*K';
    yhat = y0 + xh(2) + b0*(ud + xh(3));  dhat = xh(3);
    yraw = (cnt - cnt_prev)*kppr/(tk - tk_prev);
    cnt_prev = cnt;  tk_prev = tk;  ud_prev = ud;
    reg(k, :) = [tk, u(k), yraw, yhat, dhat, nu, S, nu^2/S, toc(t0) - tk, cnt];
    w = find(k > s(freno(:, 1)) & k <= s(freno(:, 2)) & mod(k, 2) == 0, 1);     % aviso en vivo durante el freno (cada 0.1 s)
    if ~isempty(w)
        pct = 100*yraw/(y0 + Kdc*(u(k) - u0));
        if pct < objetivo(w) - 8, msg = '<<< AFLOJA, estas frenando de mas';
        elseif pct > objetivo(w) + 8, msg = '>>> aprieta un poco mas';
        else, msg = 'BIEN, manten asi'; end
        fprintf('        t = %4.1f s   velocidad = %3.0f %% (objetivo %d %%)   %s\n', tk, pct, objetivo(w), msg);
    end
end
write(d, 0);
dt = diff([0; reg(:, 1)]);
fprintf('Listo. Desconecta los 12 V.\n');
fprintf('Periodo de lazo: media %.4f s, desviacion %.4f s, maximo %.4f s (nominal %.3f s)\n', mean(dt), std(dt), max(dt), Ts);
fprintf('Tiempo de calculo del filtro: media %.2f ms, maximo %.2f ms\n', 1e3*mean(reg(:, 9)), 1e3*max(reg(:, 9)));
fprintf('NIS medio = %.2f (esperado ~1)\n', mean(reg(:, 8)));
save('pf_kalman_datos.mat', 'Ts', 'kppr', 'u0', 'y0', 'Rv', 'Rth', 'Rq', 'sigt2', 'Q', 'a', 'b0', 'b1', 'Kdc', 'u', 'reg', 'freno', ...
    'objetivo', 'cnt0', 'yr', 'tr');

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
