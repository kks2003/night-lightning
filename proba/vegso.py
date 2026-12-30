"""A befejezés képei (NLENDING.LVL): a menekülés aknája, a Hollow Moon a viharral, és nélküle."""
import numpy as np
from scipy import ndimage as nd

import betu
from csempe import negyes
import vilag5
from domborzat import Vaszon, zaj

T = 8
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
KO = ((0, 0.), (1, .13), (3, .40), (7, .68), (15, 1.))                       # a hold: fekete, kék, türkiz, szürke, fehér
ARANY = ((0, 0.), (4, .16), (6, .42), (14, .78), (15, 1.))
IZZO = ((0, 0.), (5, .2), (13, .55), (15, 1.))


def villam(k, x0, y0, x1, y1, mag, kitores=5, vast=1.6, szin=(15, 13, 5)):
    r = np.random.default_rng(mag)
    n = 11
    s = np.linspace(0, 1, n)
    d = r.uniform(-kitores, kitores, n)
    d[[0, -1]] = 0
    X, Y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s + d
    yy, xx = np.mgrid[:k.shape[0], :k.shape[1]]
    t = np.full(k.shape, 99.)
    for a in range(n - 1):
        vx, vy = X[a + 1] - X[a], Y[a + 1] - Y[a]
        u = np.clip(((xx - X[a]) * vx + (yy - Y[a]) * vy) / (vx * vx + vy * vy), 0, 1)
        t = np.minimum(t, np.hypot(xx - X[a] - u * vx, yy - Y[a] - u * vy))
    k[t < vast * 2] = szin[2]
    k[t < vast * 1.3] = szin[1]
    k[t < vast * .6] = szin[0]


def szinre(v, skala):
    """0..1 -> színek, 4 x 4-es rácsos átmenettel"""
    h, w = v.shape
    Y, X = np.mgrid[:h, :w]
    q = (B4[Y % 4, X % 4] + .5) / 16
    f = np.array([a for _, a in skala])
    i = np.clip(np.searchsorted(f, v, "right") - 1, 0, len(f) - 2)
    t = (v - f[i]) / (f[i + 1] - f[i])
    c = np.array([a for a, _ in skala])
    return np.where(t > q, c[i + 1], c[i])


N1, N2, N3 = zaj(31, 256, 5, 5, .55), zaj(32, 256, 6, 8, .6), zaj(33, 256, 4, 3, .55)


def minta(n, x, y, m=1.):
    l = len(n)                                                               # 256 egységenként ismétlődik
    return nd.map_coordinates(n, [np.mod(y * m * l / 256, l), np.mod(x * m * l / 256, l)], order=1, mode="grid-wrap")


def _kraterek():
    r = np.random.default_rng(12)
    ki = [(-38, -34, 17), (-8, -58, 11), (-56, 8, 12), (-30, 34, 15), (26, -52, 13), (-62, -26, 8), (4, -28, 7), (58, -28, 10), (8, 62, 12), (-14, 12, 6)]
    while len(ki) < 46:
        x, y = r.uniform(-76, 76, 2)
        s = r.uniform(2.2, 6)
        if np.hypot(x, y) + s < 78 and np.hypot(x - AKNA[0], (y - AKNA[1]) * 1.25) > 36 and all(np.hypot(x - a, y - b) > s + c * .8 for a, b, c in ki):
            ki.append((x, y, s))
    return ki


AKNA = (30, 20)                                  # a nyitott akna a holdon, 26 x 21
R = 80
KRATEREK = _kraterek()


def magassag(x, y):
    h = (minta(N1, x + 90, y + 90, 1.3) - .5) * 9 + (minta(N2, x + 90, y + 90, 2.2) - .5) * 4
    for a, b, s in KRATEREK:
        d = np.hypot(x - a, y - b) / s
        h += np.where(d < 1, -s * .42 * (1 - d ** 3), 0) + s * .2 * np.exp(-((d - 1.06) / .16) ** 2)
    return h


