import argparse
import json
import os
import pickle
import numpy as np

from sklearn.model_selection import train_test_split

from modules.loadWaveFiles import load_wav_files, validate_audio
from modules.preprocessAudio import preprocess_signal
from modules.featureExtraction import extract_features
from modules.utils import normalize_features
from modules.trainClassifier import train_classifier
from modules.performance_metrics import generate_all_metrics


DEFAULT_DATA_PATH = os.path.join(os.getcwd(), "data")
DEFAULT_RESULTS_DIR = os.path.join(os.getcwd(), "results")


def load_data(data_path):
    signals, labels, sample_rates = load_wav_files(data_path)

    if len(signals) == 0:
        raise RuntimeError(f"No se encontraron archivos WAV válidos en: {data_path}")

    if not validate_audio(signals, sample_rates):
        raise RuntimeError("Falló la validación de los archivos de audio.")

    return signals, labels, sample_rates


def preprocess_data(signals, sample_rates):
    return [preprocess_signal(signal, sr) for signal, sr in zip(signals, sample_rates)]


def extract_dataset_features(signals, sample_rates):
    features = [extract_features(signal, sr) for signal, sr in zip(signals, sample_rates)]
    X = np.vstack(features)
    return X


def split_dataset(X, y):
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y,
        test_size=0.4,
        random_state=42,
        stratify=y
    )

    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp,
        test_size=0.5,
        random_state=42,
        stratify=y_temp
    )

    return X_train, X_val, X_test, y_train, y_val, y_test


def save_model(model, results_dir):
    model_file = os.path.join(results_dir, "trained_model.pkl")
    with open(model_file, "wb") as f:
        pickle.dump(model, f)
    print(f"Modelo guardado en: {model_file}")
    return model_file


def save_normalization_stats(mean, std, results_dir):
    stats = {
        "mean": mean.tolist(),
        "std": std.tolist()
    }
    stats_file = os.path.join(results_dir, "normalization_stats.json")
    with open(stats_file, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    print(f"Parámetros de normalización guardados en: {stats_file}")
    return stats_file


def main(data_path, results_dir):
    os.makedirs(results_dir, exist_ok=True)
    os.makedirs(os.path.join(results_dir, "figures"), exist_ok=True)

    print(f"Cargando datos desde: {data_path}")
    signals, labels, sample_rates = load_data(data_path)
    print(f"Se cargaron {len(signals)} archivos de audio.")

    print("Preprocesando señales...")
    signals = preprocess_data(signals, sample_rates)

    print("Extrayendo características...")
    X = extract_dataset_features(signals, sample_rates)
    y = np.array(labels)

    print("Normalizando características...")
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    save_normalization_stats(mean, std, results_dir)
    X = normalize_features(X)

    print("Dividiendo conjunto de datos...")
    X_train, X_val, X_test, y_train, y_val, y_test = split_dataset(X, y)
    print(f"Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")

    print("Entrenando clasificador...")
    model = train_classifier(X_train, y_train, X_val, y_val)

    print("Generando predicciones...")
    y_pred = model.predict(X_test)

    print("Guardando modelo...")
    save_model(model, results_dir)

    print("Guardando resultados y métricas...")
    generate_all_metrics(
        data_path=data_path,
        X=X,
        y=y,
        signals=signals,
        labels=labels,
        sample_rates=sample_rates,
        model=model,
        X_test=X_test,
        y_test=y_test,
        y_pred=y_pred,
        results_dir=results_dir
    )

    print("ETL completado. Revisa la carpeta results/ para métricas, gráficos y modelo guardado.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ETL completo para vocalIdentification_proyecto")
    parser.add_argument("--data_path", default=DEFAULT_DATA_PATH, help="Ruta a la carpeta de audio WAV")
    parser.add_argument("--results_dir", default=DEFAULT_RESULTS_DIR, help="Ruta para guardar resultados")
    args = parser.parse_args()

    main(args.data_path, args.results_dir)
