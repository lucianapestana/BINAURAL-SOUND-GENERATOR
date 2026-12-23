"""
realidade_alfa.py
Gera um áudio de 7 minutos em MP3 com:
- Batidas binaurais alfa (8–12 Hz)
- Sons de oceano/ondas
- Texturas etéreas e corais vocais suaves
- Frequências relaxantes harmônicas
Criação: ChatGPT (2025)
"""

import numpy as np
from scipy.signal import butter, lfilter
from scipy.io import wavfile
import os

try:
    from pydub import AudioSegment
    pydub_available = True
except Exception:
    pydub_available = False

# -------------------------------------
SR = 44100          # taxa de amostragem
DURATION_MIN = 7    # minutos
DURATION = DURATION_MIN * 60
OUT_DIR = "."
WAV_NAME = "realidade_alfa.wav"
MP3_NAME = "realidade_alfa.mp3"
# -------------------------------------

def butter_lowpass(cutoff, sr, order=4):
    nyq = 0.5 * sr
    normal_cutoff = cutoff / nyq
    return butter(order, normal_cutoff, btype='low', analog=False)

def butter_highpass(cutoff, sr, order=4):
    nyq = 0.5 * sr
    normal_cutoff = cutoff / nyq
    return butter(order, normal_cutoff, btype='high', analog=False)

def make_binaural(t, carrier=220.0):
    rng = np.random.default_rng(42)
    lf = rng.normal(size=800)
    lf_interp = np.interp(np.linspace(0, 1, t.size), np.linspace(0, 1, lf.size), lf)
    b, a = butter(2, 0.01)
    smooth = lfilter(b, a, lf_interp)
    beat_freq = 8 + (smooth - smooth.min()) / (smooth.max() - smooth.min() + 1e-12) * 4
    left_freq = carrier - beat_freq / 2.0
    right_freq = carrier + beat_freq / 2.0
    dt = float(t[1] - t[0])
    left = np.sin(2 * np.pi * np.cumsum(left_freq) * dt)
    right = np.sin(2 * np.pi * np.cumsum(right_freq) * dt)
    return left, right

def make_ocean(t, sr):
    """Simula ondas do mar com ruído filtrado e oscilação de amplitude."""
    rng = np.random.default_rng(123)
    noise = rng.standard_normal(t.size)
    b, a = butter_lowpass(800, sr, order=2)
    ocean = lfilter(b, a, noise)
    envelope = 0.5 * (1 + np.sin(2 * np.pi * 0.12 * t))
    ocean *= envelope
    ocean /= np.max(np.abs(ocean)) + 1e-9
    ocean *= 0.35
    return ocean

def make_ethereal_pad(t):
    """Cria uma textura suave e espacial tipo synth."""
    pad = (
        0.15 * np.sin(2 * np.pi * 110 * t)
        + 0.10 * np.sin(2 * np.pi * 220 * t + np.pi / 3)
        + 0.08 * np.sin(2 * np.pi * 330 * t + np.pi / 2)
    )
    vibrato = 0.02 * np.sin(2 * np.pi * 0.2 * t)
    pad *= 1 + vibrato
    return pad

def make_vocal_hum(t, sr):
    """Voz coral sintética suave"""
    base_freq = 130.81  # nota C3
    mod = np.sin(2 * np.pi * 0.25 * t) * 0.1
    instantaneous_freq = base_freq * (1 + mod)
    hum = 0.2 * np.sin(2 * np.pi * np.cumsum(instantaneous_freq) / sr)
    b, a = butter_lowpass(800, sr, order=3)
    hum = lfilter(b, a, hum)
    return hum

def fade_in_out(x, sr, sec=6.0):
    n = int(sr * sec)
    env = np.ones_like(x)
    env[:n] = np.linspace(0, 1, n)
    env[-n:] = np.linspace(1, 0, n)
    return x * env

def normalize_pair(l, r, peak=0.95):
    m = max(np.max(np.abs(l)), np.max(np.abs(r)), 1e-9)
    return (l * (peak / m), r * (peak / m))

def main():
    sr = SR
    duration = DURATION
    N = int(sr * duration)
    t = np.linspace(0, duration, N, endpoint=False)

    # camadas principais
    left_b, right_b = make_binaural(t)
    ocean = make_ocean(t, sr)
    pad = make_ethereal_pad(t)
    vocal = make_vocal_hum(t, sr)

    # mistura geral
    left = 0.35 * left_b + 0.55 * ocean + 0.45 * pad + 0.35 * vocal
    right = 0.35 * right_b + 0.55 * ocean + 0.45 * pad + 0.35 * vocal

    # fade in/out
    left = fade_in_out(left, sr)
    right = fade_in_out(right, sr)

    # normalização
    left, right = normalize_pair(left, right)

    # saída estéreo
    stereo = np.vstack([left, right]).T
    stereo_int16 = np.int16(stereo * 32767)

    # salvar WAV
    wav_path = os.path.join(OUT_DIR, WAV_NAME)
    wavfile.write(wav_path, sr, stereo_int16)
    print(f"WAV criado em: {wav_path}")

    # converter para MP3
    mp3_path = os.path.join(OUT_DIR, MP3_NAME)
    if pydub_available:
        try:
            audio = AudioSegment.from_wav(wav_path)
            audio.export(mp3_path, format="mp3", bitrate="192k",
                         tags={"title": "Realidade Alfa"})
            print(f"MP3 exportado com sucesso: {mp3_path}")
        except Exception as e:
            print("Erro ao converter para MP3:", e)
    else:
        print("pydub/ffmpeg não disponível; apenas WAV criado.")

if __name__ == "__main__":
    main()
