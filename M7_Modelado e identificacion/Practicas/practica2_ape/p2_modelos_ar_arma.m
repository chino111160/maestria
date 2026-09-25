% Practica 2 APE - periodograma y ajuste de modelos AR/ARMA (Yule-Walker) a la respuesta del motor
% Requiere System Identification Toolbox y Signal Processing Toolbox.

archivo = 'epc_p2_sinFreno.mat';
load(archivo, 'w', 'ventana');
Ts = ventana;
y  = detrend(w(:));
N  = numel(y);

%% Periodograma
figure; periodogram(y, [], [], 1/Ts); title('Periodograma de la velocidad (sin tendencia)')

%% Seleccion del orden AR por AIC (justificar el orden en el informe)
z = iddata(y, [], Ts);
ordenes = 1:min(10, floor(N/10));
aicAR = zeros(size(ordenes));
for n = ordenes
    aicAR(n) = aic(ar(z, n, 'yw'));
end
[~, nAR] = min(aicAR);
if nAR == ordenes(end)
    warning('El minimo de AIC esta en el limite (n = %d): elegir el "codo" de la curva o justificar un orden menor.', nAR);
end
figure; plot(ordenes, aicAR, 'o-'); grid on; xlabel('orden AR'); ylabel('AIC')
title(sprintf('Seleccion de orden (minimo en n = %d)', nAR))

%% Ajuste AR(nAR) y ARMA(nAR, nc)
nc = 2;                                    % orden MA a probar; justificarlo o compararlo
r = ajustar_ar_arma(w, Ts, nAR, nc);

fprintf('\n%-10s %10s %10s\n', 'Modelo', 'FIT k=1', 'FIT k=10');
fprintf('%-10s %9.1f%% %9.1f%%\n', sprintf('AR(%d)', nAR),        r.fitAR1,   r.fitAR10);
fprintf('%-10s %9.1f%% %9.1f%%\n', sprintf('ARMA(%d,%d)', nAR, nc), r.fitARMA1, r.fitARMA10);
disp('Polos AR:');   disp(r.polosAR.');
disp('Polos ARMA:'); disp(r.polosARMA.');
pDom = max(real(r.polosAR(abs(imag(r.polosAR)) < 1e-6)));   % polo real dominante
if ~isempty(pDom) && pDom > 0 && pDom < 1
    fprintf('Polo real dominante = %.4f -> tau aprox. = %.3f s\n', pDom, -Ts/log(pDom));
end

figure; compare(r.z, r.mAR, r.mARMA, 1); title('Prediccion a 1 paso')
figure; resid(r.z, r.mARMA);
