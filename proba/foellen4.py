"""A negyedik főellenség (THE HAMMERWORKS): nem repül, a csarnok végét zárja le. Teljes szélességű gerenda, rajta három kalapács,
ami egyenként csap le. Az ütéstől felizzik: csak addig sebezhető, amíg ki nem hűl."""
import numpy as np
import csempe
import foellen
import vilag4                                   # noqa: F401  (az anyagai is kellenek)
from domborzat import RGB, T, Vaszon
from vilag import szeli

W, H = 192, 40                                  # a gerenda; alatta a kalapácsok: 6 x 5 cella, a száruk 6 x 1
OSZLOP = (1, 9, 17)                             # a kalapácsok bal széle (cella)
ALLAPOT = 4                                     # 0 hideg, 1 meleg, 2 izzó, 3 kilőtt


def vaszon(w, h):
    v = Vaszon(w, h, 0, "vas")
    v.lyuk[:] = True
    return v


def gerenda(f=0):
    v = vaszon(W, H)
    v.doboz(0, 0, W, 34, 12, "tegla", 3, a=1.0)
    v.doboz(0, 4, W, 12, 17, "vas", 2, a=.8)
    for x in range(4, W, 12):
        v.kor(x + 2, 10, 2, 18, "gomb", "acel", .7)
    v.doboz(0, 22, W, 5, 15, "narancs", 1.5, a=.9)
    for i in OSZLOP:                            # a hajtóművek: lendkerék, két oldalt hidraulika
        x = i * 8
        v.doboz(x - 2, 0, 52, 39, 22, "vas", 3, a=.72, sarok=5)
        v.doboz(x + 10, 30, 28, 10, 25, "narancs", 2, a=.9)
        v.kor(x + 24, 15, 13, 26, "gyuru", "acel", 4, .95)
        s, t, X, Y = v.kor(x + 24, 15, 9, 22, "lap", "fekete", a=.5)
        a = np.arctan2(Y, X) + f * 2 * np.pi / 15
        v._tesz(s, (t < 9.5) & (np.abs((a / (np.pi / 2.5) + .5) % 1 - .5) < .12), 25, "acel", .9)
        v.kor(x + 24, 15, 4, 28, "gomb", "piros", .8)
        for q in (x + 1, x + 41):
            v.cso(q, 4, 28, 3, 23, True, "narancs", 9)
    for x in (64, 128):                         # kémények a kalapácsok közt
        v.kor(x, 18, 7, 26, "gyuru", "acel", 2.5)
        v.kor(x, 18, 4.6, 14, "lap", "salak", a=1.2)
    k = v.kep(kor=.32, ero=.65, arnyhossz=10)
    return k


def szar():
    """a kalapács szára, 48 x 8"""
    v = vaszon(48, 24)
    v.cso(14, 0, 24, 9.5, 12, True, "acel", 0)
    for q in (4, 39):
        v.cso(q, 0, 24, 2.4, 6, True, "narancs", 0)
    for y in range(0, 24, 8):
        v.verem(15, y + 6, 18, 1.4, 4, "fekete", .5)
    return v.kep(kor=.32, ero=.5, arnyhossz=5)[8:16]


