import os
import librosa

def load_wav_files(data_path):
    signals = []
    labels = []
    sample_rates = []

    for file in os.listdir(data_path):
        if file.endswith(".wav"):
            path = os.path.join(data_path, file)
            try:
                signal, sr = librosa.load(path, sr=None)
                label = file[0]  # a, e, i, o, u

                signals.append(signal)
                labels.append(label)
                sample_rates.append(sr)
            except Exception as e:
                print(f"Error cargando {file}: {e}")

    return signals, labels, sample_rates


def validate_audio(signals, sample_rates):
    valid = True
    for i, signal in enumerate(signals):
        if len(signal) == 0:
            print(f"Audio vacío en índice {i}")
            valid = False
        if sample_rates[i] <= 0:
            print(f"Frecuencia inválida en índice {i}")
            valid = False
    return valid