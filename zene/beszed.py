"""A bemondás a főellenség előtt, a TVC saját hangjának 16 fokozatú hangerejére (beszed.asm).

A lejátszó 400 órajelenként ír (7812,5 Hz), egy képkockában pontosan 157-et. A minták bájtjai egyenesen a 6-os portra
valók: 16 színű mód (2), szint * 4, és a képkocka első mintájában a 40h: ez jelzi a lejátszónak a képmegszakítást.
A beszed.bin egy felvételből készült (python3 zene/beszed.py felvétel.wav), a játék csak a kész adatot használja."""
import os
import sys

import numpy as np

ITT = os.path.dirname(os.path.abspath(__file__))
FS = 7812.5
KEP = 157
# a felvétel részei: kezdet, vég (s), tempó, magasság
RESZEK = ((1.08, 1.74, .82, .94), (4.80, 6.56, .95, .94))


def szintek(x, fs, agc=.18, gyur=1.8, kiemel=.55):
    import scipy.signal as sg
    x = np.pad(x, 2000)
    s = sg.sosfiltfilt(sg.butter(8, 3600, fs=fs, output="sos"), x)
    s = s + kiemel * np.gradient(s) * fs / 6283                       # a magasabb formánsok kiemelése
    s = sg.sosfiltfilt(sg.butter(2, 170, "high", fs=fs, output="sos"), s)
    n = int(.03 * fs)
    eros = np.sqrt(np.convolve(s * s, np.ones(n) / n, "same"))        # a halk részek felhúzása: kell a 4 bithez
    s = s / (eros + agc * eros.max())
    s = np.tanh(gyur * s / np.percentile(abs(s), 98)) / np.tanh(gyur)
    s = np.interp(np.arange(0, len(s) / fs, 1 / FS), np.arange(len(s)) / fs, s)
    s = np.pad(s, (0, -len(s) % KEP))
    m = len(s)
    burk = np.minimum(1, np.minimum(np.arange(m), m - 1 - np.arange(m)) / 150)
    return np.clip(np.round((7.5 + 7.5 * s) * burk), 0, 15).astype(int)


def reszek():
    """-> részenként a szintek"""
    d = np.fromfile(os.path.join(ITT, "beszed.bin"), np.uint8)
    n = d[0]
    h = [int(k) * KEP for k in d[1:1 + n]]
    d = np.stack([d[1 + n:] >> 4, d[1 + n:] & 15], 1).ravel()
    return [d[sum(h[:i]):sum(h[:i + 1])] for i in range(n)]


def adatok():
    """-> (32 KB a kártyára, asm: részenként az első 128 bájtos darab és a képkockák)"""
    ki, sor = b"", []
    for r in reszek():
        b = 2 | r.astype(np.uint8) << 2
        b[::KEP] |= 0x40
        sor.append("%d, %d" % (len(ki) // 128, len(r) // KEP))
        ki += b.tobytes() + b"\x42"                 # a rész végén még egy kép jön: ott áll le
        ki += b"\x02" * (-len(ki) % 128)
    ki += b"\x02" * 512
    assert len(ki) <= 32768
    return ki.ljust(32768, b"\0"), "bem_reszek: db " + ", ".join(sor) + "\n"


def main(be):
    import subprocess
    import wave
    w = wave.open(be)
    fs = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768
    ki = []
    for a, z, tempo, mag in RESZEK:
        d = x[int(a * fs):int(z * fs)]
        d = (d / abs(d).max() * 30000).astype("<i2").tobytes()
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(fs), "-ac", "1", "-i", "-", "-af",
                            "asetrate=%d,aresample=%d,atempo=%f" % (fs * mag, fs, tempo / mag), "-f", "s16le", "-"],
                           input=d, capture_output=True, check=True).stdout
        s = szintek(np.frombuffer(r, "<i2") / 32768, fs)
        ki.append(np.pad(s, (0, KEP * (len(s) // KEP % 2))))          # páros számú minta
        print(len(ki[-1]) // KEP, "képkocka", round(len(ki[-1]) / FS, 2), "s")
    d = np.concatenate(ki)
    open(os.path.join(ITT, "beszed.bin"), "wb").write(
        bytes([len(ki)] + [len(s) // KEP for s in ki]) + (d[::2] << 4 | d[1::2]).astype(np.uint8).tobytes())


if __name__ == "__main__":
    main(sys.argv[1])
