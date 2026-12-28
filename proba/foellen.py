#!/usr/bin/env python3
"""A főellenség (THE WARDEN): 16 x 12 csempés gép, a kártya csempés képén mozog, amikor a táj már elfogyott.
Két csempekészlete van: a rendes és egy világos, a találat villanásához."""
import numpy as np
from domborzat import T, Vaszon
from vilag import szeli

OSZ, SOR = 16, 12
W, H = OSZ * 8, SOR * 8
SZEM = (64, 48)                                 # a mag közepe
AGYU = ((17, 60), (111, 60))                    # a két ágyú tornya
MAG_R = (6, 4, 4, 4)                            # a mag változó része: oszlop, sor, szélesség, magasság
KAROK = ((0, 5, 5, 7), (11, 5, 5, 7))           # a karok vége
VILAGOS = np.array([1, 9, 10, 11, 12, 13, 14, 15, 8, 11, 15, 15, 15, 15, 15, 15], np.uint8)


def poli(v, pontok, z, anyag, a=1., el=2., rel=.9):
    """domború sokszög (óramutató szerint), tükrözve is"""
    for t in (False, True):
        p = np.array(pontok, float)
        if t:
            p[:, 0] = W - p[:, 0]
            p = p[::-1]
        d = np.full(v.z.shape, 99.)
        for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
            d = np.minimum(d, ((x1 - x0) * (v.Y - y0) - (y1 - y0) * (v.X - x0)) / np.hypot(x1 - x0, y1 - y0))
        v._tesz((slice(None), slice(None)), d > 0, z - np.clip(el - d, 0, None) * rel, anyag, a)


def gep(mag, bal, jobb):
    """mag: 0 zárva .. 2 nyitva, 3 nyitva, izzik; bal, jobb: megvan-e az ágyú"""
    v = Vaszon(W, H, 0, "burok")
    v.lyuk[:] = True
    # hajtóművek hátul, állkapocs elöl
    poli(v, ((78, 2), (88, 2), (90, 16), (76, 16)), 3, "sotet", 1.1)
    poli(v, ((72, 68), (84, 62), (88, 78), (80, 95), (75, 90), (78, 80)), 4, "acel", .8, 2.6)
    # vállak, karok
    poli(v, ((84, 20), (106, 12), (119, 18), (124, 34), (120, 52), (102, 54), (88, 46)), 5, "burok", .68, 3)
    poli(v, ((96, 22), (108, 18), (115, 24), (117, 38), (100, 40)), 7.5, "acel", .62, 1.6)
    # törzs
    poli(v, ((64, 4), (76, 5), (88, 16), (94, 34), (90, 58), (78, 74), (64, 80)), 9, "burok", .66, 4)
    poli(v, ((64, 4), (64, 80), (50, 74), (38, 58), (34, 34), (40, 16), (52, 5)), 9, "burok", .66, 4)
    poli(v, ((66, 9), (74, 10), (82, 19), (80, 26), (66, 24)), 11, "acel", .85, 1.4)
    poli(v, ((80, 32), (87, 30), (88, 54), (80, 62)), 11, "osi", .8, 1.4)
    poli(v, ((66, 68), (76, 66), (72, 73), (66, 76)), 11, "sarga", .8, 1)
    for x in (100, 104, 108):                                       # szellőzők
        for q in (x, W - x - 2):
            v.verem(q, 27, 2, 9, 4, "fekete", .5)
    for y in (12, 15, 18):
        v.verem(60, y, 8, 1.4, 3, "fekete", .5)
    for x, y in ((90, 24), (118, 27), (84, 66), (92, 44)):
        v.szegecs(x, y)
        v.szegecs(W - x, y)
    # ágyúk
    for (x, y), van in zip(AGYU, (bal, jobb)):
        v.kor(x, y, 12.5, 8, "lap", "sotet", a=1.1, el=3)
        if van:
            v.cso(x - 5, y + 2, 27, 5, 7, True, "acel", 9)
            v.verem(x - 2.5, y + 27, 5, 3, 6, "fekete", .4)
            v.kor(x, y, 9.5, 10, "gomb", "piros", .7, .75)
            v.kor(x, y, 11.5, 10, "gyuru", "acel", 3)
        else:
            v.kor(x, y, 9, 0, "godor", "fekete", 6, .5)
            v.kor(x - 2, y + 1, 5, 2, "gyuru", "rozsda", 3)
            v.kor(x + 4, y - 4, 3, 2, "gomb", "rozsda", 1)
            v.cso(x - 4, y + 8, 7, 4, 4, True, "rozsda", 0)
    # a mag
    x, y = SZEM
    v.kor(x, y, 17, 11, "gyuru", "osi", 5.5)
    s, t, X, Y = v.kor(x, y, 12, 4, "lap", "fekete", a=.4)
    if mag:
        v.kor(x, y, (0, 7, 10.5, 11.5)[mag], 3, "gomb", "piros", .8, 1.1)
    if mag < 2:                                                     # zsalu: hat lemez
        a = np.arctan2(Y, X)
        k = np.abs((a / (np.pi / 3)) % 1 - .5)
        v._tesz(s, (t < 12) & (t > (1.5, 6.5)[mag]) & (k < .46), 9 - t * .18, "acel", .8)
    k = v.kep(kor=.34, ero=.6, arnyhossz=10)
    if mag >= 2:                                                    # izzó közép
        yy, xx = np.mgrid[:H, :W]
        t = np.hypot(xx + .5 - x + 1.5, yy + .5 - y + 1.5)
        for r, c in ((6.4, 14), (3.6, 15)) if mag == 3 else ((4.6, 14), (2.2, 15)):
            k[t < r] = c
    for a, van in zip(AGYU, (bal, jobb)):
        if van:
            k[a[1] - 3:a[1] - 1, a[0] - 3:a[0] - 1] = 15
    for x in (72, 54):                                              # helyzetjelzők
        k[28:30, x:x + 2] = 12
    return szeli(k)


