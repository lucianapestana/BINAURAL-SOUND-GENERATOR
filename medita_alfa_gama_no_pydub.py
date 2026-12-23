#!/usr/bin/env python3
"""Gera Medita_Alfa_Gama.mp3 (7 min) sem pydub, usando numpy + ffmpeg.

Gera:
 - binaural híbrido: alfa (~10Hz) → gama (~40Hz)
 - ruído de fundo suave (tipo "pink-ish")
 - exporta MP3 como Medita_Alfa_Gama.mp3 usando ffmpeg (precisa estar instalado)
"""

import numpy as np
import wave
import tempfile
import subprocess
import shutil
import os

# --- Configurações ---
OUT_MP3 = "Medita_Alfa_Gama.mp3"
DURATION_S = 7 * 60           # 7 minutos -> 420s
SAMPLE_RATE = 44100
CARRIER_HZ = 440.0
BEAT_START_HZ = 10.0
BEAT_END_HZ = 40.0
BINAURAL_AMP = 0.35           # amplitude do binaural (0..1)
NOISE_AMP = 0.06              # amplitude do ruído de fundo (0..1)
MP3_BITRATE = "192k"
FADE_S = 1.0                  # fade in/out em segundos

# --- Funções ---
def generate_hybrid_binaural(duration_s, sr, carrier, beat_start, beat_end, amp, fade_s):
    n = int(sr * duration_s)
    # tempo
    # para estabilidade do cálculo da fase, usamos cumsum das frequências
    beat_curve = np.linspace(beat_start, beat_end, n)
    f_left = carrier - (beat_curve / 2.0)
    f_right = carrier + (beat_curve / 2.0)

    # calcular fases integrando frequências (evita "jumps" se f varia)
    phase_left = 2.0 * np.pi * np.cumsum(f_left) / sr
    phase_right = 2.0 * np.pi * np.cumsum(f_right) / sr

    left = np.sin(phase_left)
    right = np.sin(phase_right)

    # envelope fade in/out
    if fade_s > 0:
        n_fade = int(min(fade_s, duration_s / 2.0) * sr)
        env = np.ones(n)
        env[:n_fade] = np.linspace(0.0, 1.0, n_fade)
        env[-n_fade:] = np.linspace(1.0, 0.0, n_fade)
        left *= env
        right *= env

    left *= amp
    right *= amp
    return left, right


def generate_pinkish_noise(duration_s, sr, amp):
    # método simples: integrar ruído branco para aproximar "pink-ish"
    n = int(sr * duration_s)
    white = np.random.normal(0, 1, n)
    pink = np.cumsum(white)      # integração -> espectro mais grave
    # normalizar
    pink = pink / np.max(np.abs(pink) + 1e-12)
    pink *= amp
    # criar estéreo com pequena diferença entre canais para sensação espacial
    left = pink * 0.95
    right = pink * 1.05
    return left, right


def mix_and_save_wav(filename_wav, left1, right1, left2, right2, sr):
    # som final = soma das pistas; garantir que não haja clipping
    left = left1 + left2
    right = right1 + right2
    # normalizar para int16
    max_abs = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-12)
    norm = 0.95 / max_abs   # margem 5%
    left_i16 = np.int16(left * norm * 32767)
    right_i16 = np.int16(right * norm * 32767)

    # intercalar L,R
    stereo = np.empty((left_i16.size * 2,), dtype=np.int16)
    stereo[0::2] = left_i16
    stereo[1::2] = right_i16

    # salvar WAV
    with wave.open(filename_wav, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)  # 16 bits
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def convert_wav_to_mp3(wav_path, mp3_path, bitrate="192k"):
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path is None:
        raise RuntimeError("ffmpeg não encontrado no PATH. Instale o ffmpeg e tente novamente.")
    cmd = [
        ffmpeg_path,
        "-y",
        "-hide_banner",
        "-loglevel", "error",
        "-i", wav_path,
        "-codec:a", "libmp3lame",
        "-b:a", bitrate,
        mp3_path
    ]
    subprocess.run(cmd, check=True)


# --- Execução ---
def main():
    print("Gerando áudio híbrido (alfa -> gama) e convertendo para MP3...")
    # gera binaural
    left_b, right_b = generate_hybrid_binaural(
        DURATION_S, SAMPLE_RATE, CARRIER_HZ, BEAT_START_HZ, BEAT_END_HZ, BINAURAL_AMP, FADE_S
    )
    # gera ruído de fundo
    left_n, right_n = generate_pinkish_noise(DURATION_S, SAMPLE_RATE, NOISE_AMP)

    # salvar em WAV temporário
    tmp_wav = None
    try:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        tmp_wav = tmp.name
        tmp.close()
        mix_and_save_wav(tmp_wav, left_b, right_b, left_n, right_n, SAMPLE_RATE)
        # converter para MP3
        convert_wav_to_mp3(tmp_wav, OUT_MP3, MP3_BITRATE)
        print(f"✅ Arquivo criado: {OUT_MP3}")
    except subprocess.CalledProcessError as e:
        print("Erro ao executar ffmpeg:", e)
    except Exception as ex:
        print("Erro:", ex)
    finally:
        if tmp_wav and os.path.exists(tmp_wav):
            try:
                os.remove(tmp_wav)
            except Exception:
                pass


if __name__ == "__main__":
    main()