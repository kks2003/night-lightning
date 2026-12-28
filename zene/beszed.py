"""A bemondás a főellenség előtt. A játékban az attention.bin szól: egy riasztóhang-felvétel "Attention!" szava, a sziréna
kivonásával, lassítva, az itteni szintek() átalakításával. A WARNING tartalék: saját formáns-szintézis a TVC 16 fokozatú hangerő-regiszterére.

A lejátszó 800 órajelenként ír (3906 Hz), a képmegszakításban is ad egy mintát, és ott az időzítőt újraindítja:
egy képkocka 79 mintája a 0., 400., 1200., 2000. ... órajelre esik. A minták eleve ezekre az időkre készülnek."""
import os

import numpy as np

FS = 31250                             # a szintézis finom rácsa
KEP = 62800
ORA = 3125000
# hang: (kezdet s, F1, F2, F3, zönge, 1. és 2.-3. formáns erőssége)
WARNING = [
    (0.00, 290, 620, 2200, 0.0, 1, .5), (0.04, 300, 640, 2200, .8, 1, .7), (0.10, 330, 690, 2200, .9, 1, .8),      # W
    (0.17, 600, 900, 2400, 1.0, 1, 1), (0.29, 590, 920, 2300, 1.0, 1, 1),                # AO
    (0.36, 430, 1250, 1600, .9, 1, 1.1), (0.41, 400, 1250, 1580, .8, 1, 1.1),            # R
    (0.45, 260, 1250, 1900, .55, 1, .22), (0.51, 260, 1450, 1900, .55, 1, .22),          # N
    (0.53, 400, 1750, 1950, 1.0, 1, 1.3), (0.65, 400, 1800, 1950, 1.0, 1, 1.3),          # IH
    (0.69, 280, 1800, 1950, .6, 1, .25), (0.80, 270, 1700, 1950, .45, 1, .2), (0.88, 270, 1700, 1950, 0, 1, .2)]  # NG


def szintezis(alap=105, hang=WARNING):
    n = int(hang[-1][0] * FS) + 1
    t = np.arange(n) / FS
    p = np.array(hang).T
    f1, f2, f3, z, a1, a2 = (np.interp(t, p[0], x) for x in p[1:])
    f0 = alap * (1.08 - .16 * t / t[-1])
    faz = np.cumsum(f0) / FS
    kelt = np.diff(np.floor(faz), prepend=0)                       # impulzus zöngénként
    kelt = np.convolve(kelt, np.exp(-np.arange(40) / 6.))[:n]
    ki = np.zeros(n)
    for f, sav, e in ((f1, 70, a1), (f2, 90, a2 * .9), (f3, 130, a2 * .45)):
        r = np.exp(-np.pi * sav / FS)
        y1 = y2 = 0.
        for i in range(n):
            y = kelt[i] * (1 - r) * 12 + 2 * r * np.cos(2 * np.pi * f[i] / FS) * y1 - r * r * y2
            ki[i] += y * np.sin(2 * np.pi * f[i] / FS) ** .5 * e[i]
            y2, y1 = y1, y
    return ki * z


def szintek(jel, agc=.25, felso=180, gyur=1.1, kiemel=0.):
    """a lejátszó időpontjaiban vett, 0-15 szintű minták"""
    import scipy.signal as sg
    s = sg.sosfiltfilt(sg.butter(6, 1850, fs=FS, output="sos"), np.pad(jel, (600, 600)))
    s = s + kiemel * np.gradient(s) * FS / 6283                   # a magasabb formánsok kiemelése
    s = sg.sosfiltfilt(sg.butter(2, felso, "high", fs=FS, output="sos"), s)
    eros = np.sqrt(np.convolve(s * s, np.ones(1200) / 1200, "same"))   # a halk részek felhúzása: kell a 4 bithez
    s = s / (eros + agc * eros.max())
    s = np.tanh(gyur * s / np.percentile(abs(s), 98)) / np.tanh(gyur)
    kepek = int(len(s) * ORA / FS // KEP)
    ido = np.concatenate([k * KEP + np.r_[0, 400 + 800 * np.arange(78)] for k in range(kepek)])
    x = np.interp(ido * FS / ORA, np.arange(len(s)), s)
    m = len(x)
    burk = np.minimum(1, np.minimum(np.arange(m), m - 1 - np.arange(m)) / 60)
    return np.clip(np.round((7.5 + 7.5 * x) * burk), 0, 15).astype(int), ido


def bajtok():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "attention.bin"), "rb") as f:
        return f.read()


def warning():
    s, _ = szintek(szintezis())
    s = s[:len(s) // 158 * 158]                                    # páros számú képkocka
    s[-60:] = np.minimum(s[-60:], np.linspace(8, 0, 60).astype(int))
    return bytes(int(a) << 4 | int(b) for a, b in zip(s[::2], s[1::2]))


if __name__ == "__main__":
    import sys
    import wave
    b = warning()
    s = np.array([x for c in b for x in (c >> 4, c & 15)])
    print(len(b), "bájt")
    ido = np.concatenate([k * KEP + np.r_[0, 400 + 800 * np.arange(78)] for k in range(len(s) // 79)])
    fs = 16000
    ki = s[np.searchsorted(ido, np.arange(int(ido[-1] / ORA * fs)) * ORA / fs, "right") - 1] / 7.5 - 1
    ki = np.concatenate([np.zeros(fs // 3), ki, np.zeros(fs // 3)])
    w = wave.open(sys.argv[1], "wb"); w.setparams((1, 2, fs, 0, "NONE", "")); w.writeframes((ki * 12000).astype("<i2").tobytes())
