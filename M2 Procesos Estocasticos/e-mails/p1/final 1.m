% ================================
% 1️⃣ loadWaveFiles.m
% ================================
function [X, Y] = loadWaveFiles(folderPath)
% ============================================================
% loadWaveFiles
% Carga todos los archivos WAV de una carpeta y extrae
% características acústicas.
%
% INPUT:
%   folderPath - ruta donde están los archivos WAV
%
% OUTPUT:
%   X - matriz de características (N x d)
%   Y - etiquetas categóricas (N x 1)
% ============================================================

files = dir(fullfile(folderPath,'*.wav'));

X = [];
Y = {};

for k = 1:length(files)
    
    filename = fullfile(folderPath, files(k).name);
    [x, fs] = audioread(filename);
    
    % Extraer características
    feature_vector = extractFeatures(x, fs);
    
    X = [X; feature_vector];
    
    % Etiqueta = primera letra del nombre
    etiqueta = files(k).name(1);
    Y{end+1} = etiqueta;
    
end

Y = categorical(Y);

end
% ================================
% 2️⃣ extractFeatures.m
% ================================
function feature_vector = extractFeatures(x, fs)
% ============================================================
% extractFeatures
% Extrae características acústicas:
%   - Energía
%   - Zero Crossing Rate
%   - Centroide espectral
%   - 13 MFCC promedio
% ============================================================

x = x(:); % asegurar vector columna

% ---- Energía ----
energia = sum(x.^2);

% ---- Zero Crossing Rate ----
zcr = sum(abs(diff(sign(x))))/(2*length(x));

% ---- FFT ----
N = length(x);
X_fft = fft(x);
magnitud = abs(X_fft(1:floor(N/2)));
f = (0:length(magnitud)-1)*(fs/N);

% ---- Centroide espectral ----
centroide = sum(f'.*magnitud)/sum(magnitud);

% ---- MFCC ----
coeffs = mfcc(x, fs);
mfcc_prom = mean(coeffs);

% ---- Vector final ----
feature_vector = [energia, zcr, centroide, mfcc_prom];

end
% ================================
% 3️⃣ normalizeFeatures.m
% ================================
function [X_norm, mu, sigma] = normalizeFeatures(X)
% ============================================================
% normalizeFeatures
% Normaliza características usando media y desviación estándar
% ============================================================

mu = mean(X);
sigma = std(X);

X_norm = (X - mu) ./ sigma;

end
% ================================
% 4️⃣ trainClassifier.m
% ================================
function model = trainClassifier(Xtrain, Ytrain, method)
% ============================================================
% trainClassifier
% Entrena clasificador LDA o SVM
%
% method: 'LDA' o 'SVM'
% ============================================================

switch method
    
    case 'LDA'
        model = fitcdiscr(Xtrain, Ytrain);
        
    case 'SVM'
        model = fitcecoc(Xtrain, Ytrain);
        
    otherwise
        error('Metodo no reconocido');
        
end

end
% ================================
% 5️⃣ evaluatePerformance.m
% ================================
function evaluatePerformance(model, Xtest, Ytest, resultsPath)
% ============================================================
% evaluatePerformance
% Calcula métricas y guarda resultados en archivo de texto
% ============================================================

Ypred = predict(model, Xtest);

confMat = confusionmat(Ytest, Ypred);
accuracy = sum(Ypred == Ytest)/length(Ytest);

fileID = fopen(fullfile(resultsPath,'performance_metrics.txt'),'w');

fprintf(fileID,'Exactitud global: %.2f%%\n\n', accuracy*100);

numClasses = size(confMat,1);

for i = 1:numClasses
    
    TP = confMat(i,i);
    FP = sum(confMat(:,i)) - TP;
    FN = sum(confMat(i,:)) - TP;
    TN = sum(confMat(:)) - TP - FP - FN;
    
    precision = TP/(TP+FP);
    recall = TP/(TP+FN);
    F1 = 2*(precision*recall)/(precision+recall);
    
    fprintf(fileID,'Clase %d\n', i);
    fprintf(fileID,'Precision: %.3f\n', precision);
    fprintf(fileID,'Recall: %.3f\n', recall);
    fprintf(fileID,'F1-score: %.3f\n\n', F1);
    
end

fclose(fileID);

confusionchart(confMat);

end
% ================================
% 6️⃣ realtimeClassification.m
% ================================
function realtimeClassification(model, mu, sigma)
% ============================================================
% realtimeClassification
% Clasificación en tiempo real usando micrófono
% ============================================================

fs = 8000;
recObj = audiorecorder(fs,16,1);

disp('Pronuncie una vocal sostenida...');
recordblocking(recObj,1);

x_new = getaudiodata(recObj);

% Ventaneo 25 ms
frame_length = round(0.025*fs);
num_frames = floor(length(x_new)/frame_length);

features_all = [];

for i = 1:num_frames
    
    frame = x_new((i-1)*frame_length+1 : i*frame_length);
    feat = extractFeatures(frame, fs);
    features_all = [features_all; feat];
    
end

features_new = mean(features_all);

% Normalizar con parámetros entrenamiento
features_new = (features_new - mu) ./ sigma;

pred = predict(model, features_new);

fprintf('Vocal detectada: %s\n', char(pred));

end
% ================================
% 7️⃣ main.m
% ================================
clear; clc; close all;

% ================================
% Configuración
% ================================

dataPath = 'data';
resultsPath = 'results';
method = 'LDA'; % 'LDA' o 'SVM'

rng(1); % reproducibilidad

% ================================
% 1. Cargar datos
% ================================

[X, Y] = loadWaveFiles(dataPath);

% ================================
% 2. Normalizar
% ================================

[X_norm, mu, sigma] = normalizeFeatures(X);

% ================================
% 3. Partición train/test
% ================================

cv = cvpartition(Y,'HoldOut',0.2);

Xtrain = X_norm(training(cv),:);
Ytrain = Y(training(cv));

Xtest = X_norm(test(cv),:);
Ytest = Y(test(cv));

% ================================
% 4. Entrenar modelo
% ================================

model = trainClassifier(Xtrain, Ytrain, method);

% ================================
% 5. Evaluar desempeño
% ================================

evaluatePerformance(model, Xtest, Ytest, resultsPath);

% ================================
% 6. Clasificación en tiempo real
% ================================

realtimeClassification(model, mu, sigma);