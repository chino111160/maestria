% PROYECTO FINAL - EXTENSIONES EN LINEA (E1, E2, E4, E7) sobre el motor DC del EPC, todo con terminales digitales.
% Mismas conexiones que pf_kalman_en_linea: DIO 1 -> MOTOR DC IN ; ENCODER MDC -> DIO 0 ; DGND (y AGND) -> GND (EPC).
% Requiere pf_modelo_parametros.mat. Termina siempre con la salida en 0. Seguridad: la fuente de 12 V se conecta al final
% (cuando el script lo pide) y se desconecta primero.
%
% QUE HACE. Un lazo PI de velocidad usa la velocidad ESTIMADA por el filtro de Kalman aumentado (el mismo de pf_kalman_en_linea).
% Mientras tanto corren, en el mismo lazo de 50 ms:
%   E1  detectores sobre el filtro: CUSUM de la innovacion normalizada (falla del encoder) y CUSUM de la carga estimada d
%       (freno / perdida del actuador); el aislamiento decide cual de las dos fallas ocurrio.
%   E2  control tolerante a fallas: (a) si se detecta la falla del encoder el lazo sigue con la prediccion del modelo (sin usar
%       la medicion) un tiempo acotado y luego baja la referencia a un valor seguro; (b) ante la perdida de efectividad del
%       actuador (voltaje escrito x 0.6, sin avisar al filtro) se compensa con la carga estimada: u = u_PI - d.
%       Cada falla se prueba SIN y CON reconfiguracion en el equipo.
%   E4  un segundo filtro, en paralelo, con Q estimada en linea (covariance matching sobre la correccion del filtro).
%   E7  ventana en vivo con medicion, estimacion, bandas +-3 sigma de P y alarmas.
%
% FASES: 1) 14 s a velocidad constante (y0, R, y los umbrales de los detectores con un registro SIN falla) ;
%        2) escenario de 80 s (tiempos en s):
%   0-10 referencia y0 | 10-20 referencia y0+25 rad/s (registro sin falla, para falsas alarmas) | 22-27 FRENO A MANO
%   32-35 falla del encoder emulada (lectura congelada) SIN reconfiguracion | 40-44 idem CON reconfiguracion
%   50-58 actuador al 60 % SIN compensacion | 66-74 actuador al 60 % CON compensacion
% Durante el freno el script indica en vivo si aprietas mas o menos. Guarda pf_extensiones_datos.mat.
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
usar_gui = false;                                % E7: ventana en vivo (true la activa; puede retrasar el lazo, revisar el periodo al final)
Ts = p.Tpwm;  kppr = 2*pi/36;
a = p.a;  b0 = p.b0*kppr;  b1 = p.b1*kppr;  Kdc = p.K*kppr;  tau = p.tau;
u0 = mean(p.niveles);  B = a*b0 + b1;
F   = [1 Ts*a Ts*(B+b0); 0 a B; 0 0 1];
G1  = [Ts*B; B; 0];  G2 = [Ts*b0; 0; 0];  Gam = [Ts Ts*b0; 1 0; 0 1];  H = [1 0 0];
assert(rank([H; H*F; H*F^2]) == 3, 'Modelo aumentado no observable');
write(d, 0);
input('Salida en 0. Conecta la fuente de 12 V del EPC y pulsa Enter... ', 's');

%% Fase 1: regimen estacionario a u0 -> y0, R y umbrales de los detectores
N1 = round(14/Ts);  nsk = round(3/Ts);
fprintf('Fase 1: registro a velocidad constante (14 s), no toques el motor...\n');
cr = zeros(1, N1+1);  tr = zeros(1, N1+1);
cr(1) = read(d, "OutputFormat", "Matrix");  t0 = tic;
for k = 1:N1
    pwm_periodo(d, u0, (k-1)*Ts, t0, Ts);
    while toc(t0) < k*Ts, end
    cr(k+1) = read(d, "OutputFormat", "Matrix");  tr(k+1) = toc(t0);
