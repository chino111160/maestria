%% RLC serie con FALLA de resistencia dR(t)   (hoja 4 de tus apuntes)
%  dx/dt = A x + B u + Psi f(t)     (Psi f(t) = "matriz de falla")
%  Una resistencia R + dR(t) cambia solo el termino -R/L de la fila 2:
%      Psi f(t) = [ 0 ; -(dR(t)/L) * x2(t) ]  =  [0 ; -1/L] * ( dR(t) * i(t) )
%  Es decir  Psi = [0; -1/L]  y  f(t) = dR(t)*x2(t)  (la falla multiplica a la corriente).
%  Equivale a usar A_f = A + [0 0; 0 -dR/L], o sea R_total = R + dR.
%
%  Escenario: entrada cuadrada u = 10 V (0 -> 0.15 s), luego 0 V. La falla dR aparece en t = 0.10 s,
%  cuando el circuito ya esta en reposo (i = 0): ahi la falla NO se nota (no circula corriente por R).
%  Se hace visible cuando la entrada vuelve a mover el circuito (t = 0.15 s).
%  Se compara el sistema SANO (modelo) contra el sistema CON FALLA (planta) y se calcula el residuo.

clc; clear; close all
carpeta = fileparts(mfilename('fullpath'));
if isempty(carpeta), carpeta = pwd; end
R=20; L=0.1; Cap=220e-6;
A=[0 1/Cap; -1/L -R/L];   %matriz de estado continuo (sano)
B=[0; 1/L];               %matriz de entrada continua
C=[1 0];                  %matriz de salida (y = vc)
D=0;

%% Falla
dR   = -15;               %ohm de resistencia extra (pruebe -15, 15, 30)
tfal = 0.01;              %s: instante en que aparece la falla (0.10 = en reposo, 0.01 = en pleno transitorio)
Psi  = [0; -1/L];         %matriz de falla (afecta solo a la ecuacion de x2)
Af   = A + [0 0; 0 -dR/L];   %= A + Psi*[0 dR]  : A con R+dR

%% Discretizacion (sano y con falla)
T=1e-4;                   %tiempo de muestreo
sys_d  = c2d(ss(A ,B,C,D),T);   G  = sys_d.A;   H  = sys_d.B;     %sano
sys_df = c2d(ss(Af,B,C,D),T);   Gf = sys_df.A;  Hf = sys_df.B;    %con falla

%% Lazo de simulacion
ts=0.3;                   %tiempo de simulacion
N=round(ts/T);            %numero de muestras
t=(0:N)*T;
u = 10*(t(1:N) < 0.15);   %entrada cuadrada: 10 V hasta 0.15 s y 0 V despues
kf = round(tfal/T);       %muestra donde aparece la falla
xs = zeros(2,N+1);        %sistema sano (modelo)
xf = zeros(2,N+1);        %sistema con falla (planta real)
for k=1:N
    xs(:,k+1) = G*xs(:,k) + H*u(k);
    if k <= kf, xf(:,k+1) = G *xf(:,k) + H *u(k);    %antes de la falla
    else,       xf(:,k+1) = Gf*xf(:,k) + Hf*u(k); end %con la falla dR
end
ys = C*xs;  yf = C*xf;
res_v = yf - ys;          %residuo de voltaje  (medido - modelo sano)
res_i = xf(2,:) - xs(2,:);%residuo de corriente

%% Deteccion con umbral
umbral = 0.05;            %V
kdet = find(abs(res_v) > umbral & (1:N+1) > kf, 1);
fprintf('Falla dR = %+g ohm (R: %g -> %g) en t = %.2f s\n', dR, R, R+dR, tfal);
fprintf('polos sano: %s\n', mat2str(eig(A).',5));
fprintf('polos falla: %s\n', mat2str(eig(Af).',5));
fprintf('residuo maximo entre tfal y 0.15 s = %.3f V, %.4f A\n', max(abs(res_v(kf+1:round(0.15/T)))), max(abs(res_i(kf+1:round(0.15/T)))));
fprintf('residuo maximo despues de 0.15 s = %.3f V, %.4f A\n', max(abs(res_v(round(0.15/T):end))), max(abs(res_i(round(0.15/T):end))));
if isempty(kdet), fprintf('falla no detectada con umbral %.2f V\n', umbral);
else, fprintf('falla detectada con umbral %.2f V en t = %.4f s  (%.4f s despues de aparecer)\n', umbral, t(kdet), t(kdet)-tfal); end

%% Comprobacion: la forma Psi*f(t) dentro de ode45 da lo mismo que A_f
xo = [0;0]; to = 0; Xo = xo.'; Tt = 0;
cortes = [0 tfal 0.15 ts];
opt = odeset('RelTol',1e-9,'AbsTol',1e-12);
for s=1:3
    dRs = dR*(cortes(s) >= tfal);  us = 10*(cortes(s) < 0.15);
    [tt,xx] = ode45(@(tt,x) A*x + B*us + Psi*(dRs*x(2)), [cortes(s) cortes(s+1)], xo, opt);
    Tt = [Tt; tt(2:end)]; Xo = [Xo; xx(2:end,:)]; xo = xx(end,:).';
end
fprintf('max |discreto con falla - ode45 con Psi*f(t)| (vc) = %.2e V\n', max(abs(interp1(Tt,Xo(:,1),t.') - yf.')));

%% Graficas
figure('Position',[60 40 1000 760]);
subplot(2,2,1)
plot(t,ys,'b','LineWidth',2); hold on; plot(t,yf,'r--','LineWidth',2); grid on
xline(tfal,':k'); xline(0.15,':k');
legend('sano (modelo)','con falla','Location','east'); xlabel('Tiempo (s)'); ylabel('Voltaje (V)'); title('v_c(t)')

subplot(2,2,2)
plot(t,xs(2,:),'b','LineWidth',2); hold on; plot(t,xf(2,:),'r--','LineWidth',2); grid on
xline(tfal,':k'); xline(0.15,':k');
xlabel('Tiempo (s)'); ylabel('Corriente (A)'); title('i(t)')

subplot(2,2,3)
plot(t,res_v,'m','LineWidth',1.8); hold on; grid on; yline(umbral,'k--'); yline(-umbral,'k--');
xline(tfal,':k'); xline(0.15,':k');
if ~isempty(kdet), plot(t(kdet),res_v(kdet),'ko','MarkerFaceColor','y','MarkerSize',8); end
xlabel('Tiempo (s)'); ylabel('Residuo (V)'); title('Residuo r = y_{falla} - y_{sano}  (umbral \pm0.05 V)')

subplot(2,2,4)
plot(xs(1,:),xs(2,:),'b','LineWidth',2); hold on; plot(xf(1,:),xf(2,:),'r--','LineWidth',2); grid on
plot(xf(1,kf+1),xf(2,kf+1),'kd','MarkerFaceColor','y','MarkerSize',8)
legend('sano','con falla','instante de la falla','Location','best');
xlabel('x_1(kT)=v_c(t)'); ylabel('x_2(kT)=i(t)'); title('Plano de fase')
print(gcf, fullfile(carpeta,'figs',sprintf('rlc_falla_dR%+g_t%g.png',dR,tfal)), '-dpng', '-r110');
