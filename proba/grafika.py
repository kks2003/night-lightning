"""Night Lightning: a próba rajzai, mind programból. Szín: IRGB, 8 = átlátszó.

Minden csempének két képe van: éjszakai és villámfényben látszó; a játék a két készlet között vált."""
import numpy as np

T = 8                                           # átlátszó
W, H = 192, 1024                                # a játéktér és a pálya, képpont
rnd = np.random.RandomState(2387)


def ures(h, w):
    return np.full((h, w), T, np.uint8), np.full((h, w), T, np.uint8)


def talaj():
    """négyféle 8x8-as talaj: éjjel szinte fekete, villámfényben kékes por"""
    ki = []
    for i in range(4):
        d, l = ures(8, 8)
        yy, xx = np.mgrid[:8, :8]
        l[(yy + xx) % 2 == 0] = 1
        for _ in range(i):
            y, x = rnd.randint(0, 8, 2)
            d[y, x] = 1
            l[y, x] = 9
        ki.append((d, l))
    return ki


def korong(n, r, gyuru=False):
    yy, xx = np.mgrid[:n, :n] - (n - 1) / 2
    return np.hypot(yy, xx), xx + yy, xx, yy


def krater(n):
    d, l = ures(n, n)
    t, atlo, xx, yy = korong(n, 0)
    r = n / 2 - 1
    be = t < r
    l[be] = np.where((np.indices((n, n)).sum(0) % 2 == 0)[be], 1, 0)
    l[be & (atlo > r * .5)] = 9
    perem = be & (t > r - 2)
    d[perem & (atlo > 0)] = 1
    d[perem & (atlo < -r * .7)] = 5
    l[perem] = np.where(atlo[perem] < 0, 11, 3)
    return d, l


def kupola(n=48):
    d, l = ures(n, n)
    t, atlo, xx, yy = korong(n, 0)
    r = n / 2 - 1
    be = t < r
    d[be] = 0
    l[be] = 1
    l[be & (atlo < 4)] = 9
    l[be & (atlo < -14)] = 11
    bord = be & ((np.abs(xx) < 1) | (np.abs(yy) < 1) | (np.abs(t - r * .55) < .8))
    d[bord] = 1
    l[bord] = 3
    d[be & (t > r - 2)] = 9
    l[be & (t > r - 2)] = 15
    for a in range(12):                         # ablakok, néhány még ég
        y, x = (np.array([np.sin(a * np.pi / 6 + .26), np.cos(a * np.pi / 6 + .26)]) * r * .78 + n / 2).astype(int)
        d[y - 1:y + 1, x - 1:x + 1] = (14, 1, 5, 6)[a * 7 % 4]
        l[y - 1:y + 1, x - 1:x + 1] = 14
    return d, l