end
write(d, 0);
yr = diff(cr)*kppr ./ diff(tr);
y0 = mean(yr(nsk+1:end));  Rv = var(yr(nsk+1:end));
dth = diff(cr)*kppr;  d2 = diff(dth(nsk+1:end));
Rth = var(d2)/6;  Rq = kppr^2/12;  sigt2 = max(Rth - Rq, 0)/y0^2;
vare = (p.rmse1*kppr)^2;
fqx = 1.0;  fqd = 0.1;
qx = fqx*max(vare - (1+a^2)*Rv, 0.1*Rv);
Dmax = 0.4;  nsub = 4;  qd = fqd*(Dmax/3)^2/nsub;
Q = diag([qx qd]);  Qxi = Gam*Q*Gam';
fprintf('  y0 = %.1f rad/s ; R = %.4f rad^2 ; Q = diag(%.3f, %.2e)\n', y0, Rth, qx, qd);

% replica del filtro sobre el registro de la fase 1 (sin falla): da la linea base de d y de la innovacion
xh = [0; 0; 0];  P = diag([Rth, Rv, 0.01]);  nu1 = zeros(1, N1);  S1 = nu1;  d1 = nu1;
for k = 1:N1
    xp = F*xh + [Ts*y0; 0; 0];  Pp = F*P*F' + Qxi;
    vk = y0 + xp(2) + b0*xp(3);  Rk = Rq + sigt2*vk^2;
    nu1(k) = (cr(k+1) - cr(1))*kppr - xp(1);  S1(k) = Pp(1, 1) + Rk;  Kg = Pp(:, 1)/S1(k);
    xh = xp + Kg*nu1(k);  P = (eye(3) - Kg*H)*Pp*(eye(3) - Kg*H)' + Kg*Rk*Kg';  d1(k) = xh(3);
end
md = mean(d1(nsk+1:end));  sd = std(d1(nsk+1:end));
kd = max(0.06, 4*sd);  hd = 5*kd;                % CUSUM de la carga: margen kd y umbral hd
ks = 3;  hs = 8;                                  % CUSUM de la innovacion normalizada: margen y umbral
fprintf('  linea base de la carga: media %.3f, desv. %.3f -> CUSUM de d: margen %.3f, umbral %.3f ; CUSUM innovacion: margen %.1f, umbral %.1f\n', md, sd, kd, hd, ks, hs);

%% Controlador PI (IMC con lambda = 0.25 s sobre el modelo identificado)
lam = 0.25;  kp = tau/(Kdc*lam);  ki = kp/tau;
umin = 0.20;  umax = 0.75;  Tmax = 3;  rseg = 0.7*y0;      % tiempo maximo sin sensor [s] y referencia segura [rad/s]
fprintf('  PI: kp = %.2e, ki = %.2e (u por rad/s)\n', kp, ki);

%% Escenario
Tfin = 80;  N = round(Tfin/Ts);  s = @(t) round(t/Ts);
ref = y0*ones(1, N);  ref(s(10)+1:s(20)) = y0 + 25;
brk = [22 27];
frz = zeros(1, N);   frz(s(32)+1:s(35)) = 1;  frz(s(40)+1:s(44)) = 2;     % lectura congelada: 1 sin FTC, 2 con FTC
loss = ones(1, N);   loss(s(50)+1:s(58)) = 0.6;  loss(s(66)+1:s(74)) = 0.6;
comp = zeros(1, N);  comp(s(66)+1:s(74)) = 1;
ftc = (frz == 2);

%% Filtros: principal (Q fija) y adaptativo (E4)
xh = [0; 0; 0];  P = diag([Rth, Rv, 0.01]);
xa = xh;  Pa = P;  qxa = qx;  qda = qd;  M = 40;  bx = qx*ones(1, M);  bd = qd*ones(1, M);
gcost = 0.02;  gui_n = 0;
I = 0;  yhat_prev = y0;  dhat_prev = 0;  sf = 0;  gs = 0;  gd = 0;  alarm_d = 0;  hold = 0;  tsf = 0;
ud_prev = 0;  zprev = 0;  zfr = 0;
reg = zeros(N, 25);                              % columnas, ver cols abajo
cols = {'t','u_cmd','u_app','y_cruda','yhat','dhat','nu','S','NIS','gs','gd','sf','alarma_d','ftc_activo','ref','yhat_a','dhat_a','nis_a','qda','qxa','z_real','z_usada','tcalc','sig_d','sig_y'};
if usar_gui
    h = gui_crear(Tfin);
    gcost = 1;  nrapidas = 0;
    regw = zeros(400, 25);  regw(:, 1) = linspace(0, 20, 400)';  regw(:, [4 5 15]) = y0 + randn(400, 1)*[1 0 0] + [0 0 0];  regw(:, 24) = 0.03;  regw(:, 25) = 1;
    for w = 1:15                                                 % calentamiento con datos de relleno: las primeras veces que se dibuja tardan mucho mas
        tg = tic;  gui_actualizar(h, regw, 400, hd, hs);  tw = toc(tg);
        if tw < 0.015, nrapidas = nrapidas + 1; else, nrapidas = 0; end
        gcost = tw;
        if nrapidas >= 3, break; end
    end
    gcost = min(max(gcost, 0.005), 0.03);
