%% Detector de Correo No Deseado (Spam) - VERSIÓN FINAL CORREGIDA
% Sin necesidad de Text Analytics Toolbox
% Maneja correctamente el error de varianza cero
% Universidad de Cuenca

clear; close all; clc;

%% 1. Cargar y explorar datos
fprintf('=== DETECTOR DE SPAM ===\n\n');

% Verificar si el archivo existe
if ~isfile('emails.csv')
    error('No se encuentra el archivo emails.csv en: %s', pwd);
end

% Leer el archivo CSV
data = readtable('emails.csv');
data.Properties.VariableNames = {'message', 'label'};
fprintf('Total de correos cargados: %d\n', height(data));
fprintf('  - Ham (0): %d\n', sum(data.label == 0));
fprintf('  - Spam (1): %d\n', sum(data.label == 1));

%% 2. Visualizar distribución
figure(1);
subplot(2,2,1);
class_counts = [sum(data.label==0), sum(data.label==1)];
bar(class_counts);
set(gca, 'XTickLabel', {'Ham (0)', 'Spam (1)'});
title('Distribución de clases');
ylabel('Cantidad');
grid on;

%% 3. Dividir datos
rng(42);
n = height(data);
idx = randperm(n);
train_size = round(n * 0.7);

X_train_raw = data.message(idx(1:train_size));
y_train = data.label(idx(1:train_size));
X_val_raw = data.message(idx(train_size+1:end));
y_val = data.label(idx(train_size+1:end));

fprintf('\nDivisión de datos:\n');
fprintf('  - Entrenamiento: %d correos\n', length(X_train_raw));
fprintf('  - Validación: %d correos\n', length(X_val_raw));

%% 4. Preprocesamiento y vectorización
fprintf('\nPreprocesando textos...\n');

% Preprocesar entrenamiento
X_train = cell(length(X_train_raw), 1);
for i = 1:length(X_train_raw)
    X_train{i} = preprocessTextSimple(char(X_train_raw(i)));
    if mod(i, 500) == 0
        fprintf('  Procesado %d/%d\n', i, length(X_train_raw));
    end
end

% Preprocesar validación
X_val = cell(length(X_val_raw), 1);
for i = 1:length(X_val_raw)
    X_val{i} = preprocessTextSimple(char(X_val_raw(i)));
end

%% 5. Crear vocabulario (top 500 palabras)
fprintf('\nCreando vocabulario...\n');

% Contar frecuencias de palabras
word_count = containers.Map();
for i = 1:length(X_train)
    words = strsplit(X_train{i});
    for j = 1:length(words)
        word = words{j};
        if isempty(word)
            continue;
        end
        if isKey(word_count, word)
            word_count(word) = word_count(word) + 1;
        else
            word_count(word) = 1;
        end
    end
end

% Seleccionar top 500 palabras más frecuentes
freq = [];
words_list = {};
keys_cell = keys(word_count);
vals = cell2mat(values(word_count));

% Ordenar por frecuencia
[~, idx_sort] = sort(vals, 'descend');
top_n = min(500, length(idx_sort));
vocab = keys_cell(idx_sort(1:top_n));
fprintf('  Vocabulario: %d palabras\n', length(vocab));

%% 6. Crear matriz de características (SOLO CARACTERÍSTICAS RELEVANTES)
fprintf('\nCreando matriz de características...\n');

% Matriz de entrenamiento
X_train_matrix = zeros(length(X_train), length(vocab));
for i = 1:length(X_train)
    words = strsplit(X_train{i});
    for j = 1:length(vocab)
        X_train_matrix(i,j) = sum(strcmp(words, vocab{j}));
    end
    if mod(i, 500) == 0
        fprintf('  Matriz entrenamiento: %d/%d\n', i, length(X_train));
    end
end

% Matriz de validación
X_val_matrix = zeros(length(X_val), length(vocab));
for i = 1:length(X_val)
    words = strsplit(X_val{i});
    for j = 1:length(vocab)
        X_val_matrix(i,j) = sum(strcmp(words, vocab{j}));
    end
end

%% 7. ELIMINAR CARACTERÍSTICAS CON VARIANZA CERO (SOLUCIÓN DEL ERROR)
fprintf('\nEliminando características con varianza cero...\n');

% Calcular varianza por columna
var_cols = var(X_train_matrix, 0, 1);
cols_valid = var_cols > 0.001; % Mantener solo columnas con varianza significativa

% Filtrar matrices
X_train_filtered = X_train_matrix(:, cols_valid);
X_val_filtered = X_val_matrix(:, cols_valid);
vocab_filtered = vocab(cols_valid);

fprintf('  Características originales: %d\n', size(X_train_matrix, 2));
fprintf('  Características después de filtrar: %d\n', size(X_train_filtered, 2));

% Si no quedan características, tomar las 100 más frecuentes
if size(X_train_filtered, 2) == 0
    fprintf('  ADVERTENCIA: Sin características válidas. Usando top 100.\n');
    top_100 = min(100, length(vocab));
    X_train_filtered = X_train_matrix(:, 1:top_100);
    X_val_filtered = X_val_matrix(:, 1:top_100);
    vocab_filtered = vocab(1:top_100);
end

%% 8. Normalizar características
X_train_norm = normalize(X_train_filtered, 'range');
X_val_norm = normalize(X_val_filtered, 'range');

