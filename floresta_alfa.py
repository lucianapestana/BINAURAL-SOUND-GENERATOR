"""
Floresta Alfa — gera um áudio MP3 com:
- Batidas binaurais na faixa alfa (8–12 Hz)
- Ambiente de floresta (vento / pássaros leves)
- Texturas meditativas (pad etéreo)
- Duração: configurável (padrão 7 minutos)
- Saída: Floresta Alfa.mp3 (ou WAV se ffmpeg/pydub não estiver disponível)
"""

import numpy as np
from scipy.signal import lfilter, butter
from scipy.io import wavfile
import os

try:
    from pydub import AudioSegment
    pydub_available = True
except Exception:
    pydub_available = False

# ---------- CONFIGURAÇÃO ----------
SR = 44100           # taxa de amostragem (Hz). Se estiver lento, troque para 22050 ou 11025.
DURATION_MIN = 7    # minutos
DURATION = DURATION_MIN * 60
OUT_DIR = "."
WAV_NAME = "Floresta Alfa.wav"
MP3_NAME = "Floresta Alfa.mp3"
# -----------------------------------

def make_binaural(t, carrier=220.0):
    # cria batidas binaurais cuja diferença (beat) vai variar lentamente entre 8 e 12 Hz
    rng = np.random.default_rng(12345)
    # ruído de baixa frequência para variação lenta do beat
    lf = rng.normal(size=1000)
    lf_interp = np.interp(np.linspace(0, 1, t.size), np.linspace(0, 1, lf.size), lf)
    b, a = butter(2, 0.01)
    smooth = lfilter(b, a, lf_interp)
    beat_freq = 8.0 + (smooth - smooth.min()) / (smooth.max() - smooth.min() + 1e-12) * 4.0  # 8-12Hz

    left_freq = carrier - beat_freq / 2.0
    right_freq = carrier + beat_freq / 2.0

    dt = float(t[1] - t[0])
    left = np.sin(2 * np.pi * np.cumsum(left_freq) * dt).astype(np.float32)
    right = np.sin(2 * np.pi * np.cumsum(right_freq) * dt).astype(np.float32)

    return left, right

def make_pad(t, sr):
    # pads etéreos simples: uma combinação de osciladores baixos com vibrato lento
    freqs = [55.0, 75.0, 95.0]
    amps = [0.12, 0.09, 0.07]
    pad = np.zeros_like(t, dtype=np.float32)
    for f, a in zip(freqs, amps):
        vibrato = 0.08 * np.sin(2 * np.pi * 0.03 * t)
        instantaneous_freq = f + vibrato
        pad += a * np.sin(2 * np.pi * np.cumsum(instantaneous_freq) / sr)
    # filtro passa-baixas para suavizar
    b, a = butter(4, 1000 / (sr / 2))
    pad = lfilter(b, a, pad)
    return pad

def make_wind(t, sr):
    rng = np.random.default_rng(42)
    white = rng.standard_normal(t.size).astype(np.float32)
    b, a = butter(2, 0.02, btype='high')
    wind = lfilter(b, a, white)
    wind = wind / (np.max(np.abs(wind)) + 1e-9)
    wind *= 0.18 * (0.65 + 0.35 * np.sin(2 * np.pi * 0.015 * t))
    return wind

def make_birds(t, sr, count=40):
    # cria pássaros ocasionais (curtas chirps), pan aleatoriamente
    rng = np.random.default_rng(987)
    left = np.zeros(t.size, dtype=np.float32)
    right = np.zeros_like(left)
    for _ in range(count):
        max_start = t.size - int(0.6 * sr)
        start = int(rng.integers(0, max_start))
        chirp_len = int(rng.integers(int(0.12 * sr), int(0.9 * sr)))
        idx = np.arange(chirp_len)
        f0 = rng.uniform(1800, 3000)
        f1 = rng.uniform(2800, 6000)
        freqs = f0 + (f1 - f0) * (idx / chirp_len)
        chirp = np.sin(2 * np.pi * np.cumsum(freqs) / sr)
        env_c = np.exp(-3.0 * idx / chirp_len)
        chirp *= env_c * 0.55 * rng.uniform(0.25, 1.0)
        if rng.random() < 0.5:
            left[start:start+chirp_len] += chirp
        else:
            right[start:start+chirp_len] += chirp
    return left, right

def simple_delay(x, sr, delay_sec=0.09, decay=0.32):
    d = int(delay_sec * sr)
    out = x.copy()
    if d < x.size:
        out[d:] += decay * out[:-d]
    return out

def normalize_pair(l, r, peak=0.95):
    m = max(np.max(np.abs(l)), np.max(np.abs(r)), 1e-9)
    return (l * (peak / m), r * (peak / m))

def main():
    sr = SR
    duration = DURATION
    N = int(sr * duration)
    t = np.linspace(0, duration, N, endpoint=False).astype(np.float32)

    # binaural
    left_b, right_b = make_binaural(t, carrier=220.0)

    # envelope suave de entrada/saída
    fade = np.ones(N, dtype=np.float32)
    fade_len = int(sr * 6.0)
    fade[:fade_len] = np.linspace(0, 1, fade_len)
    fade[-fade_len:] = np.linspace(1, 0, fade_len)
    left_b *= 0.25 * fade
    right_b *= 0.25 * fade

    # pad, vento, pássaros
    pad = make_pad(t, sr)
    pad_left = 0.55 * pad
    pad_right = 0.60 * pad

    wind = make_wind(t, sr)

    birds_l, birds_r = make_birds(t, sr, count=40)

    # mix
    mix_l = left_b + pad_left + 0.7 * wind + birds_l
    mix_r = right_b + pad_right + 0.7 * wind + birds_r

    # ambiência simples (delay)
    mix_l = simple_delay(mix_l, sr, delay_sec=0.09, decay=0.32)
    mix_r = simple_delay(mix_r, sr, delay_sec=0.12, decay=0.28)

    # normalize e converter para 16-bit PCM
    mix_l, mix_r = normalize_pair(mix_l, mix_r, peak=0.95)
    stereo = np.vstack([mix_l, mix_r]).T
    stereo_int16 = np.int16(np.clip(stereo, -1.0, 1.0) * 32767)

    # salvar WAV
    wav_path = os.path.join(OUT_DIR, WAV_NAME)
    wavfile.write(wav_path, sr, stereo_int16)
    print("WAV salvo em:", wav_path)

    # tentar exportar MP3 (se pydub + ffmpeg disponíveis)
    mp3_path = os.path.join(OUT_DIR, MP3_NAME)
    if pydub_available:
        try:
            audio = AudioSegment.from_wav(wav_path)
            audio.export(mp3_path, format="mp3", bitrate="192k", tags={"title": "Floresta Alfa"})
            print("MP3 salvo em:", mp3_path)
        except Exception as e:
            print("Não foi possível exportar MP3 automaticamente (pydub/ffmpeg). Erro:", e)
            print("Você ainda tem o WAV em:", wav_path)
    else:
        print("pydub não disponível: foi criado apenas o WAV em:", wav_path)

if __name__ == "__main__":
    main()
