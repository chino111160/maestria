clc; clear; close all
R=20; L=0.1; Cap=220e-6;
A=[0 1/Cap; -1/L -R/L];   %matriz de estado continuo
B=[0; 1/L];               %matriz de entrada continua
C=[1 0];                  %matriz de salida
D=0;
sys_c=ss(A,B,C,D);        %definicion del sistema en tiempo continuo

T=1e-4;                   %tiempo de muestreo
sys_d=c2d(sys_c,T);       %sistema en tiempo discreto (retenedor de orden cero)
G=sys_d.A;                %matriz de estado discreto
H=sys_d.B;                %matriz de entrada discreta

%% Punto final deseado del plano de fase
xf = 8;  if_ = 0.1;       %queremos terminar en (x1, x2) = (8 V, 0.1 A)

%% Paso 1: respuesta a un escalon UNITARIO (u = 1 V) para encontrar cuando y con que u se llega ahi
%  El sistema es lineal y parte del reposo: con una entrada u, TODA la trayectoria se multiplica por u.
%  Entonces el punto (x1,x2) = (8, 0.1) se alcanza cuando se cumplen DOS condiciones:
%     a) x2/x1 = 0.1/8   (esto fija el INSTANTE k* y no depende de u)
%     b) u = 8 / x1_unitario(k*)   (esto fija el VALOR de u)
Nb = round(0.1/T);
xu = zeros(2,Nb+1);
for k=1:Nb, xu(:,k+1) = G*xu(:,k) + H*1; end
razon = xu(2,2:end)./xu(1,2:end);          %x2/x1 para k = 1..Nb (desde la 2da muestra)
ks = find(razon <= if_/xf, 1) + 1;         %primera muestra donde x2/x1 baja a 0.1/8 (indice de columna)
%  El cruce cae ENTRE dos muestras, asi que se afina el instante con la solucion exacta (continua)
xun  = @(tt) A\(expm(A*tt)-eye(2))*B;      %respuesta exacta al escalon unitario
rz   = @(tt) (xun(tt)'*[0;1])/(xun(tt)'*[1;0]) - if_/xf;
tstar = fzero(rz, [(ks-2)*T, (ks-1)*T]);   %instante exacto en que x2/x1 = 0.1/8
u0 = xf / (xun(tstar)'*[1;0]);             %valor de la entrada que hace x1 = 8 en ese instante
kf = floor(tstar/T);                       %muestras completas antes de t*
tau = tstar - kf*T;                        %ultimo paso parcial (tau < T)

%% Lazo de simulacion
ts=0.1;                   %tiempo de simulacion
N=round(ts/T);            %numero de muestras para la simulacion
u=u0*ones(1,N);           %entrada: escalon de u0 voltios (u0 calculado arriba)
x=zeros(2,N+1);
x(:,1)=[0;0];
for k=1:N
    x(:,k+1)=G*x(:,k)+H*u(k);    %ecuacion de estado en tiempo discreto
end
t=(0:N)*T;                %N+1 instantes
y=C*x;                    %salida y = vc

%ultimo paso parcial para llegar exactamente a t*
sys_p=c2d(sys_c,tau);
xend = sys_p.A*x(:,kf+1) + sys_p.B*u0;
xray = [x(:,1:kf+1) xend];                 %trayectoria del grafico de abajo: 0 ... t*

fprintf('Para terminar en (%g, %g):\n', xf, if_);
fprintf('   entrada u = %.3f V  (escalon)\n', u0);
fprintf('   instante final t* = %.5f s  (= %d muestras de T = %g s + un paso parcial de %.2e s)\n', tstar, kf, T, tau);
fprintf('   punto alcanzado: (%.4f V, %.4f A)\n', xend(1), xend(2));

subplot(2,2,1)
plot(t,y,'LineWidth',2); grid on
xlabel('Tiempo (s)'); ylabel('Voltaje (V)')

subplot(2,2,2)
plot(t,x(2,:),'LineWidth',2); grid on
xlabel('Tiempo (s)'); ylabel('Corriente (A)')

subplot(2,1,2)                          %grafico de abajo: solo hasta k*
plot(xray(1,:),xray(2,:),'->','LineWidth',2,'MarkerIndices',1:20:size(xray,2)); grid on
hold on
plot(xend(1),xend(2),'ro','MarkerFaceColor','r','MarkerSize',8)
text(xend(1)+0.15,xend(2),sprintf('(%.0f, %.1f)',xend(1),xend(2)),'Color','r','FontWeight','bold')
xlabel('x_1(kT)=v_c(t)'); ylabel('x_2(kT)=i(t)')
