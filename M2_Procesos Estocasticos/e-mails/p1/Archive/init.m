% init.m
% Lee emails.csv y reporta el número de mensajes spam y ham en un gráfico de pastel

% Leer el archivo como tabla
emails = readtable('emails.csv');

% Asumiendo que la columna de clasificación se llama 'label' (spam/ham)
% Usar la columna 'spam' (1=spam, 0=ham)
if any(strcmpi(emails.Properties.VariableNames, 'spam'))
    spam_col = emails.spam;
else
    error('No se encontró la columna "spam" en emails.csv');
end

% Contar spam y ham
num_spam = sum(spam_col == 1);
num_ham = sum(spam_col == 0);

% Preparar datos para el gráfico
counts = [num_spam, num_ham];
labels_pie = {'Spam', 'Ham'};

% Graficar pastel
figure;
pie(counts, labels_pie);
title('Distribución de mensajes: Spam vs Ham');

% Mostrar resultados en consola
fprintf('Mensajes Spam: %d\n', num_spam);
fprintf('Mensajes Ham: %d\n', num_ham);
