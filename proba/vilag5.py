"""Night Lightning: az ötödik pálya, a Core: a Hold szíve, az ősi építők terme. Fekete obszidián, arany berakás, bíbor plazma.
A plazma, a villámkapuk és a forgó jelek mozgó csempék (elo.asm); a plazma körül minden bíborban dereng."""
import numpy as np
import csempe
import domborzat
import vilag
from domborzat import B4, T, Vaszon, nd
from vilag import KOR, SOR, VIDEK, W, ZAJ_F, ZAJ_G, ZAJ_K, gep, poli, szeli
from vilag4 import Uzem

for nev, a in {
    "obszidian": ((0, 1, 3, 7), (.34, .98, 1.5, 1.8)),
    "arany": ((0, 4, 6, 14, 15), (.05, .24, .54, .92, 1.24)),
    "ametiszt": ((0, 5, 13, 15), (.12, .55, 1.0, 1.35)),
}.items():
    domborzat.ANYAG[nev] = a
    if nev not in domborzat.NEVEK:
        domborzat.NEVEK.append(nev)

SZIKLA, SZIKLA_SULY = (0, 1, 5), .6
FORRAS = ("vilag5.py", "vilag4.py", "vilag.py", "domborzat.py", "csempe.py")
EJ = np.array([0, 0, 1, 1, 4, 1, 4, 5, 8, 1, 2, 3, 12, 5, 6, 7], np.uint8)
MOZGO = 32                                      # 0-15 plazma, 16-19 plazmaér, 20-23 és 24-27 a két villámkapu, 28-31 forgó jel
FAZIS = 8
ER, KAPU, JEL = 16, 20, 28
AGYUK = ((40, 56), (128, 56), (84, 98), (20, 140), (148, 140), (84, 182), (36, 232), (132, 232), (8, 270), (160, 270), (20, 318), (148, 318), (84, 362),
         (40, 410), (128, 410), (84, 452), (20, 502), (148, 502), (84, 548), (36, 596), (132, 596), (84, 642), (20, 690), (148, 690), (84, 736),
         (8, 778), (160, 778), (84, 838))
# villámkapuk: t (páros): 12 darab 16 x 16-os hely: A, B: a két ütem, #: oszlop, .: szabad
KAPUK = {
    72: "#AAAA#..#BB#", 120: "#BB#..#AAAA#", 166: "#AAA#BBB#AA#", 208: "#AAAA##BBBB#", 254: "#BBBBBBB#..#", 300: "#AA#BBBB#AA#", 344: "#AAAAA#BBBB#",
    386: "#BB#AAAA#BB#", 432: "#AAAAAAAAAA#", 436: "#BBBBBBBBBB#", 480: "#AAA#..#BBB#", 526: "#BBBB##AAAA#", 572: "#AAAAAAAAAA#", 578: "#BBBBBBBBBB#",
    620: "#AA#BBBB#AA#", 666: "#BBBBB#AAAA#", 712: "#AAA#BBB#AA#", 758: "#BBBBBBBBBB#", 764: "#AAAAAAAAAA#", 806: "#AAAA##BBBB#", 812: "#BBBB##AAAA#", 860: "#AAAAAAAAAA#"}


# ---- mozgó csempék ---------------------------------------------------------------------------------------------
def plazma_kep(p, n=32):
    """32 x 32: tekergő kisülések"""
    Y, X = np.mgrid[:n, :n].astype(float)
    w = 2 * np.pi
    x, y, i = X / 32, Y / 32, p / FAZIS
    s = lambda kx, ky, m, d, a: a * np.sin(w * (kx * x + ky * y - m * i) + d)  # noqa: E731
    u, v = x + s(1, 2, 1, 0, .07) + s(2, -1, -1, 1, .05), y + s(2, 1, 1, 2, .07) + s(-1, 2, 2, 4, .04)
    a = np.sin(w * (u + v) + 1) + np.sin(w * (2 * u - v) - w * i)
    b = np.sin(w * (u - 2 * v) + 2) + np.sin(w * (u + 2 * v) + w * i)
    e = np.minimum(np.abs(a), np.abs(b) * 1.1)              # erek a nullhelyeken
    q = (B4[Y.astype(int) % 4, X.astype(int) % 4] + .5) / 16 - .5
    f = np.interp(e, (0, .10, .28, .7, 1.4), (4.4, 3.4, 2.3, 1.1, .2)) + q * .9
    return np.array((0, 1, 5, 13, 15), np.uint8)[np.clip(np.round(f), 0, 4).astype(int)]


