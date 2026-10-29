%% Leccion 7 (RLC) - La senal de control u: realimentacion de estados y llegar a (8 V, 0.1 A)
% Hasta ahora u era un dato (escalon). Ahora u se CALCULA:   u = Nbar*r - K x     (realimentacion de estados)
%   - K se elige para colocar los polos del lazo cerrado donde se quiera (asignacion de polos, formula de Ackermann)
%   - Nbar hace que vc siga a la referencia r en regimen permanente
%   - llevar el estado a (8, 0.1): trayectoria planificada (u_ff) + correccion con K
% Solo MATLAB base (ackermann y ctrb se escriben a mano).

clear; clc; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
if ~exist(fullfile(carpeta,'figs'),'dir'), mkdir(fullfile(carpeta,'figs')); end

R = 20;  L = 0.1;  Cap = 220e-6;
A = [0 1/Cap; -1/L -R/L];  B = [0; 1/L];  C = [1 0];
T = 1e-4;
[G, H] = zoh(A, B, T);

%% 1) Se puede? Controlabilidad: rank [B AB] = 2
fprintf('--- 1) Controlabilidad ---\n');
M = [B A*B];
fprintf('rank([B AB]) = %d = n  -> los polos del lazo cerrado se pueden colocar donde se quiera\n\n', rank(M));