def haz(m, kod):
    d, l = ures(m * 8, 32)
    d[1:-1, 1:-1] = 0
    l[1:-1, 1:-1] = 7
    l[1:-1, 24:-1] = 3
    for a, c, c2 in ((d, 1, 9), (l, 15, 3)):
        a[1, 1:-1] = a[1:-1, 1] = c2 if a is d else c
        a[-2, 1:-1] = a[1:-1, -2] = c if a is d else c2
    for y in range(5, m * 8 - 5, 8):
        for x in range(5, 28, 8):
            eg = (kod >> ((y // 8 * 3 + x // 8) % 8)) & 1
            d[y:y + 2, x:x + 3] = 14 if eg else 1
            l[y:y + 2, x:x + 3] = 14 if eg else 0
    return d, l


def napelem():
    d, l = ures(8, 8)
    d[:7, :7], l[:7, :7] = 0, 9
    d[0, :7] = d[:7, 0] = 1
    l[0, :7] = l[:7, 0] = 15
    l[3, 1:7] = l[1:7, 3] = 1
    return d, l


def cso(fugg):
    d, l = ures(8, 8)
    d[2:6], l[2:6] = 0, 7
    d[2], d[5] = 1, 1
    l[2], l[5] = 15, 1
    d[2:6, 3], l[2:6, 3] = 1, 3
    return (d.T, l.T) if fugg else (d, l)


def leszallo(n=48):
    d, l = ures(n, n)
    t, atlo, xx, yy = korong(n, 0)
    m = np.maximum(np.abs(xx), np.abs(yy))
    d[m < 23], l[m < 23] = 0, 7
    d[(m < 23) & (m > 21)], l[(m < 23) & (m > 21)] = 1, 15
    gy = np.abs(t - 15) < 1.2
    d[gy], l[gy] = 3, 14
    nyil = (np.abs(np.abs(xx) - (yy + 6) * .6) < 1.6) & (yy > -6) & (yy < 8)
    d[nyil], l[nyil] = 5, 13
    sarok = (np.abs(np.abs(xx) - 19) < 1.2) & (np.abs(np.abs(yy) - 19) < 1.2)
    d[sarok], l[sarok] = 12, 12
    return d, l


def rom():
    """az ősiek jele: éjjel láthatatlan, csak a villám mutatja meg"""
    d, l = ures(24, 24)
    t, atlo, xx, yy = korong(24, 0)
    l[(np.indices((24, 24)).sum(0) % 2) == 0] = 1
    jel = (np.abs(t - 10) < 1.1) | (np.abs(np.abs(xx) + np.abs(yy) - 6) < .9) | ((np.abs(xx) < 1) & (np.abs(yy) > 6) & (t < 10))
    l[jel] = 13
    l[t < 2] = 15
    return d, l


def felho(mm=8, nn=11):
    """ionfelhő: a lyukain átlátszik, ami mögötte van; az éjszakai és a villámfényes képe is lyukacsos"""
    h, w = mm * 8, nn * 8
    yy, xx = np.mgrid[:h, :w].astype(float)
    s = np.full((h, w), -9.)
    for cy, cx, r in ((.5, .5, .42), (.42, .27, .3), (.6, .74, .32), (.35, .66, .28), (.68, .36, .27)):
        s = np.maximum(s, r * h - np.hypot((yy - cy * h), (xx - cx * w) * .8))
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[yy.astype(int) % 4, xx.astype(int) % 4]
    d, l = ures(h, w)
    be = s * 1.6 > b                            # a széle ritkul
    be &= ~((s > 8) & (b >= 11))                # belül minden negyedik képpont lyuk
    be &= s > 0
    d[be] = np.where(b[be] % 3 == 0, 13, 5)
    d[be & (s > 14)] = np.where(b[be & (s > 14)] % 4 == 0, 9, 5)
    d[be & (s < 6)] = 1
    l[be] = np.where(b[be] % 3 == 0, 15, 13)
    l[be & (s < 6)] = 5
    return d, l, s


def palya():
    d, l = ures(H, W)
    fel = np.zeros((H // 8, W // 8), bool)
    fold = talaj()
    for y in range(0, H, 8):
        for x in range(0, W, 8):
            a, b = fold[rnd.choice(4, p=(.55, .2, .15, .1))]
            d[y:y + 8, x:x + 8], l[y:y + 8, x:x + 8] = a, b

    def rak(kep, cy, cx):
        a, b = kep[:2]
        h, w = a.shape
        yy, xx = cy * 8, cx * 8
        for y in range(yy, yy + h, 8):          # alatta egyforma talaj: kevesebb a különböző csempe
            for x in range(xx, xx + w, 8):
                d[y:y + 8, x:x + 8], l[y:y + 8, x:x + 8] = fold[0]
        m = (a != T) | (b != T)
        d[yy:yy + h, xx:xx + w][m] = a[m]
        l[yy:yy + h, xx:xx + w][m] = b[m]
    k1, k2, ku, le, ro = krater(24), krater(40), kupola(), leszallo(), rom()
    h1, h2 = haz(4, 0b10010010), haz(3, 0b00100100)
    for y, x in ((3, 2), (30, 18), (47, 4), (66, 19), (92, 1), (118, 16)):
        rak(k1, y, x)
    for y, x in ((22, 3), (61, 2), (84, 17), (110, 5)):
        rak(k2, y, x)
    for y, x, n in ((8, 6, 12), (38, 4, 16), (73, 5, 13), (100, 6, 13)):     # csövek
        for i in range(n):
            rak(cso(False), y, x + i)
    for y, x, n in ((9, 12, 12), (39, 9, 9), (74, 14, 9), (101, 8, 8)):
        for i in range(n):
            rak(cso(True), y + i, x)
    for y, x in ((5, 14), (35, 2), (70, 17), (97, 17)):
        rak(ku, y, x)
    for y, x in ((14, 3), (48, 11), (105, 13)):
        rak(le, y, x)
    for y, x in ((6, 6), (41, 14), (75, 6), (80, 11), (103, 2)):
        rak(h1, y, x)
    for y, x in ((11, 18), (37, 18), (44, 19), (77, 1), (98, 11)):
        rak(h2, y, x)
    for y, x, a, b in ((20, 17, 5, 5), (53, 4, 4, 6), (88, 8, 5, 6), (114, 17, 3, 5)):
        for i in range(a):
            for j in range(b):
                rak(napelem(), y + i, x + j)
    for y, x in ((1, 9), (33, 11), (58, 18), (69, 10), (95, 6), (122, 10)):
        rak(ro, y, x)
    fh = felho()
    for y, x in ((25, 10), (56, 8), (90, 12), (119, 1)):
        a, b, s = fh
        h, w = a.shape
        rak((np.full((h, w), T), np.full((h, w), T)), y, x)
        d[y * 8:y * 8 + h, x * 8:x * 8 + w][s > 0] = a[s > 0]
        l[y * 8:y * 8 + h, x * 8:x * 8 + w][s > 0] = b[s > 0]
        fel[y:y + h // 8, x:x + w // 8] |= (s.reshape(h // 8, 8, w // 8, 8) > 5).mean((1, 3)) > .6
    return d, l, fel


def csempek():
    """-> (éjszakai készlet, villámfényes készlet, térkép 128 x 24, az első felhőcsempe sorszáma)"""
    d, l, fel = palya()
    lista, terkep = {(bytes([T]) * 64, bytes([T]) * 64, False): 0}, np.zeros((H // 8, W // 8), int)
    for kor in (False, True):                   # a felhők a végére: a sorszám árulja el őket
        if kor:
            elso = len(lista)
        for y in range(H // 8):
            for x in range(W // 8):
                if fel[y, x] == kor:
                    k = tuple(a[y * 8:y * 8 + 8, x * 8:x * 8 + 8].tobytes() for a in (d, l)) + (kor,)
                    terkep[y, x] = lista.setdefault(k, len(lista))
    print("csempék: %d, ebből felhő: %d" % (len(lista), len(lista) - elso))
    assert len(lista) <= 256
    ki = [np.full((256, 64), T, np.uint8) for _ in range(2)]
    for k, i in lista.items():
        for j in range(2):
            ki[j][i] = np.frombuffer(k[j], np.uint8)
    return negyes(ki[0]), negyes(ki[1]), terkep.astype(np.uint8).tobytes(), elso


def negyes(a):
    a = np.asarray(a).reshape(-1, 2)
    return (a[:, 0] << 4 | a[:, 1]).astype(np.uint8).tobytes()


# ---- sprite-ok ------------------------------------------------------------------------------
SZIN = {".": 8, "k": 0, "b": 1, "B": 9, "m": 5, "M": 13, "c": 3, "C": 11, "g": 7, "W": 15, "r": 4, "R": 12, "y": 6, "Y": 14}
WISP = """...........W
..........CW
..gg......CW
.gCCg....cCB
.gCCg....cBB
.gWWgk..kcBB
..gggggggcBb
...kk.ggWcCb
......kgWWCC
......kgWWgM
......kgWggM
......kgWWgM
.....kggWWCC
...kkggggWWg
gggggggkggWg
gCCgkk..kggg
gCCg.....gkg
gWWg.....g.g""".split("\n")


def tukor(sorok):
    b = np.array([[SZIN[c] for c in s] for s in sorok], np.uint8)
    b = np.vstack([b, np.full((21 - len(b), 12), T, np.uint8)])
    return np.hstack([b, b[:, ::-1]])


def wisp(dol, lang):
    k = tukor(WISP)
    for x in ((1, 2, 10, 13, 21, 22) if lang else (1, 2, 11, 12, 21, 22)):
        k[18, x] = 15 if lang else 13
        k[19, x] = 13 if lang else 5
        if lang:
            k[20, x] = 5
    if dol:                                     # dőlés: az egyik szárny megrövidül
        o = np.full_like(k, T)
        be = [0, 2, 3, 4, 6, 7, 8, 10, 11]
        o[:, 3:12] = k[:, be]
        o[:, 12:] = k[:, 12:]
        k = o if dol < 0 else o[:, ::-1]
    return k


def szilank(feny):
    yy, xx = np.mgrid[:21, :24].astype(float)
    x = np.abs(xx - 11.5)
    k = np.full((21, 24), T, np.uint8)
    test = (x < (yy + 1) * .62) & (yy < 14) | (yy >= 13) & (x > 2 + (yy - 13) * .9) & (x < 9.5 - (yy - 13) * .5)
    k[test] = 7 if feny else 0
    k[test & (x % 4 < 1.1)] = 3 if feny else 1
    szel = test & ~(np.roll(test, 1, 1) & np.roll(test, -1, 1) & np.roll(test, 1, 0) & np.roll(test, -1, 0))
    k[szel] = 15 if feny else 5
    szem = np.hypot(x, yy - 9) < 2.6
    k[szem] = 12
    k[np.hypot(x, yy - 9) < 1.2] = 14
    return k[::-1]                              # lefelé repül


def gyuru(feny, fazis):
    yy, xx = np.mgrid[:21, :24].astype(float)
    y, x = yy - 10, xx - 11.5
    t, a = np.hypot(y, x), np.arctan2(y, x) + fazis * np.pi / 8
    k = np.full((21, 24), T, np.uint8)
    k[(t < 10) & (t > 5.5)] = 7 if feny else 0
    k[np.abs(t - 9.4) < .7] = 11 if feny else 3
    k[np.abs(t - 6) < .6] = 3 if feny else 1
    k[(t < 10.2) & (t > 5) & (np.abs(np.sin(2 * a)) < .3)] = 15 if feny else 9
    k[t < 2.7] = 13
    k[t < 1.3] = 15
    return k


def robban(f):
    yy, xx = np.mgrid[:21, :24].astype(float)
    t = np.hypot(yy - 10, xx - 11.5) + rnd.uniform(-2.2, 2.2, (21, 24))
    k = np.full((21, 24), T, np.uint8)
    r = (6, 9.5, 11)[f]
    for h, c in ((r, 5 if f else 12), (r * .8, 12), (r * .6, 14), (r * .4, 15)):
        k[t < h] = c
    if f == 2:
        k[t < 7] = T
        k[rnd.uniform(size=k.shape) < .35] = T
    return k


def loves():
    k = np.full((21, 24), T, np.uint8)
    for x in (4, 18):
        k[3:13, x:x + 2] = 11
        k[1:8, x:x + 2] = 15
        k[13:16, x:x + 2] = 9
    return k


def villam(irany, f):
    k = np.full((21, 24), T, np.uint8)
    n = 7
    s = np.linspace(0, 1, n)
    kit = np.array([0, 4, -3, 2, -4, 3, 0]) * (1 if f else -1)
    veg = {0: ((0, 12), (20, 12)), 1: ((0, 1), (20, 22)), 2: ((0, 22), (20, 1)), 3: ((10, 0), (10, 23))}[irany]
    p = np.outer(1 - s, veg[0]) + np.outer(s, veg[1])
    m = np.array(veg[1], float) - veg[0]
    m /= np.hypot(*m)
    p += np.outer(kit, (-m[1], m[0]))
    utak = [(p[i] * (1 - q) + p[i + 1] * q) for i in range(n - 1) for q in np.linspace(0, 1, 12)]
    for vast, c in ((1, 13), (0, 15)):
        for y, x in utak:
            y, x = int(round(y)), int(round(x))
            for dy in range(-vast, vast + 1):
                for dx in range(-vast, vast + 1):
                    if 0 <= y + dy < 21 and 0 <= x + dx < 24:
                        k[y + dy, x + dx] = c
    return k


def spriteok():
    l = [wisp(d, f) for d in (-1, 0, 1) for f in (0, 1)]                    # 0-5
    l += [szilank(0), szilank(0), gyuru(0, 0), gyuru(0, 1), szilank(1), szilank(1), gyuru(1, 0), gyuru(1, 1)]   # 6-13
    l += [robban(f) for f in range(3)] + [loves()]                          # 14-17
    l += [villam(i, f) for i in range(4) for f in (0, 1)]                   # 18-25
    return b"".join(negyes(k).ljust(256, b"\0") for k in l), l


# 3 x 5-ös betűk a TVC saját képére
JELEK = {
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001",
    "5": "111100111001111", "6": "111100111101111", "7": "111001001001001", "8": "111101111101111", "9": "111101111001111",
    "A": "111101111101101", "C": "111100100100111", "D": "110101101101110", "E": "111100111100111", "I": "111010010010111",
    "L": "100100100100111", "M": "101111111101101", "N": "111101101101101", "O": "111101101101111", "P": "111101111100100",
    "R": "110101110101101", "S": "111100111001111", "T": "111010010010010", "W": "101101111111101", " ": "0" * 15,
    "H": "101101111101101", "G": "111100101101111"}