end
fprintf('Fase 2: escenario de %d s. Aplica el freno a mano cuando el script lo indique (no lo detengas del todo).\n', Tfin);
cnt0 = read(d, "OutputFormat", "Matrix");  cnt_prev = cnt0;  tk_prev = 0;  t0 = tic;
for k = 1:N
    if k == s(19)+1, fprintf('   (prepara la mano: freno en 3 s)\n'); end
    if k == s(brk(1))+1, fprintf('   >>> APLICA EL FRENO poco a poco: la carga estimada debe quedar cerca de -0.2\n'); end
    if k == s(brk(2))+1, fprintf('   >>> SUELTA EL FRENO\n'); end
    if k == s(32)+1, fprintf('   [t=32 s] falla del encoder emulada SIN reconfiguracion (3 s)\n'); end
    if k == s(40)+1, fprintf('   [t=40 s] falla del encoder emulada CON reconfiguracion (4 s)\n'); end
    if k == s(50)+1, fprintf('   [t=50 s] actuador al 60 %% SIN compensacion (8 s)\n'); end
    if k == s(66)+1, fprintf('   [t=66 s] actuador al 60 %% CON compensacion (8 s)\n'); end
    % ---- control PI con la estimacion del paso anterior
    rk = ref(k);
    if sf && ftc(k) && tsf*Ts > Tmax, rk = rseg; end            % degradacion segura tras Tmax sin sensor
    e = rk - yhat_prev;
    uc = u0 + kp*e + I;
    if comp(k), uc = uc - dhat_prev; end                        % rechazo activo de la carga estimada (E2b)
    if ~((uc > umax && e > 0) || (uc < umin && e < 0)), I = I + ki*Ts*e; end
    uk = min(max(uc, umin), umax);
    ua = loss(k)*uk;                                            % perdida de efectividad del actuador (el filtro no lo sabe)
    ti = (k-1)*Ts;
    while toc(t0) < ti, end
    if ua > 0, write(d, 1); end
    if ua < 1
        while toc(t0) < ti + ua*Ts, end
        write(d, 0);
    end
    if usar_gui && mod(k, 5) == 0 && k > 5
        if (k*Ts - toc(t0)) > gcost + 0.004                       % la ventana solo se actualiza si cabe en el tiempo libre del periodo
            tg = toc(t0);  gui_actualizar(h, reg, k-1, hd, hs);  gcost = max(toc(t0) - tg, 0.7*gcost);  gui_n = gui_n + 1;
        else
            gcost = max(0.8*gcost, 0.005);
        end
    end
    while toc(t0) < k*Ts, end
    cnt = read(d, "OutputFormat", "Matrix");  tk = toc(t0);
    zread = (cnt - cnt0)*kppr;
    if frz(k) > 0
        if k == 1 || frz(k-1) == 0, zfr = zprev; end
        z = zfr;                                                % lectura congelada
    else
        z = zread;
    end
    ud = uk - u0;
    dtk = tk - k*Ts;                                            % retraso de la lectura respecto al instante nominal
    % ---- prediccion
    xp = F*xh + G1*ud_prev + G2*ud + [Ts*y0; 0; 0];
    Pp = F*P*F' + Qxi;
    vk = y0 + xp(2) + b0*(ud + xp(3));  Rk = Rq + sigt2*vk^2;
    zc = z;  if frz(k) == 0, zc = z - vk*dtk; end              % se compensa el retraso de lectura con la velocidad predicha
    nu = zc - xp(1);  S = Pp(1, 1) + Rk;  nis = nu^2/S;
    % ---- detector de falla del encoder (CUSUM de la innovacion normalizada)
    gs = min(max(0, gs + abs(nu)/sqrt(S) - ks), 3*hs);
    sf_prev = sf;
    if gs > hs, sf = 1; elseif gs < 0.25*hs, sf = 0; end
    recon = sf && ftc(k);                                       % reconfiguracion por falla del encoder
    if recon && (z ~= zprev) && frz(k) == 0                     % el contador vuelve a cambiar: se reanuda
        xp(1) = zc;  Pp(1, 1) = Rk;  nu = 0;  gs = 0;  sf = 0;  recon = false;
    end
    % ---- correccion (se omite si se esta reconfigurando)
    if recon
        xh = xp;  P = Pp;  tsf = tsf + 1;
    else
        Kg = Pp(:, 1)/S;
        xh = xp + Kg*nu;
        P = (eye(3) - Kg*H)*Pp*(eye(3) - Kg*H)' + Kg*Rk*Kg';
        tsf = 0;
    end
    yhat = y0 + xh(2) + b0*(ud + xh(3));  dhat = xh(3);
    % ---- detector de carga (CUSUM de d hacia abajo), suprimido durante la falla del encoder y 1 s despues
    if sf_prev && ~sf, hold = 20; end
    if sf || hold > 0
        gd = 0;  alarm_d = 0;  hold = max(hold - 1, 0);
    else
        gd = min(max(0, gd + (md - dhat) - kd), 2*hd);
        if gd > hd, alarm_d = 1; elseif gd < 0.2*hd, alarm_d = 0; end
    end
    % ---- filtro adaptativo en paralelo (E4): Q estimada con la correccion del propio filtro
    xpa = F*xa + G1*ud_prev + G2*ud + [Ts*y0; 0; 0];
    Ppa = F*Pa*F' + Gam*diag([qxa qda])*Gam';
    Sa = Ppa(1, 1) + Rk;  nua = zc - xpa(1);  Ka = Ppa(:, 1)/Sa;
    xa = xpa + Ka*nua;  Pa = (eye(3) - Ka*H)*Ppa*(eye(3) - Ka*H)' + Ka*Rk*Ka';
    bx(mod(k-1, M)+1) = (Ka(2)*nua)^2;  bd(mod(k-1, M)+1) = (Ka(3)*nua)^2;
    if ~sf && k > M
        qxa = min(max(0.9*qxa + 0.1*mean(bx), qx/10), 20*qx);
        qda = min(max(0.9*qda + 0.1*mean(bd), qd/10), 200*qd);
    end
    yhat_a = y0 + xa(2) + b0*(ud + xa(3));
    % ---- registro
    yraw = (cnt - cnt_prev)*kppr/(tk - tk_prev);
    cnt_prev = cnt;  tk_prev = tk;  ud_prev = ud;  zprev = z;  yhat_prev = yhat;  dhat_prev = dhat;
    reg(k, :) = [tk, uk, ua, yraw, yhat, dhat, nu, S, nis, gs, gd, sf, alarm_d, recon, rk, yhat_a, xa(3), nua^2/Sa, qda, qxa, zread, z, toc(t0) - tk, sqrt(max(P(3, 3), 0)), sqrt(max([0 1 b0]*P*[0; 1; b0], 0))];
    if k > s(brk(1)) && k <= s(brk(2)) && mod(k, 2) == 0
        if dhat < -0.30, msg = '<<< AFLOJA, estas frenando de mas';
        elseif dhat > -0.12, msg = '>>> aprieta un poco mas';
        else, msg = 'BIEN, manten asi'; end
        fprintf('        t = %4.1f s   carga estimada = %5.2f   %s\n', tk, dhat, msg);
    end
