"""Night Lightning: a próba világa - pálya, a TVC-háttérképek, felhő, sprite-ok. Minden kép számolt domborzat."""
import numpy as np
from domborzat import B4, EJ, EJ_FELHO, T, Vaszon, nd, zaj

W, SOR = 192, 256
H = SOR * 8


# ---- 32 x 32-es fémlapok ----------------------------------------------------------------------
def lap(v, x, y, f, z=8):
    """egy fémlap a z magasságú fedélzeten; f a fajtája"""
    a = (.80, .72, .88, .66)[f % 4]
    if f == 0:                                  # négy kis lemez, szegecsek
        for i in (0, 16):
            for j in (0, 16):
                v.doboz(x + i + .5, y + j + .5, 15, 15, z + 1, "acel", 1, a=(.80, .70)[(i + j) // 16 % 2])
        for i in (3, 13, 19, 29):
            for j in (3, 29):
                v.szegecs(x + i, y + j)
    elif f == 1:                                # szellőzőrács
        v.doboz(x + .5, y + .5, 31, 31, z + 1, "acel", 1, a=a)
        v.verem(x + 5, y + 5, 22, 22, 4, "sotet")
        for j in range(6, 26, 4):
            v.cso(x + 5, y + j, 22, 1.4, z - .5, karima=0)
    elif f == 2:                                # ventilátor
        v.doboz(x + .5, y + .5, 31, 31, z + 1, "acel", 1, a=a)
        v.kor(x + 16, y + 16, 13, z + 1.5, "gyuru", "burok", 3)
        s, t, X, Y = v.kor(x + 16, y + 16, 10.5, z, "godor", "sotet", 5, a=.55)
        szog = np.arctan2(Y, X)
        lapat = (t < 10) & (np.cos(5 * szog + t * .16) > -.1)
        v._tesz(s, lapat, z - 2.5 + np.sin(5 * szog + t * .16) * 1.6, "burok", .75)
        v.kor(x + 16, y + 16, 3, z - 1, "gomb", "burok", .7)
    elif f == 3:                                # csővezeték-csomópont
        v.doboz(x + .5, y + .5, 31, 31, z + .5, "sotet", 1, a=.8)
        v.cso(x, y + 5, 32, 3, z + 1, anyag="acel")
        v.cso(x, y + 14, 32, 2, z + 1, anyag="rozsda", karima=8)
        v.cso(x + 20, y, 32, 3.5, z + 2, True, "burok")
        v.doboz(x + 4, y + 21, 12, 9, z + 4, "acel", 1.5, a=.9)
        v.lampa(x + 7, y + 24, 2, 2, 12)
        v.lampa(x + 11, y + 24, 2, 2, 10)
    elif f == 4:                                # ajtó veszélysávval
        v.doboz(x + .5, y + .5, 31, 31, z + 1, "acel", 1, a=a)
        s, X, Y = v.resz(x + 3, y + 3, 26, 26)
        keret = (X > 0) & (X < 26) & (Y > 0) & (Y < 26)
        v._tesz(s, keret, z + 1.6, "sarga", .75)
        v._tesz(s, keret & ((X + Y) % 8 < 4), z + 1.6, "fekete", .4)
        v.doboz(x + 6, y + 6, 20, 20, z + 1, "acel", 1, a=.62)
        v.verem(x + 15.4, y + 6, 1.4, 20, 2.5, "sotet")
        for j in (10, 16, 22):
            v.verem(x + 7, y + j, 18, .7, 1)
    elif f == 5:                                # gépház: doboz, hűtőborda, lámpák
        v.doboz(x + .5, y + .5, 31, 31, z + 1, "acel", 1, a=a)
        v.doboz(x + 4, y + 4, 24, 15, z + 9, "burok", 2, a=.86)
        for i in range(7, 26, 3):
            v.verem(x + i, y + 7, 1.4, 9, 2.2, "sotet")
        v.doboz(x + 6, y + 23, 20, 5, z + 3, "acel", 1)
        for i, c in ((9, 14), (13, 14), (17, 12), (21, 14)):
            v.lampa(x + i, y + 25, 2, 1, c)
    elif f == 6:                                # nagy sima lemez hegesztéssel
        v.doboz(x + .5, y + .5, 31, 31, z + 1, "acel", 1, a=.74)
        v.doboz(x + 6, y + 6, 20, 20, z + 2, "acel", 1.2, a=.82, sarok=6)
        for i, j in ((3, 3), (29, 3), (3, 29), (29, 29)):
            v.szegecs(x + i, y + j)
    elif f == 7:                                # tartálysor
        v.doboz(x + .5, y + .5, 31, 31, z, "sotet", 1, a=.7)
        for i in (8, 24):
            for j in (8, 24):
                v.kor(x + i, y + j, 7, z + 3, "gomb", "burok", .9, a=.9)
                v.kor(x + i, y + j, 2, z + 9.5, "lap", "acel", a=.8)
        v.cso(x + 7, y + 14, 18, 2, z + 4, karima=0, anyag="rozsda")


def fedelzet(v, x, y, terv, z=8):
    """terv: sorok, minden szám egy 32-es lap; a szóköz üres"""
    for j, s in enumerate(terv):
        for i, c in enumerate(s):
            if c != " ":
                v.doboz(x + 32 * i, y + 32 * j, 32, 32, z, "acel", 0, a=.6)
                lap(v, x + 32 * i, y + 32 * j, int(c), z)


def kupola(v, x, y, r=30, z=8):
    v.doboz(x - 32, y - 32, 64, 64, z + 2, "acel", 2, a=.7, sarok=10)
    v.kor(x, y, r + 1, z + 3, "gyuru", "burok", 5)
    s, t, X, Y = v.kor(x, y, r - 4, z + 3, "gomb", "uveg", .62, a=.9)
    szog = np.arctan2(Y, X)
    borda = (t < r - 4) & ((np.abs(np.sin(4 * szog)) * t < 1.6) | (np.abs(t - r * .52) < .8))
    v._tesz(s, borda, v.z[s] + 1.2, "burok", .9)
    v.kor(x, y, 5, z + 3 + (r - 4) * .62, "gomb", "burok", .5)
    for i in range(8):
        a = i * np.pi / 4 + .39
        v.lampa(int(x + np.cos(a) * (r - 1.5)), int(y + np.sin(a) * (r - 1.5)), 2, 2, 14 if i % 3 else 12)


def leszallo(v, x, y, z=10):
    v.doboz(x, y, 64, 64, z, "acel", 2, a=.7, sarok=14)
    v.doboz(x + 3, y + 3, 58, 58, z + .8, "sotet", 1, a=.9, sarok=13)
    s, t, X, Y = v.kor(x + 32, y + 32, 24, z + .8, "lap", "acel", a=.62)
    v._tesz(s, np.abs(t - 21) < 1.6, z + .9, "sarga", .9)
    v._tesz(s, (np.abs(np.abs(X) - 7) < 2) & (np.abs(Y) < 11) | (np.abs(Y) < 1.8) & (np.abs(X) < 7), z + .9, "burok", 1.25)
    for i, j in ((9, 16), (16, 9), (54, 16), (46, 9), (9, 46), (16, 54), (54, 46), (46, 54)):
        v.lampa(x + i, y + j, 2, 2, 12)


def torony(v, x, y, w=24, h=24, z=22):
    v.doboz(x, y, w, h, z, "burok", 2.5, a=.86, sarok=5)
    v.doboz(x + 4, y + 4, w - 8, h - 8, z + 5, "acel", 1.5, a=.85)
    v.verem(x + 7, y + 7, w - 14, h - 14, 4, "sotet")
    for i in range(3, w - 4, 4):
        v.lampa(x + i, y + h - 2, 2, 1, 14)


def krater(v, x, y, r, mely=7):
    s, X, Y = v.resz(x - r * 1.5, y - r * 1.5, 3 * r, 3 * r)
    t = np.hypot(X - 1.5 * r, Y - 1.5 * r) / r
    v.z[s] += np.where(t < 1, (t * t - 1) * mely + 2.4, 2.4 * np.exp(-((t - 1) * 5) ** 2)) * (t < 1.5)


def rom(v, x, y, r=24, z=5):
    """ősi korong: a jelei csak villámfényben látszanak"""
    v.kor(x, y, r, z, "lap", "osi", a=.55)
    v.kor(x, y, r, z, "gyuru", "osi", 6, a=.8)
    v.kor(x, y, r * .55, z + .5, "gyuru", "osi", 4, a=.7)
    v.kor(x, y, r * .25, z, "gomb", "osi", .9)
    for i in range(8):
        a = i * np.pi / 4 + .2
        px, py = int(x + np.cos(a) * r * .66), int(y + np.sin(a) * r * .66)
        for dx, dy in (((0, 0), (1, 0), (2, 0), (0, 1), (0, 2)), ((0, 0), (1, 1), (2, 2), (0, 2)), ((1, 0), (0, 1), (2, 1), (1, 2)))[i % 3]:
            v.e[py + dy, px + dx] = 13


def oszlop(v, x, y, z=16):
    v.doboz(x, y, 16, 16, 6, "osi", 2, a=.7, sarok=4)
    v.kor(x + 8, y + 8, 6, z, "lap", "osi", a=.95, el=2.5)
    v.kor(x + 8, y + 8, 2.5, z, "godor", "osi", 5, a=.5)


def szakadek(v, y0, y1, mag, bal=26, jobb=26, melyseg=26):
    """a szikla letörik, a közepén lyuk: ott a TVC saját képe látszik"""
    r = np.random.RandomState(mag)
    s = slice(y0 * SSV, y1 * SSV)
    Y, X = v.Y[s], v.X[s]
    n = lambda k: np.interp(Y[:, 0], np.linspace(y0, y1, k), nd.gaussian_filter1d(r.uniform(-1, 1, k), .6))[:, None]  # noqa: E731
    vege = np.clip(np.minimum(Y - y0, y1 - Y) / 40, 0, 1)
    ferde = np.sin(vege * np.pi / 2) ** .7
    b, j = 96 - (96 - bal - 16 * n(9) - 4 * n(40)) * ferde, 96 - (96 - jobb - 16 * n(9) - 4 * n(40)) * ferde
    d = np.minimum(X - b, W - j - X) + v.csempez(ZAJ_F)[s] * 3
    le = np.clip(d, 0, None)
    lep = np.where(le < 5, le * 1.1, np.where(le < 10, 6 + (le - 5) * .3, 8 + (le - 10) * 3))
    v.z[s] -= np.where(d > 0, lep, 0)
    v.lyuk[s] |= le > 15


SSV = 4
ZAJ_K = zaj(5, 64, 4, 2, .5)
ZAJ_F = zaj(9, 64, 5, 5, .55)
ZAJ_G = zaj(21, 64, 6, 9, .7)


def akna(v, x, y, w, h):
    """keretes nyílás a fedélzeten"""
    v.doboz(x - 6, y - 6, w + 12, h + 12, 13, "burok", 2, a=.8, sarok=6)
    s, X, Y = v.resz(x - 3, y - 3, w + 6, h + 6)
    be = (X > 0) & (X < w + 6) & (Y > 0) & (Y < h + 6)
    v._tesz(s, be, 13, "sarga", .8)
    v._tesz(s, be & ((X + Y) % 8 < 4), 13, "fekete", .3)
    s, X, Y = v.resz(x, y, w, h)
    d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y))
    v._tesz(s, d > 0, 10 - d * 4, "sotet", .8)
    v.lyuk[s] |= d > 3


