"""Az utolsó főellenség (THE HEART OF THE STORM): arany karmok közt lebegő üveggömb, benne a vihar. Három őrszem kering körülötte:
amíg él valamelyik, a gömb zárva van. Félidőben függőleges villámoszlopot lő."""
import numpy as np
import fogep
import vilag5
from domborzat import B4, RGB, T, Vaszon, nd  # noqa: F401
from foellen import H, W
from vilag import szeli

SZEM = (64, 48)
MAG_R = (6, 4, 4, 4)
KAROK = ((0, 0, 5, 7), (11, 0, 5, 7))          # nincs karja; a közös készletnek kell


def gep(mag, bal=1, jobb=1):
    v = Vaszon(W, H, 0, "obszidian")
    v.lyuk[:] = True
    s = (slice(None), slice(None))
    dx, dy = v.X - 64, v.Y - 48
    t = np.hypot(dx, dy)
    sz = np.arctan2(dy, dx)
    # a külső gyűrű: arany, nyolc karommal, a két szélén kristályszárny
    for i in range(8):
        a = i * np.pi / 4 + np.pi / 8
        u, w = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
        be = (u > 30) & (u < 47) & (np.abs(w) < (47.5 - u) * .5 + .6)
        v._tesz(s, be, 11 - np.abs(w), "arany", 1.0)
    for j in (-1, 1):
        for a, h, q in ((0, 62, 6), (-.30, 58, 4.4), (.30, 58, 4.4), (-.56, 56, 3.2), (.56, 56, 3.2)):
            u, w = dx * j * np.cos(a) + dy * np.sin(a), -dx * j * np.sin(a) + dy * np.cos(a)
            be = (u > 34) & (u < h) & (np.abs(w) < np.minimum(q, (h - u) * .6))
            v._tesz(s, be, 8 - np.abs(w) * 1.2, "ametiszt", 1.1)
            v._tesz(s, (u > 34) & (u < 41) & (np.abs(w) < q + 1), 10, "arany", .9)
    v._tesz(s, (t < 39) & (t > 31), 16 - np.abs(t - 35) * 1.1, "arany", 1.0)
    v._tesz(s, (t < 37.4) & (t > 32.6) & (np.abs((sz * 24 / (2 * np.pi)) % 1 - .5) < .22), 13, "fekete", .5)
    for i in range(4):
        a = i * np.pi / 2
        v.kor(64 + 35 * np.cos(a), 48 + 35 * np.sin(a), 5, 20, "gyuru", "arany", 2.4)
        v.kor(64 + 35 * np.cos(a), 48 + 35 * np.sin(a), 2.8, 21, "gomb", "ametiszt", .9, 1.3)
    k = szeli(v.kep(kor=.34, ero=.6, arnyhossz=8))
    # a gömb: kavargó vihar
    Y, X = np.mgrid[:H, :W] + .5
    dx, dy = X - 64, Y - 48
    t = np.hypot(dx, dy)
    be = t < 31.5
    q = (B4[(Y - .5).astype(int) % 4, (X - .5).astype(int) % 4] + .5) / 16
    a = np.arctan2(dy, dx)
    orv = np.sin(3 * a + t * .22) * .5 + np.sin(2 * a - t * .16 + 1) * .4
    f = 1.15 - t / 31.5 * .75 + orv * .55 - (dx + dy) / 31.5 * .22
    sz = np.array((0, 1, 5, 5, 13), np.uint8)[np.clip(np.floor(f * 2.6 + q - .25), 0, 4).astype(int)]
    er = np.abs(np.sin(5 * a + t * .35 + np.sin(t * .5) * .8))
    sz = np.where((er < .13) & (t > 15), 13, sz)
    sz = np.where((er < .06) & (t > 17), 15, sz)
    sz = np.where(np.hypot(dx + 14, dy + 17) < 4.2, np.where(q < .7, 15, 7), sz)        # csillanás
    k = np.where(be, sz, k)
    k[(t >= 30.6) & (t < 32)] = 0
    # a mag: csukva arany csillagpajzs, nyitva izzó szív
    c = np.maximum(np.abs(dx), np.abs(dy))
    if mag < 2:
        r = (15.4, 15.4)[mag]
        cs = t < r
        lap = np.abs(((a / (np.pi / 4) + mag * .35) % 1) - .5)
        lyuk = t < (2.2, 8)[mag]
        fel = np.where((dx + dy) < 0, 14, 6)
        fel = np.where(((a / (np.pi / 4) + mag * .35) % 2 < 1), fel, np.where(fel == 14, 15, 14))
        k = np.where(cs, np.where(lap > .44, 0, fel), k)
        k = np.where(cs & (t > r - 1.6), 0, k)
        k = np.where(lyuk, 13, k)
        k = np.where(t < (1.2, 5)[mag], 15, k)
    else:
        r = (12.4, 15.2)[mag - 2]
        lobog = r + 1.2 * np.sin(8 * a + mag)
        k = np.where(t < 15.5, np.where(q < .5, 5, 13), k)
        k = np.where(t < lobog, 13, k)
        k = np.where(t < lobog * .8, np.where(q < .55, 15, 11), k)
        k = np.where(t < lobog * .55, 15, k)
    assert (c[k != T] < 64).all()
    return k.astype(np.uint8)


def villam(f):
    """a villámoszlop egy szelete, 32 x 16; 0: vékony előjel, 1, 2: a kisülés"""
    Y, X = np.mgrid[:16, :32]
    r = np.random.RandomState(20 + f)
    k = np.full((16, 32), T, np.uint8)
    if f == 0:
        k[(np.abs(X - 15.5) < 1) & (Y % 4 < 2)] = 13
        return k
    k[np.abs(X - 15.5) < 14] = np.where((X + Y) % 2 == 0, 5, T)[np.abs(X - 15.5) < 14]
    for szin, ki, va in ((13, 9, 2.4), (13, 7, 1.8), (15, 5, 1.6), (15, 3, 1.4)):
        c = np.interp(np.arange(17), np.linspace(0, 16, 6), np.r_[0, r.uniform(-1, 1, 4), 0]) * ki + 15.5
        for y in range(16):
            a, b = sorted((c[y], c[y + 1]))
            k[y][(X[y] >= a - va) & (X[y] <= b + va)] = szin
    return k


def adatok():
    k = fogep.keszlet(gep, MAG_R, KAROK, (6, 4, 4, 8), "5", 232)
    t, alap, mag, kar, hit = k
    hit[hit == 2] = 1
    hit[hit == 3] = 1
    tar = [x.tobytes() for x in t]
    v = np.zeros((3, 2, 4), np.uint8)
    for f in range(3):
        c = villam(f).reshape(2, 8, 4, 8).swapaxes(1, 2).reshape(2, 4, 64)
        for y in range(2):
            for x in range(4):
                b = c[y, x].tobytes()
                if b not in tar:
                    tar.append(b)
                v[f, y, x] = tar.index(b)
    assert len(tar) <= 256, len(tar)
    k = np.frombuffer(b"".join(tar), np.uint8).reshape(-1, 64), alap, mag, kar, hit
    spr = vilag5.spriteok()
    spr[14:16] = spr[16:18]                    # a tüske helyén itt őrszemek keringenek
    ki, a = fogep.adatok(spr, k, (0, 0, 110), ((18, 48), (110, 48)), SZEM, MAG_R, KAROK)
    from foellen import asm
    return ki, a + asm({}, sz_villam=v)


if __name__ == "__main__":
    import sys
    fogep.elonezet(gep, sys.argv[1])
    adatok()
