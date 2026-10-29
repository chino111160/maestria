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

%Lazo de simulacion
ts=0.1;                   %tiempo de simulacion
N=round(ts/T);            %numero de muestras para la simulacion
u=10*ones(1,N);           %entrada: escalon de 10 V (FALTABA definirla en los apuntes)
x=zeros(2,N+1);
x(:,1)=[0;0];
for k=1:N
    x(:,k+1)=G*x(:,k)+H*u(k);    %ecuacion de estado en tiempo discreto
end
t=(0:N)*T;                %N+1 instantes (en los apuntes: 0:T:(N+1)*T daba una muestra de mas)
y=C*x;                    %salida y = vc (FALTABA definirla en los apuntes)

subplot(2,2,1)
plot(t,y,'LineWidth',2); grid on
xlabel('Tiempo (s)'); ylabel('Voltaje (V)')

subplot(2,2,2)
plot(t,x(2,:),'LineWidth',2); grid on
xlabel('Tiempo (s)'); ylabel('Corriente (A)')

subplot(2,1,2)
plot(x(1,:),x(2,:),'->','LineWidth',2,'MarkerIndices',1:50:numel(t)); grid on
xlabel('x_1(kT)=v_c(t)'); ylabel('x_2(kT)=i(t)')
