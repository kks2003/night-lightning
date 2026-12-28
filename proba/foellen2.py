#!/usr/bin/env python3
"""A második főellenség (THE OREBREAKER): ősi óriásfúró, a vállán kristálypáncél. Ugyanúgy 16 x 12 csempés gép, mint az első;
a fúrófej három rajza forog."""
import numpy as np
import foellen
from foellen import H, OSZ, SOR, VILAGOS, W, csempek, poli
from domborzat import T, Vaszon
import vilag2
from vilag import szeli
from vilag2 import kristaly

SZEM = (64, 28)
AGYU = ((18, 34), (110, 34))                    # a két kristálypáncél közepe
MAG_R = (6, 2, 4, 3)                            # a mag változó része: oszlop, sor, szélesség, magasság
KAROK = ((0, 1, 5, 7), (11, 1, 5, 7))
FURO_R = (5, 6, 6, 6)


def gep(mag, bal, jobb, furo=0):
    v = Vaszon(W, H, 0, "burok")
    v.lyuk[:] = True
    # keresztgerenda, vállak
    poli(v, ((64, 14), (112, 18), (120, 28), (116, 44), (96, 50), (64, 46)), 4, "sotet", 1.1, 3)
    poli(v, ((64, 14), (64, 46), (32, 50), (12, 44), (8, 28), (16, 18)), 4, "sotet", 1.1, 3)
    for x in (40, 88):
        v.cso(x - 4, 4, 44, 4, 7, True, "rozsda", 12)
    # törzs
    poli(v, ((64, 1), (78, 2), (90, 12), (92, 40), (84, 52), (64, 54)), 9, "osi", .72, 4)
    poli(v, ((64, 1), (64, 54), (44, 52), (36, 40), (38, 12), (50, 2)), 9, "osi", .72, 4)
    poli(v, ((66, 5), (76, 6), (84, 14), (84, 20), (66, 14)), 11, "acel", .85, 1.4)
    for x in (84, 87):
        for q in (x, W - x - 2):
            v.verem(q, 24, 1.6, 16, 3, "fekete", .4)
    # a fúró foglalata
    v.doboz(38, 48, 52, 8, 13, "sarga", 2, a=.9, sarok=5)
    s, X, Y = v.resz(38, 48, 52, 8)
    v._tesz(s, (X > 1) & (X < 51) & (Y > 2.4) & (Y < 5.6) & ((X + Y) % 8 < 4), 13, "fekete", .4)
    # a fúrófej: kúp, rajta csavarvonal
    s = (slice(None), slice(None))
    w = np.interp(v.Y, (55, 58, 84, 95), (21, 21, 9, .4))
    d = np.abs(v.X - 64)
    be = (v.Y > 55) & (v.Y < 95) & (d < w)
    fi = np.arcsin(np.clip((v.X - 64) / np.maximum(w, .1), -1, 1))
    m = (v.Y * .52 - fi * 1.15 - furo * 2 * np.pi / 3) % (2 * np.pi)
    elore = np.sqrt(np.clip(w * w - d * d, 0, None))
    v._tesz(s, be, 2 + elore * .8 + np.where(m < 2.4, 3.2, 0), "burok", 1.05)
    v._tesz(s, be & (m >= 2.4), 2 + elore * .8, "acel", .55)
    # kristálypáncél a vállakon
    for (x, y), van, t in zip(AGYU, (bal, jobb), (1, -1)):
        v.kor(x, y, 13, 8, "lap", "acel", a=.75, el=3)
        if van:
            for sz, h, q, z in ((-90, 28, 6.5, 12), (-125, 21, 5.5, 10), (-55, 21, 5.5, 10), (-160, 17, 5, 9), (90, 24, 6, 9), (125, 18, 5, 10), (55, 17, 4.6, 9), (-20, 13, 4, 9)):
                kristaly(v, x, y, h, q, 180 - sz if t < 0 else sz, z, "kristaly", 1.05)
        else:
            v.kor(x, y, 9, 0, "godor", "fekete", 6, .5)
            v.kor(x - 2, y + 1, 5, 2, "gyuru", "rozsda", 3)
            v.kor(x + 4, y - 4, 3, 2, "gomb", "kristaly", 1)
    # a mag
    x, y = SZEM
    v.kor(x, y, 15, 12, "gyuru", "sarga", 4.5)
    s, t, X, Y = v.kor(x, y, 11, 5, "lap", "fekete", a=.4)
    if mag:
        v.kor(x, y, (0, 6, 9.5, 10.5)[mag], 4, "gomb", "zold", .8, 1.1)
    if mag < 2:                                                     # két félkör alakú lemez
        res = (.8, 5)[mag]
        v._tesz(s, (t < 11) & (np.abs(Y) > res), 10 - t * .15, "acel", .85)
    k = v.kep(kor=.34, ero=.6, arnyhossz=10)
    if mag >= 2:
        yy, xx = np.mgrid[:H, :W]
        t = np.hypot(xx + .5 - x + 1.5, yy + .5 - y + 1.5)
        for r, c in ((6, 10), (3.4, 15)) if mag == 3 else ((4.4, 10), (2, 15)):
            k[t < r] = c
    for q in (47, 79):
        k[42:44, q:q + 2] = 12
    return szeli(k)


