# -*- coding: utf-8 -*-
"""
Gera um som binaural gama exclusivo (≈40 Hz) com fundo de pássaros sintéticos.
Compatível com Python 3.13+. Use fones de ouvido estéreo e volume moderado.
"""

import numpy as np
from scipy.io import wavfile
import subprocess
import uuid
import os

# === Configurações principais ===
duration_sec = 12 * 60
sr = 44100
target_beat_hz = 40.0
fade_seconds = 8.0
noise_level = 0.06
carrier_amplitude = 0.85
birds_level = 0.15  # volume relativo dos pássaros

# === Personalização exclusiva ===
uid = uuid.uuid4()
seed = uid.int & ((1 << 32) - 1)
rng = np.random.default_rng(seed)

# Frequências portadoras (únicas)
f_left = rng.uniform(300.0, 800.0)
f_right = f_left + target_beat_hz

# LFO leve
lfo_rate = rng.uniform(0.05, 0.6)
lfo_depth = rng.uniform(0.1, 1.5)
phase_left = rng.uniform(0, 2*np.pi)
phase_right = rng.uniform(0, 2*np.pi)

# === Sinal base binaural ===
t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)
lfo = np.sin(2*np.pi * lfo_rate * t)
left_freq = f_left + lfo * lfo_depth
right_freq = f_right + lfo * lfo_depth
left_phase = phase_left + 2 * np.pi * np.cumsum(left_freq) / sr
right_phase = phase_right + 2 * np.pi * np.cumsum(right_freq) / sr
left = np.sin(left_phase)
right = np.sin(right_phase)
stereo = np.vstack((left, right)).T * carrier_amplitude

# === Ruído "quente" de fundo ===
white = rng.standard_normal(stereo.shape[0])
brown = np.cumsum(white)
brown -= np.mean(brown)
brown /= (np.max(np.abs(brown)) + 1e-9)
stereo += np.column_stack((brown, brown)) * noise_level

# === Função para gerar cantos de pássaros sintéticos ===
def make_bird_chirp(t0, duration=0.4, base_freq=1200, mod_freq=5, sr=44100):
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    # modulação em frequência para imitar um trinado
    instantaneous_freq = base_freq + 100 * np.sin(2 * np.pi * mod_freq * t)
    chirp = np.sin(2 * np.pi * np.cumsum(instantaneous_freq) / sr)
    # envelope suave
    env = np.exp(-3*t) * np.sin(np.pi*t/duration)
    return chirp * env

# === Adiciona pássaros aleatórios ===
bird_track = np.zeros(stereo.shape[0])
n_birds = int(duration_sec / 5)  # média de um canto a cada ~5 s
for _ in range(n_birds):
    start = rng.integers(0, stereo.shape[0] - sr)
    dur = rng.uniform(0.3, 0.8)
    base = rng.uniform(1000, 4000)
    mod = rng.uniform(3, 8)
    chirp = make_bird_chirp(0, dur, base_freq=base, mod_freq=mod, sr=sr)
    end = min(start + len(chirp), len(bird_track))
    bird_track[start:end] += chirp[:end - start]

# Normaliza trilha de pássaros
bird_track /= np.max(np.abs(bird_track) + 1e-9)
bird_stereo = np.column_stack((bird_track, bird_track)) * birds_level
stereo += bird_stereo

# === Fade in/out ===
envelope = np.ones_like(t)
fade_in_samples = int(fade_seconds * sr)
fade_out_samples = fade_in_samples
envelope[:fade_in_samples] = np.linspace(0, 1, fade_in_samples)
envelope[-fade_out_samples:] = np.linspace(1, 0, fade_out_samples)
stereo *= envelope[:, None]

# === Normaliza e salva ===
max_val = np.max(np.abs(stereo))
stereo_norm = stereo / (max_val + 1e-9) * 0.95
stereo_int16 = np.int16(stereo_norm * 32767)

wav_filename = f"gamma_birds_{uid}.wav"
mp3_filename = f"gamma_birds_{uid}.mp3"
wavfile.write(wav_filename, sr, stereo_int16)

# === Converte para MP3 via FFmpeg ===
subprocess.run([
    "ffmpeg", "-y",
    "-i", wav_filename,
    "-codec:a", "libmp3lame",
    "-b:a", "192k",
    mp3_filename
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

os.remove(wav_filename)

print("✅ Áudio criado com sucesso!")
print(f"Arquivo MP3: {mp3_filename}")
print(f"Duração: {duration_sec/60:.1f} minutos")
print(f"Frequências: Esquerda={f_left:.2f} Hz, Direita={f_right:.2f} Hz (Δ={target_beat_hz} Hz)")
print(f"LFO: {lfo_rate:.3f} Hz, profundidade={lfo_depth:.3f} Hz")
print(f"Número de cantos de pássaros: {n_birds}")
print(f"UUID único: {uid}")