def hold(m, dx=0., dy=0., csend=False):
    """a hold m-szeres nagyításban, a képe közepétől (dx, dy)-ra a közepe -> szín, maszk"""
    Y, X = np.mgrid[:240, :256]
    x, y = (X + .5 - 128 - dx) / m, (Y + .5 - 116 - dy) / m
    r = np.hypot(x, y)
    be = r < R
    z = np.sqrt(np.clip(R * R - r * r, 1, None))
    e = .5
    h = magassag(x, y)
    gx, gy = (magassag(x + e, y) - h) / e, (magassag(x, y + e) - h) / e
    nx, ny, nz = x / R - gx * .55, y / R - gy * .55, z / R
    n = np.sqrt(nx * nx + ny * ny + nz * nz)
    f = np.clip((-.62 * nx - .52 * ny + .59 * nz) / n, 0, 1)
    v = f ** 1.15 * (.74 + .3 * minta(N3, x + 80, y + 80, 1.1)) + .015
    k = szinre(np.clip(v * (.66 if csend else 1), 0, 1), KO)
    # a nyitott akna: lépcsős aranyszínű perem, benne az izzó mag
    ax, ay = x - AKNA[0], (y - AKNA[1]) * 1.25
    a = np.hypot(ax, ay)
    sz = np.arctan2(ay, ax)
    fny = .5 + .5 * np.cos(sz - 2.45 + np.pi)                               # a perem belső fala a fénnyel szemben világos
    perem = (a < 29) & (a >= 23)
    k = np.where(perem, szinre(np.clip(.25 + .75 * (1 - fny) * (1 + .3 * np.sign(np.sin(sz * 14))), 0, 1), ARANY), k)
    k = np.where((a >= 29) & (a < 30.5), 0, k)
    fal = (a < 23) & (a >= 15)
    k = np.where(fal, szinre(np.clip(.08 + .5 * fny * (.6 + .4 * np.sign(np.sin(sz * 10 + a))), 0, 1), ARANY), k)
    k = np.where((a < 23) & (np.abs(a - 19) < .7), 0, k)
    orv = .5 + .5 * np.sin(sz * 3 + a * .55 + minta(N1, x + 60, y + 60, 3) * 5)
    if csend:                                                                # kihűlt, sötét
        k = np.where(a < 15, szinre(np.clip(.12 + .2 * a / 15 * orv, 0, 1), KO), k)
    else:
        k = np.where(a < 15, szinre(np.clip(1.15 - a / 15 * .95 + orv * .35, 0, 1), IZZO), k)
    # repedések: az aknából futnak szét
    r_ = np.random.default_rng(5)
    for s0 in (-2.75, -1.9, 2.5, 1.3):
        px, py = AKNA[0] + 29 * np.cos(s0), AKNA[1] + 24 * np.sin(s0)
        for _ in range(9):
            s0 += r_.uniform(-.5, .5)
            qx, qy = px + 5 * np.cos(s0), py + 5 * np.sin(s0)
            u = np.clip(((x - px) * (qx - px) + (y - py) * (qy - py)) / 25, 0, 1)
            d = np.hypot(x - px - u * (qx - px), y - py - u * (qy - py))
            k = np.where(be & (a > 30) & (d < .8), 0 if csend else 13, np.where(be & (a > 30) & (d < 1.5) & (k != 13) & (not csend), 5, k))
            px, py = qx, qy
    return np.where(be, k, T), be, x, y, r


def vihar(k, be, x, y, r, erő=1., fazis=0., csend=False):
    """ionvihar: örvénylő karok a hold körül, elöl át is nyúlnak rajta"""
    s = np.arctan2(y * 1.9 + x * .35, x) + fazis
    d = np.hypot(x, y * 1.9 + x * .35)                                      # megdöntött korong
    spir = .5 + .5 * np.sin(2 * s + d * .055)
    no = minta(N2, d * 1.1 + 40 * np.cos(s * 2), s * 256 / (2 * np.pi) * 2, 1) * .9 + minta(N1, x + 128 + fazis * 20, y + 128, 1.6) * .5
    v = np.exp(-((d - 118) / 40) ** 2) * (.55 + .8 * spir) * (.55 + .9 * no)
    elol = (y * 1.9 + x * .35) > 0
    v = np.where(be & ~elol, 0, v)
    v = np.clip((v - .3) * 1.7, 0, 1) * erő
    Y, X = np.mgrid[:240, :256]
    q = (B4[Y % 4, X % 4] + .5) / 16
    c = szinre(np.clip(v * 1.15 - .1, 0, 1), ((1, 0.), (5, .22), (13, .62), (15, 1.)))
    return np.where(v * 2.2 > q + .12, c, k)


