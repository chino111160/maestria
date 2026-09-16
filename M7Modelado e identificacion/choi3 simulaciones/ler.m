% ******************* - M?nimos Cuadrados Recursivo - *********************
% ** Autor: Ismael Minchala A.                                           **
% ** Fecha: 04/10/10                                                     **
% ** Identificacion de sistemas a trav?s del algoritmo de m?nimos cua-   **
% ** drados recursivo. El usuario debe ingresar el orden de la funci?n   **
% ** de transferencia, na y el n?mero de coeficientes b, nb que el mo-   **
% ** delo ARX va a tener:                                                **
% **                                                                     **
% ** y(k) = a1*y(k-1)+a2*y(k-2)+...+an*y(k-n)+b1*u(k-1)+b2*u(k-2)+...    **
% **                                                                     **
% ** Los datos de la prueba PRBS, se leen del archivo data.txt           **
% *************************************************************************

clc; close all                                  % Limpiar pantalla
clear                                           % Limpiar variables

na = input('Ingrese el numero de coeficientes de regresion, na: ');
nb = input('Ingrese el numero de coeficientes de variable exogena, nb: ');
d = input('Ingrese el retraso del proceso, d: ');
Gamma = input('Ingrese el factor del olvido, gamma: ');

A = load('data2.txt');
[r c] = size(A);
M = A;                                          % Matriz de datos recurs.
A = A(1:10,:);                                  % Matriz de datos lotes
N = length(A(:,2));                             % Longitud de los datos(10)

% ******************** - Algoritmo LS por lotes - *************************

if na>nb+d
    nm = na;
else
    nm = nb+d;
end

Psi_N = zeros(N-nm,na+nb);                      % Inicializaci?n de Psi_N
[r c] = size(A);                                % Dimensiones de la matriz

for i = 1 : na                                  % #Columnas = na + nb
    Psi_N(:,i) = A(nm-i+1:r-i,2);
end

for i = 1 : nb                                  % #Columnas = na + nb
    Psi_N(:,i+na) = A(nm-i-d+1:r-i-d,1);
end

for i = nm+1 : N
    aux(i-nm) = Gamma^(N-i);
end

W = diag(aux);                                  % Matriz de ponderaci?n
Y = A(nm+1:r,2);                                % Vector de respuesta

Qn = (Psi_N'*W*Psi_N)^(-1);
Theta = Qn*Psi_N'*W*Y;                          % Coeficientes del sistema
J = (Y-Psi_N*Theta)'*(Y-Psi_N*Theta);
% *************************************************************************

% ****************** - Algoritmo LS por recursivo - ***********************
[r c] = size(M);
Theta_k = zeros(na+nb,r);
for i = 1 : N
    Theta_k(:,i) = Theta(:,1);
end

for i = N + 1 : r
    
    for j = 1 : na                              % #Columnas = na + nb
        psi_k(1,j) = M(i-j,2);
    end

    for j = 1 : nb                             % #Columnas = na + nb
        psi_k(1,j+na) = M(i-j-d,1);
    end

    c = 1 + psi_k*(Qn/Gamma)*psi_k';            % escalar recursivo
    Sigma = 1/(Gamma*c)*Qn*psi_k';              % vector recursivo

    Theta_k(:,i) = Theta + Sigma*(M(i,2) - psi_k*Theta);
    Theta = Theta_k(:,i);
    Qn = Qn/Gamma - Sigma*psi_k*Qn/Gamma;
end

% disp(Theta,'Theta = ')
% disp(J,'J = ');
Theta
J
% *************************************************************************

% ******************** - Gr?fica de la respuesta - ************************
k = 1:r;
[r c] = size(Theta_k);
colores = ['b','r','k','m','g','c','y','b','r','k','m','g','c'];

%a=gca();a.data_bounds=[k(1) -1;k(r) 1.5];
%a.margins(4)=0.2;

% for i = 1 : r
%     plot(k,Theta_k(i,:),colores(i));
% end

plot(k, Theta_k(1,:), k, Theta_k(2,:), ...
     k, Theta_k(3,:), k, Theta_k(4,:), 'LineWidth', 1.5)
legend('a_1', 'a_2', 'b_1', 'b_2'); grid on

title('Estimacion de los par?metros del modelo ARX');
xlabel('Muestras [k]');
ylabel('Amplitud');
% *************************************************************************