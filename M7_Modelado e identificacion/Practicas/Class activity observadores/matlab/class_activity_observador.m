%% Class activity de 06_Observers.pdf (slide 21)
% Motor DC, Ts = 50 ms:   H*Gp(z) = (26.29 z^-1 + 31.58 z^-2) / (1 - 1.245 z^-1 + 0.3448 z^-2)
% Disenar un sistema de control por asignacion de polos con observador de estado.
%
% Diseno (determinista, formulas de Ackermann hechas a mano; acker() solo se usa como chequeo):
%   - Realizacion controlable:  x(k+1) = G x + H u,  y = C x
%   - Realimentacion de estado estimado:  u = -K xt + Nbar r
%   - Observador de orden completo:  xt(k+1) = G xt + H u + Ke (y - C xt)
%   - Polos del controlador: zeta = 0.7, ts(2%) = 0.40 s.  Observador: zeta = 0.7, ts = 0.15 s
%     (~2.7 veces mas rapido) y, para comparar, observador deadbeat (polos en z = 0).

clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
if ~exist(fullfile(aqui,'figs'),'dir'), mkdir(fullfile(aqui,'figs')); end

Ts = 0.05;  a1 = -1.245;  a2 = 0.3448;  b1 = 26.29;  b2 = 31.58;
G = [0 1; -a2 -a1];  H = [0; 1];  C = [b2 b1];
I2 = eye(2);

