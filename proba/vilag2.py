"""Night Lightning: a második pálya, a Crystal Shafts világa: bányaaknák, telérek, ledőlt gépek, kristálygátak."""
import numpy as np
import domborzat
from domborzat import B4, T, Vaszon, nd
import vilag
from vilag import SOR, VIDEK, W, KOR, ZAJ_F, ZAJ_G, ZAJ_K, akna, fedelzet, gep, hid, lap, leszallo, poli, szakadek, szalag, szeli, talapzat, torony

for nev, a in {
    "kristaly": ((1, 3, 11, 15), (.10, .38, .72, 1.05)),        # a törhető kristály
    "kek": ((0, 1, 9, 11, 15), (.05, .25, .55, .95, 1.25)),     # a sziklában növő
    "zold": ((0, 2, 10, 15), (.08, .36, .80, 1.2)),
    "arany": ((4, 6, 14, 15), (.12, .40, .75, 1.08)),           # a tükörkristály
    "lila": ((0, 1, 5, 7, 15), (.10, .40, .80, 1.16, 1.5)),     # a szikla
}.items():
    domborzat.ANYAG[nev] = a
    if nev not in domborzat.NEVEK:
        domborzat.NEVEK.append(nev)
VILAGIT = [domborzat.NEVEK.index(n) for n in ("kristaly", "kek", "zold", "arany")]
EJ = np.array([0, 0, 0, 1, 0, 1, 4, 3, 8, 1, 2, 3, 12, 5, 14, 7], np.uint8)
EJ_KRIST = np.array([0, 1, 2, 3, 4, 1, 6, 11, 8, 9, 10, 11, 12, 13, 14, 15], np.uint8)    # a kristály sötétben is világít

SZIKLA, SZIKLA_SULY = (0, 1, 5, 7), .4
HATTEREK = (0, 2, 1, 0, 1)                      # nagy kristályok, gépek, folyó
FORRAS = ("vilag2.py", "vilag.py", "domborzat.py", "csempe.py")
# kristálytornyok: (x, t) mint az első pályán
AGYUK = ((40, 58), (136, 70), (88, 100), (24, 132), (152, 136), (64, 212), (112, 222), (20, 318), (156, 330), (88, 352), (40, 384), (136, 392),
         (24, 470), (152, 476), (88, 508), (48, 540), (128, 548), (16, 660), (160, 668), (64, 700), (112, 708), (32, 752), (144, 760), (88, 834))
# kristálygátak: t (páros): 12 darab 16 x 16-os tömb; k: törhető, t: tükör, a nagybetű a másik rajz
GATAK = {
    44: "kK......Kkkk", 64: "Kkkk....kKkk", 84: "kkKkkKkkKkkk", 108: "tkkKkkkKkkkt", 120: "....kKkk....", 146: "ktkkKkkkKktk",
    172: "kKk......kKk", 174: "Kt........tk", 204: "kkkKkkkkKkkk", 206: "K..kkKkk..Kk", 232: "ttkkTkkTkktt", 254: "kk.t.kk.t.Kk",
    308: "kkKkkkkkKkkk", 310: "kKk.t..t.kKk", 340: "tkKkkttkkKkt", 366: "Kkk.kKkk.kKk", 374: "tt..kKkk..tt", 398: "kkkKkkKkkkkk", 400: "Kkkkk..kkkkK",
    456: "tkkkKkkkKkkt", 462: "k..tt..tt..k", 492: "kKkkkkkkKkkk", 494: "kkkKkkkKkkkk", 524: "Tkkt.kk.tkkT", 556: "kkKkktTkkKkk", 558: "Kkkkkttkkkkk",
    640: "kkKkkkkkKkkk", 648: "t.kk.tt.kk.t", 680: "kKtkkKkktkKk", 682: "kkkkKkkkkkkk", 716: "TtkkkKkkkkTt", 718: "t.kkKkkkk..t", 736: "kkkKkkkkKkkk",
    770: "tkktkkkktkkt", 772: "kKkkkKkkkkKk", 808: "kkKkkkkkKkkk", 810: "tkkkKkkKkkkt", 812: "kkKkkkkkkKkk", 846: "TkkkttTtkkkT", 868: "kKkkkKkkkKkk"}