%% 2) K por asignacion de polos. A mano (continuo): u = -K x,  K = [k1 k2]
%  A - B K = [0 1/C ; -(1+k1)/L  -(R+k2)/L]    ->   polinomio:  s^2 + ((R+k2)/L) s + (1+k1)/(L C)
%  Para los polos deseados  s^2 + a1 s + a0:   k2 = L a1 - R ,   k1 = L C a0 - 1
sg = 200;  p_des = [-sg+1j*sg, -sg-1j*sg];
a1 = -sum(p_des);  a0 = prod(p_des);
k2 = L*a1 - R;   k1 = L*Cap*real(a0) - 1;
Kc = [k1 k2];
fprintf('--- 2) Asignacion de polos en %g +- %gj ---\n', -sg, sg);
fprintf('K continuo (a mano)  = [%.4f  %.4f]\n', Kc);
fprintf('autovalores de A - B K = %s\n', mat2str(eig(A - B*Kc).', 5));
% discreto (Ackermann): K = [0 1] * ctrb(G,H)^-1 * phi(G),  phi(z) = (z - z1)(z - z2)
z_des = exp(p_des*T);
phiG = polyvalm(real(poly(z_des)), G);
Kd = [0 1] * ([H G*H] \ phiG);
fprintf('K discreto (Ackermann) = [%.4f  %.4f]   (|autovalores de G - H K| = %s; esperado e^(%g T) = %.5f)\n\n', Kd, mat2str(abs(eig(G - H*Kd)).', 6), -sg, exp(-sg*T));
if exist('acker','file'), fprintf('   (contra acker del toolbox: diferencia %.1e)\n\n', norm(Kd - acker(G, H, z_des))); end

fprintf('Interpretacion fisica del K continuo:\n');
fprintf('   k2 = %.1f ohm: es una RESISTENCIA VIRTUAL (R_efectiva = R + k2 = %.1f ohm, mas amortiguamiento)\n', k2, R + k2);
fprintf('   k1 = %.2f: endurece el capacitor (C_efectiva = C/(1+k1) = %.1f uF, mas frecuencia propia: wn %.0f -> %.0f rad/s)\n\n', k1, 1e6*Cap/(1+k1), 1/sqrt(L*Cap), sqrt((1+k1)/(L*Cap)));

%% 3) Seguir una referencia: u = Nbar r - K x.   Nbar da ganancia 1 en continua
Nbar = 1 / (C * ((eye(2) - G + H*Kd) \ H));
fprintf('--- 3) Seguimiento ---\nNbar discreto = %.4f  (a mano en continuo: 1 + k1 = %.4f)\n\n', Nbar, 1+k1);

%% 4) Compromiso: polos mas rapidos -> mas esfuerzo de control (u)
sgs = [100 200 400 800];
ts_ = 0.3;  N = round(ts_/T);  t = (0:N)*T;  r = 10*(t(1:N) < 0.15);
fprintf('--- 4) Efecto de la posicion de los polos (referencia 10 V) ---\n');
fprintf('%-18s %-10s %-10s %-12s %-12s %-12s\n', 'polos', 'K', 'Nbar', 'u(0) [V]', 'sobreimp.', 'asent. 2% [ms]');
UC = cell(1,4);  YC = cell(1,4);
for q = 1:4
    pq = [-sgs(q)+1j*sgs(q), -sgs(q)-1j*sgs(q)];
    Kq = [0 1] * ([H G*H] \ polyvalm(real(poly(exp(pq*T))), G));
    Nq = 1 / (C * ((eye(2) - G + H*Kq) \ H));
    [yq, uq] = lazo(G, H, C, Kq, Nq, r, inf);
    UC{q} = uq;  YC{q} = yq;
    k1step = find(t >= 0.15, 1);
    Mp = max(yq(1:k1step))/10 - 1;
    ta = t(find(abs(yq(1:k1step) - 10) > 0.2, 1, 'last') + 1);
    fprintf('%-18s [%.2f %.1f] %-10.2f %-12.1f %-12.1f %-12.1f\n', sprintf('%g +- %gj', -sgs(q), sgs(q)), Kq, Nq, uq(1), 100*Mp, 1e3*ta);
end
fprintf('(el polo -100+-188 del circuito en lazo abierto asienta en 39 ms con 19%% de sobreimpulso)\n\n');

%% 5) El actuador no da tension infinita: saturacion a +-25 V
umax = 25;  q = 3;
pq = [-sgs(q)+1j*sgs(q), -sgs(q)-1j*sgs(q)];
Kq = [0 1] * ([H G*H] \ polyvalm(real(poly(exp(pq*T))), G));  Nq = 1 / (C * ((eye(2) - G + H*Kq) \ H));
[ysat, usat] = lazo(G, H, C, Kq, Nq, r, umax);
fprintf('--- 5) Saturacion +-%g V con polos en -400+-400j ---\n', umax);
fprintf('sin saturar: u(0) = %.1f V, sobreimpulso %.1f%%;   saturado: u(0) = %.1f V, sobreimpulso %.1f%%\n\n', UC{q}(1), 100*(max(YC{q}(1:1500))/10-1), usat(1), 100*(max(ysat(1:1500))/10-1));

%% 6) Llegar a (8 V, 0.1 A) en tf = 20 ms: trayectoria planificada (lazo abierto) + correccion con K
xdes = [8; 0.1];  tf = 0.020;  Nt = round(tf/T);
Cn = zeros(2, Nt);  for j = 0:Nt-1, Cn(:,j+1) = G^(Nt-1-j)*H; end
uff = (Cn'*((Cn*Cn') \ xdes)).';                      % u de minima energia (modelo NOMINAL, R = 20)
xref = zeros(2, Nt+1);
for k = 1:Nt, xref(:,k+1) = G*xref(:,k) + H*uff(k); end
fprintf('--- 6) Llegar a (8, 0.1) en %.0f ms con la planta imperfecta (R real distinta de la del modelo) ---\n', tf*1e3);
pf = [-800+800j, -800-800j];  Kf = [0 1] * ([H G*H] \ polyvalm(real(poly(exp(pf*T))), G));      % correccion con polos rapidos (-800 +- 800j)
fprintf('%-8s %-32s %-34s %-34s\n', 'R real', 'solo u_ff (lazo abierto)', 'u_ff + K  (polos -200+-200j)', 'u_ff + K  (polos -800+-800j)');
Rr = [20 25 35 50];  XL = cell(1,4);  XF = cell(1,4);  XF2 = cell(1,4);
for q = 1:4
    Aq = [0 1/Cap; -1/L -Rr(q)/L];  [Gq, Hq] = zoh(Aq, B, T);
    xo = zeros(2, Nt+1);  xc = zeros(2, Nt+1);  xd = zeros(2, Nt+1);  umx = 0;
    for k = 1:Nt
        xo(:,k+1) = Gq*xo(:,k) + Hq*uff(k);                                   % solo prealimentacion
        xc(:,k+1) = Gq*xc(:,k) + Hq*(uff(k) - Kd*(xc(:,k) - xref(:,k)));      % + realimentacion sobre el error de seguimiento
        ud = uff(k) - Kf*(xd(:,k) - xref(:,k));  umx = max(umx, abs(ud));      % lo mismo con polos mas rapidos
        xd(:,k+1) = Gq*xd(:,k) + Hq*ud;
    end
    XL{q} = xo;  XF{q} = xc;  XF2{q} = xd;
    fprintf('%-8g (%.3f V, %.4f A) err %.3f   (%.3f V, %.4f A) err %.3f   (%.3f V, %.4f A) err %.3f  |u|max %.1f V\n', Rr(q), xo(1,end), xo(2,end), norm(xo(:,end)-xdes), xc(1,end), xc(2,end), norm(xc(:,end)-xdes), xd(1,end), xd(2,end), norm(xd(:,end)-xdes), umx);
