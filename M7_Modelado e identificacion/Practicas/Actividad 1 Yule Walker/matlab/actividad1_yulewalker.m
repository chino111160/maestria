%% Actividad no. 1 - Estimacion de parametros AR por ecuaciones de Yule-Walker
% Curso M7 - Modelado e Identificacion (Minchala), 03_parametricModeling.pdf, slide 8
% Datos: ar.txt (misma carpeta que este script)
%
% Pasos que pide la actividad:
%  1) Estimar los parametros de una estructura AR(p) por Yule-Walker
%  2) Determinar la varianza y el espectro de potencia DEL MODELO (no de los datos crudos)
%  3) Sintetizar la serie y calcular el error con (i) las mismas condiciones
%     iniciales que los datos reales, y (ii) condiciones iniciales distintas
%  4) Graficar el error y calcular: estadistica descriptiva, ACF, espectro
%  5) Repetir la sintesis para horizontes de prediccion N = 5, 10, 15

clc; clear; close all
if ~exist('figs', 'dir'), mkdir('figs'); end

%% 1. Cargar y preparar los datos
data = readmatrix('ar.txt');
z = data(1, :);
z = z(~isnan(z));          % por si el archivo trae una linea final vacia
z = z - mean(z);           % centrar (los datos ya vienen ~centrados, por seguridad)
N = length(z);
t = 0:N-1;

fprintf('Datos cargados: N = %d muestras\n', N)

%% 2. Autocorrelacion muestral (hasta pmax rezagos)
pmax = 10;
r = sampleACF(z, pmax);    % r(1)=rho_0=1, r(2)=rho_1, ..., r(pmax+1)=rho_pmax

%% 3. Seleccion del orden p via PACF (recursion de Levinson-Durbin)
% La actividad no fija p explicitamente: se elige como el ultimo rezago
% cuya PACF sale de la banda de confianza del 95% (+-1.96/sqrt(N)).
% Cambia manualmente la variable "p" mas abajo si tu profesor pidio un
% orden distinto.
pacf = levinsonDurbin(r, pmax);
ci = 1.96/sqrt(N);
sig = find(abs(pacf) > ci);
if isempty(sig)
    p_hat = 1;
else
    p_hat = max(sig);
end
fprintf('Orden AR seleccionado por PACF (IC 95%%): p = %d\n', p_hat)

figure('Name', 'PACF')
stem(1:pmax, pacf, 'LineWidth', 2); grid on; hold on
plot([1 pmax], [ci ci], 'r--', [1 pmax], [-ci -ci], 'r--')
xlabel('Rezago k'); ylabel('PACF(k)')
title('PACF (Levinson-Durbin) y banda de 95%')
exportgraphics(gcf, fullfile('figs', '01_pacf.png'))

%% 4. Ecuaciones de Yule-Walker para el orden elegido
p = p_hat;                         % <- fuerza otro valor aqui si hace falta
P = toeplitz(r(1:p));               % matriz de Toeplitz de rho_0..rho_{p-1}
phi = P \ r(2:p+1)';                 % phi = P^-1 * rho   (ecs. de Yule-Walker)

gamma0_hat = var(z, 1);                        % varianza del proceso (muestral, /N)
sigma_a2   = gamma0_hat * (1 - r(2:p+1)*phi);  % varianza del ruido blanco (innovaciones)

fprintf('\nphi estimado (precision completa):\n'); fprintf('  phi1 = %.6f, phi2 = %.6f\n', phi(1), phi(2))
fprintf('Varianza del proceso (gamma0):        %.6f\n', gamma0_hat)
fprintf('Varianza del ruido blanco (sigma_a^2): %.6f\n', sigma_a2)
raices = roots([-phi(2) -phi(1) 1]); % raices de 1 - phi1*x - phi2*x^2 = 0
fprintf('Raices caracteristicas: %.4f%+.4fi , %.4f%+.4fi  (|raiz| = %.4f)\n', ...
    real(raices(1)), imag(raices(1)), real(raices(2)), imag(raices(2)), abs(raices(1)))

%% 5. Espectro de potencia TEORICO del modelo AR(p) estimado
f = 0:0.001:0.5;
den = ones(size(f));
for k = 1:p
    den = den - phi(k) * exp(-1i*2*pi*k*f);
end
pf = sigma_a2 ./ abs(den).^2;

[pf_max, idx_max] = max(pf);
fprintf('Pico del espectro: f = %.4f, S_z(f) = %.5f\n', f(idx_max), pf_max)

figure('Name', 'Espectro teorico')
semilogy(f, pf, 'LineWidth', 2); grid on
xlabel('Frecuencia normalizada f'); ylabel('S_z(f)')
title(sprintf('Espectro de potencia teorico del AR(%d) estimado', p))
exportgraphics(gcf, fullfile('figs', '02_espectro.png'))

%% 6. Sintesis de la serie con dos condiciones iniciales distintas
rng(1)  % reproducibilidad; quita o cambia la semilla para otra corrida

% i) mismas condiciones iniciales que los datos reales
ze_same = synthesizeAR(phi, sigma_a2, N, z(1:p));
e_same  = z - ze_same;

% ii) condiciones iniciales distintas (aleatorias)
ic_rand = randn(1, p) * std(z, 1);
ze_rand = synthesizeAR(phi, sigma_a2, N, ic_rand);
e_rand  = z - ze_rand;