def kristaly(v, x, y, hossz, szel, szog, z=6, anyag="kek", a=1.):
    """fekvő, hegyes hasáb három lappal; szog: 0 jobbra, 90 lefelé"""
    r = hossz + szel
    s, X, Y = v.resz(x - r, y - r, 2 * r, 2 * r)
    X, Y = X - r, Y - r
    c, n = np.cos(np.radians(szog)), np.sin(np.radians(szog))
    u, w = X * c + Y * n, np.abs(-X * n + Y * c)
    m = szel * np.clip((hossz - u) / (szel * 1.7), 0, 1)
    be = (u > -szel * .4) & (w < m)
    h = z + u * .12 + np.minimum(m - w, szel * .62) * 1.25
    be &= h > v.z[s]
    v._tesz(s, be, h, anyag, a)


def bokor(v, x, y, szog, meret=1., anyag="kek", mag=0, z=7):
    r = np.random.RandomState(mag)
    for d, h, w in ((-62, .55, .7), (58, .5, .7), (-34, .85, .85), (33, .75, .9), (-6, 1.1, 1.1), (14, .55, .75)):
        kristaly(v, x, y, 26 * h * meret, 5.4 * w * meret, szog + d + r.uniform(-5, 5), z + r.uniform(0, 3), anyag, r.uniform(.85, 1.1))


def sin_(v, x, y0, y1, z=1):
    """bányavasút, függőlegesen"""
    for y in range(y0, y1, 8):
        v.doboz(x, y + 1, 24, 4, z + 1, "rozsda", 1, a=.62)
    for q in (4, 17):
        v.doboz(x + q, y0, 3, y1 - y0, z + 3.4, "acel", 1.2, a=1.05)


def csille(v, x, y, anyag="kek"):
    v.doboz(x, y, 24, 32, 11, "rozsda", 2, a=.9, sarok=4)
    v.verem(x + 3, y + 3, 18, 26, 5, "fekete", .6)
    for i, (dx, dy, sz) in enumerate(((7, 8, 60), (15, 14, 200), (8, 20, 330), (16, 24, 120))):
        kristaly(v, x + dx, y + dy, 10, 4, sz, 8, anyag)


def furotorony(v, x, y):
    """elhagyott fúrótorony, felülről"""
    v.doboz(x - 30, y - 30, 60, 60, 8, "sotet", 2, a=.9, sarok=10)
    for d in (-24, 18):
        v.doboz(x + d, y - 28, 6, 56, 16, "sarga", 1.5, a=.8)
        v.doboz(x - 28, y + d, 56, 6, 18, "sarga", 1.5, a=.8)
    v.kor(x, y, 16, 15, "gyuru", "acel", 5)
    s, t, X, Y = v.kor(x, y, 11, 8, "kup", "burok", 1.2)
    sz = np.arctan2(Y, X)
    v._tesz(s, (t < 11) & (np.cos(3 * sz + t * .9) > .2), v.z[s] + 1.8, "acel", .95)
    for i, j in ((-26, -26), (24, -26), (-26, 24), (24, 24)):
        v.lampa(x + i, y + j, 2, 2, 12)


def telep(v, x, y, terv):
    fedelzet(v, x, y, terv, 9)


def szikla(v, o):
    k, f, g = (v.csempez(q) for q in (ZAJ_K, ZAJ_F, ZAJ_G))
    v.z = (k * 6 + (1 - np.abs(f)) ** 4 * 1.8 + g * .25).astype(np.float32)
    v.a[:] = .60 + .10 * k