end
write(d, 0);
dt = diff([0; reg(:, 1)]);
fprintf('Listo. Desconecta los 12 V.\n');
fprintf('Periodo de lazo: media %.4f s, desviacion %.4f s, maximo %.4f s (nominal %.3f s)\n', mean(dt), std(dt), max(dt), Ts);
fprintf('Ventana en vivo: %d actualizaciones, costo tipico %.1f ms\n', gui_n, 1e3*gcost);
fprintf('Tiempo de calculo por muestra: media %.2f ms, maximo %.2f ms\n', 1e3*mean(reg(:, 23)), 1e3*max(reg(:, 23)));
save('pf_extensiones_datos.mat', 'Ts', 'kppr', 'u0', 'y0', 'Rv', 'Rth', 'Rq', 'sigt2', 'Q', 'a', 'b0', 'b1', 'Kdc', 'tau', 'kp', 'ki', 'umin', 'umax', 'Tmax', 'rseg', ...
    'md', 'sd', 'kd', 'hd', 'ks', 'hs', 'd1', 'nu1', 'S1', 'ref', 'brk', 'frz', 'loss', 'comp', 'ftc', 'reg', 'cols', 'cnt0', 'yr', 'tr', 'usar_gui', 'gui_n', 'gcost');

function pwm_periodo(d, u, ti, t0, Ts)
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

