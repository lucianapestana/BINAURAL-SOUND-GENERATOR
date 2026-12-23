# -*- coding: utf-8 -*-
"""
Gera um som binaural gamma exclusivo (≈40 Hz) em MP3 de 12 minutos.
Compatível com Python 3.13+ (sem pydub nem audioop).
Use fones de ouvido estéreo. Evite volume alto.
"""

import numpy as np
from scipy.io import wavfile
import subprocess
import uuid
import os

# === Configurações ===
duration_sec = 12 * 60        # 12 minutos
sr = 44100                    # taxa de amostragem
target_beat_hz = 40.0         # batimento binaural (frequência gama)
fade_seconds = 8.0            # fade in/out
noise_level = 0.08            # ruído leve de fundo
carrier_amplitude = 0.9       # intensidade (0–1)

# === Personalização exclusiva ===
uid = uuid.uuid4()
seed = uid.int & ((1 << 32) - 1)
rng = np.random.default_rng(seed)

# Frequências portadoras únicas
f_left = rng.uniform(300.0, 800.0)
f_right = f_left + target_beat_hz

# Modulação LFO
lfo_rate = rng.uniform(0.05, 0.6)
lfo_depth = rng.uniform(0.1, 1.5)
phase_left = rng.uniform(0, 2 * np.pi)
phase_right = rng.uniform(0, 2 * np.pi)

# === Geração do sinal ===
t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)
lfo = np.sin(2 * np.pi * lfo_rate * t)

left_freq = f_left + lfo * lfo_depth
right_freq = f_right + lfo * lfo_depth
left_phase = phase_left + 2 * np.pi * np.cumsum(left_freq) / sr
right_phase = phase_right + 2 * np.pi * np.cumsum(right_freq) / sr
left = np.sin(left_phase)
right = np.sin(right_phase)
stereo = np.vstack((left, right)).T * carrier_amplitude

# Ruído suave de fundo
white = rng.standard_normal(stereo.shape[0])
brown = np.cumsum(white)
brown -= np.mean(brown)
brown /= (np.max(np.abs(brown)) + 1e-9)
stereo += np.column_stack((brown, brown)) * noise_level

# Fade in/out
envelope = np.ones_like(t)
fade_in_samples = int(fade_seconds * sr)
fade_out_samples = fade_in_samples
envelope[:fade_in_samples] = np.linspace(0, 1, fade_in_samples)
envelope[-fade_out_samples:] = np.linspace(1, 0, fade_out_samples)
stereo *= envelope[:, None]

# Normaliza e converte para int16
max_val = np.max(np.abs(stereo))
stereo_norm = stereo / max_val * 0.95
stereo_int16 = np.int16(stereo_norm * 32767)

# === Salva WAV temporário ===
wav_filename = f"gamma_personal_{uid}.wav"
mp3_filename = f"gamma_personal_{uid}.mp3"
wavfile.write(wav_filename, sr, stereo_int16)

# === Converte para MP3 com FFmpeg ===
subprocess.run([
    "ffmpeg", "-y",
    "-i", wav_filename,
    "-codec:a", "libmp3lame",
    "-b:a", "192k",
    mp3_filename
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Remove o WAV temporário (opcional)
os.remove(wav_filename)

print("✅ Áudio criado com sucesso!")
print(f"Arquivo MP3: {mp3_filename}")
print(f"Duração: {duration_sec/60:.1f} minutos")
print(f"Frequências: Esquerda={f_left:.2f} Hz, Direita={f_right:.2f} Hz (Δ={target_beat_hz} Hz)")
print(f"LFO: {lfo_rate:.3f} Hz, profundidade={lfo_depth:.3f} Hz")
print(f"UUID único: {uid}")