def falak(v, o, terv):
    """az akna két fala: (t, bal, jobb) pontok között; a széle 64 képpontonként ismétlődik, hogy kevés csempe legyen"""
    t = [q[0] for q in terv]
    tt = (o(0) - v.Y[:, :1]) / 8

    def sima(j):                                # 8 képpontos lépcsők, rövid átmenettel: a széle így többször ugyanaz a csempe
        q = np.interp(tt, t, [q[j] for q in terv]) / 8
        n = np.floor(q)
        return 8 * (n + np.clip((q - n - .5) * 6 + .5, 0, 1))
    d = np.minimum(v.X - sima(1), W - sima(2) - v.X) + v.csempez(ZAJ_F) * 6 + v.csempez(ZAJ_K) * 7
    # két párkány: a fal teteje, egy lépcső, aztán a tárna alja
    v.z += np.interp(d, (-30, 0, 3, 9, 13), (26, 20, 10, 8, 0)).astype(np.float32)
    v.a *= np.interp(d, (-1, 1, 9, 12), (1.42, 1.1, 1.0, .62))
    v.fal = d


def palya():
    pad = 64
    v = Vaszon(W, VIDEK * 8 + 2 * pad, 0, "lila")
    o = lambda t: (VIDEK - t) * 8 + pad  # noqa: E731
    szikla(v, o)
    falak(v, o, ((0, 22, 22), (30, 30, 34), (70, 40, 30), (100, 24, 44), (140, 20, 20), (200, 44, 22), (250, 46, 46), (300, 22, 26), (330, 50, 18),
                 (380, 18, 50), (440, 34, 34), (500, 22, 26), (540, 42, 42), (600, 18, 18), (650, 30, 46), (700, 46, 30), (760, 24, 24), (820, 46, 46), (896, 32, 32)))

    def hasadek(t0, t1, mag, bal=26, jobb=26):
        szakadek(v, o(t1), o(t0), mag, bal, jobb)

    def bokrok(t0, t1, lep, meret=1., anyag="kek", mag=0):
        """a két falból befelé"""
        r = np.random.RandomState(mag)
        for i, t in enumerate(range(t0, t1, lep)):
            sz = r.randint(-20, 21)
            y = int(o(t) - 4)               # a fal pereméről nő ki
            be = np.nonzero(v.fal[y * 4] > 2)[0] / 4
            if i % 2:
                bokor(v, min(be[-1] + 5, 190), y, 180 + sz, meret * r.uniform(.8, 1.15), anyag, i % 3, 13)
            else:
                bokor(v, max(be[0] - 5, 2), y, sz, meret * r.uniform(.8, 1.15), anyag, i % 3, 13)

    # ---- 1. a bánya szája: telep, vasút
    sin_(v, 84, o(108), o(0) + pad)
    csille(v, 84, o(22))
    csille(v, 84, o(27))
    telep(v, 0, o(20), ("06", "5 "))
    telep(v, 128, o(34), ("60", "03"))
    torony(v, 36, o(33))
    leszallo(v, 120, o(16))
    hid(v, o(38))
    bokrok(12, 40, 9, .8)
    furotorony(v, 44, o(74) - 4)
    v.cso(0, o(52), 84, 4, 4, anyag="rozsda")
    v.cso(108, o(54), 84, 5, 5)
    csille(v, 84, o(92), "zold")
    torony(v, 144, o(78), 32, 24)
    bokrok(60, 104, 11, 1., "zold", 3)
    # ---- 2. az első szakadék és a felvonó
    hasadek(112, 142, 5, 30, 24)
    hid(v, o(128))
    v.cso(92, o(144), 260, 5, 9, True, "burok")
    bokrok(114, 142, 7, 1., "kek", 5)
    telep(v, 0, o(170), ("056", "605", "30 "))
    telep(v, 128, o(166), ("60", "47"))
    furotorony(v, 96, o(190))
    bokrok(148, 200, 9, 1.1, "kek", 6)
    v.cso(0, o(182), 192, 4, 6, anyag="rozsda")
    # ---- 3. mélytárna: aknák a fedélzeten
    telep(v, 0, o(240), ("061560", "605006", "150473", "006050"))
    akna(v, 56, o(236), 80, 80)
    torony(v, 8, o(228), 24, 32)
    szalag(v, o(218))
    hasadek(214, 226, 9, 60, 60)
    bokrok(200, 252, 10, 1., "zold", 7)
    # ---- 4. sötét kristályerdő
    bokrok(254, 330, 4, 1.35, "kek", 8)
    hasadek(268, 300, 17, 34, 44)
    hid(v, o(284))
    for x, t, sz, an in ((60, 262, 300, "zold"), (130, 304, 230, "kek"), (70, 314, 20, "kek"), (110, 324, 160, "zold")):
        bokor(v, x, o(t), sz, 1.2, an, 1)
    sin_(v, 84, o(396), o(328))
    csille(v, 84, o(346))
    csille(v, 84, o(362), "zold")
    telep(v, 128, o(352), ("06", "60", "51"))
    telep(v, 0, o(378), ("50", "06"))
    leszallo(v, 8, o(364))
    bokrok(330, 400, 7, 1.1, "zold", 11)
    # ---- 5. a nagy szakadék
    hasadek(404, 448, 23, 22, 30)
    hid(v, o(412))
    hid(v, o(438))
    v.cso(56, o(452), 380, 6, 10, True, "rozsda", 24)
    v.cso(124, o(452), 380, 6, 10, True, "burok", 24)
    bokrok(402, 450, 5, 1.2, "kek", 13)
    furotorony(v, 50, o(468))
    furotorony(v, 142, o(486))
    v.cso(0, o(460), 192, 4, 5, anyag="rozsda")
    telep(v, 32, o(516), ("6050", "0471", "1  6"))
    bokrok(454, 556, 8, 1.2, "zold", 15)
    torony(v, 40, o(530), 40, 32, 24)
    torony(v, 128, o(536), 32, 24)
    # ---- 6. a katedrális: óriáskristályok
    for x, t, h, w, sz, an in ((4, 566, 74, 15, -38, "kek"), (188, 576, 78, 16, 218, "kek"), (2, 590, 64, 13, 12, "zold"), (190, 604, 86, 17, 196, "kek"),
                               (4, 622, 92, 17, -28, "kek"), (188, 632, 60, 13, 150, "zold"), (2, 640, 58, 12, 30, "kek")):
        kristaly(v, x, o(t), h, w, sz, 24, an)
        bokor(v, x, o(t), sz + 20, 1.1, an, 2, 24)
    hasadek(590, 624, 31, 40, 40)
    bokrok(560, 646, 6, 1., "kek", 17)
    # ---- 7. gépterem
    telep(v, 0, o(700), ("036150", "160365", "600060", "206061", "450610", "600006", "060156"))
    for x, t in ((40, 660), (152, 660), (96, 688), (40, 692), (152, 696)):
        v.kor(x, o(t), 25, 9, "lap", "acel", a=.7)
        v.kor(x, o(t), 22, 12, "gomb", "burok", .8, a=.88)
        v.kor(x, o(t), 14, 24, "gyuru", "acel", 2.5)
        v.lampa(x - 1, o(t) - 1, 2, 2, 12)
    szalag(v, o(674))
    v.cso(92, o(730), 340, 6, 15, True, "rozsda", 24)
    bokrok(646, 760, 9, 1.1, "zold", 19)
    telep(v, 0, o(728), ("60", "05"))
    telep(v, 128, o(744), ("06", "57"))
    leszallo(v, 64, o(758))
    # ---- 8. a mélység kapuja
    bokrok(764, 894, 5, 1.35, "kek", 21)
    sin_(v, 84, o(880), o(766))
    csille(v, 84, o(790))
    csille(v, 84, o(818), "zold")
    furotorony(v, 48, o(800))
    furotorony(v, 144, o(824))
    for t in (780, 832, 860):
        hid(v, o(t))
    v.doboz(0, o(892), 192, 32, 12, "osi", 3, a=.7)
    v.doboz(48, o(896), 96, 64, 15, "osi", 4, a=.8, sarok=12)
    v.kor(96, o(892) + 8, 20, 15, "gyuru", "osi", 6)
    for x in (24, 168):
        bokor(v, x, o(892) + 16, 90, .9, "kek", 1)
    for x, t in AGYUK:
        talapzat(v, x, o(t) - 24)
    q = pad * domborzat.SS
    for a in (v.z, v.m, v.a, v.lyuk):
        a[:q] = a[q:2 * q]
        a[-q:] = a[-2 * q:-q]
    k, f = kepek(v)
    a, af = arena()
    n = 256 // KOR
    return np.vstack([a] * n + [k[pad:-pad]]), np.vstack([af] * n + [f[pad:-pad]])


