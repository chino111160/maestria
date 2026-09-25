clear all;close all;clc
ts=0.5;


% Funciones de transferencia
G1p=tf([0.6806 0.4834],[ 1 -0.7859 0.3679],ts);
G2p=tf([0.2642 0.1353],[1 -0.7358 0.1353],ts);
G3p=tf([0.9986 0.83],[1 0.2222 0.6065],ts);


% vector con el codigo prbs tomado del txt
R2=[-1,-1,-1,-1,-1,1,-1,-1,-1,-1,1,1,-1,-1,-1,1,-1,1,-1,-1,1,1,1,1,-1,1,-1,-1,-1,1,1,1,-1,-1,1,-1,-1,1,-1,1,1,-1,1,1,1,-1,1,1,-1,-1,1,1,-1,1,-1,1,-1,1,1,1,1,1,1];
% se transforma en un vector de tamanio 255
R3=[ R2 R2 R2 R2 R2]; % creo un vector que contenga 63 * 5 = 315 muestras 
R3=R3(1:255); % tomo las 255 primeras muestras

% numeradores y denominadores de las funciones de transferencia
num1=G1p.num{1};
den1=G1p.den{1};
num2=G2p.num{1};
den2=G2p.den{1};
num3=G3p.num{1};
den3=G3p.den{1};

% aplico el filtro a cada funcion
filtrado1=filter(num1,den1,R3);
filtrado2=filter(num2,den2,R3);
filtrado3=filter(num3,den3,R3);
% formo un unico vector con los resultados del filtro
filtrados=[filtrado1 filtrado2 filtrado3];


% comienzan las iteraciones

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 1 Seleccion de a, gama, N 
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
Rt=[R3 R3 R3];
gama=0.8;
a=1-gama;
N=10;
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 2 Leer secuencias un y n
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
y_N=filtrados(1:N);
u_N=Rt(1:N);
y_k=filtrados;
u_k=Rt;
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 3 Obtener P_N, W_N y Theta_N
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
na=2;
nb=2;
d=0;
N2=N+1;
W_N=eye(N2-na+1); % creo Wn

[fi, co]=size(W_N);

% Lleno Wn con lo que debe tener
for i=1:fi  
    conta=i-1;
    for j=1:co
        if i==j
            W_N(i,j)=a*gama^(N2-na-conta);
        end
    end
end

% esta parte es tomada del algoritmo visto en clases
if na>nb+d
    nm = na;
else
    nm = nb+d;
end
                                            % Se crea Psi_N 
Psi_N = zeros(N-nm,na+nb);                  % Inicializacion de Psi_N
r=length(y_N);                              % Dimensiones de la matriz

for i = 1 : na                                  % #Columnas = na + nb
    Psi_N(:,i) = y_N(nm-i+1:r-i);
end

for i = 1 : nb                                  % #Columnas = na + nb
    Psi_N(:,i+na) = u_N(nm-i-d+1:r-i-d);
end
Y_N = y_N(nm+1:r)';                                % Vector de respuesta
W_N=W_N(nm+1:r,nm+1:r);
% fin del algoritmo visto en clases

% se calcula PN y Theta
P_N=(Psi_N'*W_N*Psi_N)^(-1);
Tetha_N=P_N*Psi_N'*W_N*Y_N;

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% 4 Inicio con k=N+1
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
p_k=1000*eye(4);
tetha_k=Tetha_N;
Tethas=[];
Error=0;
              %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
for k=N+1:765 % 5 Actualizo k=k+1
              %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    % 6 Formo nuevo pis_k
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    psi_a=[];
    psi_b=[];
    for i1=1:na
        psi_a(end+1)=y_k(k-i1);
    end
    for i2=1:nb
        psi_b(end+1)=u_k(k - i2 - d);
    end
    psi_k=[psi_a psi_b]'; % formo nuevo psi_k
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    % 7 calculo de c
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    c=(1/a)+psi_k'*(p_k/gama)*psi_k;
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    % 8 calculo de L(k)
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    L_k=(1/(gama*c))*p_k*psi_k;
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    % 9 calculo de tetha(k)
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    tetha_k= tetha_k+L_k*(y_k(k)-psi_k'*tetha_k); 
    Error=Error +(y_k(k)-psi_k'*tetha_k)^2; % posible error? (no funciono)
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    % 10 calculo de P(k)
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    p_k=(eye(length(L_k))-L_k*psi_k')*p_k/gama;
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    % 11 Almaceno los valores de tetha
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    Tethas=[Tethas,tetha_k];
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    % 12 Iterar desde 5
    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
 
end

%%% plot de los resultados
A1=Tethas(1,:);
A2=Tethas(2,:);
B1=Tethas(3,:);
B2=Tethas(4,:);

plot(A1,'b-.','LineWidth',1);
hold on;
plot(A2,'--','Color',[29/255, 122/255, 67/255],'LineWidth',1);
plot(B1,'r:','LineWidth',1.2);
plot(B2,'-','Color',[9/255, 184/255, 185/255],'LineWidth',1);
ylim([-1 1.5])
grid on;
legend('a1','a2','b1','b2')
xlabel('Mustras [k]')
ylabel('Amplitud')
title('Estimación de los parámetros del modelo ARX')


