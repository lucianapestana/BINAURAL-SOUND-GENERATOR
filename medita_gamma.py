import numpy as np
from scipy.signal import butter, lfilter
from scipy.io import wavfile
import os
import uuid
import subprocess

try:
    from pydub import AudioSegment
    pydub_available = True
except Exception:
    pydub_available = False

# -------------------------------
SR = 44100           # taxa de amostragem
DURATION_MIN = 12    # minutos
DURATION = DURATION_MIN * 60
OUT_DIR = "."
UUID = uuid.uuid4()
WAV_NAME = f"Medita_Gamma_{UUID}.wav"
MP3_NAME = f"Medita_Gamma_{UUID}.mp3"
# -------------------------------

def make_binaural(t, carrier=440.0):
    """Gera sinal binaural na faixa gama (~40 Hz)"""
    rng = np.random.default_rng(int(UUID.int & ((1 << 32) - 1)))

    # modulação lenta da frequência de batimento (~38–42 Hz)
    lf = rng.normal(size=800)
    lf_interp = np.interp(np.linspace(0, 1, t.size), np.linspace(0, 1, lf.size), lf)
    b, a = butter(2, 0.01)
    smooth = lfilter(b, a, lf_interp)
    beat_freq = 38 + (smooth - smooth.min()) / (smooth.max() - smooth.min() + 1e-12) * 4  # 38–42 Hz

    left_freq = carrier - beat_freq / 2.0
    right_freq = carrier + beat_freq / 2.0

    dt = float(t[1] - t[0])
    left = np.sin(2 * np.pi * np.cumsum(left_freq) * dt)
    right = np.sin(2 * np.pi * np.cumsum(right_freq) * dt)
    return left, right

def make_pad(t):
    """Pads etéreos de fundo"""
    pad = (
        0.1 * np.sin(2 * np.pi * 55 * t) +
        0.07 * np.sin(2 * np.pi * 110 * t + np.pi / 3) +
        0.05 * np.sin(2 * np.pi * 220 * t + np.pi / 2)
    )
    b, a = butter(2, 500 / (SR / 2))
    pad = lfilter(b, a, pad)
    return pad

def make_wind(t):
    """Ruído tipo vento"""
    rng = np.random.default_rng(7)
    white = rng.standard_normal(t.size)
    b, a = butter(2, 0.02, btype='high')
    wind = lfilter(b, a, white)
    wind /= np.max(np.abs(wind)) + 1e-9
    wind *= 0.15 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.015 * t))
    return wind

def normalize_pair(l, r, peak=0.95):
    m = max(np.max(np.abs(l)), np.max(np.abs(r)), 1e-9)
    return (l * (peak / m), r * (peak / m))

def fade_in_out(x, sr, sec=5.0):
    n = int(sr * sec)
    env = np.ones_like(x)
    env[:n] = np.linspace(0, 1, n)
    env[-n:] = np.linspace(1, 0, n)
    return x * env

def main():
    sr = SR
    duration = DURATION
    N = int(sr * duration)
    t = np.linspace(0, duration, N, endpoint=False)

    # camadas sonoras
    left_b, right_b = make_binaural(t)
    pad = make_pad(t)
    wind = make_wind(t)

    # mistura e ajustes
    left = 0.4 * left_b + 0.4 * pad + 0.5 * wind
    right = 0.4 * right_b + 0.4 * pad + 0.5 * wind

    left = fade_in_out(left, sr, sec=5.0)
    right = fade_in_out(right, sr, sec=5.0)
    left, right = normalize_pair(left, right, 0.95)

    stereo = np.vstack([left, right]).T
    stereo_int16 = np.int16(stereo * 32767)

    # salva WAV
    wav_path = os.path.join(OUT_DIR, WAV_NAME)
    wavfile.write(wav_path, sr, stereo_int16)
    print(f"✅ WAV criado em: {wav_path}")

    # exporta MP3
    mp3_path = os.path.join(OUT_DIR, MP3_NAME)
    if pydub_available:
        try:
            audio = AudioSegment.from_wav(wav_path)
            audio.export(mp3_path, format="mp3", bitrate="192k", tags={"title": "Medita_Gamma"})
            print("🎧 MP3 criado com sucesso:", mp3_path)
        except Exception as e:
            print("⚠️ Falha ao exportar MP3:", e)
            print("Use o WAV como alternativa:", wav_path)
    else:
        # fallback via FFmpeg (caso pydub não funcione)
        try:
            subprocess.run([
                "ffmpeg", "-y", "-i", wav_path,
                "-codec:a", "libmp3lame",
                "-b:a", "192k",
                mp3_path
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("🎧 MP3 exportado via FFmpeg:", mp3_path)
        except Exception as e:
            print("⚠️ Falha ao converter MP3:", e)
            print("Use o WAV criado:", wav_path)

if __name__ == "__main__":
    main()