def er_kep(p):
    """16 x 16: keskeny ér, lefelé futó fényekkel"""
    Y, X = np.mgrid[:16, :16]
    d = np.abs(X - 7.5)
    f = ((Y - 2 * p) % 16) / 16
    k = np.where(d < 7.6, 6, 0)
    k[d < 6] = 0
    k[d < 4.6] = 5
    k[(d < 3.4) & (f > .25)] = 13
    k[(d < 2) & (f > .55)] = 15
    k[(d < 4.6) & ((X + Y) % 2 == 0) & (f < .3)] = 1
    return k.astype(np.uint8)


def kapu_kep(p, e=False):
    """16 x 16: villámkapu; 0 ki, 1-4 egyre sűrűbb szikra, 5-7 az ív három képe"""
    Y, X = np.mgrid[:16, :16]
    k = np.where((X + Y) % 4 == 0, 1, 0)
    k[7:9] = np.where(X[7:9] % 4 < 2, 6, 0)          # a sín
    r = np.random.RandomState(50 + p)
    if p in (1, 2, 3, 4):
        for _ in range((0, 2, 4, 6, 9)[p]):
            y, x = r.randint(4, 12), r.randint(0, 15)
            k[y, x:x + 2] = (13, 15)[r.randint(2)]
    elif p >= 5:
        k[(np.abs(Y - 7.5) < 6) & ((X + Y) % 2 == 0)] = 5
        for szin, kilenges, vastag in ((13, 4.4, 1.6), (13, 3.2, 1.2), (15, 2.6, .9)):
            c = r.uniform(-1, 1, 6)
            c = np.interp(np.arange(17), np.linspace(0, 16, 7), np.r_[0, c[:5], 0]) * kilenges + 7.5     # a szélén mindig középen: illeszkedik
            for x in range(16):
                a, b = sorted((c[x], c[x + 1]))
                k[(Y[:, x] >= a - vastag) & (Y[:, x] <= b + vastag), x] = szin
    return k.astype(np.uint8)


def jel_kep(p, e=False):
    """16 x 16: arany foglalatban forgó kristály"""
    Y, X = np.mgrid[:16, :16] + .5
    d = np.hypot(X - 8, Y - 8)
    k = np.zeros((16, 16), np.uint8)
    k[d < 8] = 6
    k[(d < 7.6) & (X + Y < 15)] = 14
    k[d < 6.2] = 0
    w = abs(np.cos(p * np.pi / 8)) * 4.4 + .6
    q = np.abs(X - 8) / w + np.abs(Y - 8) / 5.6
    k[q < 1] = 13
    k[(q < 1) & (X < 8)] = 15
    k[(q < 1) & (X >= 8) & (Y > 8)] = 5
    return k


def mozgo_csempek():
    ki = b""
    for p in range(FAZIS):
        for e in (True, False):
            for k in (plazma_kep(p), er_kep(p), kapu_kep(p), kapu_kep(p), jel_kep(p)):
                if e:
                    k = np.where((k == 14) | (k == 6), EJ[k], k)
                ki += csempe.negyes(csempe.szeletel(k.astype(np.uint8)).reshape(-1, 64))
    assert len(ki) == 16384, len(ki)
    return ki


