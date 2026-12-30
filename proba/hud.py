#!/usr/bin/env python3
"""A műszerfal rajzai: betűk, számok, hajók, logó. A TVC 16 színű módjában egy képpont kétszer olyan széles, mint magas.
A rajzokban: . üres, más jel: lásd ott. Színek: IRGB számok."""
import numpy as np

T = 8

# 3 (az M, W nélkül) x 11 képpontos betűk a feliratokhoz; a vízszintes szárak két sorosak, a sarkok lekerekítettek
KIS = {
    "A": ".#. ### #.# #.# #.# #.# ### ### #.# #.# #.#", "C": ".## ### #.. #.. #.. #.. #.. #.. #.. ### .##",
    "E": "### ### #.. #.. ##. ##. #.. #.. #.. ### ###", "K": "#.# #.# #.# #.# ##. ##. ##. #.# #.# #.# #.#",
    "L": "#.. #.. #.. #.. #.. #.. #.. #.. #.. ### ###", "O": ".#. ### #.# #.# #.# #.# #.# #.# #.# ### .#.",
    "P": "##. ### #.# #.# #.# ### ##. #.. #.. #.. #..", "R": "##. ### #.# #.# #.# ### ##. #.# #.# #.# #.#",
    "S": ".## ### #.. #.. ##. ### .## ..# ..# ### ##.", "T": "### ### .#. .#. .#. .#. .#. .#. .#. .#. .#.",
    "Y": "#.# #.# #.# #.# ### ### .#. .#. .#. .#. .#.", "H": "#.# #.# #.# #.# ### ### #.# #.# #.# #.# #.#",
    "D": "##. ### #.# #.# #.# #.# #.# #.# #.# ### ##.", "N": "#..# #..# ##.# ##.# ##.# #.## #.## #.## #..# #..# #..#",
    "M": "#...# #...# ##.## ##.## #.#.# #.#.# #.#.# #...# #...# #...# #...#", " ": ".. .. .. .. .. .. .. .. .. .. ..",
    "<": "... ... ... ..# .## ### .## ..# ... ... ...", ">": "... ... ... #.. ##. ### ##. #.. ... ... ...",
    "U": "#.# #.# #.# #.# #.# #.# #.# #.# #.# ### .#.",
}
# 3 x 13 képpontos számok: hét jegy fér ki
SZAM = [
    ".#. ### #.# #.# #.# #.# #.# #.# #.# #.# #.# ### .#.",
    ".#. ##. ##. .#. .#. .#. .#. .#. .#. .#. .#. ### ###",
    ".#. ### #.# ..# ..# ..# .## .#. ##. #.. #.. ### ###",
    ".#. ### #.# ..# ..# .## .#. .## ..# ..# #.# ### .#.",
    "#.. #.. #.. #.# #.# #.# #.# ### ### ..# ..# ..# ..#",
    "### ### #.. #.. #.. ##. ### ..# ..# ..# #.# ### .#.",
    ".## ### #.. #.. #.. ##. ### #.# #.# #.# #.# ### .#.",
    "### ### ..# ..# ..# .#. .#. .#. .#. .#. .#. .#. .#.",
    ".#. ### #.# #.# #.# ### .#. ### #.# #.# #.# ### .#.",
    ".#. ### #.# #.# #.# ### .## ..# ..# ..# ..# ### ##.",
]
# a tartalék hajó bal fele
HAJO = "...S ...W ...W ..WC ..WC ..WB W.WB W.WS WSWS WSTW WTSS STBS T.ST .Y.. .R.."
HAJO_SZIN = {".": 0, "W": 15, "S": 7, "T": 3, "B": 1, "C": 11, "Y": 14, "R": 12}
ARNY = np.arange(16)
ARNY[[15, 7, 3, 11, 9]] = 7, 3, 1, 3, 1
# a fegyverek színei: fény, alap, árnyék
FEGYVER = (("PULSE", (15, 11, 3)), ("SCATTER", (15, 14, 6)), ("SEEKER", (15, 10, 2)))
LILA = (15, 13, 5)


def _m(s):
    return np.array([[c != "." for c in r] for r in s.split()])


def atmenet(h, szin):
    """soronkénti szín: fent fény, középen az alap, lent árnyék"""
    return np.array([szin[0]] * 2 + [szin[1]] * (h - 5) + [szin[2]] * 3)


