%% Detector de Correo No Deseado (Spam)
% Universidad de Cuenca
% Maestría en Representación Digital de Señales y Comunicaciones
% Módulo 2: Procesos Estocásticos

clear; close all; clc;

%% 1. Cargar y explorar datos
% Leer el archivo CSV
data = readtable('emails.csv');
fprintf('Columnas: %s, %s\n', data.Properties.VariableNames{:});
fprintf('Total de correos: %d\n', height(data));

% Renombrar columnas para mejor comprensión
data.Properties.VariableNames{'text'} = 'message';
data.Properties.VariableNames{'spam'} = 'label';

% Mostrar las primeras filas
disp(head(data, 5));

%% 2. Visualizar distribución de clases
figure;
class_counts = histcounts(data.label, [-0.5 0.5 1.5]);
bar(categorical({'Ham (0)', 'Spam (1)'}), class_counts);
title('Distribución de mensajes: Spam vs Ham');
ylabel('Cantidad');

%% 3. Dividir datos en entrenamiento y validación
rng(42); % Para reproducibilidad
cv = cvpartition(height(data), 'HoldOut', 0.3);
idxTrain = training(cv);
idxVal = test(cv);

X_train = data.message(idxTrain);
y_train = data.label(idxTrain);
X_val = data.message(idxVal);
y_val = data.label(idxVal);

fprintf('Datos de entrenamiento: %d\n', length(X_train));
fprintf('Datos de validación: %d\n', length(X_val));

%% 4. Preprocesamiento de texto y vectorización TF-IDF
% Crear un vectorizador TF-IDF
% Nota: MATLAB requiere Text Analytics Toolbox

% Preparar documentos de entrenamiento
documentsTrain = preprocessText(X_train);
documentsVal = preprocessText(X_val);

% Crear bolsa de palabras
bag = bagOfWords(documentsTrain);
bag = removeInfrequentWords(bag, 2); % Eliminar palabras poco frecuentes

% Aplicar TF-IDF
tfidfTrain = tfidf(bag, documentsTrain);
tfidfVal = tfidf(bag, documentsVal);

% Convertir a matriz completa para Naive Bayes
X_train_tfidf = full(tfidfTrain);
X_val_tfidf = full(tfidfVal);

%% 5. Entrenar modelo Naive Bayes
% Para datos TF-IDF, usamos distribución normal
model = fitcnb(X_train_tfidf, y_train, 'DistributionNames', 'normal');

%% 6. Realizar predicciones y evaluar
y_pred = predict(model, X_val_tfidf);

% Matriz de confusión
figure;
cm = confusionchart(y_val, y_pred);
cm.Title = 'Matriz de Confusión';
cm.RowSummary = 'row-normalized';
cm.ColumnSummary = 'column-normalized';

% Reporte de clasificación
fprintf('\n=== Reporte de Clasificación ===\n');
fprintf('Accuracy: %.2f%%\n', sum(y_pred == y_val)/length(y_val)*100);

% Calcular métricas por clase
[precision, recall, f1] = computeMetrics(y_val, y_pred);
fprintf('\nClase 0 (Ham): Precision=%.2f, Recall=%.2f, F1=%.2f\n', ...
    precision(1), recall(1), f1(1));
fprintf('Clase 1 (Spam): Precision=%.2f, Recall=%.2f, F1=%.2f\n', ...
    precision(2), recall(2), f1(2));

%% 7. Curva ROC
[~, scores] = predict(model, X_val_tfidf);
% Scores para clase positiva (spam)
positiveClass = find(model.ClassNames == 1);
scores_spam = scores(:, positiveClass);

[X_roc, Y_roc, ~, AUC] = perfcurve(y_val, scores_spam, 1);

figure;
plot(X_roc, Y_roc, 'b-', 'LineWidth', 2);
hold on;
plot([0 1], [0 1], 'k--');
xlabel('False Positive Rate');
ylabel('True Positive Rate');
title(sprintf('Curva ROC (AUC = %.2f)', AUC));
legend(sprintf('AUC = %.2f', AUC), 'Random Classifier', ...
    'Location', 'southeast');
grid on;

%% Funciones auxiliares

function docs = preprocessText(textData)
    % Preprocesamiento de texto
    % Convertir a string
    if iscell(textData)
        textData = string(textData);
    end
    
    % Crear arreglo de documentos
    docs = tokenizedDocument(textData);
    
    % Limpiar texto
    docs = lower(docs); % Minúsculas
    docs = removeWords(docs, stopWords); % Eliminar stop words
    docs = erasePunctuation(docs); % Eliminar puntuación
    docs = removeShortWords(docs, 2); % Eliminar palabras cortas
    docs = removeLongWords(docs, 20); % Eliminar palabras muy largas
    docs = removeNumbers(docs); % Eliminar números
    docs = normalizeWords(docs, 'Style', 'lemma'); % Lematización
end

function [precision, recall, f1] = computeMetrics(y_true, y_pred)
    % Calcular métricas de clasificación
    cm = confusionmat(y_true, y_pred);
    
    nClasses = size(cm, 1);
    precision = zeros(nClasses, 1);
    recall = zeros(nClasses, 1);
    f1 = zeros(nClasses, 1);
    
    for i = 1:nClasses
        tp = cm(i,i);
        fp = sum(cm(:,i)) - tp;
        fn = sum(cm(i,:)) - tp;
        
        precision(i) = tp / (tp + fp);
        recall(i) = tp / (tp + fn);
        f1(i) = 2 * (precision(i) * recall(i)) / (precision(i) + recall(i));
    end
    
    % Manejar división por cero
    precision(isnan(precision)) = 0;
    recall(isnan(recall)) = 0;
    f1(isnan(f1)) = 0;
end