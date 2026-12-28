"""zenemotor – a dalok közös része: szólamok, kottajelölés, a src/player.asm adatformátuma.

Egy dal (pl. country/tools/song.py) három Voice-t tölt fel, majd write()-ot hív."""
import os

DIV = 19                                    # mintaóra: 195312,5 / 19 = 10 280 Hz
SR = 195312.5 / DIV
TICKN = round(SR / 50)                      # minta / tick
TICK_RATE = SR / TICKN
VMAX = 12                                   # egy szólam legnagyobb hangereje
WAVES = [0, 1, 3, 4]                        # hullámforma-helyek: négyszög, impulzus, fűrész, zaj
SQUARE, PULSE, SAW, NOISE = range(4)
FREQ = [max(1, min(32767, round(440 * 2 ** ((n - 69) / 12) * 65536 / SR))) for n in range(128)]


def setup(div, tickn):
    """más mintaóra (a dal elkészítése előtt)"""
    global DIV, SR, TICKN, TICK_RATE
    DIV, SR, TICKN = div, 195312.5 / div, tickn
    TICK_RATE = SR / TICKN
    FREQ[:] = [max(1, min(32767, round(440 * 2 ** ((n - 69) / 12) * 65536 / SR))) for n in range(128)]


def pitch(s):
    n = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[s[0]]
    for c in s[1:-1]:
        n += {"#": 1, "b": -1}[c]
    return n + 12 * (int(s[-1]) + 1)


def parse(bar, length=16):
    out, step = [], 0
    for tok in bar.split():
        name, _, ln = tok.partition(":")
        ln = int(ln or 1)
        slide = name.startswith("~")
        name = name.lstrip("~")
        if name != "r":
            out.append((step, ln, pitch(name), slide))
        step += ln
    assert step == length, (step, bar)
    return out


class Voice:
    """tickenként legfeljebb egy hangesemény: (hullámforma, bájtok); a frekvenciaírás külön"""
    def __init__(self, idx):
        self.idx, self.ev, self.bend = idx, {}, {}

    def pluck(self, t, wave, note, vol, dec, slide=0):
        """lecsengő hang: dec tickenként eggyel halkul, 0-ig"""
        s = slide & 0xFFFF
        self.ev[t] = (wave, bytes([0xB8 + self.idx, note, vol << 4 | dec, s & 255, s >> 8]))

    def hold(self, t, wave, note, vol):
        self.ev[t] = (wave, bytes([0x80 + 16 * self.idx + vol, note]))

    def off(self, t):
        self.ev.setdefault(t, (None, bytes([0xB0 + self.idx])))

    def freq(self, t, f):
        self.bend[t] = bytes([0xB3 + self.idx, f & 255, f >> 8])


def encode(voices, total):
    out, wait, slot = bytearray(), 0, [0, 0, 0]

    def flush():
        nonlocal wait
        while wait:
            n = min(wait, 63)
            out.append(0xBF + n)
            wait -= n
    for t in range(total + 1):
        for v in voices:
            wave, data = v.ev.get(t, (None, b""))
            if not data and t not in v.bend:
                continue
            flush()
            if wave is not None and slot[v.idx] != wave:
                slot[v.idx] = wave
                out += bytes([0xBB + v.idx, wave])
            out += data + v.bend.get(t, b"")
        wait += 1
    flush()
    return bytes(out) + b"\xFF"


def tokens(ev):
    """az eseménylista eseményenként"""
    size = lambda b: 2 if b < 0xB0 else 1 if b < 0xB3 else 3 if b < 0xB6 else 5 if b < 0xBB else 2 if b < 0xBE else 1  # noqa: E731
    out, i = [], 0
    while i < len(ev):
        n = size(ev[i])
        out.append(ev[i:i + n])
        i += n
    return out


