"""Night Lightning: a negyedik pálya, a Foundry világa: ősi öntöde. Olvadt fém folyik, futószalagok járnak, prések csapódnak össze.
A fém, a szalag, a prések és a lámpáik mozgó csempék (elo.asm); a fém körül a padló vörösen dereng."""
import numpy as np
import domborzat
from domborzat import B4, T, Vaszon, nd
import vilag
from vilag import SOR, VIDEK, W, KOR, ZAJ_F, ZAJ_G, ZAJ_K, fedelzet, gep, poli, szeli, talapzat, torony, radar

for nev, a in {
    "tegla": ((0, 4, 5, 7), (.12, .46, .86, 1.3)),
    "vas": ((0, 1, 3, 7, 15), (.10, .36, .74, 1.12, 1.45)),
    "narancs": ((0, 4, 6, 14, 15), (.05, .28, .58, .98, 1.3)),
    "salak": ((0, 4, 6), (.2, .7, 1.2)),
}.items():
    domborzat.ANYAG[nev] = a
    if nev not in domborzat.NEVEK:
        domborzat.NEVEK.append(nev)

SZIKLA, SZIKLA_SULY = (0, 4, 5, 7, 6), .5
HATTEREK = (0, 2, 1, 0, 2, 0, 1, 2, 0)          # fogaskerekek, dugattyúk, olvadt tó a mélyben
FORRAS = ("vilag4.py", "vilag.py", "domborzat.py", "csempe.py")
EJ = np.array([0, 0, 2, 1, 4, 1, 4, 3, 8, 1, 2, 3, 12, 5, 14, 7], np.uint8)
MOZGO = 32                                      # 0-15 fém, 16-19 szalag, 20-23 és 24-27 a két présfajta, 28-31 a lámpájuk
FAZIS = 8
FEM, SZALAG, PRES, LAMPA = 0, 16, 20, 28
AGYUK = ((40, 60), (128, 60), (84, 100), (24, 146), (144, 146), (84, 188), (20, 236), (148, 236), (84, 300), (36, 344), (132, 344), (84, 402),
         (28, 446), (140, 446), (84, 520), (24, 566), (144, 566), (84, 606), (36, 664), (132, 664), (84, 716), (24, 770), (144, 770), (84, 838))
# futószalagok: t (páros, az alsó sora); a rajtuk utazó lövegek a hullámok közt (hullam.py)
SZALAGOK = (70, 110, 160, 206, 260, 330, 372, 428, 470, 540, 580, 646, 690, 744, 800, 850)
# prések: t (páros): 12 darab 16 x 16-os hely: A, B: a két ütem, #: tömör fal, .: szabad
PRESEK = {
    86: "##AAAA..AA##", 128: "#BBBB..AAAA#", 176: "##AA.BB.AA##", 220: "AAAA....BBBB", 222: "AAAA....BBBB", 280: "##BBB..AAA##",
    316: "#AAA.BB.AAA#", 354: "##BBAA.BBAA#", 390: "AAAAA..BBBBB", 392: "AAAAA..BBBBB", 456: "#BB.AAAA.BB#", 500: "##AAABBBAA##",
    530: "BBB.AAAA.BBB", 556: "#AAAA..BBBB#", 620: "##BB.AA.BB##", 622: "##BB.AA.BB##", 676: "AAABBB.AAABB"[:12], 704: "#BBBB.AAAAA#", 730: "#AA.BBBB.AA#",
    782: "##AAABBBAA##", 822: "BBBB.AA.BBBB", 824: "BBBB.AA.BBBB", 864: "#AAAA..BBBB#"}


# ---- mozgó csempék ---------------------------------------------------------------------------------------------
def fem_kep(p):
    """32 x 32: lassan lefelé folyó olvadt fém, rajta sötétebb kéregdarabok"""
    Y, X = np.mgrid[:32, :32].astype(float)
    w = 2 * np.pi
    x, y, i = X / 32, Y / 32, p / FAZIS
    s = lambda kx, ky, m, d, a: a * np.sin(w * (kx * x + ky * y - m * i) + d)  # noqa: E731
    torz = s(1, 1, 1, 0, .16) + s(1, -2, -1, 2, .10)
    h = np.sin(w * (x * 2 + y - i) + torz * 8) * .6 + np.sin(w * (x - 2 * y + 2 * i) + 1 + torz * 6) * .5 + s(3, 2, 2, 1, .22) + s(-4, 3, 1, .4, .16)
    q = (B4[Y.astype(int) % 4, X.astype(int) % 4] + .5) / 16 - .5
    v = np.interp(h, (-1.3, -.75, -.2, .45, 1.0, 1.35), (0, 1, 2, 3, 4, 4.5)) + q * .9
    return np.array((4, 4, 12, 14, 14, 15), np.uint8)[np.clip(np.round(v), 0, 5).astype(int)]