def keszlet():
    tar = [bytes([T] * 64)]

    def terkep(k, r=(0, 0, OSZ, SOR)):
        c = csempek(k)
        t = np.zeros((SOR, OSZ), np.uint8)
        for y, x in np.ndindex(SOR, OSZ):
            if r[0] <= x < r[0] + r[2] and r[1] <= y < r[1] + r[3]:
                b = c[y, x].astype(np.uint8).tobytes()
                if b not in tar:
                    tar.append(b)
                t[y, x] = tar.index(b)
        return t[r[1]:r[1] + r[3], r[0]:r[0] + r[2]]
    ep = gep(0, 1, 1)
    alap = terkep(ep)
    mag = [terkep(gep(m, 1, 1), MAG_R) for m in range(4)]
    roncs = gep(0, 0, 0)
    kar = [terkep(roncs, r) for r in KAROK]
    furo = [terkep(gep(0, 1, 1, f), FURO_R) for f in range(3)]
    print("főellenség 2: %d csempe" % len(tar))
    assert len(tar) <= 256, len(tar)
    # találat: 0 üres, 1 páncél, 2 bal, 3 jobb kristály, 4 mag
    be = (csempek(ep) != T).mean(2) > .35
    hit = be.astype(np.uint8)
    for i, (x, y, w, h) in enumerate(KAROK):
        hit[y:y + h, x:x + w][be[y:y + h, x:x + w]] = 2 + i
    hit[2:5, 6:10] = 4
    # nyitott magnál a fúró nem takar: a mag oszlopaiban alulról is eltalálható
    hit[6:, 7:9][be[6:, 7:9]] = 4
    return np.frombuffer(b"".join(tar), np.uint8).reshape(-1, 64), alap, mag, kar, furo, hit


def adatok():
    t, alap, mag, kar, furo, hit = keszlet()
    ki = foellen.lapok(vilag2.spriteok(), t)
    allando = {"FO_HP0": 40, "FO_HP1": 40, "FO_HP2": 128, "FO_AX0": 30, "FO_AX1": 122, "FO_AY": 256 - 40, "FO_SZY": 256 - 57,
               "FO_MAGH": MAG_R[1] * 16 + MAG_R[0], "FO_MAGS": MAG_R[3], "FO_KARH": KAROK[0][1] * 16}
    return ki, foellen.asm(allando, fo_alap=alap, fo_mag=mag, fo_kar=kar, fo_furok=furo, fo_hit=hit)


if __name__ == "__main__":
    from domborzat import RGB
    from PIL import Image
    import sys
    k = [gep(0, 1, 1), gep(1, 1, 1, 1), gep(3, 1, 0, 2), VILAGOS[gep(2, 0, 0)]]
    im = np.vstack([np.hstack(k[:2]), np.hstack(k[2:])])
    r = RGB[im]
    r[im == T] = (40, 20, 50)
    Image.fromarray(r).resize((im.shape[1] * 4, im.shape[0] * 4), 0).save(sys.argv[1])
    print(keszlet()[5])