%% 9. Entrenar modelo Naive Bayes (CORREGIDO)
fprintf('\nEntrenando modelo Naive Bayes...\n');

try
    % Usar distribución kernel en lugar de normal
    model = fitcnb(X_train_norm, y_train, ...
        'DistributionNames', 'kernel', ...
        'ClassNames', [0; 1]);
    fprintf('  Modelo entrenado con distribución kernel\n');
catch
    % Si falla, usar versión simplificada
    fprintf('  Usando versión simplificada...\n');
    
    % Reducir aún más dimensiones
    X_train_reduced = X_train_norm(:, 1:min(50, size(X_train_norm,2)));
    X_val_reduced = X_val_norm(:, 1:min(50, size(X_val_norm,2)));
    
    model = fitcnb(X_train_reduced, y_train, ...
        'DistributionNames', 'kernel', ...
        'ClassNames', [0; 1]);
end

%% 10. Evaluar modelo
fprintf('\nEvaluando modelo...\n');
y_pred = predict(model, X_val_norm(:, 1:size(model.X,2)));

% Métricas
accuracy = sum(y_pred == y_val) / length(y_val);
fprintf('\n=== RESULTADOS ===\n');
fprintf('Accuracy: %.2f%%\n', accuracy * 100);

% Matriz de confusión
figure(1);
subplot(2,2,2);
cm = confusionmat(y_val, y_pred);
labels = {'Ham (0)', 'Spam (1)'};
confusionchart(cm, labels);
title(sprintf('Matriz de Confusión (Acc: %.1f%%)', accuracy*100));

% Precisión, recall y F1 por clase
tp_ham = cm(1,1); fp_ham = cm(2,1); fn_ham = cm(1,2);
tp_spam = cm(2,2); fp_spam = cm(1,2); fn_spam = cm(2,1);

precision_ham = tp_ham / (tp_ham + fp_ham);
recall_ham = tp_ham / (tp_ham + fn_ham);
f1_ham = 2 * (precision_ham * recall_ham) / (precision_ham + recall_ham);

precision_spam = tp_spam / (tp_spam + fp_spam);
recall_spam = tp_spam / (tp_spam + fn_spam);
f1_spam = 2 * (precision_spam * recall_spam) / (precision_spam + recall_spam);

fprintf('\nMétricas por clase:\n');
fprintf('  Ham (0): Precision=%.2f, Recall=%.2f, F1=%.2f\n', ...
    precision_ham, recall_ham, f1_ham);
fprintf('  Spam (1): Precision=%.2f, Recall=%.2f, F1=%.2f\n', ...
    precision_spam, recall_spam, f1_spam);

% Curva ROC
[~, scores] = predict(model, X_val_norm(:, 1:size(model.X,2)));
scores_spam = scores(:,2);

[X_roc, Y_roc, ~, AUC] = perfcurve(y_val, scores_spam, 1);

figure(1);
subplot(2,2,3);
plot(X_roc, Y_roc, 'b-', 'LineWidth', 2);
hold on;
plot([0 1], [0 1], 'k--');
xlabel('False Positive Rate');
ylabel('True Positive Rate');
title(sprintf('Curva ROC (AUC = %.3f)', AUC));
legend(sprintf('AUC = %.3f', AUC), 'Random', 'Location', 'southeast');
grid on;

% Mostrar palabras más importantes
figure(1);
subplot(2,2,4);
% Calcular importancia por frecuencia
word_importance = sum(X_train_filtered, 1)';
[~, idx_imp] = sort(word_importance, 'descend');
top_words = vocab_filtered(idx_imp(1:min(10, length(idx_imp))));
top_scores = word_importance(idx_imp(1:min(10, length(idx_imp))));
barh(top_scores(end:-1:1));
set(gca, 'YTickLabel', top_words(end:-1:1));
title('Palabras más frecuentes');
xlabel('Frecuencia');

fprintf('\n¡Proceso completado exitosamente!\n');

%% Función de preprocesamiento SIMPLE y ROBUSTA
function clean_text = preprocessTextSimple(text)
    % Convertir a minúsculas
    text = lower(text);
    
    % Eliminar todo excepto letras y espacios
    text = regexprep(text, '[^a-z\s]', ' ');
    
    % Eliminar espacios múltiples
    text = regexprep(text, '\s+', ' ');
    
    % Stop words básicas
    stop_words = {'a','an','and','are','as','at','be','but','by','for',...
                  'if','in','into','is','it','no','not','of','on','or',...
                  'such','that','the','their','then','there','these',...
                  'they','this','to','was','will','with','i','you','he',...
                  'she','we','me','him','her','us','them','my','your',...
                  'his','from','have','has','had','can','could','would',...
                  'should','may','might','must','shall','am','are','were',...
                  'been','being','do','does','did','doing','the','and',...
                  'but','or','yet','so','for','nor','on','at','in',...
                  'by','with','without','via'};
    
    % Dividir en palabras
    words = strsplit(strtrim(text));
    
    % Filtrar stop words y palabras muy cortas
    keep = true(size(words));
    for i = 1:length(words)
        if isempty(words{i}) || length(words{i}) < 3
            keep(i) = false;
        elseif any(strcmp(words{i}, stop_words))
            keep(i) = false;
        end
    end
    
    words = words(keep);
    clean_text = strjoin(words, ' ');
end