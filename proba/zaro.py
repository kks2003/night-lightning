"""A pályák vége: a táj nem egyenes vonallal szakad meg a főellenség előtt, hanem letört peremmel.
A már kiszámolt csempekészlethez teszi hozzá: a táj belseje a bent lévő csempékből áll, csak a perem csempéi újak."""
import numpy as np
from scipy import ndimage as nd

import csempe
from domborzat import B4

T0, SOROK = 928, 6                              # a perem első sora és magassága; utána minden sor üres
KEVES, ELORE = 6, 12                            # ennyi csere soronként (képkockánként egy); ennyi sorral előbb kezdődhet
W, H = 192, SOROK * 8
SOTET = np.array([0, 0, 4, 1, 0, 1, 4, 5, 8, 1, 2, 3, 4, 5, 6, 7], np.uint8)
N = 8                                           # átlátszó


def torott(mag, lepes, a, b):
    """szögletes törésvonal: a töréspontok felváltva magasan és mélyen, köztük egyenes élek; tüskék nélkül"""
    r = np.random.RandomState(mag)
    x, y, i = [-8], [a], 0
    while x[-1] < W + 8:
        x.append(x[-1] + r.randint(lepes, 2 * lepes))
        i += 1
        y.append(r.uniform(a, a + (b - a) * .35) if i % 2 == 0 else r.uniform(b - (b - a) * .35, b))
    return nd.grey_opening(np.round(np.interp(np.arange(W), x, y)), 5)


def vag(k, h):
    """k: kép alulról fölfelé számozott sorokkal; h: oszloponként a megmaradó magasság; a perem egyetlen képpontja a táj saját
    színének sötétebb árnyalata"""
    Y = np.arange(H)[:, None]
    volt = k != N
    be = Y < h
    ki = np.pad(~be & volt, 1, "edge")
    ki[0] = ki[-1] = False
    sav = nd.binary_dilation(ki, np.ones((3, 3)))[1:-1, 1:-1] & be & volt
    k[~be] = N
    k[sav] = SOTET[k[sav]]


def szilank(k, x, y, a, b, dol, szin):
    """fölfelé álló kristály: a fél szélesség, b magasság; bal lapja világos, jobb lapja sötét, fekete szél"""
    for j in range(b):
        f = a * min(1, (b - j) / (b * .62))
        c = x + dol * j
        for i in range(int(np.floor(c - f)), int(np.ceil(c + f)) + 1):
            if 0 <= i < W and 0 <= y + j < H:
                k[y + j, i] = 0 if abs(i - c) > f - .6 else szin[0] if i < c - f * .3 else szin[1] if i < c + f * .3 else szin[2]


def perem(n, k, e):
    """k: nappali (villámfényes), e: éjszakai kép, alulról fölfelé; helyben rajzol"""
    x = np.arange(W)
    if n == 1:                                  # letört sziklaperem, a pillérek csonkjai a gerenda fölött
        h = torott(3, 9, 22, 38)
        h[(x >= 40) & (x < 152)] = 24
        for i in (40, 136):
            h[i:i + 16] = np.interp(np.arange(16), (0, 6, 9, 15), (36, 39, 32, 34) if i == 40 else (33, 31, 39, 36))
        for q in (k, e):
            vag(q, h)
    if n == 2:                                  # ép híd, a két végén kristályok nőnek
        for q in (k, e):
            q[24:] = N
            for a in ((8, 23, 5, 20, -.1), (31, 23, 4, 15, .2), (20, 23, 7, 25, .04), (161, 23, 4, 15, -.2), (184, 23, 5, 20, .1), (172, 23, 7, 25, -.04)):
                szilank(q, *a, (15, 11, 3) if q is k else (11, 3, 1))
    if n == 3:                                  # a tenger szórtan elfogy, a pillérek letörtek
        h = np.full(W, 43.)
        h[(x >= 8) & (x < 26) | (x >= 170) & (x < 184)] = 45
        s = (x < 32) | (x >= 160)
        Y, X = np.mgrid[:H, :W]
        el = (Y - 10 - 5 * np.sin(X * np.pi / 32)) / 26 > (B4[Y % 4, X % 4] + .5) / 16
        for q in (k, e):
            vag(q, np.where(s, h, H))
            q[el & ~s] = N
    if n == 4:                                  # letört acéllemez, izzó széllel
        h = torott(2, 10, 14, 30)
        kozep = (x >= 52) & (x < 144)
        h[kozep] = np.minimum(h, torott(5, 12, 6, 13))[kozep]
        for q in (k, e):
            vag(q, h)
    if n == 5:                                  # szilánkosra tört obszidián, plazmafényű él
        h = torott(12, 14, 18, 36)
        kozep = (x >= 46) & (x < 146)
        h[kozep] = 7
        for q in (k, e):
            for i in (36, 146):                 # a díszítő átlók csonkja nélkül
                r = q[14:32, i:i + 11]
                r[np.isin(r, (4, 6, 12, 14))] = 0
            vag(q, h)


