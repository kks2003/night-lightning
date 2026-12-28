"""A pálya képéből csempekészlet: egyszerre legfeljebb 256-féle látszik, de a kártyán lévő tárból menet közben
cserélődnek. A bemenő sorhoz tartozó lista mondja meg, melyik helyre melyik csempe kerül."""
import numpy as np
from domborzat import RGB, T

ABLAK = 31                                      # ennyi soron át foglalt egy csempe helye


def szeletel(kep):
    h, w = kep.shape
    return kep.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).reshape(h // 8, w // 8, 64)


def osszevon(kep, ej, keret):
    """-> csempék (n x (64 nappali + 64 éjszakai)), térkép; a hasonló csempék összevonva, amíg minden ablakba belefér"""
    k = np.concatenate([szeletel(kep), szeletel(ej)], 2)
    sor, osz = k.shape[:2]
    egyedi, terkep = np.unique(k.reshape(-1, 128).astype(np.uint8), axis=0, return_inverse=True)
    terkep = terkep.reshape(sor, osz)
    n0 = len(egyedi)
    szin = RGB[egyedi].astype(np.float32).reshape(-1, 8, 8, 3) * (.8, 1.2, .6)
    szin[egyedi.reshape(-1, 8, 8) == T] = (400, -300, 400)
    p = np.pad(szin, ((0, 0), (1, 1), (1, 1), (0, 0)), mode="edge")
    sima = sum(p[:, a:a + 8, b:b + 8] for a in range(3) for b in range(3)) / 9
    jegy = np.concatenate([sima.reshape(n0, -1), szin.reshape(n0, -1) * .5], 1)
    q = (jegy ** 2).sum(1)
    D = np.sqrt(np.clip(q[:, None] + q[None] - 2 * jegy @ jegy.T, 0, None))
    np.fill_diagonal(D, 1e9)
    # a sima sziklán egy csere alig látszik, az épületeken nagyon: előbb a szikla csempéit vonja össze
    szikla = np.isin(egyedi[:, :64], (0, 4, 6)).all(1) & (egyedi[:, :64] != 0).any(1)
    D *= np.where(szikla, .15, 1.)[:, None]
    db = np.bincount(terkep.ravel(), minlength=n0)
    ablak = [[(y + i) % sor for i in range(ABLAK)] for y in range(sor)]
    while True:
        szam = [len(np.unique(terkep[a])) for a in ablak]
        y = int(np.argmax(szam))
        if szam[y] <= keret:
            break
        for _ in range(max(1, (szam[y] - keret) // 6)):
            u = np.unique(terkep[ablak[y]])
            d = D[np.ix_(u, u)] * (db[u][:, None] ** .8)
            i, j = np.unravel_index(np.argmin(d), d.shape)
            terkep[terkep == u[i]] = u[j]
            db[u[j]] += db[u[i]]
    m, terkep = np.unique(terkep, return_inverse=True)
    egyedi = egyedi[m]
    print("csempe: %d-ből %d, egy képernyőn legfeljebb %d" % (n0, len(egyedi), keret))
    return egyedi, terkep.reshape(sor, osz)


def kioszt(terkep):
    """-> helyek térképe, soronként a feltöltések [(hely, csempe)].
    A sorok csökkenő sorrendben jönnek be; a k. sor csempéje k-tól k - 30-ig foglalja a helyét."""
    sor = len(terkep)
    ivek = []                                   # (hossz, csempe, kezdősor)
    for c in range(terkep.max() + 1):
        s = sorted(set(np.nonzero((terkep == c).any(1))[0]), reverse=True)
        elso = [k for i, k in enumerate(s) if (s[i - 1] - k) % sor >= ABLAK or len(s) == 1]
        if not elso:                            # mindig látszik
            ivek.append((sor, c, s[0]))
        for k in elso:
            veg = k
            while True:
                kov = [x for x in s if 0 < (veg - x) % sor < ABLAK]
                kov = [x for x in kov if (k - x) % sor > (k - veg) % sor]
                if not kov:
                    break
                veg = max(kov, key=lambda x: (veg - x) % sor)
            ivek.append(((k - veg) % sor + ABLAK, c, k))
    teher = np.zeros(sor, int)
    for hossz, c, k in ivek:
        teher[[(k - i) % sor for i in range(min(hossz, sor))]] += 1
    ki = _oszt(ivek, int(np.argmin(teher)), terkep, sor)
    if not ki:
        return None
    hely, lista = ki
    print("hely: egyszerre legfeljebb %d; feltöltés soronként legfeljebb %d, összesen %d"
          % (teher.max(), max(map(len, lista)), sum(map(len, lista))))
    return hely.astype(np.uint8), lista


def _oszt(ivek, vag, terkep, sor):
    """a pálya körbeér, ezért ívek színezése: a legszűkebb megfelelő rés; ha nincs, a legolcsóbbat kitúrja"""
    r = np.random.RandomState(1)
    foglalt = np.full((256, sor), -1)
    foglalt[0] = 1 << 30                        # a 0. hely mindig átlátszó: a kijelző előtt áll
    hol = {}
    sorrend = sorted(range(len(ivek)), key=lambda n: ((ivek[n][2] - vag) % sor >= ivek[n][0], (vag - ivek[n][2]) % sor, -ivek[n][0]))
    sorrend.reverse()
    for _ in range(12000):
        if not sorrend:
            break
        n = sorrend.pop()
        hossz, c, k = ivek[n]
        sorok = [(k - i) % sor for i in range(min(hossz, sor))]
        jo = np.nonzero((foglalt[:, sorok] < 0).all(1))[0]
        if len(jo):
            utan = foglalt[jo][:, [(k - i) % sor for i in range(sor)]] >= 0
            h = int(jo[np.argmin(np.where(utan.any(1), utan.argmax(1), sor))])
        else:
            ar = (foglalt[:, sorok] >= 0).sum(1) + r.uniform(0, 12, 256)
            ar[0] = 1e9
            h = int(np.argmin(ar))
            for m in set(foglalt[h, sorok]) - {-1}:
                foglalt[h][foglalt[h] == m] = -1
                sorrend.append(m)
        foglalt[h, sorok] = n
        hol[n] = h
    else:
        return None
    hely, lista = np.zeros_like(terkep), [[] for _ in range(sor)]
    for n, (hossz, c, k) in enumerate(ivek):
        lista[k].append((hol[n], c))
        for i in range(min(hossz, sor)):
            y = (k - i) % sor
            hely[y][terkep[y] == c] = hol[n]
    return hely, lista


def keszlet(kep, ej):
    """a lehető legtöbb különböző csempével, ami még kiosztható -> csempék, térkép, helyek, cserelisták"""
    for keret in range(242, 180, -4):
        csempek, terkep = osszevon(kep, ej, keret)
        ki = kioszt(terkep)
        if ki and len(csempek) <= 1024:
            ellenoriz(csempek, terkep, *ki)
            return (csempek, terkep) + ki
    raise SystemExit("nem férnek el a csempék")


def ellenoriz(kep_csempek, terkep, hely, lista):
    """lejátssza a teljes kört: minden látszó cellában a jó csempe van-e"""
    sor = len(terkep)
    tar = np.full(256, -1)
    for lepes in range(2 * sor):
        r = -lepes % sor
        for h, c in lista[r]:
            tar[h] = c
        if lepes >= sor:
            for lathato in ([(r + i) % sor for i in range(31)],):
                assert (tar[hely[lathato]] == terkep[lathato]).all(), r


def negyes(a):
    a = np.asarray(a).reshape(-1, 2)
    return (a[:, 0] << 4 | a[:, 1]).astype(np.uint8).tobytes()


def tar_bajtok(csempek):
    """csempénként 32 bájt éjszakai, 32 bájt villámfényes kép"""
    return b"".join(negyes(c[64:]) + negyes(c[:64]) for c in csempek)


def tvc_bajtok(kep):
    """TVC, 16 színű mód: bájtonként két képpont, IGRB bitpárok"""
    k = np.asarray(kep).reshape(-1, 2)
    b = lambda c: (c >> 3 & 1) << 7 | (c >> 1 & 1) << 5 | (c >> 2 & 1) << 3 | (c & 1) << 1  # noqa: E731
    return (b(k[:, 0].astype(int)) | b(k[:, 1].astype(int)) >> 1).astype(np.uint8).tobytes()
