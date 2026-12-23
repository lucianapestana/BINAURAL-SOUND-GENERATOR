"""Mistura um WAV binaural com uma gravação ambiente fornecida pelo usuário."""

import argparse
from pathlib import Path

from pydub import AudioSegment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaural", type=Path, help="arquivo WAV binaural")
    parser.add_argument("ambiente", type=Path, help="gravação ambiente em formato suportado pelo FFmpeg")
    parser.add_argument("--out", type=Path, default=Path("binaural_com_natureza.wav"))
    args = parser.parse_args()

    for path in (args.binaural, args.ambiente):
        if not path.is_file():
            parser.error(f"arquivo não encontrado: {path}")

    binaural = AudioSegment.from_file(args.binaural) - 3
    ambiente = AudioSegment.from_file(args.ambiente) - 10
    if len(ambiente) == 0:
        parser.error("o arquivo ambiente não contém áudio")

    ambiente = (ambiente * (len(binaural) // len(ambiente) + 1))[:len(binaural)]
    binaural.overlay(ambiente).export(args.out, format="wav")
    print(f"Arquivo criado: {args.out}")


if __name__ == "__main__":
    main()
