import numpy as np
import librosa

def preprocess_signal(signal, sr):
    # Normalización
    signal = signal / np.max(np.abs(signal))

    # Eliminación de silencio
    signal, _ = librosa.effects.trim(signal)

    return signal


def compute_energy(signal):
    return np.sum(signal ** 2)


def zero_crossing_rate(signal):
    return np.mean(librosa.feature.zero_crossing_rate(signal))