def hid(v, y, x0=0, x1=W, z=12):
    v.doboz(x0, y, x1 - x0, 16, z, "acel", 1.5, a=.75)
    v.verem(x0, y + 4, x1 - x0, 8, 1.6, "sotet", .8)
    for x in range(x0, x1, 8):
        v.doboz(x + 1, y + 4, 2, 8, z, "acel", .7, a=.8)
    for x in range(x0 + 7, x1 - 4, 32):
        v.lampa(x, y + 1, 2, 2, 14)
        v.lampa(x, y + 13, 2, 2, 12)


def palya():
    """-> a pálya képe villámfényben, a felhőképpontok maszkja"""
    pad = 64
    v = Vaszon(W, H + 2 * pad, 0, "ko")
    k, f, g = (v.csempez(q) for q in (ZAJ_K, ZAJ_F, ZAJ_G))
    v.z = (k * 7 + (1 - np.abs(f)) ** 3 * 2.2 + g * .5).astype(np.float32)
    v.a[:] = .62 + .10 * k
    o = lambda sor: sor * 8 + pad  # noqa: E731
    # A: sziklás felszín, leszállóhely (255..224: innen indul)
    for x, y, r in ((30, 6, 14), (150, 10, 20), (96, 18, 9), (170, 25, 10), (40, 28, 18)):
        krater(v, x, o(222) + y * 8, r)
    leszallo(v, 96, o(236))
    leszallo(v, 24, o(228))
    v.cso(0, o(246) + 3, 192, 5, 3)
    v.cso(0, o(248), 192, 3, 3, anyag="rozsda")
    v.cso(56, o(236), 80, 4, 3, True, "burok")
    torony(v, 48, o(243))
    torony(v, 136, o(247), 32, 24)
    # B: szakadék hidakkal
    szakadek(v, o(190), o(221), 3)
    hid(v, o(200))
    v.cso(0, o(210), 192, 6, 8)
    v.cso(0, o(212), 192, 3, 8, anyag="rozsda")
    v.cso(64, o(188), 100, 5, 2, True, "burok")
    # C: a telep
    fedelzet(v, 0, o(154), ("006160", "160053", "600610", "470060", "060646", "510300", "0 6004", "6 10 0"))
    kupola(v, 64, o(162))
    kupola(v, 144, o(174), 30)
    torony(v, 8, o(168))
    torony(v, 80, o(178), 32, 32, 24)
    v.cso(96, o(161), 96, 4, 14, anyag="burok")
    # D: nyitott gépakna a fedélzetben
    fedelzet(v, 0, o(122), ("036150", "160365", "600060", "450610", "600006", "206061", "510603", "060156"))
    akna(v, 28, o(126), 136, 56)
    akna(v, 28, o(137), 64, 80)
    akna(v, 108, o(137), 56, 80)
    v.cso(52, o(134), 124, 6, 16, True, "burok")
    v.cso(0, o(129), 192, 4, 17, anyag="rozsda")
    v.cso(132, o(122), 224, 4, 15, True, "acel")
    # E: szikla, ősi romok
    for x, y, r in ((160, 92, 22), (30, 118, 16), (176, 112, 10), (60, 90, 12)):
        krater(v, x, o(y), r)
    rom(v, 96, o(104), 40)
    for x, y in ((24, 98), (24, 108), (152, 98), (152, 108), (56, 93), (120, 93), (56, 114), (120, 114)):
        oszlop(v, x, o(y))
    rom(v, 40, o(88), 20)
    # F: ősi szakadék
    szakadek(v, o(56), o(86), 11, 34, 22)
    v.doboz(80, o(56), 32, 248, 9, "osi", 3, a=.72)
    for i in range(7):
        v.verem(88, o(58) + i * 32, 16, 16, 2, "osi", .6)
        for q in range(5):
            v.e[o(58) + i * 32 + 4 + q * 2, 92 + (q * i) % 5:95 + (q * i) % 5 + 2] = 13
    v.doboz(0, o(70), 192, 24, 11, "osi", 3, a=.7)
    rom(v, 96, o(71) + 4, 26, 13)
    # G: finomító
    fedelzet(v, 0, o(2), ("077516", "177060", "360160", "061770", "510774", "600061", "0605 0"))
    for x, y in ((40, 34), (96, 34), (152, 34), (64, 42), (120, 42)):
        v.kor(x, o(y) + 8, 25, 6, "lap", "acel", a=.7)
        v.kor(x, o(y) + 8, 22, 9, "gomb", "burok", .8, a=.88)
        v.kor(x, o(y) + 8, 14, 21, "gyuru", "acel", 2.5)
        v.lampa(x - 1, o(y) + 7, 2, 2, 12)
    v.cso(0, o(38) + 4, 192, 4, 9, anyag="rozsda")
    kupola(v, 128, o(10), 30)
    leszallo(v, 0, o(22), 12)
    torony(v, 96, o(24), 40, 32, 26)
    # az eleje és a vége összeér
    q = pad * SSV
    for t in (v.z, v.m, v.a, v.lyuk):
        t[:q], t[-q:] = t[-2 * q:-q].copy(), t[q:2 * q].copy()
    return v.kep()[pad:-pad]


