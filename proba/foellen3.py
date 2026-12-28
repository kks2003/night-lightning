"""A harmadik főellenség (THE LEVIATHAN): óriáspolip, félig állat, félig ősi gép. Alámerül, a víz alól gépeket küld, aztán máshol bukkan föl."""
import numpy as np
import csempe
import domborzat
import fogep
import vilag3
from domborzat import T, Vaszon
from foellen import H, W
from vilag import szeli

SZEM = (64, 79)                                 # a száj
AGYU = ((19, 70), (109, 70))                    # a két nagy csáp
MAG_R = (6, 8, 4, 4)
KAROK = ((0, 4, 5, 7), (11, 4, 5, 7))
HIT_MAG = (6, 8, 4, 4)

domborzat.ANYAG["polip"] = ((0, 1, 4, 5, 12, 15), (.05, .24, .44, .72, 1.12, 1.42))
domborzat.ANYAG["szaj"] = ((0, 4, 12, 14), (.12, .5, .95, 1.4))

for _n in ("polip", "szaj"):
    if _n not in domborzat.NEVEK:
        domborzat.NEVEK.append(_n)


def csap(v, pontok, r0, r1, z, vege=None, szivo=1):
    """csáp a pontokon át, r0-tól r1-ig vékonyodik; a belső ívén tapadókorongok"""
    p = np.array(pontok, float)
    t = np.linspace(0, len(p) - 1, 70)
    # Catmull-Rom
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    i = np.minimum(t.astype(int), len(p) - 2)
    u = (t - i)[:, None]
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    k = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    r = np.linspace(r0, r1, 70)
    for n, ((x, y), s) in enumerate(zip(k, r)):
        v.kor(x, y, s, z + n * .05, "gomb", "polip", .8, .84 + .14 * (n // 4 % 2))
    if szivo:
        e = np.gradient(k, axis=0)
        e /= np.hypot(e[:, 0], e[:, 1])[:, None]
        for n in range(4, 66, 6):
            x, y = k[n] + szivo * np.array((-e[n][1], e[n][0])) * r[n] * .5
            v.kor(x, y, max(1.3, r[n] * .34), z + 6, "gyuru", "uveg", 1.2, 1.1)
    if vege:
        x, y = k[-1]
        v.kor(x, y, vege, z + 9, "gomb", "uveg", .9, 1.25)


def gep(mag, bal, jobb):
    v = Vaszon(W, H, 0, "osi")
    v.lyuk[:] = True
    # hátsó, vékony csápok
    csap(v, ((44, 54), (30, 40), (14, 34), (6, 20), (16, 8), (27, 12)), 6, 2, 1, szivo=0)
    csap(v, ((84, 54), (99, 42), (113, 36), (123, 24), (114, 12), (103, 6)), 6, 2, 1, szivo=0)
    csap(v, ((50, 72), (43, 84), (45, 94)), 4.5, 2, 2, szivo=0)
    csap(v, ((78, 72), (86, 82), (83, 94)), 4.5, 2, 2, szivo=0)
    # a két nagy csáp: a vége világít
    if bal:
        csap(v, ((44, 60), (30, 56), (14, 52), (7, 66), (16, 80), (29, 76), (26, 67)), 9, 4, 6, 4.2, 1)
    else:
        csap(v, ((44, 60), (39, 58), (35, 57)), 9, 7, 6, szivo=0)
        v.kor(33, 56.5, 5, 9, "gomb", "piros", .7)
    if jobb:
        csap(v, ((84, 60), (98, 58), (113, 52), (121, 64), (112, 74), (113, 84)), 9, 4, 6, 4.2, -1)
    else:
        csap(v, ((84, 60), (89, 58), (93, 57)), 9, 7, 6, szivo=0)
        v.kor(95, 56.5, 5, 9, "gomb", "piros", .7)
    # a köpeny: hosszú, hegyes, bordás
    s = (slice(None), slice(None))
    fel = np.interp(v.Y, (0, 6, 20, 38, 52, 66, 78, 88), (0, 9, 21, 28, 27, 30, 26, 0))
    d = np.abs(v.X - 64 + np.sin(v.Y * .09) * 1.6)
    z = 8 + np.sqrt(np.clip(fel ** 2 - d ** 2, 0, None)) * .62
    borda = np.cos((v.Y - d * d * .018) * .62) * np.interp(v.Y, (0, 10, 48, 56), (0, 1, 1, 0))
    v._tesz(s, d < fel, z + borda * .9, "polip", .9)
    # világító foltok
    for x, y, r in ((50, 26, 2.6), (79, 24, 2.2), (45, 40, 3.2), (83, 39, 3), (55, 14, 1.8), (72, 12, 1.8), (57, 42, 2), (72, 44, 2)):
        v.kor(x, y, r, 28, "gomb", "uveg", .6, 1.3)
    # szemöldökcsont, ferde szemek
    for t in (-1, 1):
        x, y = 64 + t * 15, 59
        dx, dy = v.X - x, v.Y - y
        a, b = dx * .9 + t * dy * -.42, dy * .9 + t * dx * .42
        q = (a / 9.5) ** 2 + (b / 5.6) ** 2
        v._tesz(s, q < 1.35, 24 - q, "fekete", .5)
        v._tesz(s, q < 1, 25 + (1 - q) * 3, "sarga", 1.15)
        v._tesz(s, (np.abs(a + t * 2.5) < 1.7) & (q < .9), 28, "fekete", .2)
        v._tesz(s, (np.abs(a + t * 5) < 1.2) & (np.abs(b + 2) < 1.2), 29, "acel", 1.5)
    # a száj
    x, y = SZEM
    n = (.0, .45, 1, 1)[mag]
    if n:
        q = np.hypot((v.X - x) / (15 * n), (v.Y - y) / (14 * (.5 + n / 2)))
        v._tesz(s, q < 1, 26, "szaj", .9)
        v._tesz(s, q < .8, 14 - (1 - q) * 6, "fekete", .5)
        sz = np.arctan2((v.Y - y), (v.X - x))
        v._tesz(s, (q < .98) & (q > .52 + .44 * np.abs(((sz * 10 / (2 * np.pi)) % 1) * 2 - 1)), 27, "acel", 1.3)
    else:                                                           # csukva: egymásba harapó csőr
        be = (np.abs(v.X - x) < 13 - np.abs(v.Y - y) * .62) & (np.abs(v.Y - y) < 13)
        fog = np.abs(((v.X - x) / 6 + .5) % 1 - .5) * 9 - 2.2
        v._tesz(s, be, 24 + np.clip(3 - np.abs(v.Y - y) * .15, 0, 3), "acel", np.where(v.Y - y < fog, .95, .7))
        v._tesz(s, be & (np.abs(v.Y - y - fog) < .9), 22, "fekete", .3)
    k = v.kep(kor=.34, ero=.6, arnyhossz=10)
    if mag >= 2:
        yy, xx = np.mgrid[:H, :W]
        t = np.hypot(xx + .5 - x, yy + .5 - y)
        for r, c in ((7, 11), (4.4, 15)) if mag == 3 else ((5.4, 9), (3.6, 11), (1.8, 15)):
            k[t < r] = c
    return szeli(k)


def alatta(t):
    """a víz alatti kép: sötétkék árnyék, minden második képpont átlátszó"""
    k = np.array([T, T, T, 1, T, 1, 1, 9, T, 1, 9, 9, 9, 9, 9, 11], np.uint8)[t].reshape(-1, 8, 8)
    Y, X = np.mgrid[:8, :8]
    return np.where((X + Y) % 2 == 0, k, np.where(k == 11, 9, T)).reshape(-1, 64).astype(np.uint8)


def adatok():
    k = fogep.keszlet(gep, MAG_R, KAROK, HIT_MAG, "3")
    ki, a = fogep.adatok(vilag3.spriteok(), k, (44, 44, 140), [(x, y + 6) for x, y in AGYU], SZEM, MAG_R, KAROK)
    return ki, a, csempe.negyes(alatta(k[0])).ljust(8192, b"\x88")


if __name__ == "__main__":
    import sys
    fogep.elonezet(gep, sys.argv[1])
    fogep.keszlet(gep, MAG_R, KAROK, HIT_MAG, "3", 999)
