"""Night Lightning: a képpontonként rajzolt apróságok: lövés, villám, betűk. Szín: IRGB, 8 = átlátszó."""
import numpy as np

T = 8                                           # átlátszó


def ures():
    return np.full((21, 24), T, np.uint8)


def sugar(k, x, w, y0, y1, belso=15, kulso=11, vege=9):
    """egy energianyaláb: fehér mag, színes szél, elhaló vége"""
    k[y0 + 1:y1, x:x + w] = kulso
    k[y0:y0 + (y1 - y0) // 2, x + (w > 2):x + w - (w > 2)] = belso
    k[y1:y1 + 3, x + (w > 2):x + w - (w > 2)] = vege


def loves(n):
    """Pulse, négy szint"""
    k = ures()
    if n in (0, 1):
        for x in (4, 18):
            sugar(k, x, 2, 3 - 2 * n, 11 + 2 * n)
    elif n == 2:
        for x in (3, 19):
            sugar(k, x, 2, 4, 14)
        sugar(k, 10, 4, 0, 14)
    else:
        for x in (2, 18):
            sugar(k, x, 4, 3, 16)
        sugar(k, 9, 6, 0, 17)
    return k


def sorozat(n):
    """Scatter: izzó szemcse"""
    k = ures()
    Y, X = np.mgrid[:21, :24]
    t = np.hypot(Y - 10, X - 11.5)
    k[t < 3 + n * 1.3] = 6
    k[t < 2.5 + n * 1.2] = 14
    k[t < 1.5 + n * .8] = 15
    return k


def raketa(d):
    """Seeker: kis rakéta, a célja felé dőlve"""
    k = ures()
    for y in range(4, 19):
        x = int(round(11.5 - d * (y - 11) * .42))
        if y < 7:
            k[y, x:x + (1 if y < 5 else 2)] = 10
        elif y < 13:
            k[y, x - 1:x + 3] = (2, 15, 7, 2)
            if y > 10:
                k[y, x - 2] = k[y, x + 3] = 10
        else:
            k[y, x:x + 2] = (15, 14, 14, 12, 12, 4)[y - 13]
    return k


def golyo(f):
    """ellenséges lövedék: lüktető izzó gömb"""
    k = ures()
    Y, X = np.mgrid[:21, :24]
    t = np.hypot(Y - 10, X - 11.5)
    for r, c in ((4.3, 4), (3.6, 12), (2.5 if f else 2.1, 14), (1.5 if f else .8, 15)):
        k[t < r] = c
    return k


def mag(f):
    """Core: hatszögű kristálymag, villámmal"""
    k = ures()
    Y, X = np.mgrid[:21, :24]
    y, x = Y - 10, X - 11.5
    t = np.maximum(np.abs(y), np.abs(y) * .5 + np.abs(x) * .87)
    k[t < 9.6] = 3
    k[(t < 9.6) & (x + y < -4)] = 11
    k[t < 7.4] = 1
    k[t < 6.6] = 13 if f else 5
    ny = np.abs(np.interp(Y, (4, 10, 11, 16), (14.5, 9.5, 13.5, 8.5)) - X)
    k[(t < 6.6) & (ny < 1.3)] = 15
    return k


def kapszula(n, f):
    """fegyverkapszula: a színe és a jele mutatja a fegyvert (Pulse, Scatter, Seeker)"""
    k = ures()
    vil, sot = ((11, 3), (14, 6), (10, 2))[n]
    Y, X = np.mgrid[:21, :24]
    t = np.hypot(np.clip(np.abs(X - 11.5) - 3.5, 0, None), Y - 10)
    k[t < 7.6] = sot
    k[(t < 7.6) & (Y < 8)] = vil
    k[t < 5.9] = 0
    c = 15 if f else vil
    if n == 0:
        for x in (8, 14):
            k[6:15, x:x + 2] = c
    elif n == 1:
        for y, x in ((13, 11), (9, 7), (7, 11), (9, 15)):
            k[y - 1:y + 1, x:x + 2] = c
    else:
        k[5:16, 11:13] = c
        k[10, 7:17] = c
        k[9:12, 11:13] = 0
        k[7, 9:15] = k[13, 9:15] = c
    return k


def agyu(irany, ej):
    """talajra telepített löveg, balra vagy jobbra lefelé néző csővel"""
    k = ures()
    Y, X = np.mgrid[:21, :24]
    y, x = Y - 9., X - 11.5
    t = np.hypot(y, x)
    k[t < 8.4] = 1 if ej else 3
    k[(t < 8.4) & (x + y < -2)] = 3 if ej else 7
    k[t < 5.6] = 3 if ej else 7
    k[(t < 5.6) & (x + y < -1)] = 7 if ej else 15
    d = np.array((irany * .5, .87))
    h, o = x * d[0] + y * d[1], np.abs(x * d[1] - y * d[0])
    cso = (h > 1) & (h < 11.5) & (o < 2.3)
    k[cso] = 7 if ej else 15
    k[cso & (x * d[1] - y * d[0] > .6)] = 1 if ej else 3
    k[(h > 9) & (h < 11.5) & (o < 2.9)] = 12
    k[t < 1.9] = 12
    return k


WISP = """
...........K
..........KW
..........KW
.........KWW
.........KWC
......K..KWC
.....KWK.KWC
.....KWSKWSc
.....KWSKWSB
...KKKWSKWSB
.KKWWSWSKSTT
KWWWSTWSSWSW
KWWSTTWSTTSS
KWSTBBWSTBWS
KSTBKKWSTBSS
KTBK.KSTTKST
KBK..KRRRKTS
.K...KSTTBKS
.....KKKKKKT
..........KK
............
""".split()                                    # a bal fele, a jobb széle a tengely
WISP_SZIN = {".": T, "K": 0, "W": 15, "S": 7, "T": 3, "B": 1, "C": 11, "c": 9, "R": 12}
WISP_ARNY = np.arange(16)                       # egy fokkal sötétebb
WISP_ARNY[[15, 7, 3, 11, 12]] = 7, 3, 1, 3, 4


def wisp(dol, lang):
    """a Wisp, a címkép hajója szerint. dol: -1 (balra dől) .. 1 (jobbra): a lefelé forduló oldal rövidebb és sötétebb"""
    bal = np.array([[WISP_SZIN[c] for c in r] for r in WISP], np.uint8)
    k = ures()
    for q in (-1, 1):
        o, le = bal.copy(), q * dol
        if le > 0 or dol == 0 and q > 0:        # a fénytől elforduló oldal; a tengely mellett világos marad
            o[:, :10] = WISP_ARNY[o[:, :10]]
        w = 12 - int(round(3.2 * le if le > 0 else -1.2 * le))
        o = o[:, ((np.arange(w) + .5) * 12 / w).astype(int)]
        for x in (4, 5):                        # a hajtóművek lángja
            x = int((x + .5) * w / 12)
            y = int(np.nonzero(o[:, x] != T)[0].max()) + 1
            for d, c in enumerate((14, 12) if lang else (15, 14)):
                if y + d < 21:
                    o[y + d, x] = c
        if q < 0:
            k[:, 12 - w:12] = o
        else:
            k[:, 12:12 + w] = o[:, ::-1]
    return k


def felirat(s, n, szin, alja, koz):
    """szöveg n-szeres betűkből, 4 sprite szélesen; középre -> 4 sprite"""
    k = np.full((21, 96), T, np.uint8)
    w = sum(koz if c == " " else 4 * n for c in s) - n
    assert w <= 96
    x = (96 - w) // 2
    for c in s:
        j = np.array([int(q) for q in JELEK[c]]).reshape(5, 3).repeat(3, 0).repeat(n, 1)
        for y in range(15):
            for i in np.nonzero(j[y])[0]:
                if 0 <= x + i < 96:
                    k[3 + y, x + i] = szin if y < 9 else alja
        x += koz if c == " " else 4 * n
    be = np.pad(k != T, 1)                      # fekete körvonal, a sprite-ok határán át is
    k[(be[:-2, 1:-1] | be[2:, 1:-1] | be[1:-1, :-2] | be[1:-1, 2:]) & (k == T)] = 0
    return [k[:, i:i + 24] for i in range(0, 96, 24)]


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


JELEK = {
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001",
    "5": "111100111001111", "6": "111100111101111", "7": "111001001001001", "8": "111101111101111", "9": "111101111001111",
    "A": "111101111101101", "C": "111100100100111", "D": "110101101101110", "E": "111100111100111", "I": "111010010010111",
    "L": "100100100100111", "M": "101111111101101", "N": "111101101101101", "O": "111101101101111", "P": "111101111100100",
    "R": "110101110101101", "S": "111100111001111", "T": "111010010010010", "W": "101101111111101", " ": "0" * 15,
    "H": "101101111101101", "G": "111100101101111",
    "K": "101101110101101", "U": "101101101101111", "V": "101101101101010", "F": "111100111100100", "*": "010010111111101"}