# ---- a tárgyak ---------------------------------------------------------------------------------------------------
def ertekek(v, y, xek, y1):
    """függőleges plazmaerek: x (8-cal osztható), y..y1 (8-cal osztható)"""
    for x in xek:
        for j in range(int(y) // 8, int(y1) // 8):
            for i in range(2):
                v.moz[j, x // 8 + i] = ER + (j % 2) * 2 + i


def jel(v, x, y):
    """forgó jel, a bal felső sarka 8-cal osztható"""
    v.doboz(x - 5, y - 5, 26, 26, 9, "obszidian", 3, a=1.1, sarok=6)
    for a in range(2):
        for b in range(2):
            v.moz[int(y) // 8 + a, int(x) // 8 + b] = JEL + a * 2 + b


def medence(v, x, y, w, h, z=7):
    """plazmamedence aranykerettel"""
    v.doboz(x - 10, y - 10, w + 20, h + 20, z, "obszidian", 3, a=1.0, sarok=8)
    v.doboz(x - 5, y - 5, w + 10, h + 10, z + 2, "arany", 1.6, a=.85, sarok=5)
    v.doboz(x - 2, y - 2, w + 4, h + 4, z + 1, "fekete", 1, a=.5, sarok=3)
    v.onts(lambda X, Y: np.minimum(X, w - X) + np.minimum(Y, h - Y) > 4, x, y, w, h)


def gyuru(v, x, y, r, vast=14, mag=True):
    """kerek tér: arany gyűrűk közt plazmaárok, középen talapzat"""
    v.kor(x, y, r + 16, 6, "lap", "obszidian", a=1.0, el=4)
    v.kor(x, y, r + 5, 10, "gyuru", "arany", 5, .85)
    v.onts(lambda X, Y: np.abs(np.hypot(X - r - 1, Y - r - 1) - r + vast / 2) < vast / 2, x - r - 1, y - r - 1, 2 * r + 2, 2 * r + 2)
    b = r - vast
    v.kor(x, y, b, 8, "lap", "obszidian", a=1.15, el=3)
    v.kor(x, y, b, 10, "gyuru", "arany", 3, .85)
    if mag and b > 12:
        s, t, X, Y = v.kor(x, y, b - 6, 9, "lap", "obszidian", a=.8)
        a = np.arctan2(Y, X)
        v._tesz(s, (t < b - 5) & (t > b * .35) & (np.abs((a / (np.pi / 4) + .5) % 1 - .5) < .10), 10, "arany", .9)
        v.kor(x, y, b * .34, 12, "gyuru", "arany", 3)
        v.kor(x, y, b * .22, 15, "gomb", "ametiszt", .9, 1.2)
    for i in range(8):
        a = i * np.pi / 4 + np.pi / 8
        v.kor(x + np.cos(a) * (r + 11), y + np.sin(a) * (r + 11), 3, 12, "gomb", "arany", .8)


def piramis(v, x, y, w):
    """lépcsős gúla, a tetején kristállyal"""
    for i in range(4):
        q = i * w / 9
        v.doboz(x + q, y + q, w - 2 * q, w - 2 * q, 8 + i * 6, ("obszidian", "arany")[i % 2], 2.5, a=(1.1, .8)[i % 2])
        if i % 2 == 0:
            for t in range(4):
                a, b = ((.5, .06), (.94, .5), (.5, .94), (.06, .5))[t]
                m = w - 2 * q
                v.doboz(x + q + a * m - 2, y + q + b * m - 2, 4, 4, 9 + i * 6, "arany", 1)
    v.kor(x + w / 2, y + w / 2, w * .13, 36, "gomb", "ametiszt", 1, 1.2)


def obeliszk(v, x, y, h=40):
    """fekvő árnyékú, hegyes oszlop, arany csúccsal"""
    v.doboz(x - 4, y - 2, 24, h + 6, 8, "arany", 2, a=.8, sarok=3)
    v.doboz(x, y, 16, h, 30, "obszidian", 4, a=1.25, sarok=2)
    for i in range(3, h - 8, 7):
        v.verem(x + 5, y + i, 6, 2.4, 3, "ametiszt", 1.1)
    v.doboz(x + 3, y + h - 8, 10, 6, 33, "arany", 2)


def arc_(v, x, y, s=1.):
    """óriás arany maszk a padlóban: az építők arca"""
    q = lambda *p: poli_(v, [(x + a * s, y + b * s) for a, b in p])  # noqa: E731
    q((-34, -44), (34, -44), (44, -18), (38, 22), (18, 50), (-18, 50), (-38, 22), (-44, -18))(8, "obszidian", 1.2, 4)
    q((-27, -38), (27, -38), (36, -16), (30, 18), (14, 42), (-14, 42), (-30, 18), (-36, -16))(13, "arany", .85, 3.5)
    for t in (-1, 1):                                       # szemöldök, szem
        e = [(t * 4, -14), (t * 26, -22), (t * 27, -15), (t * 6, -6)]
        q(*(e if t > 0 else e[::-1]))(18, "arany", 1.0, 2)
        e = [(t * 7, -5), (t * 24, -12), (t * 22, -1), (t * 10, 2)]
        q(*(e if t > 0 else e[::-1]))(9, "fekete", .4, .5)
        v.kor(x + t * 16 * s, y - 4 * s, 3.4 * s, 14, "gomb", "ametiszt", .9, 1.3)
    q((-3, -18), (3, -18), (6, 12), (-6, 12))(20, "arany", .95, 3)
    q((-14, 22), (14, 22), (10, 28), (-10, 28))(9, "fekete", .4, .6)
    for i in range(-2, 3):
        v.doboz(x + (i * 6 - 1) * s, y - 36 * s, 2.4 * s, 12 * s, 15, "ametiszt", 1, a=1.1)


def poli_(v, p):
    p = np.array(p, float)

    def rajz(z, anyag, a, el):
        d = np.full(v.z.shape, 99.)
        for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
            d = np.minimum(d, ((x1 - x0) * (v.Y - y0) - (y1 - y0) * (v.X - x0)) / np.hypot(x1 - x0, y1 - y0))
        v._tesz((slice(None), slice(None)), d > 0, z - np.clip(el - d, 0, None), anyag, a)
    return rajz


def melyseg(v, x, y, w, h, z=9):
    """arany keretes nyílás a Hold szíve fölött"""
    v.doboz(x - 8, y - 8, w + 16, h + 16, z, "obszidian", 3, a=1.1, sarok=8)
    v.doboz(x - 4, y - 4, w + 8, h + 8, z + 2, "arany", 1.5, a=.8, sarok=5)
    s, X, Y = v.resz(x, y, w, h)
    d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y))
    be = (d > 0) & (np.minimum(X, w - X) + np.minimum(Y, h - Y) > 5)
    v._tesz(s, be, 8 - d * 4, "sotet", .8)
    v.lyuk[s] |= be & (d > 2.2)


def hidkor(v, x, y, r):
    """a mélység fölött: kerek nyílás, benne lebegő kereszt"""
    v.kor(x, y, r + 8, 9, "lap", "obszidian", a=1.1, el=3)
    v.kor(x, y, r + 4, 11, "gyuru", "arany", 4, .85)
    s, X, Y = v.resz(x - r, y - r, 2 * r, 2 * r)
    t = np.hypot(X - r, Y - r)
    v._tesz(s, t < r, 8 - (r - t) * 4, "sotet", .8)
    v.lyuk[s] |= t < r - 2
    for f in (0, 1):
        q = (x - 5, y - r, 10, 2 * r) if f else (x - r, y - 5, 2 * r, 10)
        v.doboz(*q, 10, "obszidian", 2, a=1.2)
        q = (x - 1.5, y - r, 3, 2 * r) if f else (x - r, y - 1.5, 2 * r, 3)
        v.doboz(*q, 11, "arany", 1, a=.9)
    v.kor(x, y, 13, 13, "lap", "obszidian", a=1.2, el=2)
    v.kor(x, y, 13, 14, "gyuru", "arany", 3)
    v.kor(x, y, 6, 17, "gomb", "ametiszt", .9, 1.2)


def kapu(v, y, terv):
    """villámkapu, y: a 16 képpontos sor teteje"""
    v.doboz(0, y - 6, W, 28, 5, "arany", 1.5, a=.62)
    v.doboz(0, y - 3, W, 22, 6, "obszidian", 1, a=1.0)
    for i, c in enumerate(terv):
        x = i * 16
        if c in "AB":
            for a in range(2):
                for b in range(2):
                    v.moz[y // 8 + a, i * 2 + b] = KAPU + (4 if c == "B" else 0) + a * 2 + b
        elif c == "#":
            v.doboz(x - 2, y - 8, 20, 32, 14, "obszidian", 3, a=1.25, sarok=4)
            v.kor(x + 8, y + 8, 8.6, 20, "gyuru", "arany", 3.4)
            v.kor(x + 8, y + 8, 5, 24, "gomb", "ametiszt", .9, 1.3)
        else:
            s, X, Y = v.resz(x, y - 3, 16, 22, 0)
            v._tesz(s, (X > 0) & (X < 16) & (Y > 0) & (Y < 22) & (np.abs((Y + np.abs(X - 8)) % 8 - 4) < 1.3), 6.4, "arany", .8)


def padlo(v):
    """nagy obszidiánlapok, átlósan is vágva, arany hajszálcsíkokkal"""
    k, f, g = (v.csempez(q) for q in (ZAJ_K, ZAJ_F, ZAJ_G))
    X, Y = v.X % 48, v.Y % 64
    d = np.minimum(np.minimum(X, 48 - X), np.minimum(Y, 64 - Y))
    a = np.abs((v.X % 96) - 48) + np.abs((v.Y % 128) - 64) * .75        # nagy rombuszok
    e = np.abs(a - 48)
    v.z = (1.6 - np.clip(1.3 - d, 0, None) * 1.1 - np.clip(1.5 - e, 0, None) * .9 + g * .25).astype(np.float32)
    be = a < 48
    v.a = (np.where(be, .74, .46) + .10 * k + .05 * f).astype(np.float32)
    v._tesz((slice(None), slice(None)), np.abs(a - 40) < .9, 1.8, "arany", .62)
    v._tesz((slice(None), slice(None)), a < 5, 2.2, "arany", .7)


def falak(v, o, terv):
    """a terem fala: (t, bal, jobb); fekete tömbök, arany él, jelsorok"""
    t = [q[0] for q in terv]
    tt = (o(0) - v.Y[:, :1]) / 8
    i = np.clip(np.searchsorted(t, tt[:, 0], "right") - 1, 0, len(terv) - 1)
    b, j = (np.array([q[n] for q in terv])[i][:, None] for n in (1, 2))
    bal, jobb = b - v.X, j - (W - v.X)
    d = np.maximum(bal, jobb)
    be = d > 0
    s = (slice(None), slice(None))
    fuga = np.minimum(v.Y % 32, 32 - v.Y % 32) < 1.1
    v._tesz(s, be, 24 - fuga * 2.5 + np.clip(d - 3, -3, 0), "obszidian", 1.12)
    v._tesz(s, be & (d > 2) & (d < 5), 25, "arany", .85)
    ir = v.csempez(JELEK)
    v._tesz(s, be & (d > 8) & (d < 15) & ir, 22.5, "ametiszt", .95)


def _jelek():
    """ősi írás: 128 x 128 képpontos, ismétlődő minta"""
    r = np.random.RandomState(9)
    k = np.zeros((128, 128), bool)
    for y in range(0, 128, 8):
        for x in range(0, 128, 8):
            m = r.rand(3, 3) < .55
            k[y + 1:y + 7, x + 1:x + 7] = np.repeat(np.repeat(m, 2, 0), 2, 1)
    return np.repeat(np.repeat(k, 4, 0), 4, 1)


JELEK = _jelek()


def tajolt(v, o):
    falak(v, o, ((-20, 24, 24), (30, 0, 0), (64, 20, 20), (86, 0, 0), (112, 24, 0), (130, 0, 24), (150, 0, 0), (200, 20, 20), (222, 0, 0), (290, 24, 24), (326, 0, 0),
                 (380, 20, 20), (400, 0, 0), (424, 24, 24), (446, 0, 0), (520, 0, 24), (540, 24, 0), (562, 20, 20), (590, 0, 0), (656, 24, 24), (680, 0, 0),
                 (750, 24, 24), (776, 0, 0), (800, 20, 20), (826, 0, 0), (852, 24, 24)))
    # ---- 1. a lejárat: az első arc
    ertekek(v, o(22), (40, 136), o(2))
    jel(v, 88, o(12))
    arc_(v, 96, o(36), 1.0)
    obeliszk(v, 20, o(52))
    obeliszk(v, 156, o(52))
    ertekek(v, o(70), (88,), o(44))
    gyuru(v, 96, o(88), 44)
    # ---- 2. kapuk és gúlák
    piramis(v, 24, o(116), 60)
    piramis(v, 108, o(116), 60)
    medence(v, 40, o(136), 112, 56)
    ertekek(v, o(152), (24, 152), o(125))
    melyseg(v, 36, o(162) + 4, 120, 56)
    gyuru(v, 48, o(186), 34, 12)
    gyuru(v, 144, o(186), 34, 12)
    jel(v, 88, o(195))
    ertekek(v, o(204), (88,), o(190))
    # ---- 3. a plazmatenger: hidak
    v.doboz(0, o(250), W, 252, 6, "arany", 2, a=.8)
    v.doboz(0, o(250) + 4, W, 244, 7, "obszidian", 2, a=1.0)
    v.onts(lambda X, Y: np.ones(X.shape, bool), 0, o(250) + 10, W, 232)
    for x in (32, 128):
        v.doboz(x - 4, o(250), 40, 252, 10, "arany", 2, a=.8)
        v.doboz(x, o(250), 32, 252, 12, "obszidian", 2, a=1.2)
        for y in range(8, 244, 24):
            v.doboz(x + 10, o(250) + y, 12, 12, 13, "arany", 2, a=.8, sarok=4)
    hidkor(v, 96, o(235), 30)
    # ---- 4. a második arc, mélységek
    arc_(v, 96, o(272), 1.15)
    for x in (16, 160):
        jel(v, x, o(286))
    melyseg(v, 24, o(292), 56, 48)
    melyseg(v, 112, o(292), 56, 48)
    medence(v, 24, o(322) + 4, 40, 88)
    medence(v, 128, o(322) + 4, 40, 88)
    piramis(v, 66, o(320), 60)
    hidkor(v, 96, o(332), 34)
    ertekek(v, o(342), (16, 160), o(326))
    # ---- 5. a nagy tér
    gyuru(v, 96, o(364), 64, 18)
    for x, t in ((8, 380), (164, 380)):
        obeliszk(v, x, o(t), 48)
    ertekek(v, o(384), (40, 136), o(376))
    melyseg(v, 28, o(410), 136, 96)
    ertekek(v, o(430), (8, 88, 168), o(414))
    # ---- 6. kettős kapu, utána a harmadik arc
    piramis(v, 16, o(450), 52)
    piramis(v, 124, o(450), 52)
    jel(v, 88, o(446))
    arc_(v, 96, o(464), 1.15)
    medence(v, 32, o(500), 128, 72)
    hidkor(v, 40, o(514), 26)
    hidkor(v, 152, o(514), 26)
    ertekek(v, o(524), (88,), o(505))
    gyuru(v, 52, o(548), 40)
    gyuru(v, 148, o(538), 32, 12)
    melyseg(v, 24, o(568), 144, 48)
    # ---- 7. a plazmafolyam
    v.doboz(24, o(640), 144, 420, 6, "arany", 2, a=.8)
    v.doboz(28, o(640) + 4, 136, 412, 7, "obszidian", 2, a=1.0)
    v.onts(lambda X, Y: np.ones(X.shape, bool), 32, o(640) + 8, 128, 404)
    for t in (636, 612, 600):
        v.doboz(24, o(t), 144, 32, 11, "arany", 2, a=.8)
        v.doboz(24, o(t) + 4, 144, 24, 13, "obszidian", 2, a=1.2)
        for x in range(36, 160, 24):
            v.doboz(x, o(t) + 10, 12, 12, 14, "arany", 2, a=.8, sarok=4)
    hidkor(v, 96, o(656), 34)
    piramis(v, 24, o(690), 60)
    piramis(v, 108, o(690), 60)
    ertekek(v, o(708), (40, 136), o(694))
    # ---- 8. a szív előtt
    gyuru(v, 96, o(728), 56, 18)
    melyseg(v, 20, o(752), 152, 48)
    arc_(v, 96, o(786), 1.25)
    for x in (12, 160):
        jel(v, x // 8 * 8, o(790))
    ertekek(v, o(804), (32, 144), o(796))
    melyseg(v, 36, o(836), 120, 96)
    ertekek(v, o(858), (16, 88, 160), o(842))
    gyuru(v, 96, o(884), 52, 16)
    v.doboz(0, o(896), W, 40, 20, "obszidian", 4, a=1.2)
    for x in range(16, W, 32):
        v.kor(x, o(894), 11, 22, "gyuru", "arany", 4)
        v.kor(x, o(894), 6, 24, "gomb", "ametiszt", .8, 1.2)
    for t, s in KAPUK.items():
        assert t % 2 == 0 and len(s) == 12, t
        kapu(v, o(t + 2), s)


def feny(k, v):
    """a plazma a képre, körülötte bíbor derengés; -> nappali, éjszakai kép, mozgó cellák"""
    h, w = k.shape
    moz = v.moz.copy()
    fem = v.fem & (k == T)
    c = fem.reshape(h // 8, 8, w // 8, 8).all((1, 3)) & (moz < 0)
    Yc, Xc = np.mgrid[:h // 8, :w // 8]
    moz = np.where(c, (Yc % 4) * 4 + Xc % 4, moz)
    p = np.tile(plazma_kep(0), (h // 32 + 1, w // 32 + 1))[:h, :w]
    ki = np.where(fem, p, k)
    ej = EJ[k].copy()
    Y, X = np.mgrid[:h, :w]
    ej = np.where((k == 1) & ((X + Y) % 2 == 0), 1, ej)         # a rombuszok sötétben is derengenek
    ej[k == T] = T
    ej = np.where(fem, p, ej)
    izz = fem | np.repeat(np.repeat((moz >= ER) & (moz < KAPU), 8, 0), 8, 1)
    if izz.any():
        d = nd.distance_transform_edt(~izz)
        Y, X = np.mgrid[:h, :w]
        q = (B4[Y % 4, X % 4] + .5) / 16
        g = np.exp(-d / 5.) * .95
        lila = np.array([5, 5, 5, 5, 5, 13, 14, 13, 8, 5, 5, 13, 13, 13, 15, 15], np.uint8)
        be = ~izz & (k != T) & (g > q)
        ki = np.where(be, lila[ki], ki)
        ej = np.where(be, np.where(k == 0, 5, lila[ej]), ej)
        szel = ~fem & (k != T) & (nd.distance_transform_edt(~fem) <= 1.2) if fem.any() else np.zeros(k.shape, bool)
        ki = np.where(szel, 15, ki)
        ej = np.where(szel, 13, ej)
    return ki.astype(np.uint8), ej.astype(np.uint8), moz


def palya():
    pad = 64
    v = Uzem(W, VIDEK * 8 + 2 * pad, 0, "obszidian")
    o = lambda t: int(VIDEK - t) * 8 + pad  # noqa: E731
    padlo(v)
    tajolt(v, o)
    for x, t in AGYUK:
        v.doboz(x - 3, o(t) - 27, 30, 30, 15, "arany", 2, a=.8, sarok=7)
        v.doboz(x, o(t) - 24, 24, 24, 17, "obszidian", 2, a=1.2, sarok=5)
        for j in range(o(t) // 8 - 4, o(t) // 8 + 1):       # a talapzat alatt nincs ér
            for i in range(x // 8 - 1, x // 8 + 4):
                v.moz[j, i] = -1
    ki, ej, moz = feny(v.kep(), v)
    a, ae, am = arena()
    n = 256 // KOR
    p = pad // 8
    return np.vstack([a] * n + [ki[pad:-pad]]), np.vstack([ae] * n + [ej[pad:-pad]]), np.vstack([am] * n + [moz[p:-p]])


def arena():
    """a kapun túl: két arany párkány közt a mélység"""
    h = KOR * 8
    v = Uzem(W, 3 * h, 0, "obszidian")
    padlo(v)
    for x in (16, 160):
        ertekek(v, 0, (x,), 3 * h)
    for i in range(3):
        melyseg(v, 52, i * h + 12, 88, 104)
        melyseg(v, 52, i * h + 140, 88, 104)
    k, e, m = feny(v.kep(), v)
    return k[h:2 * h], e[h:2 * h], m[KOR:2 * KOR]


FELHOK = [(2, 20), (1, 62), (12, 100), (2, 146), (12, 176), (3, 222), (12, 260), (2, 284), (12, 310), (3, 354), (12, 372), (2, 398), (12, 420), (3, 458), (12, 492),
          (2, 534), (12, 560), (3, 604), (12, 630), (2, 680), (12, 698), (3, 722), (12, 746), (2, 792), (12, 826), (3, 848)] + [
    (4, 896 + 128 * i + 40) for i in (0, 1)]
KOD = np.array([0, 1, 2, 5, 4, 5, 6, 13, 8, 1, 10, 13, 12, 13, 14, 15], np.uint8)      # ionizált köd: bíbor
KOD_EJ = np.array([0, 0, 2, 1, 4, 1, 6, 5, 8, 1, 10, 5, 12, 5, 14, 13], np.uint8)
HATTEREK = (0, 1, 2, 0, 1, 2, 0, 1, 2)          # viharfelhők, óriásgyűrűk, plazmaháló


def minden():
    elso = len(vilag.VEDETT)
    kep, ej, moz = palya()
    lyuk = (kep == T).any(1).reshape(SOR, 8).any(1)
    cella = np.zeros((SOR, W // 8), bool)
    f, be, s = vilag.felho()
    h, w = f.shape
    for x, t in FELHOK:
        y = SOR - t - h // 8
        szabad = moz[y:y + h // 8, x:x + w // 8] < 16
        m = np.repeat(np.repeat(szabad, 8, 0), 8, 1) & be
        kep[y * 8:y * 8 + h, x * 8:x * 8 + w][m] = KOD[f[m]]
        ej[y * 8:y * 8 + h, x * 8:x * 8 + w][m] = KOD_EJ[f[m]]
        cella[y:y + h // 8, x:x + w // 8] |= ((s.reshape(h // 8, 8, w // 8, 8) > .35).mean((1, 3)) > .5) & szabad
        c = moz[y:y + h // 8, x:x + w // 8]
        c[(c < 16) & be.reshape(h // 8, 8, w // 8, 8).any((1, 3))] = -1
    l = np.vstack([er_kep(0), kapu_kep(5), kapu_kep(6), jel_kep(1)])
    F = plazma_kep(0)
    for y, x in np.argwhere(moz >= 0):
        n = moz[y, x]
        if n < 16:
            q = F[n // 4 * 8:n // 4 * 8 + 8, n % 4 * 8:n % 4 * 8 + 8]
        else:
            n -= 16
            a, b = n // 4 * 16 + n % 4 // 2 * 8, n % 2 * 8
            q = l[a:a + 8, b:b + 8]
        kep[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = q
        ej[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = q
    maszk = np.zeros((SOR // 2, 3), np.uint8)
    for t, z in KAPUK.items():
        y = SOR - t - 2
        for i, c in enumerate(z):
            if c in "AB":
                maszk[y // 2, i // 4] |= (1 if c == "A" else 2) << (6 - 2 * (i % 4))
    return lyuk, kep, ej, cella, maszk, vilag.vedett_hely(vilag.VEDETT[elso:]), moz


# ---- a TVC saját képe: a Hold szíve felé ----------------------------------------------------------------------
def hatter(n):
    r = np.random.RandomState(90 + n)
    Y, X = np.mgrid[:240, :96].astype(float)
    q = (B4[Y.astype(int) % 4, X.astype(int) % 4] + .5) / 16
    z = nd.gaussian_filter(r.uniform(-1, 1, (240, 96)), (14, 7))
    z /= np.abs(z).max()
    z2 = nd.gaussian_filter(r.uniform(-1, 1, (240, 96)), (5, 2.5))
    z2 /= np.abs(z2).max()
    k = np.zeros((240, 96), np.uint8)
    if n == 0:                                  # viharfelhők a mélyben
        f = z * .9 + z2 * .35 + .15
        k = np.where(f > q * .9, 1, k)
        k = np.where(f - .45 > q * .8, 5, k)
    elif n == 1:                                # egymásba ágyazott óriásgyűrűk
        for cy, cx, m in ((70, 40, 1.), (190, 62, .8)):
            t = np.hypot(Y - cy, (X - cx) * 2) * m
            for a, b in ((92, 80), (66, 57), (40, 33), (17, 0)):
                fel = (np.arctan2(Y - cy, (X - cx) * 2) * 6 / np.pi) % 1
                be = (t < a) & (t > b)
                k = np.where(be & (fel > .08) & (.8 - (t - b) / (a - b) * .5 > q), 1, k)
                k = np.where(be & (np.abs(t - a) < 1.6) & (q < .7), 5, k)
            k = np.where((t < 9) & (q < .8), 13, k)
    else:                                       # plazmaháló
        a = np.sin(X * .16 + z * 5) + np.sin(Y * .07 + z2 * 2 + z * 4)
        e = np.abs(a)
        k = np.where(.9 - e > q, 1, k)
        k = np.where(.34 - e > q * .4, 5, k)
        k = np.where((e < .05) & (z > .1), 13, k)
    for _ in range(26):
        k[r.randint(0, 240), r.randint(0, 96)] = (13, 9, 7)[r.randint(3)]
    return k.astype(np.uint8)


# ---- sprite-ok ------------------------------------------------------------------------------------------------
def tuske(f):
    """szilánk: repülő arany nyílhegy, kristálymaggal"""
    def r(v):
        poli(v, ((12, 20.5), (6, 12), (2, 3), (9, 6), (12, 4)), 4, "arany", 1.05, 2.2)
        poli(v, ((12, 17), (9.4, 11), (12, 7)), 8, "ametiszt", 1.2, 1.2)
    k = gep(r)
    k[10 + f:12 + f, 11:13] = 15
    k[2:4, 11:13] = 13 if f else 15
    return k


def orszem(f):
    """lebegő maszk: két izzó szem"""
    def r(v):
        poli(v, ((12, 1), (12, 20.5), (7, 18), (3, 12), (2.4, 5), (6, 1.4)), 6, "arany", 1.0, 3)
        poli(v, ((12, 3), (12, 7), (9.6, 7), (9, 3)), 9, "ametiszt", 1.1, 1)
        for x in (.8, 19.2):
            v.cso(x + .4, 7, 9, 1.7, 4, True, "obszidian", 0)
    k = gep(r)
    k[9:12, 5:10] = k[9:12, 14:19] = 0
    k[10:12, 6:9] = k[10:12, 15:18] = 13 if f else 15
    k[15:17, 9:15] = 0
    return k


EJ_SPR = np.array([0, 1, 2, 1, 4, 1, 4, 7, 8, 1, 2, 3, 12, 13, 6, 15], np.uint8)


def spriteok():
    l = vilag.spriteok()
    e = [tuske(0), tuske(1), orszem(0), orszem(1)]
    l[10:18] = [EJ_SPR[k] for k in e] + e
    return l


if __name__ == "__main__":
    import sys
    import vilag5
    from vilag3 import elonezet
    elonezet(vilag5, sys.argv[1])