%% 1) Analisis de la planta
fprintf('Polos de lazo abierto : %s\n', mat2str(sort(eig(G))',5));
fprintf('Cero                  : z = %.4f (fuera del circulo unitario)\n', -b2/b1);
fprintf('Ganancia estatica     : %.3f\n', (b1+b2)/(1+a1+a2));
Wc = [H G*H];  Nobs = [C; C*G];
fprintf('rango(Wc) = %d, rango(N) = %d\n', rank(Wc), rank(Nobs));
% verificacion de la realizacion: respuesta al escalon, recursion directa vs. espacio de estados
n = 30;  yr = zeros(n,1);  ys = zeros(n,1);  x = [0;0];
for k = 1:n
    ys(k) = C*x;  x = G*x + H*1;
    yk1 = 0; yk2 = 0; u1 = 0; u2 = 0;
    if k>=2, yk1 = yr(k-1); u1 = 1; end
    if k>=3, yk2 = yr(k-2); u2 = 1; end
    yr(k) = -a1*yk1 - a2*yk2 + b1*u1 + b2*u2;
end
fprintf('Realizacion vs. ecuacion en diferencias (escalon): max|dif| = %.2e\n\n', max(abs(ys-yr)));

%% 2) Polos deseados y ganancias
pc = dpole(0.7, 0.40, Ts);  po = dpole(0.7, 0.15, Ts);
fprintf('Polos controlador : %.4f %+.4fj\n', real(pc), imag(pc));
fprintf('Polos observador  : %.4f %+.4fj (Bessel-like zeta=0.7)  y  z = 0 (deadbeat)\n', real(po), imag(po));
cc = [1, -2*real(pc), abs(pc)^2];  co = [1, -2*real(po), abs(po)^2];
K     = [0 1] / Wc * (G^2 + cc(2)*G + cc(3)*I2);
Ke    = (G^2 + co(2)*G + co(3)*I2) / Nobs * [0; 1];
Ke_db = (G^2) / Nobs * [0; 1];
Nbar  = 1 / (C / (I2 - G + H*K) * H);
fprintf('K     = %s\nKe    = %s\nKe_db = %s\nNbar  = %.6f\n', mat2str(K,6), mat2str(Ke',6), mat2str(Ke_db',6), Nbar);
if exist('acker','file') == 2
    Kc = acker(G,H,[pc conj(pc)]);  Kec = acker(G',C',[po conj(po)])';
    fprintf('Chequeo con acker(): |K-K_acker| = %.2e, |Ke-Ke_acker| = %.2e\n', norm(K-Kc), norm(Ke-Kec));
end
Acl = [G-H*K, H*K; zeros(2), G-Ke*C];
fprintf('Autovalores de [G-HK, HK; 0, G-KeC] (separacion): %s\n\n', mat2str(sort(eig(Acl))',4));

%% 3) Experimento 1: escalon r = 1, observador inicializado mal (xt0 = [0.01; -0.01])
nstep = 100;  xt0 = [0.01; -0.01];  sig0 = 0;
S_true = simular(G,H,C,C,K,Ke,Nbar,nstep,xt0,0,'true');
S_bes  = simular(G,H,C,C,K,Ke,Nbar,nstep,xt0,0,'obs');
S_db   = simular(G,H,C,C,K,Ke_db,Nbar,nstep,xt0,0,'obs');
fprintf('Experimento 1 (escalon r=1):\n');
casos = {'estado real', S_true; 'observador (zeta 0.7)', S_bes; 'observador deadbeat', S_db};
for i = 1:3
    S = casos{i,2};  os = 100*(max(S.y)-1);
    ts = find(abs(S.y-1) > 0.02, 1, 'last') * Ts;
    fprintf('  %-22s: sobreimpulso %5.1f %%, ts(2%%) %.2f s, |u|max %.5f, y(final) %.6f\n', ...
            casos{i,1}, os, ts, max(abs(S.u)), S.y(end));
end
fprintf('  Error de estimacion ||x-xt||: k=1..6 (zeta 0.7): %s\n', mat2str(S_bes.ee(1:6)',4));
fprintf('  Error de estimacion ||x-xt||: k=1..6 (deadbeat): %s\n\n', mat2str(S_db.ee(1:6)',4));

%% 4) Experimento 2: ruido de medicion (uniforme, sigma = 0.02) en y
sigma = 0.02;  idx = 21:nstep;
Sn_bes = simular(G,H,C,C,K,Ke,Nbar,nstep,[0;0],sigma,'obs');
Sn_db  = simular(G,H,C,C,K,Ke_db,Nbar,nstep,[0;0],sigma,'obs');
fprintf('Experimento 2 (ruido sigma = %.2f, k = 21..%d):\n', sigma, nstep);
fprintf('  zeta 0.7: RMS(y-1) = %.4f, std(u) = %.5f, RMS(error de estado) = %.4f\n', ...
        rms(Sn_bes.y(idx)-1), std(Sn_bes.u(idx)), rms(Sn_bes.ee(idx)));
fprintf('  deadbeat: RMS(y-1) = %.4f, std(u) = %.5f, RMS(error de estado) = %.4f\n\n', ...
        rms(Sn_db.y(idx)-1), std(Sn_db.u(idx)), rms(Sn_db.ee(idx)));

%% 5) Experimento 3: planta con ganancia +20 % (el diseno usa el modelo nominal)
S_g = simular(G,H,C,1.2*C,K,Ke,Nbar,nstep,[0;0],0,'obs');
fprintf('Experimento 3 (ganancia +20%%): y(final) = %.4f (error de regimen %.1f %%)\n', S_g.y(end), 100*(S_g.y(end)-1));

%% 6) Figuras
t = (0:nstep-1)'*Ts;
figure('Position',[100 100 1000 700]);
subplot(3,1,1); plot(t,S_true.y,'k',t,S_bes.y,'r--',t,S_db.y,'b:','LineWidth',1.4); grid on; yline(1,'Color',[.6 .6 .6]);
legend('estado real','observador \zeta=0.7','deadbeat','Location','southeast'); ylabel('y'); title('Escalon r = 1');
subplot(3,1,2); plot(t,S_true.u,'k',t,S_bes.u,'r--',t,S_db.u,'b:','LineWidth',1.4); grid on; ylabel('u');
subplot(3,1,3); semilogy(t,S_bes.ee+1e-16,'r',t,S_db.ee+1e-16,'b','LineWidth',1.4); grid on; ylabel('||x - xt||'); xlabel('t [s]');
ylim([1e-12 1]);
exportgraphics(gcf, fullfile(aqui,'figs','ca_escalon_matlab.png'),'Resolution',150);

figure('Position',[100 100 1000 600]);
subplot(2,1,1); plot(t,Sn_bes.y,'r',t,Sn_db.y,'b','LineWidth',1); grid on; yline(1,'k:'); ylabel('y');
legend('observador \zeta=0.7','deadbeat'); title(sprintf('Con ruido de medicion (\\sigma = %.2f)',sigma));
subplot(2,1,2); plot(t,Sn_bes.u,'r',t,Sn_db.u,'b','LineWidth',1); grid on; ylabel('u'); xlabel('t [s]');
exportgraphics(gcf, fullfile(aqui,'figs','ca_ruido_matlab.png'),'Resolution',150);

%% ---------------------- funciones locales ------------------------------
function p = dpole(zeta, ts, Ts)
sigma = 4/ts;  wd = sigma/zeta*sqrt(1-zeta^2);  p = exp((-sigma + 1i*wd)*Ts);
end

function w = ruido(n, sigma)
% uniforme de media cero y desviacion sigma, con un LCG fijo (identico en MATLAB y Julia)
s = 12345;  w = zeros(n,1);
for k = 1:n
    s = mod(48271*s, 2147483647);  w(k) = sigma*sqrt(12)*(s/2147483647 - 0.5);
end
end

function S = simular(G,H,C,Cp,K,Ke,Nbar,n,xt0,sigma,modo)
x = [0;0];  xt = xt0;  w = ruido(n,sigma);
S.y = zeros(n,1);  S.u = zeros(n,1);  S.ee = zeros(n,1);
for k = 1:n
    yk = Cp*x;  S.y(k) = yk;  ym = yk + w(k);
    if strcmp(modo,'true'), uk = -K*x + Nbar*1; else, uk = -K*xt + Nbar*1; end
    S.u(k) = uk;  S.ee(k) = norm(x - xt);
    xt = G*xt + H*uk + Ke*(ym - C*xt);
    x  = G*x + H*uk;
end
end
