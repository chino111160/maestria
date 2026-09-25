%% Procesos Estocásticos - Tarea 1 - Solución en MATLAB
clear; clc; close all;

%% 1. Probabilidad de versión B dado fallo
fprintf('=== Problema 1 ===\n');
usuarios_A = 4000;
usuarios_B = 5000;
total_usuarios = usuarios_A + usuarios_B;
fallos_totales = 3000;
fallos_B = 1500;

% Probabilidad condicional: P(B|F) = P(F∩B)/P(F)
P_B_dado_F = fallos_B / fallos_totales;
fprintf('P(usuario versión B | tuvo fallo) = %.4f\n\n', P_B_dado_F);

%% 2. Probabilidad de A ∪ B (eventos disjuntos)
fprintf('=== Problema 2 ===\n');
P_A = 1/4;
P_B = 1/3;

% Para eventos disjuntos: P(A∪B) = P(A) + P(B)
P_A_union_B = P_A + P_B;
fprintf('P(canica roja o azul) = %.4f (≈ %.4f)\n\n', P_A_union_B, 7/12);

%% 3. Probabilidad condicional: baloncesto dado fútbol
fprintf('=== Problema 3 ===\n');
solo_futbol = 30;
solo_baloncesto = 100;
ambos = 70;
total_personas = 200;

% P(Bal|Fut) = P(Bal∩Fut)/P(Fut)
P_Bal_dado_Fut = ambos / (solo_futbol + ambos);
fprintf('P(gusta baloncesto | gusta fútbol) = %.4f\n\n', P_Bal_dado_Fut);

%% 4. Probabilidad binomial: 7 veces el número 4 en 20 lanzamientos
fprintf('=== Problema 4 ===\n');
n = 20;     % número de ensayos
k = 7;      % número de éxitos
p = 1/6;    % probabilidad de éxito

% Fórmula binomial: P(X=k) = C(n,k) * p^k * (1-p)^(n-k)
coeficiente = nchoosek(n, k);
prob_binomial = coeficiente * (p^k) * ((1-p)^(n-k));
fprintf('P(4 aparece 7 veces en 20 lanzamientos) = %.6f\n\n', prob_binomial);

%% 5. Distribución discreta: a lo sumo 3 pasajeros
fprintf('=== Problema 5 ===\n');
% Datos de la tabla
x = 0:6;  % número de pasajeros
p_x = [0.10, 0.25, 0.25, 0.15, 0.15, 0.05, 0.05];

% P(X ≤ 3) = P(0) + P(1) + P(2) + P(3)
P_hasta_3 = sum(p_x(1:4));  % índices 1 a 4 corresponden a x=0,1,2,3
fprintf('P(a lo sumo 3 pasajeros) = %.4f\n\n', P_hasta_3);

% Gráfico opcional de la distribución
figure;
bar(x, p_x);
xlabel('Número de pasajeros');
ylabel('Probabilidad');
title('Distribución del número de pasajeros en taxi');
grid on;

%% 6. Problema extra: P(S_n = 4n) y aproximación asintótica
fprintf('=== Problema 6 ===\n');

% Parámetros
n_val = 100;  % valor grande para aproximación
mu_X = 3.5;   % media de un dado justo
var_X = 35/12; % varianza de un dado justo: (6^2-1)/12

% Para S_n = 4n, necesitamos que la suma sea 4n
% Esto equivale a que la media muestral sea 4

% Aproximación usando TLC:
% S_n ~ N(n*mu_X, n*var_X)
% Queremos P(S_n = 4n) ≈ f_S_n(4n) (densidad en punto continuo)

mu_S = n_val * mu_X;
sigma_S = sqrt(n_val * var_X);
valor_deseado = 4 * n_val;

% Densidad normal en el punto 4n
densidad = normpdf(valor_deseado, mu_S, sigma_S);

fprintf('Para n = %d:\n', n_val);
fprintf('  Media de S_n: %.2f\n', mu_S);
fprintf('  Desviación estándar de S_n: %.4f\n', sigma_S);
fprintf('  Valor deseado S_n = %d\n', valor_deseado);
fprintf('  Aprox. P(S_n = 4n) ≈ densidad en punto = %.10e\n\n', densidad);

% Fórmula asintótica general
% P(S_n = 4n) ≈ 1/√(2πnσ²) * exp(-(n(4-μ))²/(2nσ²))
% Simplifica a: 1/√(2πnσ²) * exp(-n(4-μ)²/(2σ²))

sigma2 = var_X;
diferencia = 4 - mu_X;
termino_exponencial = exp(-n_val * diferencia^2 / (2 * sigma2));
termino_normalizacion = 1 / sqrt(2 * pi * n_val * sigma2);
aproximacion_asintotica = termino_normalizacion * termino_exponencial;

fprintf('Aproximación asintótica (n grande):\n');
fprintf('  P(S_n = 4n) ≈ %.10e\n\n', aproximacion_asintotica);

%% 7. Problema extra: Independencia y probabilidad condicional
fprintf('=== Problema 7 ===\n');
fprintf('a) Demostración de no independencia:\n');
fprintf('   T = tiempo primer éxito\n');
fprintf('   N(m) = número de éxitos en m ensayos\n');
fprintf('   Si T=1 ⇒ Y_1=1 ⇒ N(m)≥1\n');
fprintf('   Luego P(T=1, N(m)=0) = 0\n');
fprintf('   Pero P(T=1)=p>0 y P(N(m)=0)=(1-p)^m>0 para p<1\n');
fprintf('   Producto es positivo pero conjunta es cero ⇒ No independientes\n\n');

fprintf('b) Cálculo P(T > m | N(m) = 0):\n');
fprintf('   N(m)=0 significa Y_1=0,...,Y_m=0\n');
fprintf('   Si no hubo éxitos en primeros m ensayos,\n');
fprintf('   entonces T > m seguro\n');
fprintf('   Por lo tanto, P(T > m | N(m) = 0) = 1\n\n');

%% Resumen de resultados
fprintf('=== RESUMEN DE RESULTADOS ===\n');
fprintf('1. P(B|F) = %.4f\n', P_B_dado_F);
fprintf('2. P(A∪B) = %.4f\n', P_A_union_B);
fprintf('3. P(Bal|Fut) = %.4f\n', P_Bal_dado_Fut);
fprintf('4. P(X=7) = %.6f\n', prob_binomial);
fprintf('5. P(X≤3) = %.4f\n', P_hasta_3);
fprintf('6. Para n=%d, P(S_n=4n) ≈ %.4e\n', n_val, densidad);
fprintf('7. P(T>m|N(m)=0) = 1\n');