def kepek(v, **kw):
    """-> nappali és éjszakai kép; a kristályok éjjel is világítanak"""
    k = v.kep(**kw)
    m = np.isin(v.m[domborzat.SS // 2::domborzat.SS, domborzat.SS // 2::domborzat.SS], VILAGIT)
    Y, X = np.mgrid[:k.shape[0], :k.shape[1]]
    e = EJ[k]
    e[(k == 1) & (B4[Y % 4, X % 4] < 2) & (v.m[2::4, 2::4] == domborzat.NEVEK.index("lila"))] = 1     # a tárna alja ne legyen egészen fekete
    return k, np.where(m, EJ_KRIST[k], e).astype(np.uint8)


def arena():
    h = KOR * 8
    v = Vaszon(W, 3 * h, 0, "lila")
    szikla(v, None)
    falak(v, lambda t: 0, ((-9999, 24, 24), (9999, 24, 24)))
    s, X, Y = v.resz(52, 0, 88, 3 * h, 0)
    v._tesz(s, X > 0, 6 - np.minimum(X, 88 - X) * 4, "lila", .5)
    v.lyuk[s] |= np.minimum(X, 88 - X) > 6
    for i in range(3):
        for x in (40, 136):
            v.doboz(x, i * h, 16, h, 10, "sotet", 2, a=1.1)
            for y in range(4, h, 32):
                v.kor(x + 8, i * h + y + 12, 5, 11, "gyuru", "sarga", 2.5, a=.8)
        hid(v, i * h + 96)
        for x, y, sz in ((2, 40, 0), (190, 72, 180), (2, 168, -10), (190, 200, 170)):
            bokor(v, x + (18 if x < 9 else -18), i * h + y, sz, 1.25, "kek", 2, 13)
    k, f = kepek(v)
    return k[h:2 * h], f[h:2 * h]


# ---- a kristálygátak tömbjei, 16 x 16 képpont ---------------------------------------------------------------
def ko(k, x, y, r, n, forg, szinek, tabla=.42):
    """csiszolt kő: n oldallap, mindegyik egyszínű a fény felé fordulása szerint, középen a tábla; fekete szél"""
    Y, X = np.mgrid[:k.shape[0], :k.shape[1]] + .5
    q = np.stack([(X - x) * np.cos(forg + i * 2 * np.pi / n) + (Y - y) * np.sin(forg + i * 2 * np.pi / n) for i in range(n)])
    t, i = q.max(0), q.argmax(0)
    szog = forg + i * 2 * np.pi / n
    f = np.clip((np.cos(szog + 3 * np.pi / 4) + 1) / 2 * (len(szinek) - .01), 0, len(szinek) - 1).astype(int)
    be = t < r
    k[be] = np.array(szinek)[f][be]
    k[t < r * tabla] = szinek[-2]
    k[(t < r * tabla) & (X + Y < x + y - r * .12)] = szinek[-1]
    k[(t >= r - 1) & (t < r)] = 0


def tomb(fajta, valt):
    """a törhető csomó kisebb-nagyobb kékeszöld kövek, a tükör egy nagy arany gyémánt foglalatban"""
    k = np.zeros((16, 16), np.uint8)
    if fajta == "k":
        for q in ((13, 3, 3.6, 5, 0), (3.2, 13, 3.6, 5, .9), (13, 13, 3.6, 6, .3), (3.4, 3.2, 3.6, 5, .4), (8, 8, 6.6, 6, .5)) if not valt else (
                (3.4, 9.4, 3.8, 5, .2), (13, 10.4, 3.6, 6, .8), (3.4, 2.8, 3.4, 5, .5), (12.4, 3.4, 3.8, 5, 1.1), (4.4, 13.8, 3.2, 5, 0), (8.6, 10, 5.4, 6, .1), (7.6, 4.2, 4.2, 5, .7)):
            ko(k, *q, (1, 1, 3, 3, 11, 15))
    else:
        k[1:15, 1:15] = 1
        for a in (1, 14):
            k[a, 3:13] = k[3:13, a] = 3
        ko(k, 8, 8, 7.4, 8, 0 if valt else np.pi / 8, (4, 6, 6, 14, 14, 15), .5)
    return k


def gatak():
    """-> {(sor, oszlop) cellában: kép}, maszk: 16 képpontonként 3 bájt, tömbönként 2 bit (1 törhető, 2 tükör)"""
    rajz = {c: tomb(c.lower(), c.isupper()) for c in "kKtT"}
    m = np.zeros((SOR // 2, 3), np.uint8)
    ki = {}
    for t, s in GATAK.items():
        assert t % 2 == 0 and len(s) == 12, t
        y = SOR - t - 2                         # t: az alsó sora
        for i, c in enumerate(s):
            if c != ".":
                ki[y, 2 * i] = rajz[c]
                m[y // 2, i // 4] |= (1 if c in "kK" else 2) << (6 - 2 * (i % 4))
    return ki, m


# ---- iongőz: mint a felhő, hidegebb színnel; a gátak közelében nincs
FELHOK = [(9, 22), (12, 52), (2, 92), (13, 114), (3, 152), (13, 182), (4, 214), (12, 240), (3, 276), (13, 290), (4, 322), (12, 348),
          (2, 384), (13, 408), (3, 424), (12, 442), (4, 472), (13, 502), (3, 532), (12, 566), (4, 584), (12, 604), (3, 624), (13, 656), (4, 690), (12, 726),
          (3, 748), (13, 782), (4, 820), (12, 854)] + [(1, 896 + 128 * i + 40) for i in (0, 1)]
GOZ = np.array([0, 1, 2, 3, 4, 3, 6, 7, 8, 9, 10, 11, 12, 11, 14, 15], np.uint8)
GOZ_EJ = np.array([0, 0, 2, 3, 4, 1, 6, 7, 8, 9, 10, 11, 12, 3, 14, 11], np.uint8)


def minden():
    elso = len(vilag.VEDETT)
    kep, ej = palya()
    lyuk = (kep == 8).reshape(SOR, 8, 24, 8).all((1, 3)).any(1)
    cella = np.zeros((SOR, W // 8), bool)
    f, be, s = vilag.felho()
    h, w = f.shape
    for x, t in FELHOK:
        y = SOR - t - h // 8
        kep[y * 8:y * 8 + h, x * 8:x * 8 + w][be] = GOZ[f[be]]
        ej[y * 8:y * 8 + h, x * 8:x * 8 + w][be] = GOZ_EJ[f[be]]
        cella[y:y + h // 8, x:x + w // 8] |= (s.reshape(h // 8, 8, w // 8, 8) > .35).mean((1, 3)) > .5
    tombok, maszk = gatak()
    for (y, x), k in tombok.items():
        kep[y * 8:y * 8 + 16, x * 8:x * 8 + 16] = k
        ej[y * 8:y * 8 + 16, x * 8:x * 8 + 16] = np.array([0, 1, 2, 3, 4, 1, 6, 3, 8, 9, 10, 11, 12, 13, 14, 15])[k]
        cella[y:y + 2, x:x + 2] = False
    vedett = [(x * 8, y * 8, 2) for y, x in tombok] + vilag.vedett_hely(vilag.VEDETT[elso:])
    return lyuk, kep, ej, cella, maszk, vedett


# ---- a TVC saját képe: a mélység ----------------------------------------------------------------------------
def hatter(n):
    v = Vaszon(W, 304, -30, "sotet")
    r = np.random.RandomState(20 + n)
    if n == 0:                                  # kristálymező
        v.a[:] = .35
        for i in range(170):
            x, y = r.uniform(0, 192), r.uniform(0, 304)
            kristaly(v, x, y, r.uniform(20, 58), r.uniform(4, 10), r.uniform(0, 360), -30 + i * .09, ("kek", "kek", "kek", "osi")[r.randint(4)], .55 + i * .004)
    elif n == 1:                                # föld alatti tó, körben sziklák
        v.z += vilag.nd.gaussian_filter(r.uniform(-1, 1, v.z.shape), 26) * 260
        v.m[:] = domborzat.NEVEK.index("lila")
    else:                                       # fogaskerekek
        for y in range(0, 304, 32):
            for x in range(0, 192, 32):
                v.doboz(x, y, 31, 31, -40, "sotet", 2, a=.45)
        for x, y, q in ((40, 60, 38), (128, 96, 50), (52, 170, 44), (140, 220, 40), (60, 272, 34), (10, 118, 20)):
            s, t, X, Y = v.kor(x, y, q, -26, "lap", "sotet", a=.9, el=3)
            sz = np.arctan2(Y, X)
            v._tesz(s, (t < q) & (t > q * .8) & (np.cos(sz * round(q / 2.6)) < 0), -34, "sotet", .4)
            v._tesz(s, (t < q * .72) & (t > q * .3) & (np.abs(np.sin(sz * 2.5)) > .35), -32, "fekete", .5)
            v.kor(x, y, q * .24, -24, "gomb", "rozsda", .8)
        v.cso(88, 0, 304, 7, -14, True, "rozsda", 32, a=.8)
    v.a *= .55
    k = v.kep(kor=.30, ero=.8, szeles=2)
    X, Y = np.meshgrid(np.arange(0, 192, 2), np.arange(304))
    if n == 1:                                  # a tó tükre dereng
        z = v.z.reshape(304, 4, 96, 8).mean((1, 3))
        d = np.interp(-30 - z, (0, 3, 9, 20), (0, .5, 1.6, 2.6))
        d += .8 * np.sin(Y * .42 + np.sin(X * .06 + Y * .02) * 5) * np.sin(X * .09 + Y * .05) * (z < -33)
        q = (B4[Y % 4, X // 2 % 4] + .5) / 16
        viz = np.array((0, 1, 9, 3, 11))[np.clip(np.floor(d + q), 0, 4).astype(int)]
        k = np.where(z < -30, viz, k)
    for _ in range(40):
        y, x = r.randint(0, 300), r.randint(0, 95)
        k[y, x] = (9, 11, 14)[r.randint(3)] if n != 1 else 11
    k[k == T] = 0
    k = np.array([0, 1, 2, 3, 4, 5, 4, 3, 0, 1, 10, 3, 12, 13, 14, 15])[k] if n != 1 else np.array([0, 1, 2, 3, 4, 1, 4, 5, 0, 9, 10, 11, 12, 13, 14, 15])[k]
    return k[32:272].astype(np.uint8)


# ---- sprite-ok ------------------------------------------------------------------------------------------------
def szilank(f):
    """kristálydenevér: két csapkodó kristályszárny"""
    def r(v):
        d = 3 * f
        poli(v, ((12, 7), (12, 13), (7, 13 - d), (1, 17 - 3 * d), (2, 9 - d), (6, 6)), 3, "kristaly", 1., 1.8)
        poli(v, ((12, 1), (12, 19), (9.5, 12), (9.5, 6)), 6, "burok", .9, 2)
    k = gep(r)
    k[6:9, 11:13] = 12
    k[7, 11:13] = 14
    return k


def furo(f):
    """fúrógép: forgó fej előre (lefelé), két hajtómű"""
    def r(v):
        poli(v, ((12, 1), (12, 10), (5, 10), (3, 7), (4, 2), (8, 1)), 5, "sarga", .85, 2)
        poli(v, ((8, 3), (12, 3), (12, 8), (8, 8)), 7, "acel", .9, 1)
        s = (slice(None), slice(None))
        w = np.clip((20.5 - v.Y) * .62, 0, 6.4)
        d = np.abs(v.X - 12)
        v._tesz(s, (v.Y > 9.5) & (d < w), 3 + (w - d) * .9 + 1.6 * np.sin((v.Y + (v.X - 12) * .5) * 1.5 + f * np.pi), "acel", 1.05)
    k = gep(r)
    k[1, 6:8] = k[1, 16:18] = 12 if f else 14
    return k


def kristalytorony(irany, ej):
    """talajon álló kristály, a hegye balra vagy jobbra lő"""
    def r(v):
        v.kor(12, 10.5, 8.6, 2, "lap", "acel", a=.8)
        for sz, h, w in ((90 - 34 * irany, 12, 3.6), (90 + 60 * irany, 8.5, 3), (-60, 8.5, 3), (-125, 8.5, 3)):
            kristaly(v, 12, 9.5, h, w, sz, 4, "arany", 1.05)
        v.kor(12, 9.5, 3.4, 9, "gomb", "arany", 1)
    k = gep(r)
    k[9:11, 11:13] = 12
    return EJ_SPR[k] if ej else k


EJ_SPR = np.array([0, 1, 2, 1, 4, 1, 4, 3, 8, 1, 2, 3, 12, 5, 6, 7], np.uint8)


def spriteok():
    l = vilag.spriteok()
    e = [szilank(0), szilank(1), furo(0), furo(1)]
    l[10:18] = [EJ_SPR[k] for k in e] + e
    l[60:64] = [szeli(kristalytorony(i, e)) for e in (1, 0) for i in (-1, 1)]
    return l


if __name__ == "__main__":
    import sys
    from PIL import Image
    from domborzat import RGB
    ny = np.load(sys.argv[2])["k"] if len(sys.argv) > 2 else None
    lyuk, kep, ej, cella, maszk, _ = minden()
    np.savez_compressed(sys.argv[1] + ".npz", kep=kep, ej=ej, lyuk=lyuk)
    t = np.nonzero(lyuk[::-1])[0]
    print("lyukak:", [(int(a), int(b)) for a, b in zip(np.r_[t[0], t[1:][np.diff(t) > 1]], np.r_[t[:-1][np.diff(t) > 1], t[-1]])])
    h = [hatter(i) for i in range(3)]
    for nev, k in (("nappal", kep), ("ej", ej)):
        r = RGB[k]
        r[k == T] = (30, 30, 90)
        n = 6
        q = VIDEK * 8 // n
        ki = np.hstack([np.pad(r[-(i + 1) * q:len(r) - i * q], ((0, 0), (0, 8), (0, 0))) for i in range(n)])
        Image.fromarray(ki).save(sys.argv[1] + "_" + nev + ".png")
    k = np.hstack([np.repeat(q, 2, 1) for q in h])
    Image.fromarray(RGB[k]).save(sys.argv[1] + "_hatter.png")
    s = spriteok()
    k = np.hstack([s[i] for i in list(range(10, 18)) + list(range(60, 64))])
    b = np.hstack([np.pad(tomb(c.lower(), c.isupper()), ((0, 5), (0, 8))) for c in "kKtT"] * 3)
    r = RGB[np.vstack([k, b[:, :k.shape[1]]])]
    Image.fromarray(r).resize((r.shape[1] * 5, r.shape[0] * 5), 0).save(sys.argv[1] + "_spr.png")
