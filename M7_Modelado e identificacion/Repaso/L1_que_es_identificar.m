%% Leccion 1 - ¿Que es identificar un sistema? Los 4 pasos, en un ejemplo completo y pequeno
% Inventamos un "sistema desconocido" cuyos numeros SI conocemos (para poder comprobar el resultado),
% y recorremos los 4 pasos: 1) datos  2) estructura  3) estimar  4) validar.
% Sistema "real" (lo que la naturaleza hace, sin que lo sepamos):
%       y(k) = 0.8*y(k-1) + 0.5*u(k-1) + ruido      (ruido de desviacion 0.05)
% Solo MATLAB base.

clear; clc; close all
rng(1);                                   % semilla fija: los numeros aleatorios se repiten

%% PASO 1: ADQUIRIR DATOS (experimento: aplicamos una entrada y medimos la salida)
a_real = 0.8;  b_real = 0.5;  sigma = 0.05;
N = 200;
u = sign(randn(N,1));                     % entrada: +1 / -1 al azar (excita bien al sistema)
y = zeros(N,1);
for k = 2:N
    y(k) = a_real*y(k-1) + b_real*u(k-1) + sigma*randn;
end
Ne = 150;                                 % los primeros 150 datos "para estimar", los ultimos 50 "para validar"
fprintf('PASO 1: %d datos (u e y). Estimacion: 1..%d, validacion: %d..%d\n\n', N, Ne, Ne+1, N);

%% PASO 2: ELEGIR LA ESTRUCTURA DEL MODELO (dos candidatos)
%  Modelo A (sin memoria):   y(k) = b*u(k)                      -> 1 parametro
%  Modelo B (con memoria):   y(k) = a*y(k-1) + b*u(k-1)         -> 2 parametros
fprintf('PASO 2: candidatos: A (sin memoria, 1 parametro) y B (con memoria, 2 parametros)\n\n');

%% PASO 3: ESTIMAR LOS PARAMETROS (minimos cuadrados con los datos de estimacion)
ke = (2:Ne)';
PhiA = u(ke);                             % A: una columna
PhiB = [y(ke-1), u(ke-1)];                % B: dos columnas  [y(k-1)  u(k-1)]
thA = PhiA \ y(ke);
thB = PhiB \ y(ke);
fprintf('PASO 3: parametros estimados\n');
fprintf('   Modelo A: b = %.3f\n', thA);
fprintf('   Modelo B: a = %.3f  b = %.3f      (valores reales: a = %.1f, b = %.1f)\n\n', thB(1), thB(2), a_real, b_real);

%% PASO 4: VALIDAR (con datos que NO se usaron para estimar)
kv = (Ne+1:N)';
fit = @(yy, yh) 100*(1 - norm(yy - yh)/norm(yy - mean(yy)));
ypA = u(kv) * thA;                                        % A: prediccion
ypB = [y(kv-1), u(kv-1)] * thB;                           % B: prediccion a un paso
ysB = zeros(numel(kv),1);  yprev = y(Ne);                 % B: simulacion libre (usa sus propios resultados)
for i = 1:numel(kv)
    ysB(i) = thB(1)*yprev + thB(2)*u(kv(i)-1);  yprev = ysB(i);
end
res = y(kv) - ypB;
fprintf('PASO 4: validacion (FIT, 100 %% = perfecto)\n');
fprintf('   Modelo A (sin memoria):  FIT = %6.1f %%\n', fit(y(kv), ypA));
fprintf('   Modelo B, prediccion 1 paso: FIT = %5.1f %%    simulacion libre: FIT = %5.1f %%\n', fit(y(kv), ypB), fit(y(kv), ysB));
fprintf('   Desviacion de los residuos del modelo B = %.3f   (el ruido real era %.3f)\n', std(res), sigma);

%% Figura
figure('Position', [100 100 950 650]);
subplot(3,1,1); stairs(u(1:60), 'k'); grid on; ylabel('entrada u'); title('Paso 1: datos (primeros 60)');
subplot(3,1,2); plot(1:60, y(1:60), 'b'); grid on; ylabel('salida y');
subplot(3,1,3); plot(kv, y(kv), 'k', kv, ypA, 'r:', kv, ypB, 'b--', kv, ysB, 'g', 'LineWidth', 1.3); grid on
legend('medido', 'A: sin memoria', 'B: pred. 1 paso', 'B: simulacion libre', 'Location', 'best');
title('Paso 4: validacion (datos nuevos)'); xlabel('k');
