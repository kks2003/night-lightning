"""A harmadik főellenség (THE LEVIATHAN): óriás, ősi tengeri gép. Alámerül, a víz alól gépeket küld, aztán máshol bukkan föl."""
import numpy as np
import csempe
import fogep
import vilag3
from domborzat import T, Vaszon
from foellen import H, W, poli
from vilag import szeli

SZEM = (64, 44)
AGYU = ((18, 48), (110, 48))
MAG_R = (6, 4, 4, 3)
KAROK = ((0, 3, 5, 7), (11, 3, 5, 7))
HIT_MAG = (6, 4, 4, 8)


def gep(mag, bal, jobb):
    v = Vaszon(W, H, 0, "osi")
    v.lyuk[:] = True
    # farok hátul, uszonyok
    for i in range(4):
        v.cso(56 - i * 1.5, 1 + i * 5, 16 + i * 3, 4, 2 + i, anyag="burok", karima=0, a=.8)
    poli(v, ((78, 20), (98, 4), (106, 6), (100, 24), (92, 34)), 3, "narancs", .8, 2.5)
    poli(v, ((80, 24), (108, 22), (126, 38), (127, 58), (118, 76), (108, 78), (112, 62), (98, 58), (84, 60)), 5, "burok", .72, 4)
    poli(v, ((90, 30), (106, 28), (118, 40), (118, 52), (100, 46)), 8, "narancs", .85, 1.8)
    # törzs: egymásra csúszó páncélgyűrűk
    for i, (y, w, h) in enumerate(((12, 17, 14), (20, 22, 15), (29, 26, 16), (39, 27, 20), (52, 25, 18), (64, 20, 14))):
        poli(v, ((64, y), (64 + w * .8, y + 1), (64 + w, y + h * .45), (64 + w * .82, y + h), (64, y + h + 2)), 8 + i * .8, "osi", (.72, .8)[i % 2], 3.4)
        poli(v, ((64, y), (64, y + h + 2), (64 - w * .82, y + h), (64 - w, y + h * .45), (64 - w * .8, y + 1)), 8 + i * .8, "osi", (.72, .8)[i % 2], 3.4)
    # állkapocs: két agyar, köztük fogak
    poli(v, ((70, 72), (84, 62), (92, 70), (90, 84), (79, 95), (82, 82), (76, 78)), 13, "acel", .95, 3)
    for x in (58, 64, 70):
        poli_(v, x)
    # szemek
    for x in (47, 81):
        v.kor(x, 68, 4.4, 13, "gyuru", "sotet", 2)
        v.kor(x, 68, 2.8, 14, "gomb", "piros", 1, 1.2)
    # kopoltyúágyúk
    for (x, y), van in zip(AGYU, (bal, jobb)):
        v.kor(x, y, 13, 9, "lap", "sotet", a=1.1, el=3)
        if van:
            v.cso(x - 4.5, y + 3, 25, 4.5, 8, True, "acel", 8)
            v.verem(x - 2, y + 25, 4, 3, 6, "fekete", .4)
            v.kor(x, y, 10, 10, "gomb", "narancs", .75, .95)
            v.kor(x, y, 12, 11, "gyuru", "burok", 3)
        else:
            v.kor(x, y, 9.5, 0, "godor", "fekete", 7, .5)
            v.kor(x - 2, y + 2, 5, 2, "gyuru", "rozsda", 3)
            v.kor(x + 4, y - 4, 3, 2, "gomb", "narancs", 1)
    # a mag a torok fölött
    x, y = SZEM
    v.kor(x, y, 15.5, 14, "gyuru", "narancs", 4.5)
    s, t, X, Y = v.kor(x, y, 11.5, 6, "lap", "fekete", a=.4)
    if mag:
        v.kor(x, y, (0, 6.5, 10, 11)[mag], 5, "gomb", "uveg", .8, 1.2)
    if mag < 2:                                                     # íriszlemezek
        a = np.arctan2(Y, X) + t * .06
        k = np.abs((a / (np.pi / 4)) % 1 - .5)
        v._tesz(s, (t < 11.5) & (t > (1.2, 6)[mag]) & (k < .46), 11 - t * .16, "acel", .85)
    k = v.kep(kor=.34, ero=.6, arnyhossz=10)
    if mag >= 2:
        yy, xx = np.mgrid[:H, :W]
        t = np.hypot(xx + .5 - x + 1.5, yy + .5 - y + 1.5)
        for r, c in ((6.6, 11), (3.8, 15)) if mag == 3 else ((4.8, 11), (2.2, 15)):
            k[t < r] = c
    return szeli(k)


def poli_(v, x):
    """fog"""
    s = (slice(None), slice(None))
    y = v.Y - 76
    v._tesz(s, (y > 0) & (y < 9) & (np.abs(v.X - x) < 2.6 - y * .28), 14, "acel", 1.2)


def alatta(t):
    """a víz alatti kép: sötétkék árnyék, minden második képpont átlátszó"""
    k = np.array([T, T, T, 1, T, 1, 1, 9, T, 1, 9, 9, 9, 9, 9, 11], np.uint8)[t].reshape(-1, 8, 8)
    Y, X = np.mgrid[:8, :8]
    return np.where((X + Y) % 2 == 0, k, np.where(k == 11, 9, T)).reshape(-1, 64).astype(np.uint8)


def adatok():
    k = fogep.keszlet(gep, MAG_R, KAROK, HIT_MAG, "3")
    ki, a = fogep.adatok(vilag3.spriteok(), k, (44, 44, 140), [(x, y + 28) for x, y in AGYU], SZEM, MAG_R, KAROK)
    return ki, a, csempe.negyes(alatta(k[0])).ljust(8192, b"\x88")


if __name__ == "__main__":
    import sys
    fogep.elonezet(gep, sys.argv[1])
    fogep.keszlet(gep, MAG_R, KAROK, HIT_MAG, "3", 999)