def feny(k, ero):
    """villámfény: minden egy fokkal világosabb"""
    f = np.array([1, 9, 10, 11, 12, 13, 14, 15, 8, 11, 10, 15, 12, 15, 15, 15])
    return f[k]


def kepek():
    """14 kép"""
    ki = []
    for m in (4.2, 2.9, 2.05, 1.5, 1.18):                                    # távolodás: az akna fölül indul
        t = (m - 1) / 3.2
        a = hold(m, -AKNA[0] * m * t ** .5, -AKNA[1] * m * t ** .5)
        ki.append(vihar(*a, 1, -m * .8))
    alap = hold(1.)
    ki += [vihar(*alap, 1, f - .8) for f in (0, .35, .7)]                      # 5-7: a vihar
    v = ki[7]
    for mag, veg in ((3, (170, 122)), (8, (150, 140))):                         # 8-9: az utolsó nagy villám
        k = feny(v, 1).copy()
        k[k == 8] = 1
        q = k.T.copy()                                                       # (a villám rajza vízszintes: elforgatva)
        villam(q, 0, 40 if mag == 3 else 230, veg[1], veg[0], mag, 26, 2.6)
        villam(q, 60, 110 if mag == 3 else 170, 150, 40 if mag == 3 else 236, mag + 20, 14, 1.2)
        villam(q, veg[1], veg[0], 239, 100 if mag == 3 else 190, mag + 40, 18, 1.4)
        ki.append(q.T)
    ki += [vihar(*alap, e, .8) for e in (.62, .38, .2)]                          # 10-12: szétoszlik
    ki.append(hold(1., csend=True)[0])                                                             # 13: a csendes hold
    return ki


def akna():
    """a menekülés aknája: 256 x 128, ismétlődik; középen átlátszó"""
    v = Vaszon(256, 384, -20, "fekete")
    k = v.csempez(zaj(41, 64, 5, 6, .6))
    g = v.csempez(zaj(42, 64, 6, 9, .7))
    w = 52 + k * 5
    d = np.maximum(w - v.X, v.X - (256 - w))
    s = (slice(None), slice(None))
    v._tesz(s, d > 0, np.clip(d * 1.1, 0, 14) + g * 1.7, "osi", .62)
    v.lyuk[:] = d <= 0
    for y in range(0, 384, 64):
        for b in (0, 1):
            X = (lambda x, l: 256 - x - l) if b else (lambda x, l: x)
            v.doboz(X(0, 58), y + 6, 58, 18, 20, "obszidian", 3, a=1.1, sarok=5)
            v.doboz(X(0, 55), y + 11, 55, 8, 24, "arany", 2, a=.9)
            v.kor(X(50, 0), y + 15, 7, 24, "gyuru", "arany", 3)
            v.kor(X(50, 0), y + 15, 4, 28, "gomb", "ametiszt", .9, 1.3)
        for b in (0, 1):
            X = (lambda x, l: 256 - x - l) if b else (lambda x, l: x)
            v.doboz(X(14, 20), y + 32, 20, 24, 21, "arany", 2, a=.7, sarok=4)
            v.verem(X(18, 12), y + 36, 12, 16, 8, "ametiszt", 1.25)
        v.cso(4, y, 64, 3.5, 17, True, "acel", 16)
        v.cso(245, y, 64, 3.5, 17, True, "acel", 16)
    return v.kep()[128:256]


