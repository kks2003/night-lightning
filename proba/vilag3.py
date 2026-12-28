"""Night Lightning: a harmadik pálya, a Methane Sea világa: hullámzó metántenger, jégtáblák, úszó fúrótornyok, hajóroncsok, sziklák, ősi kapu.
A tenger csempéi mozognak (elo.asm), és félig átlátszók: alattuk a TVC saját képe a mélység."""
import numpy as np
import domborzat
from domborzat import B4, T, Vaszon, nd
import vilag
from vilag import SOR, VIDEK, W, KOR, ZAJ_F, ZAJ_G, ZAJ_K, fedelzet, gep, hid, kupola, leszallo, oszlop, poli, radar, rom, szeli, talapzat, torony
from vilag2 import ko, kristaly

for nev, a in {
    "jeg": ((1, 3, 11, 7, 15), (.08, .34, .70, .90, 1.02)),
    "szirt": ((0, 1, 3, 7, 11), (.10, .40, .74, 1.12, 1.45)),
    "narancs": ((0, 4, 6, 14, 15), (.05, .28, .58, .98, 1.3)),
}.items():
    domborzat.ANYAG[nev] = a
    if nev not in domborzat.NEVEK:
        domborzat.NEVEK.append(nev)

SZIKLA, SZIKLA_SULY = (1, 3, 11, 0, 7, 15), .5
HATTEREK = (0, 1, 2)                            # elsüllyedt gépek, víz alatti város, a Leviatán árnyéka
FORRAS = ("vilag3.py", "vilag2.py", "vilag.py", "domborzat.py", "csempe.py")
EJ = np.array([0, 0, 0, 1, 0, 1, 4, 3, 8, 1, 2, 3, 12, 5, 14, 11], np.uint8)
MOZGO = 32                                      # ennyi hely a mozgó csempéké, a végén
LAP_W, LAP_H, FAZIS = 64, 32, 8                 # a hullám mintája
# bójákon, mólókon ülő lövegek
AGYUK = ((84, 62), (20, 96), (148, 104), (84, 138), (28, 176), (140, 184), (84, 214), (24, 250), (144, 262), (84, 318), (28, 352), (140, 360),
         (84, 398), (20, 432), (148, 446), (40, 506), (128, 514), (84, 590), (20, 624), (148, 636), (84, 678), (36, 716), (132, 728), (84, 790), (84, 850))


# ---- a hullám ------------------------------------------------------------------------------------------------
def hullam_kep(p, ejjel=False):
    Y, X = np.mgrid[:LAP_H, :LAP_W].astype(float)
    x, y, i = X / LAP_W, Y / LAP_H, p / FAZIS
    w = 2 * np.pi
    f = lambda kx, ky, m, d, a: a * np.sin(w * (kx * x + ky * y - m * i) + d)  # noqa: E731
    torz = f(1, 1, 1, 0, .11) + f(2, -1, 1, 1.3, .07)           # a tarajok kanyarognak
    a = np.sin(w * (2 * y + 1 * x - i) + torz * 9)
    b = np.sin(w * (3 * y - 2 * x - i) + 2.1 + torz * 7)
    c = np.sin(w * (2 * y + 4 * x + i) + 4.)
    h = .62 * a + .55 * b + .28 * c + f(5, 3, -1, .7, .16) + f(-7, 4, 1, 2, .12)
    q = (B4[Y.astype(int) % 4, X.astype(int) % 4] + .5) / 16
    v = np.interp(h, (-1.6, -.45, .30, .75, 1.12, 1.35), (0, 0, 1.0, 2.0, 3.0, 4.0)) + (q - .5) * .75
    k = np.array((T, 1, 3, 11, 15), np.uint8)[np.clip(np.round(v), 0, 4).astype(int)]
    # a taraj árnyékos oldala: sötétkék
    return EJ[k] * (k != T) + T * (k == T) if ejjel else k


def mozgo_csempek():
    """-> 16 KB: fázisonként 32 éjszakai és 32 nappali csempe"""
    import csempe
    ki = b""
    for p in range(FAZIS):
        for e in (True, False):
            k = hullam_kep(p, e).astype(np.uint8)
            ki += csempe.negyes(csempe.szeletel(k).reshape(-1, 64))
    assert len(ki) == 16384
    return ki