# (honnan, hová, oszlopok): a perem alá a bent lévő csempékből: 1.: a pilléreket összefogó gerenda, 2.: a híd
MASOL = {1: ((912, 928, 5, 19), (913, 929, 5, 19), (914, 930, 5, 19), (915, 931, 5, 19)), 2: ((913, 928, 0, 24), (914, 929, 0, 24), (915, 930, 0, 24))}


def elso_fazis(v):
    """a mozgó csempék első fázisa: 32 éjszakai, 32 nappali csempe -> csempénként nappali és éjszakai kép"""
    if not v:
        return None
    d = np.frombuffer(v.mozgo_csempek()[:v.MOZGO * 64], np.uint8).reshape(2, v.MOZGO, 32)
    k = np.stack([d >> 4, d & 15], -1).reshape(2, v.MOZGO, 64).astype(np.uint8)
    return np.concatenate([k[1], k[0]], 1)


def lezar(n, szakaszok, foglal, mozgok):
    """szakaszok: a pálya csempéi (csempék, helyek, cserelisták); mozgok: a mozgó csempék első fázisa vagy None
    -> ugyanaz a peremmel, és a perem képe (nappal, éjjel) az ellenőrzéshez"""
    szakaszok = [(c, h.copy(), [list(x) for x in l]) for c, h, l in szakaszok]
    b, t0 = divmod(T0, csempe.SZAK)
    hely = np.vstack([s[1] for s in szakaszok])
    bent = {0: np.full(128, N, np.uint8)}
    for i in range(foglal):
        bent[256 - foglal + i] = mozgok[i]
    for s in szakaszok[:b + 1]:
        for t, l in enumerate(s[2]):
            if s is szakaszok[b] and t >= t0:
                break
            for h, c in l:
                bent[h] = s[0][c]
    regi = hely[T0:T0 + SOROK].copy()
    for honnan, hova, x0, x1 in MASOL.get(n, ()):
        regi[hova - T0, x0:x1] = hely[honnan, x0:x1]
    # a perem fölötti sorokat is a bent lévő csempék adják (a táj ott ismétlődik)
    kep = np.array([[bent[int(h)] for h in r] for r in regi])          # sor, oszlop, 128
    q = kep.reshape(SOROK, 24, 2, 8, 8)[:, :, :, ::-1].transpose(2, 0, 3, 1, 4).reshape(2, H, W).copy()
    perem(n, q[0], q[1])
    uj = q.reshape(2, SOROK, 8, 24, 8).transpose(1, 3, 0, 2, 4)[:, :, :, ::-1].reshape(SOROK, 24, 128)
    csempek, terkep, lista = list(szakaszok[b][0]), szakaszok[b][1], szakaszok[b][2]
    n0 = len(csempek)
    terkep[t0:] = 0
    for t in range(t0, csempe.SZAK):
        lista[t] = []
    for s in szakaszok[b + 1:]:
        s[1][:] = 0
        for l in s[2]:
            l.clear()
    mikor = dict.fromkeys(range(256), 0)          # hely -> az utolsó sor, ahol kellett
    for t in range(T0 - 40, T0):
        mikor.update(dict.fromkeys(hely[t].tolist(), t))
    foglalt, kesz, ujak = set(), {}, []
    for i in range(SOROK):
        t = T0 + i
        hasznalt = set(hely[t - 31:T0].ravel().tolist()) | {int(h) for j in range(i, SOROK) for h, a, c in zip(regi[j], kep[j], uj[j]) if (a == c).all()} | foglalt
        szabad = sorted((h for h in range(255 - foglal, 0, -1) if h not in hasznalt), key=mikor.get, reverse=True)      # a legrégebben üres a végén
        for x in range(24):
            a = uj[i, x]
            if (a == N).all():
                continue
            if (a == kep[i, x]).all():
                terkep[t0 + i, x] = regi[i, x]
                continue
            j = a.tobytes()
            if j not in kesz:
                assert szabad, "nincs hely a peremnek (%d. pálya, %d. sor)" % (n, i)
                kesz[j] = h = szabad.pop()
                foglalt.add(h)
                csempek.append(a)
                ujak.append((h, len(csempek) - 1))
                lista[t0 + i].append(ujak[-1])
            terkep[t0 + i, x] = kesz[j]
    # ami csak az elmaradt sorokhoz kellett volna, azt nem kell betölteni
    regiek = set(regi.ravel().tolist())
    for t in range(t0 - ELORE, t0):
        lista[t] = [x for x in lista[t] if x in ujak or x[0] in hely[b * csempe.SZAK + t:T0] or x[0] in regiek]
    # soronként legfeljebb KEVES csere: ilyenkor már a sziréna és a bemondás is dolgozik; a fölösleg az előbbi sorokra kerül
    for t in range(t0 + SOROK - 1, t0 - ELORE, -1):
        l = lista[t]
        while len(l) > KEVES and (t >= t0 or any(x in ujak for x in l)):
            tilos = set(hely[b * csempe.SZAK + t - 32:T0].ravel().tolist()) | {x[0] for i in range(t - 1, t0) for x in lista[i] if x not in ujak}
            jo = [x for x in l if x in ujak and x[0] not in tilos]
            assert jo, "nem osztható el a betöltés (%d. pálya, %d. sor)" % (n, t - t0)
            l.remove(jo[-1])
            lista[t - 1].append(jo[-1])
    # próba: a listákat sorban végrehajtva a képernyőn végig a jó csempék állnak-e
    tart = {}
    for t in range(t0 - ELORE - 32, t0 + SOROK):
        for h, c in lista[t]:
            tart[h] = t, c
        for i in range(max(0, t - 30), t):
            for h in terkep[i]:
                assert h == 0 or int(h) not in tart or tart[int(h)][0] <= i, (n, t, i, h)
        if t >= t0:
            for x in range(24):
                h = int(terkep[t, x])
                a = csempek[tart[h][1]] if h in tart else bent.get(h, csempek[0])
                assert (a == uj[t - t0, x]).all() or h == 0, (n, t, x)
    print("a %d. pálya pereme: %d új csempe, soronként legfeljebb %d" % (n, len(csempek) - n0, max(len(lista[t0 + i]) for i in range(-ELORE, SOROK))))
    szakaszok[b] = np.array(csempek), terkep, lista
    assert len(csempek) <= 512
    return szakaszok, q[:, ::-1]