def compress(ev, base):
    """az ismétlődő részletek egyszer tárolva, hívással (BE lo hi ... 00); base = az események helye"""
    seq, parts = tokens(ev), []             # a hívás a sorozatban: a részlet sorszáma (int)
    for n in (400, 300, 200, 150, 100, 75, 50, 40, 32, 25, 20, 16, 12, 10, 8, 6, 5, 4):
        while True:
            seen, last = {}, {}
            for i in range(len(seq) - n):
                k = tuple(seq[i:i + n])
                if i >= last.get(k, 0):
                    seen.setdefault(k, []).append(i)
                    last[k] = i + n
            best, gain = None, 8
            for k, at in seen.items():
                if len(at) > 1 and not any(isinstance(t, int) for t in k):
                    g = (len(at) - 1) * sum(map(len, k)) - 3 * len(at) - 1
                    if g > gain:
                        best, gain = k, g
            if not best:
                break
            new, i, at = [], 0, set(seen[best])
            while i < len(seq):
                new.append(len(parts) if i in at else seq[i])
                i += n if i in at else 1
            seq = new
            parts.append(b"".join(best))
    main = sum(3 if isinstance(t, int) else len(t) for t in seq)
    addr, pos = [], base + main
    for p in parts:
        addr.append(pos)
        pos += len(p) + 1
    out = b"".join(b"\xBE" + addr[t].to_bytes(2, "little") if isinstance(t, int) else t for t in seq)
    assert b"".join(parts[t] if isinstance(t, int) else t for t in seq) == ev
    return out + b"".join(p + b"\0" for p in parts)


def mix_table():
    """a három szólam összege -> 4 bites kimenet; a ritka csúcsoknál telít"""
    return bytes(min(15, round(s * 15 / 27)) for s in range(64))


def tvc_text(s):
    """magyar szöveg a TVC karakterkódjaival (Á 80h.. Ű 88h, á 90h.. ű 98h)"""
    codes = {ord(c): 0x80 + i for i, c in enumerate("ÁÉÍÓÖŐÚÜŰ")}
    codes.update({ord(c): 0x90 + i for i, c in enumerate("áéíóöőúüű")})
    return s.translate(codes).encode("latin-1")


def write(root, voices, total, title, subtitle, features=(), nevek=()):
    """root/build: song.bin, title.bin, menu_title.inc, features.inc"""
    ev = encode(voices, total)
    if "CALL" in features:
        ev = compress(ev, 336)
    head = bytes([0, 0, 0, DIV, 0, 0, TICKN, len(WAVES)]) + bytes(WAVES + [0] * (5 - len(WAVES))) + bytes([VMAX, 0, 0])
    data = head + mix_table() + b"".join(f.to_bytes(2, "little") for f in FREQ) + ev
    assert len(head) == 16 and len(data) == 336 + len(ev) and max(len(title), len(subtitle)) < 32
    assert len(data) < 28500, "a dal és a hullámtáblák nem férnek el a memóriában"
    build = os.path.join(root, "build")
    os.makedirs(build, exist_ok=True)
    with open(os.path.join(build, "song.bin"), "wb") as f:
        f.write(data)
    with open(os.path.join(build, "title.bin"), "wb") as f:
        f.write(tvc_text(title).ljust(32))
    with open(os.path.join(build, "menu_title.inc"), "w") as f:
        for line in (title.upper(), subtitle):
            f.write("            db %s\n" % ", ".join(map(str, tvc_text(line) + b"\r\n")))
    if "LATVANY" in features:                # a hangerősávok feliratai
        nevek = (*nevek, "Kártya 1", "Kártya 2", "Kártya 3") if nevek else ("Dallam", "Kíséret", "Basszus")
        assert max(map(len, nevek)) <= 11
        with open(os.path.join(build, "latvany.inc"), "w") as f:
            for n in nevek:
                f.write("            db %s, 0\n" % ", ".join(map(str, tvc_text(n))))
    on = {"DRUMS", "WAVE_PULSE", "WAVE_SAW", "WAVE_NOISE", "PITCH", "CARDS", "SN", "SID", "SAA", "OPL",
          "DECAY", "WAVECHG", *features}
    names = ("DRUMS WAVE_PULSE WAVE_TRI WAVE_SAW WAVE_NOISE WAVE_SINE IRQ0038 PITCH CARDS SN SID SAA OPL "
             "FASTMIX WAVE_PULSE12 DECAY WAVECHG LOOP BIGMEM ENVPLAY SHOWOUT GITAR CALL GTLOOP GTVIB GTMIX LATVANY ZONGORA").split()
    with open(os.path.join(build, "features.inc"), "w") as f:
        f.writelines("FEAT_%s equ %d\n" % (n, n in on) for n in names)
    s = total / TICK_RATE
    print("%d:%04.1f, a dal adata %d bájt" % (s // 60, s % 60, len(data)))