def szo(s, szin):
    ki = []
    for c in s:
        m = _m(KIS[c])
        ki += [np.where(m, atmenet(len(m), szin)[:, None], 0), np.zeros((len(m), 1), int)]
    return np.hstack(ki[:-1])


def szam(n):
    m = _m(SZAM[n])
    return np.where(m, np.array([15] * 6 + [11] * 4 + [3] * 3)[:, None], 0)


def hajo(van):
    b = np.array([[HAJO_SZIN[c] for c in r] for r in HAJO.split()])
    k = np.hstack([b, ARNY[b[:, ::-1]]])
    return k if van else np.where((k > 0) & (np.arange(len(k)) < 13)[:, None], 1, 0)


def szint(szin):
    """egy szint jele: ferde, fénylő lap; szin None: üres"""
    m = _m(".### .### .### #### #### ###. ###. ###.")
    if szin is None:
        return np.where(m, 1, 0)
    return np.where(m, np.array([szin[0], szin[0], szin[1], szin[1], szin[1], szin[1], szin[2], szin[2]])[:, None], 0)


def csik():
    """az Arc csíkjának soronkénti színei: tele, üres"""
    return [(c, u) for c, u in zip((13, 15, 15, 13, 13, 13, 13, 5, 5, 5), (0, 1, 1, 1, 1, 1, 1, 1, 1, 0))]


NIGHT = {
    "N": "##..## ##..## ###.## ###.## ###### ###### ##.### ##.### ##..## ##..## ##..## ##..##",
    "I": "## ## ## ## ## ## ## ## ## ## ## ##",
    "G": ".#### ##### ##.## ##... ##... ##... ##.## ##.## ##.## ##.## ##### .####",
    "H": "##.## ##.## ##.## ##.## ##.## ##### ##### ##.## ##.## ##.## ##.## ##.##",
    "T": "###### ###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##..",
}
LIGHTNING = {
    "L": "#. #. #. #. #. #. #. #. #. ## ##", "I": "# # # # # # # # # # #",
    "G": ".## ### #.. #.. #.. #.# #.# #.# #.# ### .##", "H": "#.# #.# #.# #.# ### ### #.# #.# #.# #.# #.#",
    "T": "### ### .#. .#. .#. .#. .#. .#. .#. .#. .#.", "N": "#..# #..# ##.# ##.# ##.# #.## #.## #.## #..# #..# #..#",
}
# az Arc csíkja mellé
VILLAM = "...# ..## ..#. .##. .### #### ..#. .##. .#.. #..."


VX, VY = 12, 3                                      # a logó villáma: 10 x 27 képpont, innen


