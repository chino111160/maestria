clc; clear; close all
ts=0.3;  %solucion de tiempo (0.3 s para alcanzar a ver el cambio de t=0.1 s)
c=[1 0];  %y = vc
x0=[0;0];
[t,x]=ode45(@ec_rlc,[0 ts],x0);
y=x*c';   %x es N x 2 (una fila por instante), por eso se traspone c

subplot(2,2,1)
plot(t,y,'LineWidth',2);grid on
xlabel('Tiempo(s)');ylabel('Voltaje(V)')

subplot(2,2,2)
plot(t,x(:,2),'r','LineWidth',2);grid on
xlabel('Tiempo(s)');ylabel('Corriente(A)')

subplot(2,1,2)
plot(x(:,1),x(:,2),'m','LineWidth',1.0);grid on
xlabel('x_1(t)=v_c(t)');ylabel('x_2(t)=i(t)')

function dx=ec_rlc(t,x)
L=0.1;Cap=220e-6;
if t>0.1
    u=5;R=5;      %despues del cambio
else
    u=10;R=20;    %antes del cambio
end

A=[0 1/Cap;-1/L -R/L];B=[0;1/L];
dx=A*x+B*u; %ecuacion de estado
end
