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


# 8 x 15 képpontos betűk a képre kiírt feliratokhoz; egy jel egy sor, a szám az ismétlés
BETUK = {
    "!": "###:10 ...:2 ###:3",
    "U": "###..###:11 ########:2 .######.:1 ..####..:1",
    "4": ".....###:1 ....####:1 ...#####:1 ..######:1 .###.###:2 ###..###:3 ########:3 .....###:3",
    "5": "########:3 ###.....:2 #######.:1 ########:2 ###..###:1 .....###:2 ###..###:1 ########:2 .######.:1",
    "A": "..####..:1 .######.:1 ########:1 ###..###:5 ########:3 ###..###:4",
    "C": "..#####.:1 .#######:1 ########:1 ###..###:1 ###.....:7 ###..###:1 ########:1 .#######:1 ..#####.:1",
    "D": "######..:1 #######.:1 ########:1 ###..###:9 ########:1 #######.:1 ######..:1",
    "E": "########:3 ###.....:3 ######..:3 ###.....:3 ########:3",
    "F": "########:3 ###.....:3 ######..:3 ###.....:6",
    "G": "..#####.:1 .#######:1 ########:1 ###.....:4 ###.####:3 ###..###:2 ########:1 .#######:1 ..#####.:1",
    "I": "###:15", "L": "###.....:12 ########:3",
    "M": "##......##:1 ###....###:1 ####..####:2 ##########:2 ###.##.###:2 ###....###:7",
    "N": "###..###:2 ####.###:3 ########:5 ###.####:3 ###..###:2", ".": "...:12 ###:3",
    "O": "..####..:1 .######.:1 ########:1 ###..###:9 ########:1 .######.:1 ..####..:1",
    "P": "######..:1 #######.:1 ########:1 ###..###:4 ########:1 #######.:1 ######..:1 ###.....:5",
    "R": "######..:1 #######.:1 ########:1 ###..###:3 ########:1 #######.:1 ######..:1 #######.:1 ###.###.:1 ###..###:4",
    "S": "..#####.:1 .#######:1 ########:1 ###..###:1 ###.....:1 ######..:1 #######.:1 .#######:1 ..######:1 .....###:1 "
         "###..###:1 ########:2 #######.:1 .#####..:1",
    "W": "###....###:7 ###.##.###:3 ##########:3 ####..####:1 ###....###:1",
    "H": "###..###:6 ########:3 ###..###:6", "T": "########:3 ..###...:12", "Y": "###..###:5 ########:1 .######.:2 ..####..:1 ..###...:6",
    "1": ".###:1 ####:3 .###:11", "2": "..####..:1 .######.:1 ########:1 ###..###:2 .....###:2 ....###.:2 ...###..:1 ..###...:1 .###....:1 ########:3",
    "3": "..####..:1 .######.:1 ########:1 ###..###:1 .....###:2 ...####.:3 .....###:2 ###..###:1 ########:1 .######.:1 ..####..:1",
    "Q": "..####..:1 .######.:1 ########:1 ###..###:7 ###.####:2 ########:1 .######.:1 ..###.##:1",
    "?": "..####..:1 .######.:1 ########:1 ###..###:1 .....###:2 ....###.:2 ...###..:2 ........:2 ...###..:3",
    "V": "###..###:9 .######.:3 ..####..:2 ...##...:1",
}


def felirat(s, res, szo, szin, szel=96):
    """szel képpont (4 sprite) szélesen, középre; res: a betűk, szo: a szavak köze; szin: (fény, alap, árnyék) -> 4 sprite"""
    jel = []
    for c in s:
        if c != " ":
            jel.append(np.array([[q == "#" for q in r] for a in BETUK[c].split() for r in [a.split(":")[0]] * int(a.split(":")[1])]))
            assert len(jel[-1]) == 15, c
        else:
            jel.append(None)
    w = sum(szo - res if j is None else j.shape[1] + res for j in jel) - res
    assert w <= szel - 2, (s, w)
    k = np.full((21, szel), T, np.uint8)
    x = (szel - w) // 2
    for j in jel:
        if j is None:
            x += szo - res
            continue
        for y, i in np.argwhere(j):
            k[3 + y, x + i] = szin[0] if y < 4 else szin[1] if y < 10 else szin[2]
        x += j.shape[1] + res
    be = np.pad(k != T, 1)                      # fekete körvonal, a sprite-ok határán át is
    k[(be[:-2, 1:-1] | be[2:, 1:-1] | be[1:-1, :-2] | be[1:-1, 2:]) & (k == T)] = 0
    return [k[:, i:i + 24] for i in range(0, szel, 24)]