def fej(a):
    """48 x 40; a: állapot"""
    v = vaszon(48, 40)
    if a == 3:                                  # letört csonk, az alja olvadt
        v.cso(14, 0, 13, 9.5, 10, True, "rozsda", 0)
        s, X, Y = v.resz(12, 8, 24, 14)
        z = 13 + 4 * np.sin(X * 1.1) + 2 * np.sin(X * 2.7 + 1)
        v.lyuk[s] |= Y + 8 > z
        v._tesz(s, (Y + 8 > z - 3) & (Y + 8 < z) & (X > 3) & (X < 21), 14, "narancs", 1.2)
        return v.kep(kor=.32, ero=.6, arnyhossz=5)
    v.doboz(8, 0, 32, 10, 14, "narancs", 2, a=.9, sarok=3)
    v.doboz(0, 6, 48, 34, 18, "vas", 4, a=.92, sarok=6)
    v.doboz(5, 10, 38, 12, 20, "acel", 2, a=.72, sarok=3)
    for x in (10, 38):
        v.kor(x, 16, 3, 22, "gomb", "acel", .8)
    v.doboz(17, 12, 14, 8, 21, "fekete", 1, a=.7)
    v.doboz(1, 26, 46, 13, 21, ("acel", "tegla", "narancs")[a], 2.5, a=(.62, 1.15, 1.35)[a], sarok=3)
    k = v.kep(kor=.32, ero=.65, arnyhossz=6)
    Y, X = np.mgrid[:40, :48]
    q = (domb4(Y, X) + .5) / 16
    if a:                                       # lentről felfelé hűl
        g = np.clip((Y - (22, 14, 4)[a]) / (18, 22, 24)[a], 0, 1) * (0, .8, 1.25)[a]
        be = (k != T) & (k != 0)
        k = np.where(be & (g > q), 4, k)
        k = np.where(be & (g - .35 > q * .9), 12, k)
        k = np.where(be & (g - .72 > q * .7), 14, k)
        if a == 2:
            k = np.where(be & (Y > 33) & (q < .6), 15, k)
            k[13:19, 18:30] = np.where((X[13:19, 18:30] // 2) % 2, 14, 12)
    else:
        k[26:36, 3:45] = np.where((X[26:36, 3:45] + Y[26:36, 3:45]) % 12 < 5, 0, np.where(k[26:36, 3:45] == 15, 14, 6))
    return k


def domb4(Y, X):
    from domborzat import B4
    return B4[Y % 4, X % 4]


def keszlet():
    tar = [bytes([T] * 64)]

    def terkep(k):
        h, w = k.shape
        c = szeli(k).reshape(h // 8, 8, w // 8, 8).swapaxes(1, 2).reshape(h // 8, w // 8, 64)
        t = np.zeros(c.shape[:2], np.uint8)
        for y in range(h // 8):
            for x in range(w // 8):
                b = c[y, x].astype(np.uint8).tobytes()
                if b not in tar:
                    tar.append(b)
                t[y, x] = tar.index(b)
        return t
    ger = terkep(gerenda())
    kerekek = [terkep(gerenda(f)[:, 64:128])[:4, 2:6] for f in range(3)]
    assert (ger[:4, 2:6] == ger[:4, 10:14]).all() and (ger[:4, 2:6] == ger[:4, 18:22]).all()
    sz = terkep(szar())
    fejek = [terkep(fej(a)) for a in range(ALLAPOT)]
    print("főellenség 4: %d csempe" % len(tar))
    assert len(tar) <= 256, len(tar)
    return np.frombuffer(b"".join(tar), np.uint8).reshape(-1, 64), ger, sz, np.stack(fejek), np.stack(kerekek)


def adatok():
    t, ger, sz, fejek, kerekek = keszlet()
    allando = {"FO_HP0": 60, "FO_HP1": 60, "FO_HP2": 60}
    return foellen.lapok(vilag4.spriteok(), t), foellen.asm(allando, ka_gerenda=ger, ka_szar=sz, ka_fej=fejek, ka_kerekek=kerekek)


if __name__ == "__main__":
    import sys
    from PIL import Image
    im = np.full((168, W), T, np.uint8)
    im[:40] = gerenda()
    for o, n, a in zip(OSZLOP, (1, 8, 4), (0, 2, 1)):
        for i in range(n):
            im[40 + i * 8:48 + i * 8, o * 8:o * 8 + 48] = szar()
        im[40 + n * 8:80 + n * 8, o * 8:o * 8 + 48] = fej(a)
    im[88:128, 8:56] = fej(3)
    r = RGB[im]
    r[im == T] = (0, 0, 70)
    Image.fromarray(r).resize((W * 4, 168 * 4), 0).save(sys.argv[1])
    keszlet()