end

%% Figura
figure('Position', [20 20 1350 820]);
col = lines(4);
subplot(2,3,1); hold on; grid on
for q = 1:4, plot(t, YC{q}, 'LineWidth', 1.8, 'Color', col(q,:)); end
plot(t(1:N), r, 'k:'); xlim([0 0.3]);
legend(arrayfun(@(s) sprintf('polos -%g\\pm%gj', s, s), sgs, 'UniformOutput', false), 'Location', 'northeast'); xlabel('t (s)'); ylabel('v_c (V)'); title('Lazo cerrado: polos mas rapidos')

subplot(2,3,2); hold on; grid on
for q = 1:4, plot(t(1:N), UC{q}, 'LineWidth', 1.8, 'Color', col(q,:)); end
yline(umax, 'k--'); yline(-umax, 'k--'); xlim([0 0.3]); ylim([-120 300]); xlabel('t (s)'); ylabel('u (V)'); title('Senal de control: rapido = mucha tension')

subplot(2,3,3); hold on; grid on
plot(real(eig(A)), imag(eig(A)), 'bx', 'MarkerSize', 11, 'LineWidth', 2);
for q = 1:4, plot(-sgs(q), sgs(q), 'o', 'Color', col(q,:), 'MarkerFaceColor', col(q,:)); plot(-sgs(q), -sgs(q), 'o', 'Color', col(q,:), 'MarkerFaceColor', col(q,:)); end
xline(0, 'k'); yline(0, 'k'); xlabel('parte real'); ylabel('parte imaginaria'); title('Polos: x = circuito, o = lazo cerrado')

subplot(2,3,4); hold on; grid on
plot(t, YC{3}, 'b', 'LineWidth', 2); plot(t, ysat, 'r', 'LineWidth', 2); plot(t(1:N), r, 'k:'); xlim([0 0.3]);
legend('sin saturar', 'saturado a \pm25 V'); xlabel('t (s)'); ylabel('v_c (V)'); title('Saturacion del actuador')

subplot(2,3,5); hold on; grid on
plot(xref(1,:), xref(2,:), 'k', 'LineWidth', 2.5);
cl = lines(4);
for q = 2:4, plot(XL{q}(1,:), XL{q}(2,:), '--', 'Color', cl(q,:), 'LineWidth', 1.5); end
plot(XF{4}(1,:), XF{4}(2,:), '-', 'Color', [0.5 0.5 0.5], 'LineWidth', 1.8); plot(XF2{4}(1,:), XF2{4}(2,:), '-', 'Color', cl(4,:), 'LineWidth', 2.2);
plot(8, 0.1, 'ro', 'MarkerFaceColor', 'r', 'MarkerSize', 9);
legend('trayectoria planificada (R = 20)', 'R = 25 solo u_{ff}', 'R = 35 solo u_{ff}', 'R = 50 solo u_{ff}', 'R = 50 con K (-200)', 'R = 50 con K (-800)', '(8, 0.1)', 'Location', 'northwest');
xlabel('v_c (V)'); ylabel('i (A)'); title('Llegar a (8, 0.1): planta distinta del modelo')

subplot(2,3,6); hold on; grid on
errL = cellfun(@(x) norm(x(:,end)-xdes), XL);  errF = cellfun(@(x) norm(x(:,end)-xdes), XF);  errF2 = cellfun(@(x) norm(x(:,end)-xdes), XF2);
bar(categorical(arrayfun(@num2str, Rr, 'UniformOutput', false)), [errL; errF; errF2]');
legend('solo u_{ff}', 'u_{ff} + K (-200)', 'u_{ff} + K (-800)'); xlabel('R real (ohm)'); ylabel('distancia final a (8, 0.1)'); title('Error en el punto final')
print(gcf, fullfile(carpeta,'figs','RLC_L7_control_de_estados.png'), '-dpng', '-r110');

%% ---------------- funciones locales ----------------
function [G, H] = zoh(A, B, T)
n = size(A,1);  M = expm([A B; zeros(1,n+1)]*T);  G = M(1:n,1:n);  H = M(1:n,n+1);
end

function [y, u] = lazo(G, H, C, K, Nbar, r, umax)
% lazo cerrado discreto con saturacion de u:  u = sat( Nbar r - K x )
N = numel(r);  x = zeros(2, N+1);  u = zeros(1, N);
for k = 1:N
    u(k) = min(max(Nbar*r(k) - K*x(:,k), -umax), umax);
    x(:,k+1) = G*x(:,k) + H*u(k);
end
y = C*x;
end