if __name__ == "__main__":
    import lzma
    import os
    import pickle
    import sys

    from PIL import Image

    import vilag
    import vilag2
    import vilag3
    import vilag4
    import vilag5
    pal = np.array([[(c >> i & 1) * (255 if c & 8 else 170) for i in (1, 2, 0)] for c in range(16)], np.uint8)
    pal = pal[:, [1, 0, 2]]
    pal[8] = 50, 50, 70
    im = Image.new("RGB", (5 * 400, 2 * 280), (90, 0, 0))
    for n in range(1, 6):
        with lzma.open(os.path.join("szamolt", "palya%d.pickle.xz" % n)) as f:
            sz = pickle.load(f)[1]
        v = {3: vilag3, 4: vilag4, 5: vilag5}.get(n)
        sz, _ = lezar(n, sz, getattr(v, "MOZGO", 0), elso_fazis(v))
        # úgy, ahogy a kártya látja: a cserelisták sorban
        tart = {0: np.full(128, N, np.uint8)}
        if v:
            tart.update({256 - v.MOZGO + i: c for i, c in enumerate(elso_fazis(v))})
        ki = []
        for b, s in enumerate(sz):
            for t in range(csempe.SZAK):
                for h, c in s[2][t]:
                    tart[h] = s[0][c]
                if T0 - 11 <= b * csempe.SZAK + t < T0 + SOROK:
                    ki.append([tart[int(h)] for h in s[1][t]])
        a = np.array(ki)[::-1]
        for e in (0, 1):
            q = a[:, :, 64 * e:64 * e + 64].reshape(-1, 24, 8, 8).transpose(0, 2, 1, 3).reshape(-1, W)
            hv = (v or (vilag if n == 1 else vilag2))
            hk = np.repeat(np.asarray(hv.hatter(hv.HATTEREK[-1])), 2, 1)[60:60 + len(q), :W]
            q = np.where(q == N, hk, q).astype(int)
            im.paste(Image.fromarray(pal[q]).resize((W * 2, len(q) * 2), 0), ((n - 1) * 400, e * 280))
    im.save(sys.argv[1])
