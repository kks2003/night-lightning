"""A pálya képéből csempekészlet: egyszerre legfeljebb 255-féle látszik, de a kártyán lévő tárból menet közben
cserélődnek. A bemenő sorhoz tartozó lista mondja meg, melyik helyre melyik csempe kerül.
A sorok itt a haladás irányában számozódnak (t = 0 a pálya eleje). A pálya SZAK soros szakaszokban töltődik, mindegyikhez
a saját csempéi tartoznak (legfeljebb 512). Az utolsó két szakasz ismétlődik, amíg a pálya véget nem ér."""
import numpy as np
from domborzat import RGB, T

ABLAK = 31                                      # ennyi soron át foglalt egy csempe helye
SZAK = 128
SORONKENT = 18                                  # ennyi csempecsere fér egy sor idejébe (7 képkocka x 3, tartalékkal)


def szeletel(kep):
    h, w = kep.shape
    return kep.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).reshape(h // 8, w // 8, 64)


def osszevon(kep, ej, keret, szak_keret, vedett, sziklas, sziklasuly):
    """-> csempék (n x (64 nappali + 64 éjszakai)), térkép; a hasonló csempék összevonva, amíg minden ablakba belefér"""
    k = np.concatenate([szeletel(kep), szeletel(ej)], 2)[::-1]
    sor, osz = k.shape[:2]
    veg = sor - 2 * SZAK
    egyedi, terkep = np.unique(k.reshape(-1, 128).astype(np.uint8), axis=0, return_inverse=True)
    nyers = egyedi
    # ugyanaz a csempe két távoli helyen két külön egyed: ahol nincs szorítás, ott nem kell lecserélni
    terkep = terkep.reshape(sor, osz)
    kulon, szam = [], 0
    uj = np.zeros_like(terkep)
    for c in range(len(egyedi)):
        s = np.nonzero((terkep == c).any(1))[0]
        for r in np.split(s, np.nonzero(np.diff(s) >= ABLAK)[0] + 1):
            uj[r[0]:r[-1] + 1][terkep[r[0]:r[-1] + 1] == c] = szam
            kulon.append(c)
            szam += 1
    eredeti, egyedi, terkep = np.array(kulon), egyedi[kulon], uj
    n0 = len(egyedi)
    szin = RGB[egyedi].astype(np.float32).reshape(-1, 8, 8, 3) * (.8, 1.2, .6)
    szin[egyedi.reshape(-1, 8, 8) == T] = (400, -300, 400)
    p = np.pad(szin, ((0, 0), (1, 1), (1, 1), (0, 0)), mode="edge")
    sima = sum(p[:, a:a + 8, b:b + 8] for a in range(3) for b in range(3)) / 9
    jegy = np.concatenate([sima.reshape(n0, -1), szin.reshape(n0, -1) * .5], 1).astype(np.float32)
    # a sima sziklán egy csere alig látszik, az épületeken nagyon: előbb a szikla csempéit vonja össze
    e = egyedi[:, :64]
    szikla = np.isin(e, sziklas).all(1) & (e != 0).any(1) & (np.isin(e, sziklas[:3]).all(1) | (e == sziklas[2]).any(1))
    suly = np.where(szikla, sziklasuly, 1.)
    for x, y, n in vedett:                  # n x n csempe
        t = sor - 1 - y // 8
        suly[terkep[t + 1 - n:t + 1, x // 8:x // 8 + n]] = 8
    db = np.bincount(terkep.ravel(), minlength=n0).astype(float)
    van = np.zeros((n0, sor), bool)             # melyik sorban fordul elő
    van[terkep, np.arange(sor)[:, None]] = True

    def ablakok(v):
        """v: n x sor -> foglalt-e az adott sorban (31 sorig, a körforgó részben végig), majd szakaszonként van-e"""
        o = np.cumsum(np.pad(v.astype(np.int16), ((0, 0), (ABLAK, 0))), 1)
        a = o[:, ABLAK:] - o[:, :-ABLAK] > 0
        a[:, veg:] |= np.logical_or.accumulate(v[:, veg:], 1)
        return np.concatenate([a, v.reshape(len(v), -1, SZAK).any(2)], 1)
    A = ablakok(van)
    szam = A.sum(0).astype(int)
    hatar = np.r_[np.full(sor, keret), np.full(sor // SZAK, szak_keret)]
    cel = np.arange(n0)
    while (szam > hatar).any():
        y = int(np.argmax(szam - hatar))
        u = np.nonzero(A[:, y])[0]
        q = (jegy[u] ** 2).sum(1)
        # négyzetes: inkább sok apró eltérés, mint egy durva; szikla helyére csak szikla
        d = np.clip(q[:, None] + q[None] - 2 * jegy[u] @ jegy[u].T, 0, None) * suly[u][:, None] * db[u][:, None] ** .8
        d[np.ix_(szikla[u], ~szikla[u])] *= 100
        np.fill_diagonal(d, 1e15)
        for _ in range(max(1, (szam[y] - hatar[y]) // 4)):
            i, j = np.unravel_index(np.argmin(d), d.shape)
            a, b = u[i], u[j]
            cel[a] = b
            db[b] += db[a]
            van[b] |= van[a]
            van[a] = False
            szam -= A[a].astype(int) + A[b]
            A[a], A[b] = False, ablakok(van[b:b + 1])[0]
            szam += A[b]
            d[i], d[:, i] = 1e15, 1e15
    while (cel[cel] != cel).any():
        cel = cel[cel]
    m, terkep = np.unique(eredeti[cel[terkep]], return_inverse=True)
    egyedi = nyers
    print("csempe: %d-ből %d, egy képernyőn legfeljebb %d" % (n0, len(m), szam[:sor].max()))
    return egyedi[m], terkep.reshape(sor, osz)


def kioszt(terkep, foglal=0):
    """-> helyek térképe, soronként a feltöltések [(hely, csempe)]"""
    sor = len(terkep)
    veg = sor - 2 * SZAK
    ivek = []                                   # [kezdősor, az utolsó foglalt sor, csempe]
    for c in range(terkep.max() + 1):
        s = np.nonzero((terkep == c).any(1))[0]
        for t in s:
            if ivek and ivek[-1][2] == c and t <= ivek[-1][1]:
                ivek[-1][1] = t + ABLAK - 1
            else:
                ivek.append([t, t + ABLAK - 1, c])
            if t >= veg:
                ivek[-1][1] = sor
    # ha egy sorban túl sok a csere, a fölösleg az előző sorra kerül
    be = [[] for _ in range(sor)]
    for v in ivek:
        be[v[0]].append(v)
    for t in range(sor - 1, 32, -1):
        while len(be[t]) > SORONKENT:
            v = be[t].pop()
            v[0] = t - 1
            be[t - 1].append(v)
    szabad, foglalt = list(range(255 - foglal, 0, -1)), []           # a 0. hely mindig átlátszó: a kijelző előtt áll
    hely, lista = np.zeros_like(terkep), [[] for _ in range(sor)]
    for t in range(sor):
        szabad = [h for v, h in foglalt if v < t] + szabad
        foglalt = [x for x in foglalt if x[0] >= t]
        for v in be[t]:
            if not szabad:
                return None
            h = szabad.pop()
            foglalt.append((v[1], h))
            lista[t].append((h, v[2]))
            y = np.arange(v[0], min(v[1], sor - 1) + 1)
            hely[y] = np.where(terkep[y] == v[2], h, hely[y])
    print("feltöltés soronként legfeljebb %d, összesen %d" % (max(map(len, lista[33:])), sum(map(len, lista))))
    return hely.astype(np.uint8), lista


def keszlet(kep, ej, vedett, sziklas, sziklasuly, mozgo=None, foglal=0):
    """mozgo: cellánként a mozgó csempe száma vagy -1; ezek az utolsó "foglal" helyen állnak, nem cserélődnek
    -> a szakaszok [(csempék, helyek, cserelisták (hely, a szakaszon belüli csempe))], t szerint"""
    if mozgo is not None:
        m = np.repeat(np.repeat(mozgo >= 0, 8, 0), 8, 1)
        kep, ej = np.where(m, T, kep).astype(np.uint8), np.where(m, T, ej).astype(np.uint8)
    for keret in range(250 - foglal, 200 - foglal, -6):
        csempek, terkep = osszevon(kep, ej, keret, 500, vedett, sziklas, sziklasuly)
        ki = kioszt(terkep, foglal)
        if ki:
            break
    else:
        raise SystemExit("nem férnek el a csempék")
    hely, lista = ki
    ellenoriz(terkep, hely, lista)
    if mozgo is not None:
        m = mozgo[::-1]
        hely = np.where(m >= 0, 256 - foglal + m, hely).astype(np.uint8)
    szakaszok = []
    for b in range(0, len(terkep), SZAK):
        kell = sorted({c for r in lista[b:b + SZAK] for _, c in r})
        assert len(kell) <= 512, (b, len(kell))
        n = {c: i for i, c in enumerate(kell)}
        szakaszok.append((csempek[kell], hely[b:b + SZAK], [[(h, n[c]) for h, c in r] for r in lista[b:b + SZAK]]))
    print("csempe szakaszonként:", *(len(x[0]) for x in szakaszok))
    return szakaszok


def ellenoriz(terkep, hely, lista):
    """lejátssza a pályát, a végén kétszer körbe: minden látszó cellában a jó csempe van-e"""
    sor = len(terkep)
    tar = np.full(256, -1)
    volt = []
    for t in list(range(sor)) + 2 * list(range(sor - 2 * SZAK, sor)):
        for h, c in lista[t]:
            tar[h] = c
        volt = (volt + [t])[-ABLAK:]
        assert (tar[hely[volt]] == terkep[volt]).all(), t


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
