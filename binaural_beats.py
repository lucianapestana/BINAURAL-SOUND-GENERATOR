#!/usr/bin/env python3
"""
Gerador simples de batimentos binaurais (binaural beats).

Gera um arquivo WAV estéreo onde cada ouvido recebe uma frequência levemente diferente.
A diferença entre as frequências é o "batimento" percebido (e.g. ~10 Hz para alfa, ~40 Hz para gama).

Uso:
    python binaural_beats.py --type alpha --duration 420 --carrier 440 --out alpha_7min.wav

Dependências:
    numpy (pip install numpy)
"""

import argparse
import math
import wave
import struct
import numpy as np


def generate_binaural_wav(
    filename: str,
    beat_hz: float,
    carrier_hz: float = 440.0,
    duration_s: float = 420.0,
    sample_rate: int = 44100,
    amplitude: float = 0.5,
    fade_s: float = 0.5,
):
    """
    Gera e grava um WAV estéreo com batimentos binaurais.

    - beat_hz: frequência do batimento percebido (diferença entre canais), ex: 10 ou 40
    - carrier_hz: frequência central (tom) em que os tons ficam centrados
    - duration_s: duração em segundos (p.ex. 420 = 7 minutos)
    - sample_rate: taxa de amostragem
    - amplitude: escala (0.0..1.0), onde 1.0 corresponde ao max int16 (mantemos 0.9 limite interno)
    - fade_s: tempo de fade in/out em segundos para evitar cliques
    """
    # Frequências para cada canal (centralizadas em carrier_hz)
    f_left = carrier_hz - (beat_hz / 2.0)
    f_right = carrier_hz + (beat_hz / 2.0)

    n_samples = int(sample_rate * duration_s)
    t = np.linspace(0, duration_s, n_samples, endpoint=False)

    # Gerar ondas sinusoidais
    left = np.sin(2.0 * np.pi * f_left * t)
    right = np.sin(2.0 * np.pi * f_right * t)

    # Aplicar envelope (fade in/out) linear
    if fade_s > 0:
        n_fade = int(min(fade_s, duration_s / 2.0) * sample_rate)
        fade_in = np.linspace(0.0, 1.0, n_fade)
        fade_out = np.linspace(1.0, 0.0, n_fade)
        env = np.ones(n_samples)
        env[:n_fade] = fade_in
        env[-n_fade:] = fade_out
        left *= env
        right *= env

    # Normalizar amplitude e converter para int16
    max_int16 = 32767
    scale = amplitude * 0.9  # margem para evitar clipping
    left_int = np.int16(left * max_int16 * scale)
    right_int = np.int16(right * max_int16 * scale)

    # Intercalar canais para formato stereo frames
    stereo = np.empty((n_samples * 2,), dtype=np.int16)
    stereo[0::2] = left_int
    stereo[1::2] = right_int

    # Gravar WAV
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)  # 2 bytes = 16 bits
        wf.setframerate(sample_rate)
        wf.writeframes(stereo.tobytes())


def main():
    parser = argparse.ArgumentParser(
        description="Gerador de batimentos binaurais simples (alpha ~10Hz, gamma ~40Hz)."
    )
    parser.add_argument(
        "--type",
        choices=["alpha", "gamma", "custom"],
        default="alpha",
        help="Tipo de batimento: 'alpha' (~10 Hz), 'gamma' (~40 Hz) ou 'custom' para especificar --beat.",
    )
    parser.add_argument(
        "--beat",
        type=float,
        default=None,
        help="Frequência do batimento em Hz (usada quando --type custom).",
    )
    parser.add_argument(
        "--carrier",
        type=float,
        default=440.0,
        help="Frequência do tom central (em Hz). Padrão 440 Hz.",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=420.0,
        help="Duração em segundos. Padrão 420 (7 minutos).",
    )
    parser.add_argument(
        "--out",
        type=str,
        default=None,
        help="Nome do arquivo de saída .wav. Se omitido, usa um nome baseado em tipo/duração.",
    )
    parser.add_argument(
        "--samplerate",
        type=int,
        default=44100,
        help="Taxa de amostragem (samples por segundo). Padrão 44100.",
    )
    parser.add_argument(
        "--amplitude",
        type=float,
        default=0.5,
        help="Amplitude (0.0..1.0). Padrão 0.5.",
    )
    parser.add_argument(
        "--fade",
        type=float,
        default=0.5,
        help="Segundos de fade in/out para suavizar início e fim. Padrão 0.5s.",
    )

    args = parser.parse_args()

    if args.type == "alpha":
        beat_hz = 10.0
    elif args.type == "gamma":
        beat_hz = 40.0
    else:  # custom
        if args.beat is None:
            parser.error("--type custom requer --beat <Hz>")
        beat_hz = float(args.beat)

    if args.out:
        out_name = args.out
    else:
        out_name = f"binaural_{args.type}_{int(beat_hz)}Hz_{int(args.duration)}s.wav"

    generate_binaural_wav(
        filename=out_name,
        beat_hz=beat_hz,
        carrier_hz=args.carrier,
        duration_s=args.duration,
        sample_rate=args.samplerate,
        amplitude=args.amplitude,
        fade_s=args.fade,
    )

    print(f"Arquivo gerado: {out_name}  (beat={beat_hz}Hz, carrier={args.carrier}Hz, duration={args.duration}s)")


if __name__ == "__main__":
    main()