# ---- ionfelhő -------------------------------------------------------------------------------------
def felho(w=80, h=56):
    """-> kép, maszk, sűrűség: gomolygó, belülről derengő felhő; egy része lyuk, ott a mögötte lévő sejthető"""
    v = Vaszon(w, h, -20, "osi")
    r = np.random.RandomState(12)
    z = np.full(v.z.shape, -20.)
    for i in range(46):
        a, t = r.uniform(0, 2 * np.pi), r.uniform(0, 1) ** .6
        x, y = w / 2 + np.cos(a) * t * (w / 2 - 12), h / 2 + np.sin(a) * t * (h / 2 - 11)
        q = (13 - 5 * t) * r.uniform(.75, 1.15)
        d2 = (v.X - x) ** 2 + ((v.Y - y) * 1.15) ** 2
        z = np.maximum(z, np.sqrt(np.clip(q * q - d2, 0, None)) * .9 + (1 - t) * 7 - np.where(d2 < q * q, 0, 99))
    be = z > -20
    sima = nd.gaussian_filter(np.where(be, z, -2), 5)
    gy, gx = np.gradient(sima, .25)
    k = lambda q: q.reshape(h, 4, w, 4).mean((1, 3))  # noqa: E731
    feny = k(.44 + (gx + gy) * .24 + sima * .014)
    s = k(np.clip(nd.gaussian_filter(be.astype(float), 11) * 1.7 - .55, 0, 1))
    Y, X = np.mgrid[:h, :w]
    b = B4[Y % 4, X % 4]
    q = (b + .5) / 16
    j = np.interp(feny, (.1, .32, .55, .85, 1.15), range(5))
    j = np.clip(np.floor(j) + (j % 1 > .5 + (q - .5) * .8), 0, 4).astype(int)
    ki = np.array((1, 5, 5, 13, 15))[j]
    ki[(s > .3) & np.isin(b, (0, 1, 2)) | (j < 2) & np.isin(b, (3, 4, 5, 8))] = T
    return ki, s > q * .9, s