# ---- a tárgyak -----------------------------------------------------------------------------------------------
def tabla(v, x, y, r, mag, z=5, anyag="jeg", nyujt=1.):
    """úszó jégtábla: szabálytalan sokszög, letört perem, repedések"""
    rs = np.random.RandomState(mag)
    s, X, Y = v.resz(x - r * 1.5, y - r * 1.5, 3 * r, 3 * r)
    X, Y = X - r * 1.5, (Y - r * 1.5) / nyujt
    n = 7 + mag % 3
    d = np.full(X.shape, 99.)
    for i in range(n):
        a = 2 * np.pi * i / n + rs.uniform(-.3, .3)
        d = np.minimum(d, r * rs.uniform(.78, 1.08) - X * np.cos(a) - Y * np.sin(a))
    d += v.csempez(ZAJ_F)[s] * 2
    zz = z + np.interp(d, (0, 2.5, 4, 9), (-3.4, -.6, 0, .4)) + v.csempez(ZAJ_K)[s] * 1.6
    v._tesz(s, d > 0, zz, anyag, .92)
    for _ in range(2 + r // 14):
        a, e = rs.uniform(0, np.pi), rs.uniform(-r * .4, r * .4)
        t = np.abs(X * np.cos(a) + Y * np.sin(a) - e + 3 * np.sin((X * np.sin(a) - Y * np.cos(a)) * .22 + mag))
        m = (t < .8) & (d > 1.5)
        v.z[s] -= np.where(m, 2.2, 0)
        v.a[s] = np.where(m, .45, v.a[s])


def szirt(v, x, y, r, mag, z=20, ho=True):
    """meredek sziklasziget, a teteje jeges"""
    rs = np.random.RandomState(mag)
    s, X, Y = v.resz(x - r * 1.6, y - r * 1.6, 3.2 * r, 3.2 * r)
    X, Y = X - r * 1.6, Y - r * 1.6
    t = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    R = r * (1 + sum(rs.uniform(.04, .13) * np.sin(k * a + rs.uniform(0, 6)) for k in (2, 3, 4, 5, 7)))
    g = v.csempez(ZAJ_F)[s]
    d = 1 - t / R + g * .07
    zz = np.interp(d, (0, .10, .18, .34, .42, .62, .70, 1), (0, 4, 4.6, 10, 10.8, z * .86, z * .9, z)) + (1 - np.abs(g)) ** 4 * 2.4
    v._tesz(s, d > 0, zz, "szirt", .95)
    if ho:
        v._tesz(s, d > .60 + g * .14, zz + .8, "jeg", .98)


def boja(v, x, y):
    v.kor(x, y, 9, 4, "gyuru", "narancs", 5, .95)
    v.kor(x, y, 5, 6, "lap", "acel", a=.8)
    v.kor(x, y, 2.4, 9, "gomb", "piros", 1)


def uszo(v, x, y, w, h, z=8):
    """pontonkeret a fedélzet alá: két hengeres úszótest oldalt, lökhárítók"""
    for q in (x - 5, x + w - 4):
        v.cso(q, y - 4, h + 8, 4.5, z - 6, True, "narancs", 16, a=.95)
    v.doboz(x, y, w, h, z, "acel", 1.5, a=.62)


def furosziget(v, x, y, terv, torony_=(16, 16), cs=True):
    """úszó fúrótorony: fedélzet pontonokon, a közepén rácsos torony, daru"""
    w, h = 32 * max(map(len, terv)), 32 * len(terv)
    uszo(v, x, y, w, h)
    fedelzet(v, x, y, terv, 8)
    if torony_:
        a, b = x + torony_[0], y + torony_[1]
        v.doboz(a - 14, b - 14, 28, 28, 12, "sotet", 2, a=.9, sarok=5)
        for d in (-13, 9):
            v.doboz(a + d, b - 14, 4, 28, 22, "narancs", 1, a=.95)
            v.doboz(a - 14, b + d, 28, 4, 24, "narancs", 1, a=.95)
        v.kor(a, b, 6, 20, "gyuru", "burok", 3)
        v.kor(a, b, 3, 26, "gomb", "piros", .8)
    if cs:                                      # égő fáklya konzolon
        v.cso(x + w - 2, y + 6, 18, 2, 10, karima=6)
        v.kor(x + w + 17, y + 8, 4, 12, "gyuru", "burok", 2)
        v.lampa(x + w + 16, y + 7, 2, 2, 14)
        v.lampa(x + w + 16, y + 5, 1, 2, 12)


def tanker(v, x, y, h=176, w=46, mag=0):
    """tartályhajó, orrával fölfelé; x: a közepe"""
    s, X, Y = v.resz(x - w / 2, y, w, h)
    fel = w / 2 * np.clip(np.interp(Y, (0, 10, 26, 44, h - 14, h), (.05, .42, .82, 1, 1, .82)), 0, 1)
    d = fel - np.abs(X - w / 2)
    be = (Y > 0) & (Y < h) & (d > 0)
    v._tesz(s, be, 7 - np.clip(3 - d, 0, None) * 1.3, "piros", .72)
    be = (Y > 7) & (Y < h - 4) & (d > 4)
    v._tesz(s, be, 8.5 - np.clip(6 - d, 0, None) * .6, "acel", .60)
    for i in range(3):                          # gömbtartályok
        cy = y + 50 + i * 32
        v.kor(x, cy, 14.5, 9, "gyuru", "sotet", 4, .9)
        v.kor(x, cy, 12.5, 9, "gomb", "narancs" if (i + mag) % 3 == 1 else "burok", .8, .95)
        v.doboz(x - 14, cy - 1, 28, 2, 20, "acel", .8, a=.9)
    v.cso(x - 1.5, y + 22, h - 60, 1.6, 20, True, "sarga", 0, a=.8)
    v.doboz(x - 17, y + h - 34, 34, 20, 18, "burok", 2, a=.92, sarok=4)
    v.doboz(x - 22, y + h - 28, 44, 7, 21, "burok", 1.5, a=.85)
    for i in range(-15, 15, 5):
        v.lampa(x + i, y + h - 16, 3, 1, 14)
    v.kor(x, y + h - 9, 4, 14, "gyuru", "sotet", 2)
    v.lampa(x - 1, y + 14, 2, 2, 12)


def cso_uszo(v, y, x0=0, x1=W, anyag="narancs"):
    """vezeték a vízen, úszókon"""
    for x in range(x0 + 12, x1, 32):
        v.doboz(x - 7, y - 5, 14, 20, 3, "sotet", 2, a=.95, sarok=4)
    v.cso(x0, y, x1 - x0, 5, 4, anyag=anyag, karima=32, a=.95)


def molo(v, y0, y1, x, w=32, z=8):
    """hosszú móló, függőlegesen"""
    for y in range(int(y0) // 32 * 32, int(y1) + 1, 32):
        for q in (x - 3, x + w - 5):
            v.kor(q + 4, y + 16, 5, 6, "gomb", "sotet", .6)
    v.doboz(x, y0, w, y1 - y0, z, "acel", 1.5, a=.66)
    for y in range(int(y0) // 8 * 8, int(y1), 8):
        v.verem(x + 3, y, w - 6, 1, 1.6)
    v.cso(x + 3, y0, y1 - y0, 2, z, True, "rozsda", 32)
    for y in range(int(y0) // 64 * 64 + 9, int(y1) - 2, 64):
        v.lampa(x + w - 4, y, 2, 2, 14)


def bordak(v, x, y, n=6, dx=0):
    """ősi, félig elsüllyedt hajó bordái"""
    for i in range(n):
        q = 26 * np.sin((i + 1) / (n + 1) * np.pi) + 6
        v.cso(x - q + i * dx, y + i * 16, 2 * q, 3, 4 + (i % 2), anyag="osi", karima=0, a=.95)
    v.cso(x - 4, y - 10, n * 16 + 14, 4, 6, True, "osi", 16, a=.85)


def part(v, o, terv, mag=0):
    """összefüggő jégmező a két szélen: (t, bal, jobb); 0: nyílt víz; 192-nél szélesebb együtt: végig szárazföld"""
    t = [q[0] for q in terv]
    tt = (o(0) - v.Y[:, :1]) / 8

    def szel(j):
        q = np.interp(tt, t, [q[j] for q in terv]) / 8
        n = np.floor(q)
        return 8 * (n + np.clip((q - n - .5) * 6 + .5, 0, 1))
    b, j = szel(1), szel(2)
    d = np.maximum(b - v.X, j - (W - v.X)) + v.csempez(ZAJ_F) * 5 + v.csempez(ZAJ_K) * 6
    k = v.csempez(ZAJ_K)
    r = 1 - np.abs(v.csempez(ZAJ_F))
    zz = np.interp(d, (0, 2, 4, 11, 14, 60), (0, 3.4, 4, 4.6, 7.4, 8.5)) + k * 2.4 - np.where(d > 5, (r > .955) * 2.6, 0)
    be = (d > 0) & ((b > 1) | (j > 1))
    g = v.csempez(ZAJ_G)
    v._tesz((slice(None), slice(None)), be, zz, "jeg", np.interp(d, (0, 4, 10, 13, 40), (.72, .66, .70, .98, .90)) + k * .10 + g * .10)
    v.a = np.where(be & (d > 5) & (r > .955), .5, v.a)


def tajolt(v, o):
    """o(t): a t. sor alja képpontban"""
    # ---- 1. a kikötő
    part(v, o, ((-20, 70, 60), (6, 74, 58), (22, 40, 40), (34, 0, 20), (48, 0, 0)))
    molo(v, o(40), o(-9), 80)
    fedelzet(v, 0, o(12), ("06", "50"))
    fedelzet(v, 128, o(15), ("60", "05"))
    kupola(v, 30, o(20))
    torony(v, 134, o(24), 32, 24)
    leszallo(v, 64, o(46))
    tanker(v, 150, o(54), 176, 46, 0)
    boja(v, 40, o(38))
    tabla(v, 22, o(48), 17, 1)
    # ---- 2. nyílt tenger, vezeték, fúrószigetek
    cso_uszo(v, o(64))
    boja(v, 48, o(74))
    boja(v, 150, o(78))
    furosziget(v, 32, o(94), ("06", "51"), (32, 24))
    tabla(v, 158, o(92), 24, 2)
    tabla(v, 128, o(100), 12, 3)
    furosziget(v, 112, o(122), ("60", "03"), (32, 40))
    v.cso(64, o(112), 60, 4, 6, anyag="narancs")
    tabla(v, 26, o(118), 20, 4, nyujt=1.2)
    tanker(v, 42, o(158), 192, 48, 1)
    cso_uszo(v, o(134), 72, W)
    boja(v, 98, o(148))
    tabla(v, 158, o(150), 26, 5)
    tabla(v, 120, o(158), 10, 6)
    # ---- 3. úszó város
    furosziget(v, 0, o(190), ("061", "605", "150"), (48, 48), False)
    furosziget(v, 112, o(186), ("06", "60"), (32, 32), False)
    hid(v, o(180), 96, 112)
    cso_uszo(v, o(198))
    kupola(v, 144, o(202))
    furosziget(v, 48, o(222), ("060", "475", "606"), (48, 80))
    tabla(v, 14, o(210), 20, 7)
    tabla(v, 178, o(216), 18, 8)
    boja(v, 176, o(230))
    # ---- 4. jégpáncél: szárazföld a tenger közepén
    part(v, o, ((226, 0, 0), (232, 40, 0), (240, 96, 80), (244, 130, 120), (284, 130, 120), (290, 80, 90), (297, 24, 40), (304, 0, 0)))
    fedelzet(v, 0, o(262), ("0616", "6050", "1506", "0060"), 10)
    fedelzet(v, 128, o(276), ("06", "60", "51", "06"), 10)
    kupola(v, 160, o(254))
    radar(v, 44, o(272))
    leszallo(v, 64, o(284), 11)
    torony(v, 100, o(268), 32, 24)
    v.cso(0, o(246), 192, 4, 9, anyag="narancs", karima=32)
    v.cso(0, o(279), 64, 4, 9, anyag="rozsda")
    for x, t in ((150, 247), (30, 283), (170, 284)):
        kristaly(v, x, o(t), 22, 5, 250, 9, "jeg", 1.05)
        kristaly(v, x + 6, o(t) + 3, 16, 4, 290, 9, "jeg", 1.0)
    # ---- 5. vihar: roncsok, sodródó jég
    for x, t, r, m in ((50, 306, 22, 9), (140, 312, 27, 10), (96, 322, 11, 11), (20, 330, 24, 12), (164, 340, 20, 13), (90, 346, 24, 14)):
        tabla(v, x, o(t), r, m)
    bordak(v, 128, o(334), 7, 2)
    cso_uszo(v, o(356), 0, 88)
    tanker(v, 140, o(392), 192, 50, 2)
    furosziget(v, 0, o(378), ("06", "15"), (32, 32), False)
    tabla(v, 66, o(392), 14, 15)
    molo(v, o(420), o(386), 80, 32)
    furosziget(v, 0, o(412), ("060", "605"), (48, 24), False)
    furosziget(v, 112, o(424), ("60", "15", "06"), (32, 48), False)
    cso_uszo(v, o(436))
    bordak(v, 52, o(456), 8, -1)
    tabla(v, 150, o(454), 28, 16)
    tabla(v, 108, o(464), 16, 17)
    # ---- 6. a finomító: összefüggő fedélzet
    q = ("061560", "605006", "7 5 73"[:0] or "750573", "006057", "160360", "277206", "600650", "057160", "606005", "360617", "061 60"[:0] or "061060")
    uszo(v, 0, o(518), 192, 352)
    fedelzet(v, 0, o(518), q)
    for x, t, r in ((40, 512), (152, 508)) and ((40, 512, 26), (150, 505, 26), (96, 494, 28), (34, 484, 24)):
        v.kor(x, o(t), r, 10, "lap", "sotet", a=.8)
        v.kor(x, o(t), r - 3, 12, "gomb", "burok", .55, a=.95)
        v.kor(x, o(t), r - 2, 13, "gyuru", "narancs", 3, .95)
        v.kor(x, o(t), 4, 12 + (r - 3) * .55, "gomb", "piros", .7)
    v.cso(66, o(512), 60, 4, 18, anyag="narancs")
    v.cso(92, o(518), 170, 5, 20, True, "narancs", 32)
    v.cso(0, o(498), 192, 4, 16, anyag="acel")
    torony(v, 136, o(488), 40, 32, 26)
    cso_uszo(v, o(524))
    # ---- 7. sziklaszigetek, világítótorony, ősi romok
    for x, t, r, m in ((36, 538, 26, 1), (156, 546, 30, 2), (92, 556, 16, 3), (24, 566, 22, 4), (128, 576, 24, 5), (60, 588, 28, 6), (170, 598, 26, 7),
                       (110, 606, 17, 8), (26, 618, 30, 9), (150, 628, 28, 10), (86, 634, 18, 11)):
        szirt(v, x, o(t), r, m, 14 + r * .35)
    v.kor(156, o(546), 9, 26, "lap", "burok", a=.95, el=2)
    v.kor(156, o(546), 5, 30, "gomb", "sarga", 1)
    rom(v, 60, o(588), 15, 25)
    tabla(v, 100, o(544), 13, 18)
    tabla(v, 72, o(608), 14, 19)
    v.doboz(80, o(664), 32, 224, 7, "osi", 3, a=.72)
    for i in range(7):
        v.verem(88, o(664) + 8 + i * 32, 16, 16, 2, "osi", .6)
    for t in (642, 654, 662):
        for x in (40, 136):
            oszlop(v, x, o(t))
    v.doboz(16, o(672), 160, 32, 9, "osi", 3, a=.72)
    rom(v, 96, o(670), 22, 11)
    # ---- 8. az utolsó flotta
    tanker(v, 34, o(712), 192, 48, 0)
    tanker(v, 158, o(724), 192, 48, 1)
    cso_uszo(v, o(700), 60, 132)
    furosziget(v, 64, o(744), ("06", "60"), (32, 32))
    tabla(v, 24, o(740), 22, 20)
    tabla(v, 164, o(746), 20, 21)
    # ---- 9. jégtorlasz, aztán a kapu
    part(v, o, ((750, 0, 0), (757, 60, 30), (764, 100, 60), (772, 60, 110), (790, 110, 100), (806, 70, 60), (816, 46, 90), (830, 30, 40), (842, 0, 0)))
    for x, t, r, m in ((150, 762, 22, 12), (30, 776, 26, 13), (160, 800, 24, 14), (22, 814, 24, 15), (164, 832, 24, 16), (30, 842, 26, 17)):
        szirt(v, x, o(t), r, m, 14 + r * .35)
    bordak(v, 104, o(824), 7, -2)
    v.doboz(80, o(880), 32, 288, 7, "osi", 3, a=.72)
    for i in range(9):
        v.verem(88, o(880) + 8 + i * 32, 16, 16, 2, "osi", .6)
    for t in (852, 862, 872, 882):
        for x in (32, 144):
            oszlop(v, x, o(t))
    v.doboz(0, o(896), 192, 56, 12, "osi", 3, a=.72)
    for x in (32, 160):
        v.kor(x, o(892), 24, 16, "gyuru", "osi", 6)
        v.kor(x, o(892), 14, 14, "gomb", "uveg", .8)
    rom(v, 96, o(892), 24, 15)


def viz(k, v, o_sor):
    """a kép átlátszó része a tenger: hullám, a tárgyak körül hab és árnyék -> nappali, éjszakai kép, mozgó cellák"""
    h, w = k.shape
    fold = k != T
    d = nd.distance_transform_edt(~fold)
    Y, X = np.mgrid[:h, :w]
    p = np.tile(hullam_kep(0), (h // LAP_H + 1, w // LAP_W + 1))[:h, :w]
    arny = np.zeros_like(fold)
    for i in range(2, 9, 2):                    # a tárgyak árnyéka jobbra lent
        arny[i:, i:] |= fold[:-i, :-i]
    ki = k.copy()
    cella = (d.reshape(h // 8, 8, w // 8, 8).min((1, 3)) > 2.5) & ~arny.reshape(h // 8, 8, w // 8, 8).any((1, 3))
    be = ~fold & ~np.repeat(np.repeat(cella, 8, 0), 8, 1)       # az álló, part menti víz
    ki[be & ~arny] = p[be & ~arny]
    hab = be & (d <= 1.5)
    ki[hab] = np.where((X + Y * 2)[hab] % 5 < 3, 15, 11)
    hab = be & (d > 1.5) & (d <= 3)
    ki[hab] = np.where((X * 2 + Y)[hab] % 4 < 2, 11, 3)
    nagy = np.repeat(np.repeat(cella, 8, 0), 8, 1)
    ki[nagy] = p[nagy]
    return ki, cella


def palya():
    pad = 64
    v = Vaszon(W, VIDEK * 8 + 2 * pad, 0, "jeg")
    v.lyuk[:] = True
    o = lambda t: (VIDEK - t) * 8 + pad  # noqa: E731
    tajolt(v, o)
    for x, t in AGYUK:
        y = o(t) - 24
        if v.lyuk[y * 4 + 48, x * 4 + 48]:
            v.kor(x + 12, y + 12, 15, 4, "gyuru", "narancs", 6, .95)
        talapzat(v, x, y)
    k = v.kep()
    a = arena()
    n = 256 // KOR
    return np.vstack([a] * n + [k[pad:-pad]])


def arena():
    """a kapun túl: nyílt tenger, két oldalt ősi pillérsor"""
    h = KOR * 8
    v = Vaszon(W, 3 * h, 0, "osi")
    v.lyuk[:] = True
    for i in range(3):
        for x in (0, 160):
            v.doboz(x, i * h, 32, h, 8, "osi", 3, a=.7)
            for y in range(0, h, 64):
                v.kor(x + 16, i * h + y + 32, 12, 11, "gyuru", "osi", 5)
                v.kor(x + 16, i * h + y + 32, 6, 9, "gomb", "uveg", .9)
        for x in (44, 132):
            oszlop(v, x, i * h + 40)
            oszlop(v, x, i * h + 168)
    return v.kep()[h:2 * h]


FELHOK = [(9, 26), (1, 60), (12, 84), (4, 108), (12, 136), (2, 168), (13, 204), (3, 226), (12, 246), (2, 268), (12, 296), (3, 316), (13, 346), (2, 372),
          (12, 402), (4, 428), (12, 470), (2, 500), (12, 530), (3, 552), (12, 582), (2, 604), (12, 640), (3, 680), (12, 702), (2, 752), (12, 780),
          (3, 822), (12, 850)] + [(4, 896 + 128 * i + 40) for i in (0, 1)]
KOD = np.array([0, 1, 2, 3, 4, 3, 6, 7, 8, 9, 10, 11, 12, 11, 14, 15], np.uint8)
KOD_EJ = np.array([0, 0, 2, 3, 4, 1, 6, 7, 8, 9, 10, 11, 12, 3, 14, 11], np.uint8)


def minden():
    elso = len(vilag.VEDETT)
    kep = palya()
    kep, moz = viz(kep, None, None)
    lyuk = (kep == T).any(1).reshape(SOR, 8).any(1)
    ej = np.where(kep == T, T, EJ[kep]).astype(np.uint8)
    cella = np.zeros((SOR, W // 8), bool)
    f, be, s = vilag.felho()
    h, w = f.shape
    for x, t in FELHOK:
        y = SOR - t - h // 8
        kep[y * 8:y * 8 + h, x * 8:x * 8 + w][be] = KOD[f[be]]
        ej[y * 8:y * 8 + h, x * 8:x * 8 + w][be] = KOD_EJ[f[be]]
        cella[y:y + h // 8, x:x + w // 8] |= (s.reshape(h // 8, 8, w // 8, 8) > .35).mean((1, 3)) > .5
        moz[y:y + h // 8, x:x + w // 8] &= ~be.reshape(h // 8, 8, w // 8, 8).any((1, 3))
    Y, X = np.mgrid[:SOR, :W // 8]
    mozgo = np.where(moz, Y % (LAP_H // 8) * (LAP_W // 8) + X % (LAP_W // 8), -1)
    vedett = vilag.vedett_hely(vilag.VEDETT[elso:])
    return lyuk, kep, ej, cella, np.zeros((SOR // 2, 3), np.uint8), vedett, mozgo


# ---- a TVC saját képe: a tenger mélye ----------------------------------------------------------------------
def hatter(n):
    v = Vaszon(W, 304, -40, "sotet")
    r = np.random.RandomState(50 + n)
    v.z += nd.gaussian_filter(r.uniform(-1, 1, v.z.shape), 30) * 300
    v.a[:] = .5
    if n == 0:                                  # elsüllyedt gépek, roncsok
        vilag.roncs(v, 60, 70)
        for x, y, q in ((150, 60, 26), (30, 240, 30), (150, 250, 34)):
            v.kor(x, y, q, -28, "gyuru", "acel", 8, .9)
            v.kor(x, y, q * .4, -28, "gomb", "acel", 1, .8)
    elif n == 1:                                # elsüllyedt ősi város
        for y in range(8, 304, 48):
            for x in range(4, 192, 48):
                q = r.randint(0, 4)
                v.doboz(x, y, 40, 40, -30 + q * 5, "osi", 4, a=.8, sarok=q * 4)
                v.verem(x + 12, y + 12, 16, 16, 5, "osi", .5)
        v.cso(92, 0, 304, 6, -20, True, "osi", 24, a=.8)
    else:                                       # a Leviatán alszik
        for y in range(20, 290, 9):
            q = 50 * np.sin((y - 12) / 290 * np.pi) ** .7 + 6
            x = 96 + 18 * np.sin(y / 60)
            v.doboz(x - q, y, 2 * q, 8, -22, "osi", 3, a=.9)
            v.kor(x, y + 4, 7, -20, "gomb", "acel", .8)
    v.a *= .62
    k = v.kep(kor=.32, ero=.8, szeles=2)
    v2 = {0: 0, 1: 0, 3: 1, 7: 1, 15: 9, 11: 9, 5: 1, 4: 0, 6: 1, 14: 9, 12: 4, 9: 1, 2: 0, 10: 1, 13: 1, 8: 0}
    k = np.vectorize(v2.get)(k)
    Y, X = np.mgrid[:304, :96]
    q = (B4[Y % 4, X % 4] + .5) / 16            # a víz színe: sötétkék derengés
    z = nd.gaussian_filter(r.uniform(-1, 1, (304, 96)), 14)
    z = z / np.abs(z).max() * .35 + .55
    k = np.where((k == 0) & (z > q), 1, k)
    if n:                                       # fények a mélyben
        for _ in range(26):
            y, x = r.randint(0, 300), r.randint(0, 94)
            k[y:y + 2, x] = 11 if n == 1 else 9
    if n == 2:
        for x in (42, 53):
            k[60:63, x - 1:x + 1] = 12
    return k[32:272].astype(np.uint8)


# ---- sprite-ok ------------------------------------------------------------------------------------------------
def raja(f):
    """siklórája: csapkodó szárnyú, ostorfarkú gép"""
    def r(v):
        d = 2.5 * f
        poli(v, ((12, 1), (12, 17), (8, 13), (.6, 14 - 2 * d), (3, 8 - d), (8, 3)), 3, "narancs", .95, 2.2)
        poli(v, ((12, 2), (12, 15), (9.6, 11), (9.6, 5)), 6, "burok", .9, 1.8)
    k = gep(r)
    k[17:21, 11:13] = (7, 3)
    k[13:15, 9:11] = k[13:15, 13:15] = 12
    return k


def bukar(f):
    """tengeralattjáró: henger, elöl optika, oldalt két forgó csavar"""
    def r(v):
        v.kor(12, 6.5, 5.6, 2, "gomb", "burok", .9)
        v.kor(12, 13.5, 5.6, 2, "gomb", "burok", .9)
        v.doboz(6.4, 6, 11.2, 8, 6.6, "burok", 3, a=.95)
        for x in (3.4, 20.6):
            v.kor(x, 7.5, 3.2, 3, "gyuru", "narancs", 2, 1.)
            v.doboz(x - (.7, 2.6)[f], 7.5 - (2.6, .7)[f], (1.4, 5.2)[f], (5.2, 1.4)[f], 5, "acel", .5, a=1.1)
        v.doboz(3, 11, 18, 2.6, 5, "narancs", 1, a=.95)
        v.kor(12, 8.5, 2.8, 8, "gyuru", "acel", 1.6)
    k = gep(r)
    k[15:18, 10:14] = 12
    k[16, 11:13] = 14 if f else 15
    k[8, 11:13] = 11
    return k


def vizi_agyu(irany, ej):
    k = vilag.spriteok()[60 + (0 if ej else 2) + (irany > 0)]
    return k


EJ_SPR = np.array([0, 1, 2, 1, 4, 1, 4, 3, 8, 1, 2, 3, 12, 5, 6, 7], np.uint8)


def spriteok():
    l = vilag.spriteok()
    e = [raja(0), raja(1), bukar(0), bukar(1)]
    l[10:18] = [EJ_SPR[k] for k in e] + e
    return l


def elonezet(m, nev, mozgo_kep=None):
    """képek a megnézéshez: m = a világ modulja"""
    from PIL import Image
    from domborzat import RGB
    a = m.minden()
    lyuk, kep, ej = a[:3]
    np.savez_compressed(nev + ".npz", kep=kep, ej=ej, lyuk=lyuk)
    t = np.nonzero(lyuk[::-1])[0]
    print("lyukak:", [(int(a), int(b)) for a, b in zip(np.r_[t[0], t[1:][np.diff(t) > 1]], np.r_[t[:-1][np.diff(t) > 1], t[-1]])])
    h = [m.hatter(i) for i in range(3)]
    hh = np.repeat(np.vstack([h[0]] * 40)[:len(kep)], 2, 1)
    for n, k in (("nappal", kep), ("ej", ej)):
        r = RGB[np.where(k == T, hh, k)]
        db = 6
        q = VIDEK * 8 // db
        ki = np.hstack([np.pad(r[-(i + 1) * q:len(r) - i * q], ((0, 0), (0, 8), (0, 0))) for i in range(db)])
        Image.fromarray(ki).save(nev + "_" + n + ".png")
    Image.fromarray(RGB[np.hstack([np.repeat(q, 2, 1) for q in h])]).save(nev + "_hatter.png")
    s = m.spriteok()
    r = RGB[np.hstack([s[i] for i in list(range(10, 18)) + list(range(60, 64))])]
    Image.fromarray(r).resize((r.shape[1] * 5, r.shape[0] * 5), 0).save(nev + "_spr.png")


if __name__ == "__main__":
    import sys
    import vilag3
    vilag3.elonezet(vilag3, sys.argv[1])
