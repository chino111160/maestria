import numpy as np
import librosa

def extract_features(signal, sr):
    features = []

    # FFT (magnitud promedio)
    fft = np.abs(np.fft.fft(signal))
    features.append(np.mean(fft))

    # MFCC (13 coeficientes)
    mfcc = librosa.feature.mfcc(y=signal, sr=sr, n_mfcc=13)
    features.extend(np.mean(mfcc, axis=1))

    # Energía
    energy = np.sum(signal ** 2)
    features.append(energy)

    # Centroide espectral
    centroid = librosa.feature.spectral_centroid(y=signal, sr=sr)
    features.append(np.mean(centroid))

    # Ancho de banda
    bandwidth = librosa.feature.spectral_bandwidth(y=signal, sr=sr)
    features.append(np.mean(bandwidth))

    # Pitch (frecuencia fundamental)
    pitches, magnitudes = librosa.piptrack(y=signal, sr=sr)
    pitch = np.mean(pitches[pitches > 0]) if np.any(pitches > 0) else 0
    features.append(pitch)

    return np.array(features)