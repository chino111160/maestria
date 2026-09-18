---
tipo: entidad
modulo: [M2]
tags: [reconocimiento-de-voz, lda, mfcc, clasificacion]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Proyecto: identificación automática de vocales

Proyecto aplicado principal de M2 (procesamiento digital de señales + machine learning + procesos estocásticos), en `vocalIdentification_proyecto/` (con una copia de prueba en `vocalIdentification_proyecto_prueba/` y un respaldo (ahora en `reciclaje/`) en `respaldo/`).

## Pipeline (`main.ipynb`)

1. **Carga**: 53 archivos `.wav`, etiquetados por la vocal grabada (a/e/i/o/u, tomada de la inicial del nombre de archivo) vía `librosa`.
2. **Validación**: chequeo de integridad (audio no vacío, frecuencia de muestreo válida).
3. **Preprocesamiento**: normalización de amplitud, recorte de silencio (`librosa.effects.trim`).
4. **Extracción de características**: FFT (media), **13 coeficientes MFCC** (Mel-Frequency Cepstral Coefficients), energía de la señal, centroide espectral.
5. **Normalización** (z-score) de las características.
6. **Partición** 60/20/20 (train/val/test), estratificada.
7. **Clasificador**: **LDA** (Linear Discriminant Analysis, `sklearn`).
8. **Evaluación**: accuracy, precision/recall/F1 (macro), matriz de confusión, espectrogramas.

## Resultados (dataset de 53 muestras)

| Métrica | Valor |
|---|---|
| Accuracy | 90.9% |
| Precision (macro) | 0.95 |
| Recall (macro) | 0.90 |
| F1 (macro) | 0.905 |

Desempeño por clase (extracto): **a** — precision 0.75, recall 1.00, f1 0.86 (el modelo sobre-predice "a"); **e** — precision 1.00, recall 0.50, f1 0.67 (varias "e" reales se confunden con otra clase); **i** — perfecto (1.00/1.00/1.00).

Con un dataset de solo 53 muestras (train=31), las métricas por clase son ruidosas (pocas muestras de test por vocal) — resultado esperable, no indica necesariamente un problema del método sino del tamaño muestral.

## Estructura del código

Módulos separados por responsabilidad: `loadWaveFiles.py`, `preprocessAudio.py`, `featureExtraction.py`, `trainClassifier.py`, `evaluatePerformance.py`, `plotResults.py` — diseño limpio tipo pipeline ML reutilizable.

## Conexión con el enfoque de automatización+IA

Ejemplo compacto y completo de todo el flujo clásico de reconocimiento de patrones en señales (audio → features → clasificador lineal), directamente transferible a cualquier señal de sensor en un proyecto de automatización (vibración, corriente, voz para control por comandos, etc.). El mismo patrón MFCC+LDA es una base razonable para explorar antes de pasar a modelos más complejos.

## Fuentes

- [`M2 Procesos Estocasticos/vocalIdentification_proyecto/main.ipynb`](<../../M2 Procesos Estocasticos/vocalIdentification_proyecto/main.ipynb>) (30 celdas)
- `README.TXT`, `presentacion_vocales_final.pptx`

## Ver también

[[fundamentos-de-probabilidad]], [[estadistica-descriptiva-y-momentos]]
