"""Música de fondo del video: un colchón suave de acordes (Do, La menor, Fa, Sol), hecho con código.

Es original y sin derechos de terceros. Suena bajo para no tapar a nadie si alguien le pone voz encima.
Uso: python3 video/musica.py  ->  video/musica.wav (60 s, estéreo, 44,1 kHz)
"""
import wave
from pathlib import Path

import numpy as np

SR = 44100
DURACION = 60.0
ACORDES = [  # frecuencias en Hz
    [130.81, 196.00, 329.63, 493.88],  # Do maj7
    [110.00, 164.81, 261.63, 392.00],  # La m7
    [87.31, 130.81, 220.00, 329.63],   # Fa maj7
    [98.00, 146.83, 246.94, 329.63],   # Sol 6
]
POR_ACORDE = 5.0
CAMBIOS_DE_ESCENA = [7.5, 15.0, 21.0, 27.0, 33.0, 39.0, 45.0, 52.0]


def voz(f, t, detune):
    fase = 2 * np.pi * (f + detune) * t
    return np.sin(fase) + 0.22 * np.sin(2 * fase) + 0.06 * np.sin(3 * fase)


def envolvente(t, inicio, dur, ataque=1.4, caida=1.8):
    x = t - inicio
    sube = np.clip(x / ataque, 0, 1)
    baja = np.clip((dur + caida - x) / caida, 0, 1)
    return np.where((x >= 0) & (x <= dur + caida), np.sin(sube * np.pi / 2) ** 2 * baja, 0.0)


def pasa_bajos(x, corte=1400.0):
    a = np.exp(-2 * np.pi * corte / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):  # un polo; 60 s caben sin problema
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def main():
    t = np.arange(int(SR * DURACION)) / SR
    izq, der = np.zeros_like(t), np.zeros_like(t)
    n = int(DURACION / POR_ACORDE)
    for k in range(n):
        notas = ACORDES[k % len(ACORDES)]
        env = envolvente(t, k * POR_ACORDE, POR_ACORDE)
        for j, f in enumerate(notas):
            peso = 0.9 if j == 0 else 0.55
            izq += peso * env * voz(f, t, -0.35 * (j + 1))
            der += peso * env * voz(f, t, 0.35 * (j + 1))
    # un toque suave de campana en cada cambio de escena (Mi5 y Sol5)
    for i, c in enumerate(CAMBIOS_DE_ESCENA):
        f = 659.25 if i % 2 == 0 else 783.99
        x = t - c
        toque = np.where(x >= 0, np.sin(2 * np.pi * f * x) * np.exp(-x * 2.2), 0.0)
        izq += 0.35 * toque
        der += 0.35 * toque
    tremolo = 1 + 0.06 * np.sin(2 * np.pi * 0.18 * t)
    izq, der = pasa_bajos(izq * tremolo), pasa_bajos(der * tremolo)
    estereo = np.stack([izq, der], axis=1)
    estereo /= np.max(np.abs(estereo))
    estereo *= 10 ** (-9 / 20)  # pico a -9 dBFS: de fondo
    fade = np.ones_like(t)
    fade[t < 1.5] = np.sin(np.clip(t[t < 1.5] / 1.5, 0, 1) * np.pi / 2) ** 2
    final = t > DURACION - 2.5
    fade[final] = np.cos(np.clip((t[final] - (DURACION - 2.5)) / 2.5, 0, 1) * np.pi / 2) ** 2
    estereo *= fade[:, None]
    datos = (estereo * 32767).astype("<i2").tobytes()
    salida = Path(__file__).resolve().parent / "musica.wav"
    with wave.open(str(salida), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(datos)
    rms = 20 * np.log10(np.sqrt(np.mean(estereo ** 2)) + 1e-12)
    print(f"Listo: {salida} (nivel medio {rms:.1f} dBFS)")


if __name__ == "__main__":
    main()