KISBETUK = {      # a címkép nehézségi fokozatai: 11 képpont magas, 2 képpontos szárak, lekerekített sarkok
    "E": "########|########|##......|##......|######..|######..|##......|##......|##......|########|########",
    "A": "..####..|.######.|###..###|##....##|##....##|########|########|##....##|##....##|##....##|##....##",
    "S": ".######.|########|##....##|##......|#######.|.#######|......##|......##|##....##|########|.######.",
    "Y": "##....##|##....##|##....##|###..###|.######.|..####..|...##...|...##...|...##...|...##...|...##...",
    "N": "##....##|###...##|####..##|####..##|##.##.##|##.##.##|##..####|##..####|##...###|##....##|##....##",
    "O": ".######.|########|##....##|##....##|##....##|##....##|##....##|##....##|##....##|########|.######.",
    "R": "#######.|########|##....##|##....##|##...###|#######.|######..|##.###..|##..###.|##...###|##....##",
    "M": "##......##|###....###|####..####|##.####.##|##.####.##|##..##..##|##..##..##|##......##|##......##|##......##|##......##",
    "L": "##......|##......|##......|##......|##......|##......|##......|##......|##......|########|########",
    "H": "##....##|##....##|##....##|##....##|########|########|##....##|##....##|##....##|##....##|##....##",
    "D": "######..|#######.|##...###|##....##|##....##|##....##|##....##|##....##|##...###|#######.|######..",
}


def fokozat(s, szin, leghosszabb, szel=96):
    """nehézségi fokozat a két nyíllal, 11 x szel képpont, középen; szin: (fény, alap, árnyék); a nyilak a leghosszabb szó két oldalán állnak"""
    jel = [np.array([[q == "#" for q in r] for r in KISBETUK[c].split("|")]) for c in s]
    ny = np.array([[x < 6 - abs(y - 5) for x in range(6)] for y in range(11)])
    kozt = np.zeros((11, 2), bool)
    b = np.hstack([q for j in jel for q in (j, kozt)][:-1])
    sav = np.array([0, 0] + [1] * 7 + [2, 2])[:, None]
    k = np.where(b, np.array(szin)[sav], T)
    nyil = np.where(ny, np.where(np.arange(11)[:, None] < 7, szin[1], szin[2]), T)
    bal = 10 + (sum(len(KISBETUK[c].split("|")[0]) + 2 for c in leghosszabb) - 2 - k.shape[1]) // 2
    jobb = 20 + sum(len(KISBETUK[c].split("|")[0]) + 2 for c in leghosszabb) - 2 - k.shape[1] - bal
    k = np.hstack([nyil[:, ::-1], np.full((11, bal), T), k, np.full((11, jobb), T), nyil])
    x = (szel - k.shape[1]) // 2
    assert x >= 0, s
    return np.pad(k, ((0, 0), (x, szel - x - k.shape[1])), constant_values=T).astype(np.uint8)


def langok(kep, x1, x2, y0):
    """a címkép két lángja megnagyítva (két méret), csak az eredeti folt és a fekete ég fölött -> 2 x 2 sprite"""
    ki = []
    for x0 in (x1, x2):
        for f in (.84, .7):
            k = np.full((21, 24), T, np.uint8)
            for y, x in np.ndindex(21, 24):
                Y, X = y0 + y - 10, x0 + x - 12
                c = kep[int(round(y0 + (y - 10) * f)), int(round(x0 + (x - 12) * f))]
                if c in (4, 6, 12, 14, 15) and kep[Y, X] in (0, 4, 6, 8, 12, 14, 15) and (y - 10) ** 2 + (x - 12) ** 2 < 150:
                    k[y, x] = c
            ki.append(k)
    return ki


def csillan():
    """a címkép felcsillanó csillaga, négy méretben; a közepe: 12, 10"""
    ki = []
    for n in (1, 3, 5, 8):
        k = np.full((21, 24), T, np.uint8)
        for d in range(n + 1):
            c = 15 if d <= n // 3 else 11 if d <= n * .7 else 9
            for y, x in ((d, 0), (-d, 0), (0, d), (0, -d)):
                k[10 + y, 12 + x] = c
        for r, c in {1: [], 3: [(1, 9)], 5: [(1, 11), (2, 9)], 8: [(1, 15), (2, 11), (3, 9)]}[n]:
            for y, x in ((r, r), (r, -r), (-r, r), (-r, -r)):
                k[10 + y, 12 + x] = c
        if n == 8:                              # a vastag magja
            for a, b in ((1, 2), (2, 1)):
                for y, x in ((a, b), (a, -b), (-a, b), (-a, -b)):
                    k[10 + y, 12 + x] = 11
        ki.append(k)
    return ki


def kis_felirat(s, betuk, szin, szel=72):
    """mint a felirat, a ranglista 8 x 11-es betűivel; szel képpont szélesen"""
    k, x = np.full((21, szel), T, np.uint8), (szel - sum(4 if c == " " else 8 for c in s) + 1) // 2
    for c in s:
        for y, i in np.argwhere(betuk[c]) if c != " " else ():
            k[5 + y, x + i] = szin[0] if y < 4 else szin[1] if y < 7 else szin[2]
        x += 4 if c == " " else 8
    be = np.pad(k != T, 1)
    k[(be[:-2, 1:-1] | be[2:, 1:-1] | be[1:-1, :-2] | be[1:-1, 2:]) & (k == T)] = 0
    return [k[:, i:i + 24] for i in range(0, szel, 24)]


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
