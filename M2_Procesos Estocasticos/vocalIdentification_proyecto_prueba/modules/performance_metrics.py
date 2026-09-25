# ============================================================
# modules/performance_metrics.py
# Módulo para documentación y visualización de resultados
# Proyecto: Identificación de vocales en tiempo real
# ============================================================

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score, precision_score, recall_score, f1_score

class PerformanceMetrics:
    """
    Clase para generar y guardar todas las métricas del proyecto.
    
    ESTRUCTURA:
        results/figures/           # Gráficos (PNG)
        results/performance_metrics.txt  # Métricas principales
    """
    
    def __init__(self, data_path, results_dir="results"):
        self.data_path = data_path
        self.results_dir = results_dir
        self.figures_dir = f"{results_dir}/figures"
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Crear carpeta de figuras
        os.makedirs(self.figures_dir, exist_ok=True)
        
        # Variables para almacenar resultados
        self.X = None
        self.y = None
        self.signals = None
        self.labels = None
        self.sample_rates = None
        self.model = None
        self.X_test = None
        self.y_test = None
        self.y_pred = None
        self.vocals = None
        self.vocal_counts = None
        self.feature_names = None
        
        print("✅ Módulo de métricas inicializado")
        print(f"   • Figuras: {self.figures_dir}")
        print(f"   • Métricas: {self.results_dir}/performance_metrics.txt")
    
    def generate_all_results(self, X, y, signals, labels, sample_rates, 
                            model=None, X_test=None, y_test=None, y_pred=None):
        """Genera TODOS los resultados y métricas del proyecto"""
        
        # Guardar datos
        self.X = X
        self.y = y
        self.signals = signals
        self.labels = labels
        self.sample_rates = sample_rates
        self.model = model
        self.X_test = X_test
        self.y_test = y_test
        self.y_pred = y_pred
        self.vocals, self.vocal_counts = np.unique(y, return_counts=True)
        
        print("\n" + "="*60)
        print("📊 GENERANDO MÉTRICAS DEL PROYECTO")
        print("="*60)
        
        # Generar resultados
        self._generate_dataset_summary()
        self._generate_feature_statistics()
        self._generate_visualizations()
        self._generate_model_results()
        
        print("\n" + "="*60)
        print("✅ MÉTRICAS GENERADAS EXITOSAMENTE")
        print("="*60)
    
    def _generate_dataset_summary(self):
        """Genera resumen de la base de datos"""
        print("\n📁 [1/4] Generando resumen...")
        
        info_archivos = []
        archivos = [f for f in os.listdir(self.data_path) if f.endswith('.wav')]
        
        for i, (archivo, label, sr) in enumerate(zip(archivos, self.labels, self.sample_rates)):
            if i < len(self.signals):
                info_archivos.append({
                    'Archivo': archivo,
                    'Vocal': label,
                    'Frecuencia_Hz': sr,
                    'Duracion_seg': round(len(self.signals[i])/sr, 3)
                })
        
        df_info = pd.DataFrame(info_archivos)
        df_info.to_csv(f"{self.results_dir}/resumen_base_datos.csv", index=False)
        
        print(f"   ✓ {len(info_archivos)} archivos")
        print(f"   ✓ Distribución: {dict(zip(self.vocals, self.vocal_counts))}")
    
    def _generate_feature_statistics(self):
        """Calcula estadísticas de características"""
        print("\n📊 [2/4] Calculando estadísticas...")
        
        self.feature_names = [
            'FFT_Media', 'MFCC_1', 'MFCC_2', 'MFCC_3', 'MFCC_4', 'MFCC_5',
            'MFCC_6', 'MFCC_7', 'MFCC_8', 'MFCC_9', 'MFCC_10',
            'MFCC_11', 'MFCC_12', 'MFCC_13', 'Energia',
            'Centroide_Espectral', 'Ancho_Banda_Espectral', 'Pitch'
        ]
        
        df_carac = pd.DataFrame(self.X, columns=self.feature_names)
        df_carac['Vocal'] = self.y
        
        stats = df_carac.groupby('Vocal').agg(['mean', 'std', 'min', 'max'])
        stats.to_csv(f"{self.results_dir}/estadisticas_por_vocal.csv")
        
        print(f"   ✓ {len(self.feature_names)} características")
    
    def _generate_visualizations(self):
        """Genera todas las visualizaciones"""
        print("\n📈 [3/4] Generando gráficos...")
        
        df_carac = pd.DataFrame(self.X, columns=self.feature_names)
        df_carac['Vocal'] = self.y
        
        # Boxplots
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        caracteristicas = ['Energia', 'Centroide_Espectral', 'Ancho_Banda_Espectral', 
                          'Pitch', 'FFT_Media', 'MFCC_1']
        
        for i, (ax, carac) in enumerate(zip(axes.flat, caracteristicas)):
            data_to_plot = [df_carac[df_carac['Vocal'] == v][carac] for v in self.vocals]
            ax.boxplot(data_to_plot)
            ax.set_xticklabels(self.vocals)
            ax.set_title(f'Distribución de {carac}')
            ax.set_xlabel('Vocal')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f"{self.figures_dir}/boxplots.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # Matriz de correlación
        plt.figure(figsize=(12, 10))
        corr = df_carac[self.feature_names].corr()
        sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', center=0)
        plt.title('Matriz de Correlación')
        plt.tight_layout()
        plt.savefig(f"{self.figures_dir}/correlacion.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"   ✓ Gráficos en {self.figures_dir}")
    
    def _generate_model_results(self):
        """Genera resultados del modelo"""
        print("\n🤖 [4/4] Procesando modelo...")
        
        if self.model is not None and self.y_pred is not None:
            # Matriz de confusión
            cm = confusion_matrix(self.y_test, self.y_pred)
            
            plt.figure(figsize=(10, 8))
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                       xticklabels=self.vocals, yticklabels=self.vocals)
            plt.xlabel('Predicción')
            plt.ylabel('Real')
            plt.title('Matriz de Confusión')
            plt.tight_layout()
            plt.savefig(f"{self.figures_dir}/matriz_confusion.png", dpi=300, bbox_inches='tight')
            plt.close()
            
            # Métricas
            acc = accuracy_score(self.y_test, self.y_pred)
            precision = precision_score(self.y_test, self.y_pred, average='macro')
            recall = recall_score(self.y_test, self.y_pred, average='macro')
            f1 = f1_score(self.y_test, self.y_pred, average='macro')
            
            # Guardar en archivo de texto
            with open(f"{self.results_dir}/performance_metrics.txt", 'w', encoding='utf-8') as f:
                f.write("="*50 + "\n")
                f.write("MÉTRICAS DE RENDIMIENTO\n")
                f.write("="*50 + "\n\n")
                f.write(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
                f.write(f"Accuracy: {acc:.4f} ({acc*100:.2f}%)\n")
                f.write(f"Precisión (macro): {precision:.4f}\n")
                f.write(f"Recall (macro): {recall:.4f}\n")
                f.write(f"F1-Score (macro): {f1:.4f}\n\n")
                f.write("Matriz de Confusión:\n")
                f.write(f"{cm}\n")
            
            print(f"   ✓ Accuracy: {acc:.4f} ({acc*100:.2f}%)")
            
        else:
            with open(f"{self.results_dir}/performance_metrics.txt", 'w') as f:
                f.write("No hay modelo entrenado para evaluar.\n")
            print("   ⚠ Sin modelo para evaluar")
    
    def show_summary(self):
        """Muestra resumen en pantalla"""
        print("\n" + "="*60)
        print("📊 RESUMEN EJECUTIVO")
        print("="*60)
        
        print(f"\n📁 Archivos: {len(self.signals)}")
        print(f"📊 Características: {self.X.shape[1] if self.X is not None else 0}")
        
        if self.y_pred is not None:
            acc = accuracy_score(self.y_test, self.y_pred)
            print(f"🎯 Accuracy: {acc:.4f} ({acc*100:.2f}%)")
        
        print(f"\n📂 Archivos generados:")
        print(f"   • {self.figures_dir}/")
        print(f"   • {self.results_dir}/performance_metrics.txt")
        print("="*60)


# ============================================================
# FUNCIÓN PRINCIPAL
# ============================================================

def generate_all_metrics(data_path, X, y, signals, labels, sample_rates,
                        model=None, X_test=None, y_test=None, y_pred=None,
                        results_dir="results", show_summary=True):
    """Función de una sola línea para generar todas las métricas"""
    metrics = PerformanceMetrics(data_path, results_dir)
    metrics.generate_all_results(X, y, signals, labels, sample_rates,
                                model, X_test, y_test, y_pred)
    if show_summary:
        metrics.show_summary()
    return metrics