def csempek(k):
    """-> csempék (32 bájt), térkép; a 0. üres"""
    h, w = k.shape
    c = k.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    l, t = {bytes(np.full(64, T, np.uint8)): 0}, []
    for q in c.astype(np.uint8):
        t.append(l.setdefault(q.tobytes(), len(l)))
    assert len(l) <= 256, len(l)
    return b"".join(negyes(np.frombuffer(q, np.uint8)) for q in l), np.array(t, np.uint8).reshape(h // 8, w // 8)


def betukeszlet():
    """két szín x 64 jel x 2 csempe"""
    ki = b""
    for szin in ("feher", "arany"):
        for c in range(32, 96):
            ch = chr(c) if chr(c) in betu.BETU or chr(c) in betu.EKEZET else " "
            k = betu.jel(ch, szin) if ch != " " else np.full((16, 8), T)
            ki += negyes(k[:8]) + negyes(k[8:])
    return ki


def kicsi(k, w):
    """sprite kicsinyítve: a legvilágosabb képpont marad"""
    n = 24 // w
    ki = np.full((21, 24), T, np.uint8)
    for y in range(21 // n):
        for x in range(w):
            q = k[y * n:y * n + n, x * n:x * n + n].ravel()
            j = q[(q != T) & (q != 0)]
            if len(j) * 2 >= len(q) * .6:
                ki[10 - 21 // n // 2 + y, 12 - w // 2 + x] = max(j, key=lambda c: (c in (15, 14, 12), c in (7, 11), c))
    return ki


FENYEK = 44


def fenyek():
    """a kolónia lámpái a csendes holdon: (cím, bájt), csoportonként gyulladnak ki"""
    r = np.random.default_rng(3)
    ki = []
    for cx, cy, n in ((-30, 34, 8), (-50, 0, 7), (4, -26, 8), (-14, 12, 6), (40, -18, 6), (6, 58, 5)):
        for _ in range(n):
            for _ in range(99):
                x, y = cx + r.normal(0, 6), cy + r.normal(0, 4)
                xx, yy = int(128 + x) // 2, int(116 + y)
                if np.hypot(x, y) < 74 and np.hypot(x - AKNA[0], (y - AKNA[1]) * 1.25) > 32 and all(abs(xx - a) + abs(yy - b) > 3 for a, b, _ in ki):
                    break
            ki.append((xx, yy, r.choice([0xEE, 0xEE, 0xFE, 0xEF])))
    for i in range(12):                                                      # és az akna pereme
        a = i * np.pi / 6 - 2
        ki.append((int(128 + AKNA[0] + 26 * np.cos(a)) // 2, int(116 + AKNA[1] + 26 * np.sin(a) / 1.25), 0xBB))
    return ki


def ut():
    """a Wisp útja a kitöréstől: két képkockánként x, y, kép"""
    ki = []
    for i in range(90):
        t = i / 89
        x = 24 + 140 + 26 * t + 70 * t ** 3
        y = 21 + 112 - 6 * t - 125 * t ** 2.2
        ki.append((int(min(x - 12, 255)), int(max(y - 10, 0)), 10 if t < .22 else 11 if t < .5 else 12 if t < .8 else 4 + i % 2))
    return ki


SZOVEG = {
    "tort": """The last machine fell silent,
and the storm died with it.

One by one, the lights of the
old colony came back.

Nobody knows
who turned them on.


The Wisp is still out there:
a spark in the dark,
listening.""",
    "nehez": """

Deep below the core
something counted to six.""",
    "konnyu": """You made it out alive.

The moon sleeps,
but the storm will return.


*Now try hard!""",
    "stab": """


*NIGHT LIGHTNING

A game for the Videoton TVC
and the TVC256K++ card


*Idea, design, testing
Károly Kiss (KKS2003)


*Code, graphics, music
Claude (Anthropic)


*Special thanks to


*Zoltán Vass
for creating
the TVC256K++ card


*Zsolt Bertók (Bery)
for bringing TVC
programming back to life


*The TVC group
for keeping
the machine alive


*Zsolt Prievara (PZsolt)
for the title picture


*and to everyone who still
turns on a TVC



Thank you for playing!


*Your score
#######




*THE END





""",
}


def szoveg_asm():
    ki = []
    for nev, s in SZOVEG.items():
        ki.append("vs_%s:" % nev)
        for l in betu.kod(s.upper()).split("\n"):
            ar = l.startswith("*")
            l = l.lstrip("*")
            assert len(l) <= 32, l
            if l.startswith("####"):
                ki.append("            db %d\nvs_pont:    db \"       \", 0" % ((32 - 7) // 2))
            else:
                assert all(c in betu.BETU or c in betu.EKEZET for c in l), l
                ki.append("            db %d%s, 0" % ((32 - len(l)) // 2 + 128 * ar, ', "%s"' % l if l else ""))
        ki.append("            db 0FFh")
    ki.append("vs_ut:")
    ki += ["            db %d, %d, %d" % q for q in ut()] + ["            db 0", "vs_fenyek:"]
    ki += ["            dw %d\n            db %d" % (0x8000 + y * 128 + x, b) for x, y, b in fenyek()]
    return "\n".join(ki + ["FENYEK      equ %d" % len(fenyek())]) + "\n" + ut_adat(HELYEK)[1]


def spriteok():
    l = vilag5.spriteok()
    w = l[4]
    l[10:13] = [kicsi(w, 4), kicsi(w, 8), kicsi(w, 12)]
    h = hold(.25, csend=True)[0]
    h = h[116 - 21:116 + 21, 128 - 24:128 + 24].astype(np.uint8)
    for x, y in ((14, 24), (17, 27), (12, 20), (22, 14), (30, 16), (20, 33), (29, 32), (36, 26)):
        h[y, x] = 14
    l[13:17] = [h[:21, :24], h[:21, 24:], h[21:, :24], h[21:, 24:]]
    return l


UT_KEPEK = 14                                       # páros: az utolsó a 6-7. lapra jut


def ut_kepek():
    """a csendes hold a kigyúlt lámpákkal elúszik a sprite-ok helyére (hold_s: a közepe 212, 44), közben a negyedére megy össze"""
    ki, L = [], fenyek()
    for i in range(1, UT_KEPEK + 1):
        u = i / (UT_KEPEK + 1)
        m = .25 ** (.6 * u * u * (3 - 2 * u) + .4 * u)
        q = (1 - m) / .75                                                    # egyenes út, távlat szerint
        dx, dy = 84 * q, -72 * q
        k = hold(m, dx, dy, csend=True)[0].astype(np.uint8)
        w = 2 if m > .7 else 1
        for j, (x, y, b) in enumerate(L):
            if j * 17 % len(L) < 8 + (len(L) - 8) * (m - .25) / .75:
                X, Y = int(128 + dx + (2 * x + 1 - 128) * m), int(116 + dy + (y + 1 - 116) * m)
                k[Y:Y + w, X:X + w] = b & 15
        ki.append(k)
    return ki


def ut_adat(helyek):
    """helyek: a fájl üres részei (kezdet, hossz) -> {kezdet: tömörített darab}, a program táblái. A képekből csak az a sáv kell,
    ami a két képpel korábbihoz (ugyanazon a lapon) képest változhat; a sávok folytatólagosan állnak, bárhol darabolhatók"""
    import hashlib
    import lzma
    import os
    import pickle
    import zx7
    itt = os.path.dirname(os.path.abspath(__file__))
    kulcs = hashlib.sha256(open(os.path.join(itt, "vegso.py"), "rb").read() + repr(helyek).encode()).hexdigest()
    tarolt = os.path.join(itt, "szamolt", "vegso_ut.pickle.xz")               # (a tömörítés lassú)
    if os.path.exists(tarolt):
        with lzma.open(tarolt) as q:
            regi, ki = pickle.load(q)
        if regi == kulcs:
            return ki
    F, nyers, sav = ut_kepek(), b"", []
    for i, k in enumerate(F):
        a, b = 0, 240
        if i > 1:
            r = np.nonzero(np.any((k != T) | (F[i - 2] != T), 1))[0]
            a, b = int(r[0]) // 2, int(r[-1]) // 2 + 1
            a, b = 2 * a, 2 * b
        nyers += negyes(k)[a * 128:b * 128]
        sav.append((a // 2, (b - a) // 2))
    darab, tabla, p = {}, [], 0
    for h, l in helyek:
        jo, a, b = None, 1, min(64, (len(nyers) - p) // 256)
        while a <= b:                                                        # a leghosszabb, ami még elfér
            c = (a + b) // 2
            z = zx7.compress(nyers[p:p + c * 256])
            if len(z) <= l:
                jo, a = (c, z), c + 1
            else:
                b = c - 1
        if jo:
            darab[h] = jo[1]
            tabla.append((h // 256, -(-len(jo[1]) // 256), jo[0]))
            p += jo[0] * 256
    assert p == len(nyers), "a hold útja nem fér el: %d / %d" % (p, len(nyers))
    s = "vs_utkep:\n" + "".join("            db %d, %d\n" % q for q in sav) + "            db 0, 0\n"
    s += "vs_utdarab:\n" + "".join("            dw %d\n            db %d, %d\n" % q for q in tabla) + "            db 0, 0, 0\n"
    ki = darab, s + "UT_HOSSZ    equ %d\n" % (len(nyers) // 256)
    with lzma.open(tarolt, "wb") as q:
        pickle.dump((kulcs, ki), q)
    return ki


# a fájl üres helyei: a térképek után 8 KB, a csempék és a program mögött, és minden kép alatt 2 KB
HELYEK = [(26 * 16384, 8192), (24 * 16384 + 3584, 4608), (26 * 16384 + 14336, 2048)] + [(i * 32768 + 30720, 2048) for i in range(12)] + [(28 * 16384 + i * 32768 + 30720, 2048) for i in range(2)]


def fajl(sajat):
    """-> 32 x 16 KB: 0-23 a képek (12 x 32 KB), 24 csempék, 25 térképek, 26 felső fele a program, 27 sprite-ok, 28-31 két kép"""
    assert len(sajat) <= 6144
    q = [negyes(k).ljust(32768, b"\0") for k in kepek()]
    cs, t = csempek(akna())
    terk = b"".join(np.vstack([np.roll(t, -i, 0)] * 2)[:30].tobytes().ljust(1024, b"\0") for i in range(16))
    ki = bytearray(b"".join(q[:12]) + cs.ljust(8192, b"\0") + betukeszlet() + terk + bytes(8192) + sajat.ljust(8192, b"\0")
            + b"".join(negyes(k).ljust(256, b"\0") for k in spriteok()) + b"".join(q[12:]))
    for h, d in ut_adat(HELYEK)[0].items():
        assert not any(ki[h:h + len(d)])
        ki[h:h + len(d)] = d
    return bytes(ki)


if __name__ == "__main__":
    import sys
    from PIL import Image
    pal = []
    for i in range(16):
        h = 255 if i & 8 else 170
        pal += [h if i & 4 else 0, h if i & 2 else 0, h if i & 1 else 0]
    pal[24:27] = 0, 0, 0
    a = akna()
    print(len(csempek(a)[0]) // 32, "csempe")
    im = Image.fromarray(np.vstack([a, a]).astype(np.uint8), "P")
    im.putpalette(pal)
    im.convert("RGB").resize((1024, 1024), 0).save(sys.argv[1].replace(".png", "_a.png"))
    s = np.hstack(spriteok()[10:17])
    im = Image.fromarray(np.where(s == 8, 0, s).astype(np.uint8), "P")
    im.putpalette(pal)
    im.convert("RGB").resize((24 * 7 * 6, 126), 0).save(sys.argv[1].replace(".png", "_s.png"))
    q = kepek()
    q += [q[-1]] * 2
    k = np.vstack([np.hstack(q[i:i + 4]) for i in range(0, 16, 4)])
    im = Image.fromarray(k.astype(np.uint8), "P")
    im.putpalette(pal)
    im.convert("RGB").save(sys.argv[1])
    im.crop((256, 256 - 16, 768, 480)).convert("RGB").resize((1536, 720), 0).save(sys.argv[1].replace(".png", "_n.png"))
