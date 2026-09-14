# init.py
# Lee emails.csv y reporta el número de mensajes spam y ham en un gráfico de pastel
import pandas as pd
import matplotlib.pyplot as plt

# Leer el archivo como DataFrame
df = pd.read_csv('emails.csv')

# Usar la columna 'spam' (1=spam, 0=ham)
if 'spam' in df.columns:
    spam_col = df['spam']
else:
    raise ValueError('No se encontró la columna "spam" en emails.csv')

# Contar spam y ham
num_spam = (spam_col == 1).sum()
num_ham = (spam_col == 0).sum()

# Preparar datos para el gráfico
counts = [num_spam, num_ham]
labels_pie = ['Spam', 'Ham']

# Graficar pastel
plt.figure()
plt.pie(counts, labels=labels_pie, autopct='%1.1f%%')
plt.title('Distribución de mensajes: Spam vs Ham')
plt.show()

# Mostrar resultados en consola
print(f'Mensajes Spam: {num_spam}')
print(f'Mensajes Ham: {num_ham}')
