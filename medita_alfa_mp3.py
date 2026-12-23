#!/usr/bin/env python3
"""
Gera Medita_Alfa_Gama_MP3 exclusivo em ALFA (8-12 Hz) — 7 minutos (420s).

Produz: Medita_Alfa_AlfaOnly.mp3  (nome padrão)
Requisitos:
 - numpy (pip install numpy)
 - ffmpeg disponível no PATH (ffmpeg -version)

Opções de linha de comando:
  --beat  (float)  : frequência de batimento fixa em Hz (ex: 10.0)
  --sweep          : se presente, faz sweep linear de 8 -> 12 Hz
  --carrier        : frequência portadora (padrão 440.0 Hz)
  --duration       : duração em segundos (padrão 420)
  --out            : nome do arquivo MP3 de saída (padrão Medita_Alfa_AlfaOnly.mp3)
  --samplerate     : taxa de amostragem (padrão 44100)
  --amplitude      : amplitude do binaural (0..1) (padrão 0.35)
  --fade           : fade in/out em segundos (padrão 1.0)
"""

import argparse
import numpy as np
import wave
import tempfile
import subprocess
import shutil
import os
import sys

DEFAULT_OUT = "Medita_Alfa_AlfaOnly.mp3"
DEFAULT_DURATION = 7 * 60  # 420s


def generate_binaural(left_freqs, right_freqs, duration_s, sr, amp, fade_s):
    n = int(sr * duration_s)
    # integrar frequências em fase para evitar saltos
    phase_left = 2.0 * np.pi * np.cumsum(left_freqs) / sr
    phase_right = 2.0 * np.pi * np.cumsum(right_freqs) / sr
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


def write_wav(path, left, right, sr):
    # normalizar para evitar clipping (mas manter amplitude especificada)
    maxv = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-12)
    norm = 0.99 / maxv
    left_i16 = np.int16(left * norm * 32767)
    right_i16 = np.int16(right * norm * 32767)

    stereo = np.empty((left_i16.size * 2,), dtype=np.int16)
    stereo[0::2] = left_i16
    stereo[1::2] = right_i16

    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)  # 16 bits
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def convert_wav_to_mp3(wav_path, mp3_path, bitrate="192k"):
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise FileNotFoundError("ffmpeg não encontrado no PATH. Instale o ffmpeg e adicione ao PATH.")
    cmd = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel", "error",
        "-i", wav_path,
        "-codec:a", "libmp3lame",
        "-b:a", bitrate,
        mp3_path,
    ]
    subprocess.run(cmd, check=True)


def main():
    parser = argparse.ArgumentParser(description="Gera MP3 com batimentos binaurais ALFA (8-12 Hz).")
    parser.add_argument("--beat", type=float, default=None,
                        help="Frequência de batimento fixa em Hz (ex: 10). Se não, usa sweep se --sweep for passado.")
    parser.add_argument("--sweep", action="store_true",
                        help="Faz sweep linear de 8 -> 12 Hz ao longo da duração.")
    parser.add_argument("--carrier", type=float, default=440.0, help="Frequência portadora (Hz).")
    parser.add_argument("--duration", type=float, default=DEFAULT_DURATION, help="Duração em segundos.")
    parser.add_argument("--out", type=str, default=DEFAULT_OUT, help="Nome do arquivo MP3 de saída.")
    parser.add_argument("--samplerate", type=int, default=44100)
    parser.add_argument("--amplitude", type=float, default=0.35, help="Amplitude (0..1)")
    parser.add_argument("--fade", type=float, default=1.0, help="Fade in/out em segundos")
    args = parser.parse_args()

    # determinar batimento
    if args.beat is None and not args.sweep:
        # padrão: 10 Hz se nada for especificado
        beat_center = 10.0
        use_sweep = False
    else:
        beat_center = args.beat
        use_sweep = args.sweep

    sr = args.samplerate
    n = int(sr * args.duration)
    # criar vetor de frequências instantâneas
    if use_sweep:
        # sweep de 8 -> 12 Hz linear
        beat_curve = np.linspace(8.0, 12.0, n)
    elif beat_center is not None:
        beat_curve = np.full(n, float(beat_center))
    else:
        beat_curve = np.full(n, 10.0)

    # frequências para cada canal (portadora +/- beat/2)
    left_freqs = np.full(n, args.carrier) - (beat_curve / 2.0)
    right_freqs = np.full(n, args.carrier) + (beat_curve / 2.0)

    # gerar sinais
    left, right = generate_binaural(left_freqs, right_freqs, args.duration, sr, args.amplitude, args.fade)

    # salvar temporariamente WAV e converter
    tmp_wav = None
    try:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        tmp_wav = tmp.name
        tmp.close()
        write_wav(tmp_wav, left, right, sr)
        convert_wav_to_mp3(tmp_wav, args.out)
        print(f"✅ Arquivo MP3 gerado: {args.out}")
        print(f"   - Duração: {args.duration} s")
        if use_sweep:
            print("   - Batimento: sweep 8 → 12 Hz (faixa ALFA)")
        else:
            print(f"   - Batimento fixo: {beat_curve[0]:.2f} Hz (faixa ALFA)")
        print("Use fones de ouvido estéreo para efeito binaural.")
    except subprocess.CalledProcessError as e:
        print("Erro ao converter WAV para MP3 com ffmpeg:", e, file=sys.stderr)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
    except Exception as ex:
        print("Erro:", ex, file=sys.stderr)
    finally:
        if tmp_wav and os.path.exists(tmp_wav):
            try:
                os.remove(tmp_wav)
            except Exception:
                pass


if __name__ == "__main__":
    main()
