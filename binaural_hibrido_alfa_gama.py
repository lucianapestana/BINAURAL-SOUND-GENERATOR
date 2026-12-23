#!/usr/bin/env python3
"""
Gerador de áudio híbrido de batimentos binaurais:
Começa em ~10 Hz (faixa alfa) e aumenta gradualmente até ~40 Hz (faixa gama).

Duração padrão: 7 minutos (420 s)
Saída: binaural_hibrido_alpha_gamma.wav
"""

import numpy as np
import wave

def generate_hybrid_binaural(
    filename="binaural_hibrido_alpha_gamma.wav",
    carrier_hz=440.0,
    beat_start_hz=10.0,   # início (alfa)
    beat_end_hz=40.0,     # fim (gama)
    duration_s=420.0,
    sample_rate=44100,
    amplitude=0.5,
    fade_s=0.5,
):
    n_samples = int(sample_rate * duration_s)
    t = np.linspace(0, duration_s, n_samples, endpoint=False)

    # Variação suave de batimento de 10 Hz → 40 Hz (curva linear)
    beat_curve = np.linspace(beat_start_hz, beat_end_hz, n_samples)

    # Frequências instantâneas para cada canal
    f_left = carrier_hz - (beat_curve / 2.0)
    f_right = carrier_hz + (beat_curve / 2.0)

    # Integrar a frequência ao longo do tempo → fase
    phase_left = 2.0 * np.pi * np.cumsum(f_left) / sample_rate
    phase_right = 2.0 * np.pi * np.cumsum(f_right) / sample_rate

    # Ondas estéreo
    left = np.sin(phase_left)
    right = np.sin(phase_right)

    # Fade in/out para evitar cliques
    if fade_s > 0:
        n_fade = int(min(fade_s, duration_s / 2.0) * sample_rate)
        fade_in = np.linspace(0, 1, n_fade)
        fade_out = np.linspace(1, 0, n_fade)
        env = np.ones(n_samples)
        env[:n_fade] = fade_in
        env[-n_fade:] = fade_out
        left *= env
        right *= env

    # Normalização e conversão para int16
    max_int16 = 32767
    scale = amplitude * 0.9
    left_int = np.int16(left * max_int16 * scale)
    right_int = np.int16(right * max_int16 * scale)

    # Intercalar canais (L, R)
    stereo = np.empty((n_samples * 2,), dtype=np.int16)
    stereo[0::2] = left_int
    stereo[1::2] = right_int

    # Gravar WAV estéreo
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(stereo.tobytes())

    print(f"✅ Áudio gerado: {filename}")
    print(f"   - Duração: {duration_s/60:.1f} min")
    print(f"   - Batimento: {beat_start_hz} → {beat_end_hz} Hz (alfa → gama)")
    print(f"   - Frequência portadora: {carrier_hz} Hz")
    print("Recomenda-se uso com fones de ouvido estéreo 🎧")


if __name__ == "__main__":
    generate_hybrid_binaural()