def szalag_kep(p):
    """16 x 16: gumiszalag léccel, fázisonként 4 képpontot megy jobbra"""
    Y, X = np.mgrid[:16, :16]
    x = (X - 4 * p) % 16
    k = np.where((X + Y) % 2 == 0, 0, 1)
    k[(x == 2)] = 7
    k[(x == 3)] = 3
    k[(x == 4)] = 0
    k[(x > 8) & (x < 14) & (Y > 5) & (Y < 10)] = 4
    k[(x > 9) & (x < 13) & (Y > 5) & (Y < 8)] = 6
    k[0] = k[15] = 0
    return k.astype(np.uint8)


def pres_kep(p, e=False):
    """16 x 16: két pofa felülről és alulról; p = 0 nyitva .. 7 zárva"""
    Y, X = np.mgrid[:16, :16]
    k = np.where((X + Y) % 4 == 0, 1, 0)                # nyitva: a sötét akna
    k[(X % 8 == 3) & (Y % 2 == 0)] = 4
    d = (0, 2, 3, 4, 5, 6, 7, 8)[p]
    f = np.minimum(Y, 15 - Y)                           # távolság a peremtől
    pofa = f < d
    b = np.array((3, 7, 7, 15, 7, 7, 3, 1))[X % 8]
    k = np.where(pofa, b, k)
    el = pofa & (f >= d - 3)
    k = np.where(el, np.where((X + f) % 6 < 3, 14, 0), k)      # a pofák éle: veszélysáv
    if p == 7:
        k[7:9] = np.where(X[7:9] % 2, 15, 12)
    if e:
        k = np.where(k == 15, 7, np.where(k == 7, 3, np.where(k == 3, 1, k)))
    return k.astype(np.uint8)


def lampa_kep(p, e=False):
    """16 x 16: a prések forgó jelzőfénye"""
    Y, X = np.mgrid[:16, :16] + .5
    t = np.hypot(X - 8, Y - 8)
    a = (np.arctan2(Y - 8, X - 8) / (2 * np.pi) - p / 8) % .5
    k = np.zeros((16, 16), np.uint8)
    k[t < 8] = 3 if not e else 1
    k[t < 6.6] = 0
    k[t < 6] = 4
    k[(t < 6) & (a < .20)] = 12
    k[(t < 5) & (a < .12)] = 14
    k[t < 1.8] = 15
    return k


def mozgo_csempek():
    import csempe
    ki = b""
    for p in range(FAZIS):
        for e in (True, False):
            sz = szalag_kep(p)
            l = [fem_kep(p), np.where(e, np.array([0, 1, 2, 1, 4, 1, 4, 3])[np.minimum(sz, 7)], sz), pres_kep(p, e), pres_kep(p, e), lampa_kep(p, e)]
            ki += b"".join(csempe.negyes(csempe.szeletel(k.astype(np.uint8)).reshape(-1, 64)) for k in l)
    assert len(ki) == 16384, len(ki)
    return ki