figure('Name', 'Series sintetizadas')
subplot(2,1,1)
plot(t, z, t, ze_same, 'LineWidth', 1.5); grid on
legend('z_t (real)', 'ze_t (sintetizada)')
title('Mismas condiciones iniciales')
subplot(2,1,2)
plot(t, z, t, ze_rand, 'LineWidth', 1.5); grid on
legend('z_t (real)', 'ze_t (sintetizada)')
title('Condiciones iniciales distintas')
exportgraphics(gcf, fullfile('figs', '03_series_sintetizadas.png'))

%% 7. Analisis del error para cada caso
analyzeError(e_same, 'mismas condiciones iniciales', pmax, fullfile('figs', '04_error_mismasCI.png'));
analyzeError(e_rand, 'condiciones iniciales distintas', pmax, fullfile('figs', '05_error_CIdistintas.png'));

%% 8. Horizontes de prediccion variables: N = 5, 10, 15
horizons = [5 10 15];
mse_h = zeros(size(horizons));

figure('Name', 'Horizontes de prediccion')
for i = 1:length(horizons)
    Nh = horizons(i);
    zeh = synthesizeAR(phi, sigma_a2, Nh, z(1:p));
    eh  = z(1:Nh) - zeh;
    mse_h(i) = mean(eh.^2);

    subplot(length(horizons), 1, i)
    plot(0:Nh-1, z(1:Nh), 'o-', 0:Nh-1, zeh, 'x-', 'LineWidth', 1.5); grid on
    title(sprintf('Horizonte N=%d  (MSE=%.4f)', Nh, mse_h(i)))
    legend('real', 'sintetizada')
end
exportgraphics(gcf, fullfile('figs', '06_horizontes.png'))

fprintf('\nMSE por horizonte de prediccion:\n')
for i = 1:length(horizons)
    fprintf('  N=%2d -> MSE = %.5f\n', horizons(i), mse_h(i))
end

%% ======================= Funciones auxiliares =======================

function r = sampleACF(z, pmax)
    % Autocorrelacion muestral, misma convencion que yuleWalker_so.m del
    % curso: todos los rezagos promedian sobre el mismo rango 1:N-pmax
    % (no 1:N-j) para que todos los rho_k se calculen con el mismo N efectivo.
    N = length(z);
    mu = mean(z);
    c = zeros(1, pmax+1);
    for j = 0:pmax
        for k = 1:N-pmax
            c(j+1) = c(j+1) + (z(k)-mu)*(z(k+j)-mu);
        end
    end
    c = c / N;
    r = c / c(1);
end

function pacf = levinsonDurbin(r, pmax)
    % Recursion de Levinson-Durbin: resuelve Yule-Walker de forma
    % incremental y de paso da la funcion de autocorrelacion parcial
    % (PACF), util para elegir el orden p del modelo.
    pacf = zeros(1, pmax);
    phi = [];
    E = r(1);
    for k = 1:pmax
        if k == 1
            kk = r(2) / E;
        else
            acc = r(k+1) - phi * fliplr(r(2:k))';
            kk = acc / E;
        end
        phi = [phi - kk*fliplr(phi), kk];
        E = E * (1 - kk^2);
        pacf(k) = kk;
    end
end

function ze = synthesizeAR(phi, sigma_a2, N, ic)
    p = length(phi);
    ze = zeros(1, N);
    ze(1:p) = ic;
    a = randn(1, N) * sqrt(sigma_a2);
    for k = p+1:N
        ze(k) = phi' * fliplr(ze(k-p:k-1))' + a(k);
    end
end

function [pxx, freqs] = periodogramManual(e)
    % Periodograma clasico (sin toolbox): S(f_k) = (1/N)|FFT(e-mean(e))|^2
    N = length(e);
    ee = e - mean(e);
    E = fft(ee);
    pxx_full = (1/N) * abs(E).^2;
    half = floor(N/2) + 1;
    pxx = pxx_full(1:half);
    freqs = (0:half-1) / N;    % frecuencia normalizada, 0..0.5
end

function analyzeError(e, ttl, pmax, figpath)
    fprintf('\n--- Error: %s ---\n', ttl)
    fprintf('media = %.5f, var = %.5f, std = %.5f\n', mean(e), var(e,1), std(e,1))
    fprintf('skewness = %.5f, kurtosis = %.5f\n', skewness(e), kurtosis(e))

    r_e = sampleACF(e, pmax);
    ci = 1.96/sqrt(length(e));
    fprintf('IC 95%% para ACF: +-%.5f\n', ci)
    fprintf('r_e (rezagos 0..%d):\n', pmax); disp(r_e)
    [pxx, freqs] = periodogramManual(e);

    figure('Name', ['Error - ' ttl])
    subplot(3,1,1)
    plot(e, 'LineWidth', 1.5); grid on
    title(['Senal de error: ' ttl])
    subplot(3,1,2)
    stem(0:pmax, r_e, 'LineWidth', 1.5); grid on; hold on
    plot([0 pmax], [ci ci], 'r--', [0 pmax], [-ci -ci], 'r--')
    title('ACF del error')
    subplot(3,1,3)
    % se excluye f=0 (componente DC, ~0 tras centrar la senal): en escala
    % log distorsiona el eje porque cae varios ordenes de magnitud
    semilogy(freqs(2:end), pxx(2:end), 'LineWidth', 1.5); grid on
    xlabel('Frecuencia normalizada f'); ylabel('S_e(f)')
    title('Periodograma del error')
    if nargin >= 4
        exportgraphics(gcf, figpath)
    end
end