function h = gui_crear(Tfin)
    % E7: ventana en vivo (medicion, estimacion, bandas +-3 sigma, alarmas)
    h.fig = figure('Name', 'Sombra del motor: estimacion en vivo', 'NumberTitle', 'off');
    h.a1 = subplot(3, 1, 1);  hold on;  grid on;
    h.raw = plot(nan, nan, '.', 'Color', [0.65 0.65 0.65]);  h.ref = plot(nan, nan, 'k--');
    h.ban1 = plot(nan, nan, ':', 'Color', [0.2 0.6 0.2]);  h.ban1b = plot(nan, nan, ':', 'Color', [0.2 0.6 0.2]);
    h.yh = plot(nan, nan, 'Color', [0 0.45 0.74], 'LineWidth', 1.4);
    ylabel('velocidad [rad/s]');  legend([h.raw h.ref h.yh h.ban1], {'medicion (conteo)', 'referencia', 'estimacion', '\pm3\sigma'}, 'Location', 'southwest');
    h.a2 = subplot(3, 1, 2);  hold on;  grid on;
    h.dh = plot(nan, nan, 'Color', [0.85 0.33 0.1], 'LineWidth', 1.4);
    h.ban2 = plot(nan, nan, ':', 'Color', [0.85 0.33 0.1]);  h.ban2b = plot(nan, nan, ':', 'Color', [0.85 0.33 0.1]);
    h.al = plot(nan, nan, 'rs', 'MarkerFaceColor', 'r', 'MarkerSize', 4);
    ylabel('carga estimada d');  ylim([-0.7 0.3]);
    h.a3 = subplot(3, 1, 3);  hold on;  grid on;
    h.cd = plot(nan, nan, 'Color', [0.49 0.18 0.56]);  h.cs = plot(nan, nan, 'Color', [0.47 0.67 0.19]);
    ylabel('CUSUM / umbral');  xlabel('t [s]');  ylim([0 3]);  legend([h.cd h.cs], {'carga (d)', 'encoder (innovacion)'}, 'Location', 'northwest');
    h.txt = annotation('textbox', [0.60 0.935 0.38 0.05], 'String', 'ESTADO: normal', 'FitBoxToText', 'off', 'BackgroundColor', [0.8 1 0.8], 'EdgeColor', 'none', 'FontWeight', 'bold');
    h.Tfin = Tfin;  drawnow;
end

function gui_actualizar(h, reg, k, hd, hs)
    i = max(1, k-399):k;  t = reg(i, 1);
    set(h.raw, 'XData', t, 'YData', reg(i, 4));  set(h.ref, 'XData', t, 'YData', reg(i, 15));
    set(h.yh, 'XData', t, 'YData', reg(i, 5));
    sg = 3*reg(i, 24);                                  % +-3 sigma de d
    set(h.dh, 'XData', t, 'YData', reg(i, 6));  set(h.ban2, 'XData', t, 'YData', reg(i, 6) + sg);  set(h.ban2b, 'XData', t, 'YData', reg(i, 6) - sg);
    set(h.ban1, 'XData', t, 'YData', reg(i, 5) + 3*reg(i, 25));  set(h.ban1b, 'XData', t, 'YData', reg(i, 5) - 3*reg(i, 25));
    ia = i(reg(i, 13) > 0 | reg(i, 12) > 0);
    set(h.al, 'XData', reg(ia, 1), 'YData', 0.25*ones(size(ia)));
    set(h.cd, 'XData', t, 'YData', reg(i, 11)/hd);  set(h.cs, 'XData', t, 'YData', reg(i, 10)/hs);
    xl = [max(0, t(end)-20), max(20, t(end))];
    set([h.a1 h.a2 h.a3], 'XLim', xl);
    if reg(k, 12) > 0
        set(h.txt, 'String', 'ALARMA: FALLA DEL ENCODER', 'BackgroundColor', [1 0.6 0.6]);
    elseif reg(k, 13) > 0
        set(h.txt, 'String', 'ALARMA: AUMENTO DE CARGA', 'BackgroundColor', [1 0.85 0.5]);
    else
        set(h.txt, 'String', 'ESTADO: normal', 'BackgroundColor', [0.8 1 0.8]);
    end
    drawnow limitrate;
end
