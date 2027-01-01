"""A pálya végi villám: nagy cikcakk, izzó szegéllyel, oldalágakkal, és a vonalán kettévágott háttér két széle.
Minden 384 x 240-es, ahol a képpont kétszer olyan magas, mint széles"""
import numpy as np
from PIL import Image, ImageDraw

W, H, S = 384, 240, 8                           # S: túlmintavétel
T = 8                                           # átlátszó
FO = [(277, -4), (241, 34), (271, 52), (213, 104), (251, 122), (203, 170), (235, 186), (205, 244)]
AGAK = [[(241, 34), (205, 52), (213, 62), (173, 84)], [(271, 52), (307, 76), (299, 86), (341, 116)], [(213, 104), (175, 122), (183, 132), (153, 150)],
        [(251, 122), (289, 150), (281, 160), (313, 188)], [(203, 170), (171, 196), (177, 206), (149, 228)]]
RETEGEK = ((21, 5, .3), (14, 5, .8), (8.5, 13, 2), (4.4, 15, 2))    # szélesség, szín (IRGB), sűrűség: sötét izzás, bíbor, fehér mag


def _tor(r, p, a):
    o = [p[0]]
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        n = max(1, round(abs(y1 - y0) / 15))
        o += [(x0 + (x1 - x0) * i / n + r.randint(-a, a + 1), y0 + (y1 - y0) * i / n + r.randint(-2, 3)) for i in range(1, n)] + [(x1, y1)]
    return o


_r = np.random.RandomState(11)
FO = _tor(_r, FO, 5)
AGAK = [_tor(_r, a, 4) for a in AGAK]
_RACS = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (H // 4, W // 4))
EL = np.interp(np.arange(H), [p[1] for p in FO], [p[0] for p in FO]).round().astype(int)
X0, X1 = (EL.min() - 14) // 2 * 2, (EL.max() + 15) // 2 * 2     # a két szél képe
B0, B1 = 140, 354                                               # a villám képe az ágakkal
NEV_X, NEV_Y = 112, 86                                          # a következő pálya neve: 288 x 47


def rajz(k, agak):
    k = k.copy()
    for szel, szin, s in RETEGEK:
        kep = Image.new("L", (W * S // 2, H * S))
        d = ImageDraw.Draw(kep)
        for p, v in [(FO, 1)] + [(a, .4) for a in AGAK] * agak:
            d.line([(x * S / 2, y * S) for x, y in p], fill=255, width=max(1, int(szel * v * S / 2)), joint="curve")
        k[(np.asarray(kep.resize((W, H), Image.BOX)) > 127) & (_RACS < s)] = szin
    return k


def kepek(hatter, nev):
    """-> a villám, a bal és a jobb szél, a név"""
    v = rajz(np.full((H, W), T, np.uint8), 1)
    assert (v[:, :B0] == T).all() and (v[:, B1:] == T).all()
    h = rajz(hatter, 0)[:, X0:X1]
    bal = np.arange(X0, X1) < EL[:, None]
    return [v[:, B0:B1], np.where(bal, h, T), np.where(bal, T, h), nev]


def allandok(cim):
    """cim: az első kép helye a kártyán"""
    s, t = "NY_X0       equ %d\nNY_X1       equ %d\nNY_B0       equ %d\nNY_BW       equ %d\nNY_NX       equ %d\nNY_NY       equ %d\n" % (X0, X1, B0, B1 - B0, NEV_X, NEV_Y), ""
    for i, (w, h) in enumerate(((B1 - B0, H), (X1 - X0, H), (X1 - X0, H), (288, 47))):
        t += "            db %d, %d, %d, %d, %d, %d, %d\n" % (3 + i, cim & 255, cim >> 8 & 255, cim >> 16, w >> 8 << 1, w & 255, h)
        cim += w // 2 * h
    # szétcsúszás: képkockánként a fél táv fele; a végén mindkét fél kint van
    ut = [int(n ** 1.75 * .55 / 2) + 1 for n in range(60)]
    ut = ut[:next(i for i, d in enumerate(ut) if 2 * d >= max(X1, 512 - X0)) + 1]
    assert ut[-1] < 256
    return s + "ny_t:\n" + t + "ny_ut:\n            db " + ", ".join(map(str, ut + [0])) + "\n"
