PROYECTO: IDENTIFICACIÓN AUTOMÁTICA DE VOCALES
================================================

Este proyecto implementa un sistema de reconocimiento automático de vocales
utilizando técnicas de Procesamiento Digital de Señales y Machine Learning.

ESTRUCTURA DEL PROYECTO:
-----------------------
- main.ipynb : Notebook principal que ejecuta todo el flujo de trabajo
- modules/ : Contiene los módulos Python con la lógica del sistema
- data/ : Carpeta para almacenar los archivos de audio
- results/ : Carpeta donde se guardan los resultados y figuras

MÓDULOS:
--------
- utils.py : Configuraciones y utilidades generales
- loadWaveFiles.py : Carga y filtrado de archivos de audio
- preprocessAudio.py : Preprocesamiento y validación de audio
- featureExtraction.py : Extracción de características (MFCC, etc.)
- trainClassifier.py : Entrenamiento de clasificadores
- evaluatePerformance.py : Evaluación y métricas
- plotResults.py : Visualización de resultados

INSTRUCCIONES:
-------------
1. Colocar los archivos de audio en la carpeta 'data/'
2. Ejecutar main.ipynb paso a paso
3. Los resultados se guardarán en la carpeta 'results/'

REQUISITOS:
----------
- Python 3.7+
- numpy
- matplotlib
- librosa
- scikit-learn
- joblib

AUTOR: Efraín Alvarado