FELHOK = ((9, 198), (12, 158), (4, 124), (11, 98), (3, 58), (12, 26), (5, 232))


def felhokkel(kep):
    """rárakja a felhőket -> nappali kép, éjszakai kép, a cellák felhők-e"""
    kep = kep.copy()
    ej = EJ[kep]
    cella = np.zeros((SOR, W // 8), bool)
    f, be, s = felho()
    h, w = f.shape
    for x, y in FELHOK:
        r = kep[y * 8:y * 8 + h, x * 8:x * 8 + w]
        r[be] = f[be]
        ej[y * 8:y * 8 + h, x * 8:x * 8 + w][be] = EJ_FELHO[f[be]]
        cella[y:y + h // 8, x:x + w // 8] |= (s.reshape(h // 8, 8, w // 8, 8) > .35).mean((1, 3)) > .5
    return kep, ej, cella


# ---- a TVC saját képe: a mélység. 96 x 240 széles képpont -----------------------------------------
def hatter(n):
    v = Vaszon(W, 304, -30, "sotet")
    Y = v.Y
    if n == 0:                                  # gépcsarnok a hasadék alján
        for y in range(0, 304, 38):
            v.doboz(0, y, 192, 34, -28, "sotet", 2, a=.62)
            v.cso(0, y + 8, 192, 6, -26, anyag="acel", karima=24, a=.7)
        for x, r in ((34, 15), (100, 20), (164, 12)):
            v.cso(x - r, 0, 304, r, -20, True, "acel", 48, a=.75)
        for y in (60, 160, 250):
            v.cso(0, y, 192, 9, -6, anyag="rozsda", karima=32, a=.8)
            for x in (66, 130):
                v.kor(x, y + 9, 13, 2, "gyuru", "acel", 5)
    elif n == 1:                                # reaktorakna: gyűrűk, középen izzás
        for i, r in enumerate(range(150, 20, -14)):
            v.kor(96, 150, r, -30 - i * 5, "lap", "acel", a=.85 - i * .035, el=4)
            v.kor(96, 150, r, -29 - i * 5, "gyuru", "sotet", 4)
        for a in range(12):
            q = a * np.pi / 6
            for t in range(34, 140, 4):
                v.kor(96 + np.cos(q) * t, 150 + np.sin(q) * t, 3.4, -28 - (150 - t) * .28, "gomb", "acel", .9, a=.8)
    else:                                       # az ősi város
        r = np.random.RandomState(8)
        for y in range(0, 304, 32):
            for x in range(0, 192, 24):
                z = -30 + r.randint(0, 5) * 6
                v.doboz(x + 1, y + 1, 22, 30, z, "osi", 3, a=.8, sarok=r.randint(0, 9))
                v.verem(x + 7, y + 8, 10, 14, 5, "osi", .5)
        for x in (52, 140):
            v.cso(x, 0, 304, 7, -8, True, "osi", 24, a=.8)
    v.a *= .50
    k = v.kep(kor=.30, ero=.8, szeles=2)
    X, Y = np.meshgrid(np.arange(0, 192, 2), np.arange(304))
    q = (B4[Y % 4, X // 2 % 4] + .5) / 16
    if n == 1:
        t = np.hypot(X - 96, Y - 150)
        iz = np.interp(t, (0, 16, 26, 48), (4, 3, 2, 0))
        k = np.where(iz > .02, np.where(iz > 1, np.array((0, 4, 12, 14, 15))[np.clip(np.floor(iz) + (iz % 1 > q), 0, 4).astype(int)], np.where(iz > q, 4, k)), k)
    r = np.random.RandomState(n)
    for _ in range(46):                         # távoli fények
        y, x = r.randint(0, 300), r.randint(0, 95)
        k[y:y + 1 + (n == 2), x] = ((14, 14, 12), (12, 14, 4), (13, 11, 13))[n][r.randint(3)]
    k[k == T] = 0
    # a mélység sötétebb, mint a felszín: a világos színek egy fokkal lejjebb
    k = np.array([0, 1, 2, 3, 4, 5, 4, 3, 0, 1, 10, 3, 12, 13, 14, 15])[k]
    return k[32:272].astype(np.uint8)


# ---- sprite-ok, 24 x 21 ------------------------------------------------------------------------------
def szeli(k):
    """fekete körvonal, hogy bármilyen talajon látszódjon"""
    be = np.pad(k != T, 1)
    kor = (be[:-2, 1:-1] | be[2:, 1:-1] | be[1:-1, :-2] | be[1:-1, 2:]) & (k == T)
    k = k.copy()
    k[kor] = 0
    return k


def gep(rajz, **kw):
    v = Vaszon(24, 21, 0, "burok")
    v.lyuk[:] = True
    rajz(v)
    kw = {"kor": .34, "ero": .5, "arnyhossz": 6, **kw}
    return szeli(v.kep(**kw))


def poli(v, pontok, z, anyag, a=1., el=1.6, tukor=True):
    """domború sokszög (óramutató szerint), tükrözve is"""
    for t in ((False, True) if tukor else (False,)):
        p = np.array(pontok, float)
        if t:
            p[:, 0] = 24 - p[:, 0]
            p = p[::-1]
        d = np.full(v.z.shape, 99.)
        for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
            l = np.hypot(x1 - x0, y1 - y0)
            d = np.minimum(d, ((x1 - x0) * (v.Y - y0) - (y1 - y0) * (v.X - x0)) / l)
        s = (slice(None), slice(None))
        v._tesz(s, d > 0, z - np.clip(el - d, 0, None) * .9, anyag, a)


def wisp(dol, lang):
    """dol: -1 (balra dől) .. 1 (jobbra): a lefelé forduló oldal rövidebb és sötétebb, a felemelt nagyobb és világosabb"""
    def r(v):
        def oldal(q):                               # q: -1 bal, 1 jobb -> (szélesség, világosság, magasság)
            le = q * dol
            return (1 - .36 * le, 1 - .42 * le, -1.6 * le) if le > 0 else (1 + .05 * le, 1 - .22 * le, -1.4 * le)
        kx = 12 + dol * 1.1                         # a törzs a lefelé forduló oldal felé látszik
        for q in (-1, 1):
            w, a, m = oldal(q)
            X = lambda x: kx + q * (12 - x) * w  # noqa: E731
            for pont, z, sz, el in ((((11, 6), (12, 6), (12, 16), (3, 17), (1.5, 14.5)), 2, .72, 1.6),
                                    (((8, 9), (10, 9), (8, 14), (5, 15)), 2.8, .8, 1)):
                p = [(X(x), y) for x, y in pont]
                poli(v, p if q < 0 else p[::-1], z + m, "hajo", sz * a, el, False)
            sx = np.clip(X(3.2), 1.9, 22.1)
            for y0, h in ((3.5, 6), (12, 6.5)):     # hajtóművek
                hw = 1.9 * (1 - .32 * max(0, q * dol) + .12 * max(0, -q * dol))
                v.cso(sx - hw, y0, h, hw, 3 + m, True, "hajo", 0, .8 * a)
                v.kor(sx, y0 + .6, hw * .8, 5.5 + m, "lap", "uveg", a=1.1 * a, el=.5)
            b, e = sorted((sx, kx))
            v.cso(b, 6.2, e - b, .9, 2 + m, anyag="hajo", karima=0, a=a)
        s, X, Y = v.resz(0, 0, 24, 21)
        t = np.hypot((X - kx) / 2.7, (Y - 10) / 9.5)                                      # törzs
        v._tesz(s, t < 1, 4 + 4 * np.sqrt(np.clip(1 - t * t, 0, None)) - dol * (X - kx) * .9, "hajo", .84)
        cx = kx + dol * 1.2
        t = np.hypot((X - cx) / 1.9, (Y - 6.8) / 3.2)
        v._tesz(s, t < 1, 9 + 2 * np.sqrt(np.clip(1 - t * t, 0, None)), "uveg", .95)
        v._tesz(s, (np.abs(X - cx) < .9) & (np.abs(Y - 14) < 1.9), 10, "osi", 1.2)
    k = gep(r)
    for q in (-1, 1):
        cx = int(np.clip(12 + dol * 1.1 + q * 8.8 * (1 - .36 * max(0, q * dol) + .05 * min(0, q * dol)), 1.9, 22.1) - .5)
        for d, c in ((0, 15), (1, 13 if lang else 5)) + (((2, 5),) if lang else ()):
            if 18 + d < 21:
                k[18 + d, cx:cx + 2 - (d == 2)] = c
    return k


def szilank(_):
    def r(v):
        poli(v, ((12, 1), (12, 19), (10.5, 17), (.6, 5), (2, 1.5), (8, 5)), 3, "burok", .8, 2.4)
        poli(v, ((3, 3), (5, 5), (9.5, 13), (7.5, 12)), 4.4, "osi", 1.1, 1)
        v.kor(12, 8.5, 3.4, 4.5, "gyuru", "burok", 1.6)
    k = gep(r)
    k[7:10, 11:13] = 12
    k[8, 11:13] = 14
    return k


def gyuru(f):
    def r(v):
        s, t, X, Y = v.kor(12, 10.5, 9.4, 3, "gyuru", "burok", 5.4)
        a = np.arctan2(Y, X) + f * np.pi / 6
        v._tesz(s, (t < 9.9) & (t > 3.6) & (np.abs(np.sin(1.5 * a)) < .28), 6, "osi", 1.05)
        v.kor(12, 10.5, 3, 3, "gomb", "osi", 1)
    k = gep(r)
    k[10:12, 11:13] = 15
    return k


def robban(f):
    r = np.random.RandomState(40 + f)
    Y, X = np.mgrid[:21, :24].astype(float)
    n = nd.gaussian_filter(r.uniform(-1, 1, (21, 24)), 1) * 3.4
    t = np.hypot(Y - 10, X - 11.5) + n * (1 + f)
    v = (5.2, 9.5, 11)[f] - t
    if f == 2:
        v = np.minimum(v, t - 5.5)
    q = (B4[Y.astype(int) % 4, X.astype(int) % 4] + .5) / 16
    j = np.clip(v / (1.2, 1.9, 1.5)[f] + q - .5, -1, 4)
    k = np.array((T, 4, 12, 14, 15, 15))[np.clip(np.floor(j) + 1, 0, 5 if f < 2 else 3).astype(int)]
    return k.astype(np.uint8)


def muszer():
    """a kijelző háttere, 32 x 240 széles képpont"""
    v = Vaszon(64, 240, 0, "sotet")
    v.doboz(0, 0, 64, 240, 4, "acel", 2, a=.62)
    for y, h in ((10, 36), (52, 36), (94, 36), (136, 24), (192, 40)):   # pont, Arc, fegyver, hajók, cím
        v.doboz(0, y, 64, h, 6, "acel", 1.5, a=.8, sarok=3)
        v.verem(2, y + 3, 60, h - 6, 5, "fekete", 0)
    for y in (5, 49, 91, 133, 188, 235):
        for x in (6, 57):
            v.kor(x, y, 1.6, 5.5, "lap", "burok", el=.8)
    for y in range(166, 184, 4):                                        # szellőző
        v.verem(10, y, 44, 2, 4, "fekete", .5)
    return v.kep(szeles=2, ero=.6).astype(np.uint8)


def spriteok():
    from grafika import felirat, golyo, kapszula, loves, mag, raketa, sorozat, villam
    ej = lambda k: np.where(k == 13, 5, EJ[k]).astype(np.uint8)  # noqa: E731
    e = [szilank(0), szilank(1), gyuru(0), gyuru(1)]
    l = [wisp(d / 2, f) for d in range(-2, 3) for f in (0, 1)]              # 0-9
    l += [ej(k) for k in e] + e                                             # 10-17
    l += [robban(f) for f in range(3)]                                      # 18-20
    l += [villam(i, f) for i in range(4) for f in (0, 1)]                   # 21-28
    l += [loves(n) for n in range(4)] + [sorozat(n) for n in (0, 1)]        # 29-32 Pulse, 33-34 Scatter
    l += [raketa(d) for d in (-1, 0, 1)] + [golyo(f) for f in (0, 1)]       # 35-37 Seeker, 38-39 ellenséges
    l += [mag(f) for f in (0, 1)] + [kapszula(n, f) for n in range(3) for f in (0, 1)]          # 40-41, 42-47
    l += felirat("GAME OVER", 3, 15, 13, 3) + felirat("PRESS FIRE", 2, 11, 3, 5)  # 48-51, 52-55
    assert len(l) == 56
    return [szeli(k) if 29 <= i < 48 else k for i, k in enumerate(l)]