def logo(w=32, h=70, villam=False):
    """hold, villám, NIGHT / LIGHTNING; villam: csak a villám látható képpontjai"""
    k = np.zeros((h, w), int)
    Y, X = np.mgrid[0:h, 0:w]
    q = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[Y % 4, X % 4] / 16 + .03
    cx, cy, r = 16, 24, 21.5
    x, y = (X + .5 - cx) * 2, Y + .5 - cy
    t = np.hypot(x, y)
    feny = np.clip((-x * .6 - y * .8) / r * .7 + .62, 0, 1)
    k[(t < r) & (feny > q)] = 1
    k[(t < r) & (feny - .62 > q * .6)] = 3
    for a, b, s in ((-13, -3, 3.2), (13, -7, 2.6), (-5, -14, 2.2)):             # kráterek
        d = np.hypot(x - a, y - b)
        k[d < s] = 1
        k[(d < s + 1) & (d >= s - .6) & (x - a + y - b > 0) & (t < r)] = 3
    k[(t < r) & (t > r - 1.7) & (-x * .6 - y * .8 > -9)] = 11
    # villám: fentről jobbról balra le
    v = "......####. .....####.. .....###... ....####... ...####.... ...###..... ..######### ..########. .....####.. ....####... ....###.... ...###..... ...##...... ..##....... ..#........"
    m = np.repeat(_m(v), 2, 0)
    be = np.pad(m, 2)
    kor = np.zeros_like(be)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (0,) if abs(dy) == 2 else (-1, 0, 1):
            kor |= np.roll(np.roll(be, dy, 0), dx, 1)
    y0, x0 = 1, 11
    A = k[y0:y0 + kor.shape[0], x0 - 2:x0 - 2 + kor.shape[1]]
    A[kor[:A.shape[0], :A.shape[1]]] = 0
    for yy, xx in np.argwhere(m):
        bal = xx == 0 or not m[yy, xx - 1]
        jobb = xx == m.shape[1] - 1 or not m[yy, xx + 1]
        k[y0 + 2 + yy, x0 + xx] = 15 if bal else 6 if jobb else 14

    csak = np.zeros_like(k)
    csak[y0 + 2:y0 + 2 + m.shape[0], x0:x0 + m.shape[1]] = m

    def ir(s, F, y0, x0, szinek):
        x = x0
        poz = []
        for c in s:
            g = _m(F[c])
            for yy, xx in np.argwhere(g):
                poz.append((y0 + yy, x + xx, szinek[yy]))
            x += g.shape[1] + 1
        for a, b, _ in poz:                                                  # fekete szegély
            k[max(a - 2, 0):a + 3, max(b - 1, 0):b + 2] = 0
        for a, b, c in poz:
            if 0 <= b < w and a < h:
                k[a, b] = c
        return x
    ir("NIGHT", NIGHT, 32, 2, [15, 15, 14, 14, 14, 14, 14, 14, 14, 6, 6, 6])
    ir("LIGHTNING", LIGHTNING, 49, 0, [15, 15, 15, 15, 15, 11, 11, 11, 11, 3, 3])
    if villam:
        assert not k[VY + 27:VY + 29].any() and not csak[:, :VX].any() and not csak[:, VX + 10:].any()
        return (k * csak)[VY:VY + 27, VX:VX + 10]
    k[63, 1:31] = 1
    k[63, 6:26] = 3
    k[63, 11:21] = 11
    k[62:65, 15:17] = 15
    k[60:67, 15:17][[0, 1, 5, 6]] = np.array([[11, 0], [15, 11], [15, 11], [11, 0]])
    return k


def panelra(k):
    """a műszerfal képére (32 x 240) az állandó feliratok"""
    def rak(y, x, d):
        k[y:y + d.shape[0], x:x + d.shape[1]] = d
    rak(14, 2, szo("SCORE", LILA))
    rak(28, 26, szam(0))                                                     # a pontszám utolsó jegye mindig 0
    rak(56, 2, szo("ARC", LILA))
    m = _m(VILLAM)
    rak(72, 27, np.where(m, np.array([15] * 3 + [14] * 4 + [6] * 3)[:, None], 0))
    rak(166, 0, logo())
    return k


def adatok():
    """a program által kirajzolt képek -> asm, és ami a TVC képének nem látszó végére kerül (240. sortól, a háttérképpel együtt töltődik be)"""
    from csempe import tvc_bajtok
    ki, veg = [], bytearray()

    def d(nev, k):
        b = tvc_bajtok(np.pad(k, ((0, 0), (0, k.shape[1] % 2))))
        ki.append("%s equ %d" % (nev.ljust(11), 0x8000 + 15360 + len(veg)))
        veg.extend(b)
    d("h_szam", np.vstack([np.pad(szam(n), ((0, 0), (0, 1))) for n in range(10)]))         # 2 bájt x 13
    d("h_nev", np.vstack([np.pad(szo(n, s), ((0, 1), (0, 28 - szo(n, s).shape[1]))) for n, s in FEGYVER]))    # 14 bájt x 12 (az utolsó sor üres)
    d("h_szint", np.vstack([szint(s) for _, s in FEGYVER] + [szint(None)]))                 # 2 bájt x 8
    d("h_hajo", np.vstack([hajo(False), hajo(True)]))                                       # 4 bájt x 15
    d("h_csik", np.array([[a, a, b, b] for a, b in csik()]))                                # soronként tele, üres
    ki.append("H_ADAT      equ %d" % len(veg))
    assert len(veg) <= 1024
    b = tvc_bajtok(logo(villam=True))                                                       # 5 bájt x 27
    ki.append("h_villam:")
    ki.extend("            db " + ", ".join(map(str, b[i:i + 15])) for i in range(0, len(b), 15))
    ki.append("V_HELY      equ %d" % (0x8000 + (166 + VY) * 64 + 48 + VX // 2))
    ki.extend("SZ_%d equ %d" % (c, tvc_bajtok(np.array([[c, c]]))[0]) for c in range(16))      # mindkét képpont ilyen színű
    return "\n".join(ki) + "\n", bytes(veg)