# ---- a tárgyak ---------------------------------------------------------------------------------------------------
class Uzem(Vaszon):
    """a vászon mellett: hol van olvadt fém (képpont), és melyik cella milyen mozgó csempe"""
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.fem = np.zeros((self.h, self.w), bool)
        self.moz = np.full((self.h // 8, self.w // 8), -1)

    def onts(self, be_fn, x, y, w, h):
        """olvadt fém: be_fn(X, Y) a téglalapon belül"""
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        Y, X = np.mgrid[y0:y1, x0:x1] + .5
        be = be_fn(X - x, Y - y)
        self.fem[y0:y1, x0:x1] |= be
        self.lyuk[y0 * 4:y1 * 4, x0 * 4:x1 * 4] |= np.repeat(np.repeat(be, 4, 0), 4, 1)


def csatorna(v, x, y0, y1, w=32, z=6):
    """egyenes öntőcsatorna, függőlegesen; a széle samott"""
    v.doboz(x - 8, y0, w + 16, y1 - y0, z, "tegla", 2.5, a=1.1)
    for y in range(int(y0) // 16 * 16, int(y1), 16):
        for q in (x - 8, x + w + 1):
            v.verem(q, y, 7, 1.2, 2.5)
    v.verem(x - 1.5, y0 + 3, w + 3, y1 - y0 - 6, 6, "salak", .8)
    v.onts(lambda X, Y: np.ones(X.shape, bool), int(x), int(y0) + 5, w, int(y1 - y0) - 10)


def folyo(v, y, x0=0, x1=W, h=24, z=6):
    """vízszintes öntőcsatorna"""
    v.doboz(x0, y - 8, x1 - x0, h + 16, z, "tegla", 2.5, a=1.1)
    for x in range(int(x0) // 16 * 16, int(x1), 16):
        for q in (y - 8, y + h + 1):
            v.verem(x, q, 1.2, 7, 2.5)
    v.verem(x0, y - 1.5, x1 - x0, h + 3, 6, "salak", .8)
    v.onts(lambda X, Y: np.ones(X.shape, bool), int(x0), int(y), int(x1 - x0), h)


def kemence(v, x, y, r=36):
    """nyitott tetejű olvasztókemence"""
    v.doboz(x - r - 6, y - r - 6, 2 * r + 12, 2 * r + 12, 8, "vas", 2, a=.62, sarok=16)
    v.kor(x, y, r + 2, 18, "lap", "tegla", a=1.05, el=6)
    v.kor(x, y, r + 1, 17, "gyuru", "vas", 5, 1.)
    v.kor(x, y, r - 5, 17, "gyuru", "narancs", 4, .9)
    v.kor(x, y, r - 8, 8, "lap", "salak", a=.6)
    n = r - 10
    v.onts(lambda X, Y: np.hypot(X - n, Y - n) < n, x - n, y - n, 2 * n, 2 * n)
    for i in range(8):
        a = i * np.pi / 4 + .39
        v.kor(x + np.cos(a) * (r + 1), y + np.sin(a) * (r + 1), 3, 21, "gomb", "vas", .8, 1.1)


def forma(v, x, y, sor=3, osz=3):
    """öntőformák: megtöltött és már kihűlt tuskók"""
    v.doboz(x - 4, y - 4, osz * 24 + 8, sor * 24 + 8, 6, "vas", 2, a=.6, sarok=4)
    for j in range(sor):
        for i in range(osz):
            a, b = x + i * 24 + 2, y + j * 24 + 2
            v.doboz(a, b, 20, 20, 10, "tegla", 2, a=1.05)
            if (i * 2 + j) % 3 == 0:
                v.verem(a + 3, b + 3, 14, 14, 5, "salak", .8)
                v.onts(lambda X, Y: np.ones(X.shape, bool), int(a + 4), int(b + 4), 12, 12)
            else:
                v.doboz(a + 4, b + 4, 12, 12, 13, ("acel", "narancs")[(i + j) % 2], 2.5, a=.9)


def daru(v, y, x, z=26):
    """futódaru: két sín közt híd, rajta üst"""
    for q in (0, 184):
        v.doboz(q, y - 40, 8, 96, 12, "vas", 1.5, a=.7)
    v.doboz(0, y, W, 6, z, "narancs", 1.5, a=.95)
    v.doboz(0, y + 14, W, 6, z, "narancs", 1.5, a=.95)
    for q in range(4, W, 16):
        v.doboz(q, y + 5, 3, 10, z - 2, "vas", .8, a=.9)
    v.doboz(x - 14, y - 4, 28, 28, z + 4, "acel", 2, a=.85, sarok=5)
    v.kor(x, y + 10, 9, z + 5, "gyuru", "sotet", 4)
    v.kor(x, y + 10, 4, z + 5, "gomb", "piros", .8)
    for q in (x - 11, x + 9):
        v.lampa(int(q), int(y) - 2, 2, 2, 14)


def ulleszt(v, x, y, w, h, z=22):
    """gépblokk dugattyúkkal"""
    v.doboz(x, y, w, h, z, "burok", 3, a=.78, sarok=6)
    v.doboz(x + 4, y + 4, w - 8, h - 8, z + 3, "vas", 1.5, a=.72)
    for i in range(int(w - 16) // 20 + 1):
        v.kor(x + 14 + i * 20, y + h / 2, 7.5, z + 4, "gyuru", "acel", 3)
        v.kor(x + 14 + i * 20, y + h / 2, 5, z + 5, "gomb", "narancs", .7, .9)


def akna(v, x, y, w, h):
    """rácsos nyílás, alatta a mélység"""
    v.doboz(x - 6, y - 6, w + 12, h + 12, 10, "vas", 2, a=.85, sarok=6)
    s, X, Y = v.resz(x - 3, y - 3, w + 6, h + 6)
    be = (X > 0) & (X < w + 6) & (Y > 0) & (Y < h + 6)
    v._tesz(s, be, 10, "sarga", .8)
    v._tesz(s, be & ((X + Y) % 8 < 4), 10, "fekete", .3)
    s, X, Y = v.resz(x, y, w, h)
    d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y))
    v._tesz(s, d > 0, 8 - d * 4, "sotet", .8)
    v.lyuk[s] |= d > 2.5
    for q in range(int(x) + 20, int(x + w) - 6, 24):          # tartógerendák
        v.doboz(q, y, 5, h, 6, "vas", 1.5, a=.8)


def futoszalag(v, y):
    """y: a 16 képpontos szalag teteje (8-cal osztható)"""
    v.doboz(0, y - 8, W, 32, 9, "vas", 2, a=.72)
    for x in range(0, W, 16):
        v.kor(x + 8, y - 4, 2.4, 9.4, "gomb", "narancs", .5)
        v.kor(x + 8, y + 20, 2.4, 9.4, "gomb", "narancs", .5)
    for i in range(24):
        for j in range(2):
            v.moz[y // 8 + j, i] = SZALAG + j * 2 + i % 2


def presor(v, y, terv, t):
    """y: a 16 képpontos sor teteje; fölötte-alatta a prések háza"""
    v.doboz(0, y - 16, W, 48, 14, "vas", 2, a=.60)
    v.verem(0, y - 1, W, 18, 6, "fekete", .6)
    for i, c in enumerate(terv):
        x = i * 16
        if c in "AB":
            for q in (y - 14, y + 18):                         # hidraulika
                v.doboz(x + 1, q, 14, 12, 18, "narancs" if c == "A" else "acel", 2, a=.9, sarok=3)
                v.kor(x + 8, q + 6, 3.6, 19, "gyuru", "sotet", 2)
            for a in range(2):
                for b in range(2):
                    v.moz[y // 8 + a, i * 2 + b] = PRES + (4 if c == "B" else 0) + a * 2 + b
        elif c == "#":
            v.doboz(x, y - 14, 16, 44, 24, "burok", 2.5, a=.8)
            v.doboz(x + 3, y - 10, 10, 36, 26, "vas", 1.5, a=.8)
        else:
            v.doboz(x, y - 16, 16, 48, 6, "vas", 1, a=.9)
            s, X, Y = v.resz(x, y - 16, 16, 48, 0)
            v._tesz(s, (X > 0) & (X < 16) & (Y > 0) & (Y < 48) & ((X + Y) % 16 < 3), 6.2, "sarga", .7)
    for i in (0, 11):
        if terv[i] == "#":
            for a in range(2):
                for b in range(2):
                    v.moz[y // 8 + a, i * 2 + b] = LAMPA + a * 2 + b


def padlo(v):
    """öntöttvas lapok, közöttük fugák; a falak mentén tégla"""
    k, f, g = (v.csempez(q) for q in (ZAJ_K, ZAJ_F, ZAJ_G))
    X, Y = v.X % 32, v.Y % 32
    d = np.minimum(np.minimum(X, 32 - X), np.minimum(Y, 32 - Y))
    v.z = (1.4 - np.clip(1.6 - d, 0, None) * 1.2 + g * .35).astype(np.float32)
    rombusz = (np.abs((X + Y) % 8 - 4) < 1) ^ (np.abs((X - Y) % 8 - 4) < 1)
    nagy = ((v.X // 32 + v.Y // 32) % 3 == 0)
    v.z += np.where(rombusz & (d > 4) & nagy, .55, 0).astype(np.float32)
    v.a = (.66 + .10 * k + np.where(nagy, .05, -.03)).astype(np.float32)


def terem(v, o, terv):
    """téglafalak a két oldalon: (t, bal, jobb)"""
    t = [q[0] for q in terv]
    tt = (o(0) - v.Y[:, :1]) / 8
    i = np.clip(np.searchsorted(t, tt[:, 0], "right") - 1, 0, len(terv) - 1)
    b, j = (np.array([q[n] for q in terv])[i][:, None] for n in (1, 2))
    d = np.maximum(b - v.X, j - (W - v.X))
    be = d > 0
    sor = np.floor(v.Y / 8)
    x = (v.X + 8 * (sor % 2)) % 16
    y = v.Y % 8
    fuga = (np.minimum(x, 16 - x) < .8) | (np.minimum(y, 8 - y) < .8)
    zz = np.where(d < 4, 22 + np.clip(d - 2, -4, 0), 20 - fuga * 1.8 + v.csempez(ZAJ_G) * .6)
    v._tesz((slice(None), slice(None)), be, zz, "tegla", .92)
    v.a = np.where(be & (d < 4), 1.15, v.a)


def tajolt(v, o):
    terem(v, o, ((-20, 16, 16), (40, 0, 0), (76, 24, 24), (100, 0, 0), (134, 16, 16), (168, 0, 0), (236, 32, 0), (250, 0, 0), (290, 24, 24), (324, 0, 0), (396, 16, 16),
                 (420, 0, 0), (484, 24, 24), (512, 0, 0), (590, 16, 16), (636, 0, 0), (700, 24, 24), (736, 0, 0), (776, 24, 24), (834, 0, 0), (870, 32, 32)))
    r = np.random.RandomState(4)
    # ---- 1. a rakodó
    fedelzet(v, 32, o(14), ("0660", "5005", "0110"), 6)
    kemence(v, 96, o(34), 40)
    csatorna(v, 80, o(58), o(40), 32)
    forma(v, 12, o(48), 3, 2)
    forma(v, 132, o(48), 3, 2)
    ulleszt(v, 24, o(24), 40, 28)
    ulleszt(v, 128, o(24), 40, 28)
    # ---- 2. az első csarnok: aknák, fogaskerekek a mélyben
    akna(v, 36, o(104) - 24, 120, 48)
    folyo(v, o(121), h=24)
    daru(v, o(140), 60)
    akna(v, 24, o(156), 56, 72)
    akna(v, 112, o(156), 56, 72)
    kemence(v, 40, o(196) + 12, 34)
    kemence(v, 152, o(196) + 12, 34)
    csatorna(v, 80, o(217), o(208), 32)
    # ---- 3. a hengersor: zárt padló (háttércsere)
    fedelzet(v, 32, o(256), ("0660", "7007", "0550", "6006"), 6)
    folyo(v, o(234), h=16)
    forma(v, 12, o(276), 4, 2)
    forma(v, 132, o(276), 4, 2)
    csatorna(v, 80, o(278), o(264), 32)
    # ---- 4. olvadt tó: hidak a fém fölött
    v.doboz(0, o(312), W, 176, 6, "tegla", 3, a=1.0)
    v.verem(4, o(312) + 4, W - 8, 168, 6, "salak", .8)
    v.onts(lambda X, Y: np.ones(X.shape, bool), 6, o(312) + 7, W - 12, 160)
    for x in (64, 104):
        v.doboz(x, o(312), 24, 176, 12, "vas", 2, a=.8)
        v.doboz(x + 4, o(312), 16, 176, 13, "acel", 1, a=.6)
        for y in range(0, 176, 16):
            v.verem(x + 5, o(312) + y, 14, 1.5, 2)
    kemence(v, 96, o(301), 34)
    akna(v, 28, o(350), 136, 88)
    daru(v, o(364), 130)
    folyo(v, o(384), h=24)
    akna(v, 24, o(418), 56, 80)
    akna(v, 112, o(418), 56, 80)
    # ---- 5. a nagy olvasztó
    kemence(v, 96, o(444), 44)
    for x in (24, 168):
        kemence(v, x, o(436), 26)
    folyo(v, o(466) + 4, h=16)
    fedelzet(v, 0, o(494) , ("061", "605"), 6)
    fedelzet(v, 96, o(494), ("160", "506"), 6)
    csatorna(v, 80, o(526), o(504), 32)
    ulleszt(v, 16, o(522), 48, 36)
    ulleszt(v, 128, o(522), 48, 36)
    akna(v, 16, o(576), 160, 104)
    folyo(v, o(552), h=16)
    # ---- 6. a futómű: szalagok, formák
    forma(v, 12, o(604), 4, 2)
    forma(v, 132, o(604), 4, 2)
    kemence(v, 96, o(596), 36)
    csatorna(v, 80, o(618), o(601), 32)
    daru(v, o(634), 90)
    v.doboz(0, o(668), W, 128, 6, "tegla", 3, a=1.0)
    v.verem(4, o(668) + 4, W - 8, 120, 6, "salak", .8)
    v.onts(lambda X, Y: np.ones(X.shape, bool), 6, o(668) + 7, W - 12, 112)
    for x in (24, 80, 136):
        v.doboz(x, o(668), 32, 128, 12, "vas", 2, a=.8)
        v.doboz(x + 4, o(668), 24, 128, 13, "acel", 1, a=.62)
        for y in range(0, 128, 16):
            v.verem(x + 5, o(668) + y, 22, 1.5, 2)
    # ---- 7. a présgépek sora
    ulleszt(v, 8, o(702), 72, 36)
    ulleszt(v, 112, o(702), 72, 36)
    akna(v, 28, o(726), 136, 72)
    kemence(v, 44, o(758), 34)
    kemence(v, 148, o(758), 34)
    csatorna(v, 80, o(778), o(750), 32)
    akna(v, 28, o(796), 136, 48)
    folyo(v, o(816), h=24)
    # ---- 8. a kapu
    kemence(v, 96, o(836), 40)
    akna(v, 12, o(846), 40, 88)
    akna(v, 140, o(846), 40, 88)
    fedelzet(v, 32, o(886), ("0660", "5005", "0110"), 6)
    v.doboz(0, o(896), W, 64, 24, "burok", 4, a=.8)
    for x in (32, 96, 160):
        v.kor(x, o(892), 24, 26, "gyuru", "narancs", 6)
        v.kor(x, o(892), 15, 25, "gomb", "piros", .5, .9)
    for t in SZALAGOK:
        assert t % 2 == 0
        futoszalag(v, o(t + 2))
    for t, s in PRESEK.items():
        assert t % 2 == 0 and len(s) == 12
        presor(v, o(t + 2), s, t)


def feny(k, v):
    """az olvadt fém a képre, körülötte vörös derengés; -> nappali, éjszakai kép, mozgó cellák"""
    h, w = k.shape
    moz = v.moz.copy()
    fem = v.fem & (k == T)
    c = fem.reshape(h // 8, 8, w // 8, 8).all((1, 3)) & (moz < 0)
    Yc, Xc = np.mgrid[:h // 8, :w // 8]
    moz = np.where(c, FEM + (Yc % 4) * 4 + Xc % 4, moz)
    p = np.tile(fem_kep(0), (h // 32 + 1, w // 32 + 1))[:h, :w]
    ki = np.where(fem, p, k)
    if fem.any():
        d = nd.distance_transform_edt(~fem)
        Y, X = np.mgrid[:h, :w]
        q = (B4[Y % 4, X % 4] + .5) / 16
        g = np.exp(-d / 9.) * 1.15
        meleg = np.array([0, 4, 6, 6, 4, 4, 14, 14, 8, 5, 14, 14, 12, 12, 14, 15], np.uint8)
        ki = np.where(~fem & (k != T) & (g > q), meleg[ki], ki)
        szel = ~fem & (k != T) & (d <= 1.5)
        ki = np.where(szel, 12, ki)
        belso = fem & (nd.distance_transform_edt(fem) <= 1.2)
        ki = np.where(belso, 4, ki)
    ej = EJ[ki].copy()
    ej[ki == T] = T
    if fem.any():
        izzik = (g > q) | fem
        ej = np.where(izzik & (k != T) | fem, np.where(ki == 14, np.where(fem, 14, 6), ki), ej)
    return ki.astype(np.uint8), ej.astype(np.uint8), moz


def palya():
    pad = 64
    v = Uzem(W, VIDEK * 8 + 2 * pad, 0, "vas")
    o = lambda t: int(VIDEK - t) * 8 + pad  # noqa: E731
    padlo(v)
    tajolt(v, o)
    for x, t in AGYUK:
        talapzat(v, x, o(t) - 24)
    ki, ej, moz = feny(v.kep(), v)
    a, ae, am = arena()
    n = 256 // KOR
    p = pad // 8
    return np.vstack([a] * n + [ki[pad:-pad]]), np.vstack([ae] * n + [ej[pad:-pad]]), np.vstack([am] * n + [moz[p:-p]])


def arena():
    """a kapun túl: két öntőcsatorna közt az akna"""
    h = KOR * 8
    v = Uzem(W, 3 * h, 0, "vas")
    padlo(v)
    csatorna(v, 24, -20, 3 * h + 20, 16)
    csatorna(v, 152, -20, 3 * h + 20, 16)
    for i in range(3):
        akna(v, 64, i * h + 24, 64, 80)
        akna(v, 64, i * h + 152, 64, 80)
        for y in (0, 128):
            v.doboz(52, i * h + y + 2, 88, 14, 12, "narancs", 2, a=.9)
    k, e, m = feny(v.kep(), v)
    return k[h:2 * h], e[h:2 * h], m[KOR:2 * KOR]


FELHOK = [(9, 22), (1, 52), (12, 96), (2, 116), (12, 136), (3, 168), (12, 196), (2, 228), (12, 246), (3, 268), (12, 290), (2, 322), (12, 340), (3, 362),
          (12, 378), (2, 402), (12, 420), (3, 440), (12, 478), (2, 508), (12, 546), (3, 566), (12, 590), (2, 610), (12, 636), (3, 656), (12, 682),
          (2, 710), (12, 750), (3, 770), (12, 808), (3, 838)] + [(4, 896 + 128 * i + 40) for i in (0, 1)]
FUST = np.array([0, 1, 2, 5, 4, 5, 6, 7, 8, 1, 10, 7, 12, 7, 14, 15], np.uint8)       # füst: szürke, lilás árnyék
FUST_EJ = np.array([0, 0, 2, 1, 4, 1, 6, 5, 8, 1, 10, 5, 12, 5, 14, 7], np.uint8)


def minden():
    elso = len(vilag.VEDETT)
    kep, ej, moz = palya()
    lyuk = (kep == T).any(1).reshape(SOR, 8).any(1)
    cella = np.zeros((SOR, W // 8), bool)
    f, be, s = vilag.felho()
    h, w = f.shape
    for x, t in FELHOK:
        y = SOR - t - h // 8
        m = np.repeat(np.repeat(moz[y:y + h // 8, x:x + w // 8] < 16, 8, 0), 8, 1) & be      # a prés és a szalag fölött nincs füst
        kep[y * 8:y * 8 + h, x * 8:x * 8 + w][m] = FUST[f[m]]
        ej[y * 8:y * 8 + h, x * 8:x * 8 + w][m] = FUST_EJ[f[m]]
        cella[y:y + h // 8, x:x + w // 8] |= ((s.reshape(h // 8, 8, w // 8, 8) > .35).mean((1, 3)) > .5) & (moz[y:y + h // 8, x:x + w // 8] < 16)
        c = moz[y:y + h // 8, x:x + w // 8]
        c[(c < 16) & be.reshape(h // 8, 8, w // 8, 8).any((1, 3))] = -1
    for p in (0,):                                  # a mozgó cellák első képe, az előnézethez
        l = np.vstack([np.hstack([szalag_kep(p)] * 1), pres_kep(5), pres_kep(7), lampa_kep(p)])
        for y, x in np.argwhere(moz >= 16):
            n = moz[y, x] - 16
            a, b = n // 4 * 16 + n % 4 // 2 * 8, n % 2 * 8
            kep[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = l[a:a + 8, b:b + 8]
            ej[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = EJ[l[a:a + 8, b:b + 8]]
        F = np.tile(fem_kep(0), (SOR // 4, W // 32))
        m = np.repeat(np.repeat((moz >= 0) & (moz < 16), 8, 0), 8, 1)
        kep[m] = F[m]
        ej[m] = F[m]
    maszk = np.zeros((SOR // 2, 3), np.uint8)       # 16 képpontonként 2 bit: 1, 2: a két présfajta
    for t, s in PRESEK.items():
        y = SOR - t - 2
        for i, c in enumerate(s):
            if c in "AB":
                maszk[y // 2, i // 4] |= (1 if c == "A" else 2) << (6 - 2 * (i % 4))
    return lyuk, kep, ej, cella, maszk, vilag.vedett_hely(vilag.VEDETT[elso:]), moz


# ---- a TVC saját képe: a mélység ----------------------------------------------------------------------------
def hatter(n):
    v = Vaszon(W, 304, -40, "sotet")
    r = np.random.RandomState(70 + n)
    v.a[:] = .5
    if n == 0:                                  # egymásba kapó fogaskerekek
        for x, y, q in ((40, 66, 44), (132, 40, 40), (120, 140, 56), (30, 190, 38), (150, 250, 46), (60, 270, 36)):
            s, t, X, Y = v.kor(x, y, q, -26, "lap", "rozsda", a=.9, el=3)
            sz = np.arctan2(Y, X)
            v._tesz(s, (t < q) & (t > q * .84) & (np.cos(sz * round(q / 2.4)) < 0), -38, "fekete", .4)
            v._tesz(s, (t < q * .72) & (t > q * .3) & (np.abs(np.sin(sz * 2.5)) > .4), -34, "fekete", .5)
            v.kor(x, y, q * .24, -22, "gomb", "acel", .8)
    elif n == 2:                                # dugattyúsor
        for y in range(4, 304, 40):
            for x in range(4, 192, 47):
                v.doboz(x, y, 38, 32, -34, "rozsda", 3, a=.8, sarok=4)
                v.kor(x + 19, y + 16, 12, -28, "gyuru", "acel", 4)
                v.kor(x + 19, y + 16, 7, -30 + r.randint(0, 3) * 5, "gomb", "acel", .7, .9)
        for x in (44, 138):
            v.cso(x, 0, 304, 4, -20, True, "rozsda", 24, a=.8)
    else:
        v.z += nd.gaussian_filter(r.uniform(-1, 1, v.z.shape), 24) * 260
    v.a *= .62
    k = v.kep(kor=.32, ero=.8, szeles=2)
    k = np.array([0, 0, 0, 1, 4, 1, 4, 5, 0, 1, 6, 5, 4, 5, 6, 7], np.uint8)[k]
    Y, X = np.mgrid[:304, :96]
    q = (B4[Y % 4, X % 4] + .5) / 16
    if n == 1:                                  # olvadt tó, fekete szigetekkel
        z = nd.gaussian_filter(v.z.reshape(304, 4, 96, 8).mean((1, 3)), 1)
        d = np.interp(-39 - z, (-1, 0, 2, 6, 12), (0, 1, 1.8, 2.6, 3.2))
        k = np.where(d > .3, np.array((0, 4, 12, 6, 14))[np.clip(np.floor(d + q * .9), 0, 4).astype(int)], k)
        k = np.where((k == 14) & (q < .6), 12, k)
    else:                                       # alulról vörös derengés
        g = nd.gaussian_filter(r.uniform(-1, 1, (304, 96)), 16)
        k = np.where((k == 0) & (g / np.abs(g).max() * .5 + .25 > q), 4, k)
    for _ in range(24):
        y, x = r.randint(0, 300), r.randint(0, 95)
        k[y, x] = (14, 12)[r.randint(2)]
    return k[32:272].astype(np.uint8)


# ---- sprite-ok ------------------------------------------------------------------------------------------------
def fureszes(f):
    """körfűrész-drón"""
    def r(v):
        s, t, X, Y = v.kor(12, 10.5, 9.6, 2, "lap", "acel", a=1.05, el=2)
        sz = np.arctan2(Y, X) + f * np.pi / 10
        ki = (t > 7.4 + 1.2 * ((sz * 10 / (2 * np.pi)) % 1) * 1.6)
        v.lyuk[s] |= ki
        v._tesz(s, (t < 7) & (np.abs(np.sin(sz * 2.5)) < .25), 2.2, "sotet", .7)
        v.kor(12, 10.5, 4.6, 4, "gomb", "narancs", .9)
    k = gep(r)
    k[9:12, 11:13] = 12
    k[10, 11:13] = 15
    return k


def kalapacs(f):
    """repülő kalapács: széles fej elöl, két fúvóka hátul"""
    def r(v):
        poli(v, ((12, 9), (12, 20), (3, 20), (1.6, 17), (1.6, 12), (4, 9)), 5, "vas", 1.0, 2.4)
        poli(v, ((12, 1), (12, 10), (8, 10), (7, 4), (9, 1)), 7, "narancs", .95, 1.8)
        for x in (4.5, 19.5):
            v.cso(x - 2, 3, 7, 2, 3, True, "burok", 0)
    k = gep(r)
    k[18:20, 4:20] = np.where(np.arange(16) % 4 < 2, 14, 0)
    k[1:3, 3:6] = k[1:3, 18:21] = 12 if f else 14
    k[5:7, 11:13] = 12
    return k


EJ_SPR = np.array([0, 1, 2, 1, 4, 1, 4, 3, 8, 1, 2, 3, 12, 5, 6, 7], np.uint8)


def spriteok():
    l = vilag.spriteok()
    e = [fureszes(0), fureszes(1), kalapacs(0), kalapacs(1)]
    l[10:18] = [EJ_SPR[k] for k in e] + e
    return l


if __name__ == "__main__":
    import sys
    import vilag4
    from vilag3 import elonezet
    elonezet(vilag4, sys.argv[1])
