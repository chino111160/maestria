%% RLC serie con falla dR(t) y SENAL DE CONTROL u (realimentacion de estados)
%  Hasta ahora u era una entrada fija (escalon/cuadrada). Aqui u es la salida de un CONTROLADOR:
%        u(k) = Nbar*ref(k) - K*x(k)          (saturada a +-umax, como un actuador real)
%  K se calcula por asignacion de polos con el circuito SANO (acker, como en el curso) y Nbar da
%  ganancia 1 en continua (vc sigue a ref). La falla dR cambia la planta, pero el controlador sigue igual.
%
%  Tres cosas para ver:
%   1) como REACCIONA u ante la falla (el control intenta compensarla),
%   2) cuanto de la falla queda oculta por el control (el voltaje se parece mas al sano),
%   3) deteccion con un modelo SANO alimentado con la MISMA u aplicada a la planta:
%        r(k) = y_medida(k) - y_modelo(k)     (el residuo sigue siendo sensible a la falla)

clc; clear; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
R=20; L=0.1; Cap=220e-6;
A=[0 1/Cap; -1/L -R/L];   B=[0; 1/L];   C=[1 0];   D=0;

%% Falla
dR   = -15;               %ohm (pruebe -15, 15, 30)
tfal = 0.01;              %s: instante en que aparece la falla
Af   = A + [0 0; 0 -dR/L];

%% Discretizacion
T=1e-4;
sys_d  = c2d(ss(A ,B,C,D),T);   G  = sys_d.A;   H  = sys_d.B;     %sano
sys_df = c2d(ss(Af,B,C,D),T);   Gf = sys_df.A;  Hf = sys_df.B;    %con falla

%% Controlador por asignacion de polos (con el modelo sano)
polos_c = [-200+200j, -200-200j];             %polos deseados en lazo cerrado (mas rapidos que -100+-188j)
K    = acker(G, H, exp(polos_c*T));           %ganancia de realimentacion de estados (discreta)
Nbar = 1/(C*((eye(2) - G + H*K)\H));          %pre-ganancia: ganancia estatica 1 de ref a vc
umax = 25;                                    %V: saturacion del actuador

%% Simulacion
ts=0.3;  N=round(ts/T);  t=(0:N)*T;
ref = 10*(t(1:N) < 0.15);                     %referencia: 10 V hasta 0.15 s y luego 0 V
kf  = round(tfal/T);
xs = zeros(2,N+1);  xf = zeros(2,N+1);  xm = zeros(2,N+1);   %sano, con falla, modelo sano (con u aplicada)
us = zeros(1,N);    uf = zeros(1,N);
for k=1:N
    us(k) = min(max(Nbar*ref(k) - K*xs(:,k), -umax), umax);   %control del sistema sano
    uf(k) = min(max(Nbar*ref(k) - K*xf(:,k), -umax), umax);   %control del sistema con falla (mide x de la planta con falla)
    xs(:,k+1) = G*xs(:,k) + H*us(k);
    if k <= kf, xf(:,k+1) = G *xf(:,k) + H *uf(k);
    else,       xf(:,k+1) = Gf*xf(:,k) + Hf*uf(k); end
    xm(:,k+1) = G*xm(:,k) + H*uf(k);                          %modelo SANO alimentado con la u realmente aplicada
end
ys = C*xs;  yf = C*xf;  ym = C*xm;
r_v = yf - ym;                                %residuo con el modelo alimentado con u
r_i = xf(2,:) - xm(2,:);
dif_cl = yf - ys;                             %diferencia directa sano vs falla (lazo cerrado)

%% Resultados
umbral = 0.05;
kdet = find(abs(r_v) > umbral & (1:N+1) > kf, 1);
fprintf('Falla dR = %+g ohm (R: %g -> %g) en t = %.2f s\n', dR, R, R+dR, tfal);
fprintf('K = %s   Nbar = %.4f\n', mat2str(K,5), Nbar);
fprintf('polos lazo cerrado sano  = %s\n', mat2str(eig(G-H*K).',4));
fprintf('polos lazo cerrado falla = %s\n', mat2str(eig(Gf-Hf*K).',4));
fprintf('|u| maximo:  sano %.2f V,  con falla %.2f V   (saturacion %.0f V)\n', max(abs(us)), max(abs(uf)), umax);
fprintf('sobreimpulso de vc (primer escalon):  sano %.1f %%,  con falla %.1f %%\n', 100*(max(ys(1:round(0.15/T)))/10-1), 100*(max(yf(1:round(0.15/T)))/10-1));
fprintf('max |yfalla - ysano| en lazo cerrado = %.3f V\n', max(abs(dif_cl)));
if isempty(kdet), fprintf('falla no detectada (umbral %.2f V)\n', umbral);
else, fprintf('residuo con u: detectada en t = %.4f s (%.4f s despues de aparecer), residuo max = %.3f V\n', t(kdet), t(kdet)-tfal, max(abs(r_v))); end

%% Graficas
figure('Position',[40 30 1100 820]);
subplot(2,2,1)
plot(t,ys,'b','LineWidth',2); hold on; plot(t,yf,'r--','LineWidth',2); plot(t(1:N),ref,'k:','LineWidth',1.2); grid on
xline(tfal,':k'); legend('sano','con falla','referencia','Location','east');
xlabel('Tiempo (s)'); ylabel('Voltaje (V)'); title('v_c(t) en lazo cerrado')

subplot(2,2,2)
plot(t(1:N),us,'b','LineWidth',2); hold on; plot(t(1:N),uf,'r--','LineWidth',2); grid on
yline(umax,'k:'); yline(-umax,'k:'); xline(tfal,':k');
legend('u sano','u con falla','saturacion','Location','northeast');
xlabel('Tiempo (s)'); ylabel('u (V)'); title('Senal de control u(k) = N_{bar} ref - K x(k)')

subplot(2,2,3)
plot(t,r_v,'m','LineWidth',1.8); hold on; grid on; yline(umbral,'k--'); yline(-umbral,'k--'); xline(tfal,':k');
if ~isempty(kdet), plot(t(kdet),r_v(kdet),'ko','MarkerFaceColor','y','MarkerSize',8); end
xlabel('Tiempo (s)'); ylabel('Residuo (V)'); title('Residuo r = y_{medida} - y_{modelo sano con la misma u}')

subplot(2,2,4)
plot(t,xs(2,:),'b','LineWidth',2); hold on; plot(t,xf(2,:),'r--','LineWidth',2); grid on; xline(tfal,':k');
legend('sano','con falla'); xlabel('Tiempo (s)'); ylabel('Corriente (A)'); title('i(t) en lazo cerrado')
print(gcf, fullfile(carpeta,'figs',sprintf('rlc_falla_control_dR%+g_t%g.png',dR,tfal)), '-dpng', '-r110');
