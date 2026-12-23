#!/usr/bin/env python3
"""
Gera um áudio relaxante híbrido (faixa alfa → gama) com leve ruído ambiente.
Saída: Medita_Alfa_Gama.mp3
Duração: 7 minutos (420 s)
"""

import numpy as np
from pydub import AudioSegment
import io
import wave

def generate_hybrid_binaural(
    beat_start_hz=10.0,   # início (alfa)
    beat_end_hz=40.0,     # fim (gama)
    carrier_hz=440.0,
    duration_s=420.0,
    sample_rate=44100,
    amplitude=0.4,
    fade_s=1.0,
):
    """Gera som estéreo binaural em buffer de bytes WAV."""
    n_samples = int(sample_rate * duration_s)
    t = np.linspace(0, duration_s, n_samples, endpoint=False)

    # Curva de transição do batimento (alfa → gama)
    beat_curve = np.linspace(beat_start_hz, beat_end_hz, n_samples)

    f_left = carrier_hz - (beat_curve / 2.0)
    f_right = carrier_hz + (beat_curve / 2.0)

    phase_left = 2 * np.pi * np.cumsum(f_left) / sample_rate
    phase_right = 2 * np.pi * np.cumsum(f_right) / sample_rate

    left = np.sin(phase_left)
    right = np.sin(phase_right)

    # Fade in/out
    if fade_s > 0:
        n_fade = int(min(fade_s, duration_s / 2.0) * sample_rate)
        fade_in = np.linspace(0, 1, n_fade)
        fade_out = np.linspace(1, 0, n_fade)
        env = np.ones(n_samples)
        env[:n_fade] = fade_in
        env[-n_fade:] = fade_out
        left *= env
        right *= env

    # Normalizar amplitude
    max_int16 = 32767
    scale = amplitude * 0.9
    left_int = np.int16(left * max_int16 * scale)
    right_int = np.int16(right * max_int16 * scale)

    # Intercalar estéreo
    stereo = np.empty((n_samples * 2,), dtype=np.int16)
    stereo[0::2] = left_int
    stereo[1::2] = right_int

    # Criar WAV em memória
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(stereo.tobytes())
    buf.seek(0)
    return buf


def generate_relaxing_noise(duration_s=420.0, sample_rate=44100, amplitude=0.05):
    """Gera ruído branco suave (sons relaxantes de fundo sintéticos)."""
    n_samples = int(sample_rate * duration_s)
    noise = np.random.normal(0, 1, n_samples)
    # Passar filtro simples (ruído "pinkish")
    pinkish = np.cumsum(noise)
    pinkish /= np.max(np.abs(pinkish))
    pinkish *= amplitude

    # Estéreo
    pinkish_stereo = np.column_stack((pinkish, pinkish))
    max_int16 = 32767
    noise_int = np.int16(pinkish_stereo * max_int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(noise_int.tobytes())
    buf.seek(0)
    return buf


def main():
    print("🎵 Gerando áudio 'Medita_Alfa_Gama.mp3' ...")

    # Gerar faixas
    binaural_buf = generate_hybrid_binaural()
    relax_buf = generate_relaxing_noise()

    # Carregar em AudioSegment
    binaural = AudioSegment.from_file(binaural_buf, format="wav")
    relax = AudioSegment.from_file(relax_buf, format="wav")

    # Ajustar volumes
    binaural = binaural - 3   # -3 dB
    relax = relax - 15        # ruído ambiente mais suave

    # Combinar os sons
    mix = binaural.overlay(relax)

    # Exportar como MP3
    mix.export("Medita_Alfa_Gama.mp3", format="mp3", bitrate="192k")

    print("✅ Arquivo gerado com sucesso: Medita_Alfa_Gama.mp3")
    print("   - Duração: 7 minutos")
    print("   - Transição: Alfa (~10 Hz) → Gama (~40 Hz)")
    print("   - Use fones de ouvido estéreo 🎧")


if __name__ == "__main__":
    main()
