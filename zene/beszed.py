"""A bemondás a főellenség előtt, a TVC saját hangjának 16 fokozatú hangerejére (beszed.asm).

A lejátszó 400 órajelenként ír (7812,5 Hz), egy képkockában pontosan 157-et. A minták bájtjai egyenesen a 6-os portra
valók: 16 színű mód (2), szint * 4, és a képkocka első mintájában a 40h: ez jelzi a lejátszónak a képmegszakítást.
A beszed.bin egy felvételből készült (python3 zene/beszed.py felvétel.wav), a játék csak a kész adatot használja.
A gameover.bin ugyanígy a GAME OVER hangja (python3 zene/beszed.py felvétel.wav gameover): lágyabb, nem torzít."""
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


def lagy(x, fs, agc=.5, kiemel=.3, cel=.36):
    """mint a szintek, de torzítás nélkül: lassú szintezés, puha határoló a kívánt átlagos erőig (cel), a vége elhalkul"""
    import scipy.signal as sg
    x = np.pad(x, 2000)
    s = sg.sosfiltfilt(sg.butter(8, 3400, fs=fs, output="sos"), x)
    s = s + kiemel * np.gradient(s) * fs / 6283
    s = sg.sosfiltfilt(sg.butter(2, 150, "high", fs=fs, output="sos"), s)
    w = np.hanning(int(.12 * fs))
    eros = np.sqrt(np.convolve(s * s, w / w.sum(), "same"))
    s = s / (eros + agc * eros.max())
    s = s * np.clip((len(s) - np.arange(len(s))) / (.25 * fs), 0, 1)
    s = s / abs(s).max()

    def f(g):
        y = np.tanh(g * s)
        return y / abs(y).max()
    lo, hi = .1, 50.
    for _ in range(40):
        g = (lo * hi) ** .5
        lo, hi = (g, hi) if np.sqrt((f(g)[2000:-2000] ** 2).mean()) < cel else (lo, g)
    s = f(g)
    s = np.interp(np.arange(0, len(s) / fs, 1 / FS), np.arange(len(s)) / fs, s)
    s = np.pad(s, (0, -len(s) % KEP))
    m = len(s)
    burk = np.minimum(1, np.minimum(np.arange(m), m - 1 - np.arange(m)) / 150)
    return np.clip(np.round((7.5 + 7.5 * s) * burk), 0, 15).astype(int)


def olvas(nev):
    """-> részenként a szintek"""
    d = np.fromfile(os.path.join(ITT, nev), np.uint8)
    n = d[0]
    h = [int(k) * KEP for k in d[1:1 + n]]
    d = np.stack([d[1 + n:] >> 4, d[1 + n:] & 15], 1).ravel()
    return [d[sum(h[:i]):sum(h[:i + 1])] for i in range(n)]


def ir(nev, ki):
    d = np.concatenate(ki)
    open(os.path.join(ITT, nev), "wb").write(
        bytes([len(ki)] + [len(s) // KEP for s in ki]) + (d[::2] << 4 | d[1::2]).astype(np.uint8).tobytes())


def bajtok(r):
    """egy rész a kártyára: a végén még egy kép jön, ott áll le; 128 bájtos darabokra kiegészítve"""
    b = 2 | r.astype(np.uint8) << 2
    b[::KEP] |= 0x40
    b = b.tobytes() + b"\x42"
    return b + b"\x02" * (-len(b) % 128)


def gameover(zene):
    """a GAME OVER 16 KB-ja: elöl a záró zene (512 bájt), utána a hang -> (bájtok, asm)"""
    r, = olvas("gameover.bin")
    assert len(zene) <= 512
    b = zene.ljust(512, b"\0") + bajtok(r) + b"\x02" * 512
    return b.ljust(16384, b"\0"), "GO_KEP      equ %d\n" % (len(r) // KEP)


def reszek():
    """-> részenként a szintek"""
    return olvas("beszed.bin")


def adatok():
    """-> (32 KB a kártyára, asm: részenként az első 128 bájtos darab és a képkockák)"""
    ki, sor = b"", []
    for r in reszek():
        sor.append("%d, %d" % (len(ki) // 128, len(r) // KEP))
        ki += bajtok(r)
    ki += b"\x02" * 512
    assert len(ki) <= 32768
    return ki.ljust(32768, b"\0"), "bem_reszek: db " + ", ".join(sor) + "\n"


def main(be, mi="beszed"):
    import subprocess
    import wave
    w = wave.open(be)
    fs = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768
    if mi == "gameover":
        s = lagy(x[int(.03 * fs):int(1.60 * fs)], fs)
        ir("gameover.bin", [np.pad(s, (0, KEP * (len(s) // KEP % 2)))])
        return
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
    ir("beszed.bin", ki)


if __name__ == "__main__":
    main(*sys.argv[1:3])