def csempek(k):
    return k.reshape(SOR, 8, OSZ, 8).transpose(0, 2, 1, 3).reshape(SOR, OSZ, 64)


def keszlet():
    """-> (n x 64 csempe, a 0. átlátszó), alaptérkép, a mag 4 képe, a két kar roncsa, találati térkép"""
    tar, ki = [bytes([T] * 64)], []

    def terkep(k):
        t = np.zeros((SOR, OSZ), np.uint8)
        for y, x in np.ndindex(SOR, OSZ):
            b = csempek(k)[y, x].astype(np.uint8).tobytes()
            if b not in tar:
                tar.append(b)
            t[y, x] = tar.index(b)
        return t

    def ki_(t, r):
        return t[r[1]:r[1] + r[3], r[0]:r[0] + r[2]]
    alap = terkep(gep(0, 1, 1))
    for m in range(1, 4):
        ki.append(ki_(terkep(gep(m, 1, 1)), MAG_R))
    ronc = terkep(gep(0, 0, 0))
    assert len(tar) <= 256, len(tar)
    # találat: 0 üres, 1 páncél, 2 bal, 3 jobb ágyú, 4 mag; az alig foglalt cella üres
    be = (csempek(gep(0, 1, 1)) != T).mean(2) > .35
    hit = be.astype(np.uint8)
    for i, (x, y) in enumerate(AGYU):
        hit[y // 8 - 1:SOR, (x - 10) // 8:(x + 10) // 8 + 1][be[y // 8 - 1:SOR, (x - 10) // 8:(x + 10) // 8 + 1]] = 2 + i
    x, y = SZEM[0] // 8, SZEM[1] // 8
    hit[y - 1:SOR, x - 1:x + 1][be[y - 1:SOR, x - 1:x + 1]] = 4
    return np.frombuffer(b"".join(tar), np.uint8).reshape(-1, 64), alap, [ki_(alap, MAG_R)] + ki, [ki_(ronc, r) for r in KAROK], hit



def lapok(f, t):
    """f: a pálya sprite-jai, t: a csempék -> 32 KB a lassú memóriába: a sprite-ok második lapja, a két csempekészlet"""
    import csempe
    from grafika import felirat
    f[12:14] = f[16:18] = [szeli(_gomb(i)) for i in (0, 1)]                 # a gyűrűk helyén a mag lövedékei
    f[60:64] = felirat("WARNING", 3, 8, (15, 12, 4))
    f[10:12] = f[14:16]                                                    # a szilánk itt mindig világos
    lap = b"".join(csempe.negyes(k).ljust(256, b"\0") for k in f)
    ki = lap.ljust(16384, b"\0") + b"".join(csempe.negyes(k).ljust(8192, b"\x88") for k in (t, VILAGOS[t]))
    assert len(ki) == 32768
    return ki


def asm(allando, **tablak):
    sor = ["%s equ %d" % q for q in allando.items()]
    for nev, a in tablak.items():
        a = np.asarray(a).ravel()
        sor.append(nev + ":")
        sor += ["            db " + ", ".join(map(str, a[i:i + 16])) for i in range(0, len(a), 16)]
    return "\n".join(sor) + "\n"


def adatok():
    import vilag
    t, alap, mag, kar, hit = keszlet()
    return lapok(vilag.spriteok(), t), asm({"FO_HP0": 32, "FO_HP1": 32, "FO_HP2": 96, "FO_AX0": 29, "FO_AX1": 123, "FO_AY": 3, "FO_SZY": 256 - 37,
                                            "FO_MAGH": 4 * 16 + 6, "FO_MAGS": 4, "FO_KARH": 5 * 16}, fo_alap=alap, fo_mag=mag, fo_kar=kar, fo_hit=hit)


def _gomb(f):
    Y, X = np.mgrid[:21, :24]
    t = np.hypot(X - 11.5, Y - 10)
    k = np.full((21, 24), T, np.uint8)
    for r, c in ((5.6, 5), (4.6, 13), (2.6, 15)) if f else ((5.0, 5), (4.0, 13), (2.0, 15)):
        k[t < r] = c
    return k

if __name__ == "__main__":
    from domborzat import RGB
    from PIL import Image
    import sys
    k = [gep(0, 1, 1), gep(1, 1, 1), gep(3, 1, 0), VILAGOS[gep(2, 0, 0)]]
    im = np.vstack([np.hstack(k[:2]), np.hstack(k[2:])])
    r = RGB[im]
    r[im == T] = (40, 20, 50)
    Image.fromarray(r).resize((im.shape[1] * 4, im.shape[0] * 4), 0).save(sys.argv[1])
    t = keszlet()
    print(len(t[0]))
    print(t[4])
