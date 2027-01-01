"""A pályák adatai: a NIGHTn.DAT a cserélhető programrésszel, a három háttérrel és a kártya rajzaival"""
import hashlib
import os
import struct
import subprocess

import numpy as np

import dave
import foellen
import foellen2
import foellen3
import foellen4
import foellen5
import fogep
import hud
import hullam
import vilag
import vilag2
import vilag3
import vilag4
import vilag5
import villam
import zaro
from domborzat import EJ_FELHO, T
from grafika import felirat
import hatter

HERE = os.path.dirname(os.path.abspath(__file__))
PROBA = os.path.join(HERE, "..", "proba")
B = os.path.join(HERE, "build")
SOR, W = vilag.SOR, vilag.W
SIMA = np.arange(16)
dal = dave.dal
# világ, főellenség, hullámok, zene, a főellenség zenéje, név, a felhő színei nappal és éjjel
PALYAK = [(vilag, foellen, hullam.palya1, dal.dal, dal.fonok, "DEAD COLONY", SIMA, EJ_FELHO),
          (vilag2, foellen2, hullam.palya2, dal.furo, dal.fonok2, "CRYSTAL SHAFTS", vilag2.GOZ, vilag2.GOZ_EJ),
          (vilag3, foellen3, hullam.palya3, dal.tenger, dal.fonok3, "METHANE SEA", vilag3.KOD, vilag3.KOD_EJ),
          (vilag4, foellen4, hullam.palya4, dal.koho, dal.fonok4, "THE FOUNDRY", vilag4.FUST, vilag4.FUST_EJ),
          (vilag5, foellen5, hullam.palya5, dal.mag_zene, dal.fonok5, "THE CORE", vilag5.KOD, vilag5.KOD_EJ)]
NEVEK = [p[5] for p in PALYAK][1:] + [None]              # a pálya végén ezek jönnek
EROK = [foellen.adatok, foellen2.adatok, foellen3.adatok, foellen4.adatok, foellen5.adatok]
HATTER = 0x0D8000                               # a három háttér, a tájképek között
TAR, TAR_H = 0x300000, 0xC0000                  # a tömörített adatok a kártyán: pályánként külön helyen, ott is maradnak
NYILAS = 0x1D8000                               # a pálya végi villám képei, a nappali táj után
DARAB = 96 * SOR * 8 // 3                       # kicsomagolva ennyi egy darab: legfeljebb 16 kicsomagolás várhat a sorban

# IRGB szín -> Enterprise színindex: 1-7 a világosak, 8-15 a sötétek (FIXBIAS = 0); 0 fekete, 8 átlátszó
EP = np.array([0] + [8 + (c >> 2 & 1 | c & 2 | (c & 1) << 2) for c in range(1, 8)] + [8] + [c >> 2 & 1 | c & 2 | (c & 1) << 2 for c in range(1, 8)], np.uint8)


def kartya(k):
    """IRGB kép -> a 2dfx képpontjai: az alsó fél bájt a bal"""
    k = EP[np.asarray(k)]
    return (k[:, ::2] | k[:, 1::2] << 4).astype(np.uint8).tobytes()


def nick(k):
    """IRGB kép -> a NICK 16 színű bájtjai"""
    k = EP[np.asarray(k)].astype(int)
    b, j = k[:, ::2], k[:, 1::2]
    f = lambda q, h: sum((q >> i & 1) << x for i, x in enumerate(h))  # noqa: E731
    return (f(b, (7, 3, 5, 1)) | f(j, (6, 2, 4, 0))).astype(np.uint8).tobytes()


def ki(nev, s):
    with open(os.path.join(B, nev), "w") as f:
        f.write(s)


def db(b, n=24):
    b = list(b)
    return "".join("            db " + ", ".join(map(str, b[i:i + n])) + "\n" for i in range(0, len(b), n))


def tenger():
    """a 3. pálya: a táj a vízen; a víz helye átlátszó, mögötte külön, mozgó réteg van. A tárgyaknak árnyéka és habja van"""
    k = vilag3.palya()
    fold = k != T
    h, w = k.shape
    Y, X = np.mgrid[:h, :w]
    d = vilag3.nd.distance_transform_edt(~fold)
    arny = np.zeros_like(fold)
    for i in range(2, 9, 2):                    # jobbra lent
        arny[i:, i:] |= fold[:-i, :-i]
    k[arny & ~fold & ((X + Y) % 2 == 0)] = 0
    hab = ~fold & (d <= 1.5)
    k[hab] = np.where((X + Y * 2)[hab] % 5 < 3, 15, 11)
    hab = ~fold & (d > 1.5) & (d <= 3)
    k[hab] = np.where((X * 2 + Y)[hab] % 4 < 2, 11, 3)
    ej = np.where(k == T, T, vilag3.EJ[k]).astype(np.uint8)
    t0, t1 = (SOR - zaro.T0 - zaro.SOROK) * 8, (SOR - zaro.T0) * 8      # a pálya végén a víz is szétfoszlik: ott a rajz része
    for q, e in ((k, False), (ej, True)):
        r = q[t0:t1]
        p = np.tile(vilag3.hullam_kep(0, e), (zaro.SOROK // 4 + 2, w // vilag3.LAP_W))[t0 % 32:][:t1 - t0]
        r[r == T] = p[r == T]
    return fold.reshape(SOR, 8, w).all((1, 2)) ^ True, k.astype(np.uint8), ej, None, np.zeros((SOR // 2, 3), np.uint8), None


def vizreteg():
    """a 700000h-tól: 8 éjszakai, 8 nappali fázis, 272 sor, 8000h-nként; utána a Leviatán a víz alatt, négy állapotban, 3000h-nként"""
    k = b""
    for e in (True, False):
        for p in range(vilag3.FAZIS):
            k += kartya(np.tile(vilag3.hullam_kep(p, e), (9, 3))[:272]).ljust(0x8000, b"\x88")
    Y, X = np.mgrid[:96, :128]
    for i in range(4):
        g = np.array([T, T, T, 1, T, 1, 1, 9, T, 1, 9, 9, 9, 9, 9, 11], np.uint8)[np.asarray(foellen3.gep(0, i >> 1, i & 1))]
        k += kartya(np.where((X + Y) % 2 == 0, g, np.where(g == 11, 9, T))).ljust(0x3000, b"\x88")
    return k


def ontode():
    """a 4. pálya: a folyó fém, a futószalag, a prések és a lámpák helye átlátszó, mögöttük mozgó sávok vannak.
    A sávok 16 képsoronként: 0 semmi, 1-2 csak fém (a minta felső és alsó fele), 3-tól fém kimaszkolva (ahol a mélybe is látni)"""
    v = vilag4
    k, e, moz = v.palya()
    f, v.fem_kep = v.fem_kep, lambda p: np.full((32, 32), T)
    nap, ej, _ = v.palya()
    v.fem_kep = f
    fem = (nap == T) & (k != T)
    cs = np.repeat(np.repeat(moz >= 16, 8, 0), 8, 1)
    nap[cs] = ej[cs] = T
    sav, maszk = np.zeros(SOR // 2, np.uint8), []
    for i in range(SOR // 2):
        s = slice(i * 16, i * 16 + 16)
        if i < (SOR - zaro.T0) // 2:            # a pálya végén minden a rajzban marad
            nap[s], ej[s] = k[s], e[s]
        elif fem[s].any():
            sav[i] = 1 + i % 2
            if (k[s] == T).any():
                m = (i % 2, fem[s].tobytes())
                if m not in maszk:
                    maszk.append(m)
                sav[i] = 3 + maszk.index(m)
    mintak = sorted(set(v.PRESEK.values()), key=lambda q: (q[0] + q[11] != "##", q))
    sz = 3 + len(maszk)
    for t in v.SZALAGOK:
        sav[(SOR - t - 2) // 2] = sz
    for t, q in v.PRESEK.items():
        sav[(SOR - t - 2) // 2] = sz + 1 + mintak.index(q)
    assert (sav[cs.reshape(-1, 16 * W).any(1)] >= sz).all()
    l = [(SOR - t - 2) // 2 for t, q in v.PRESEK.items() if q[0] + q[11] == "##"]
    assert all((a - b) % 2 for a in l for b in l if 0 < a - b < 16)          # két lámpasor jut a képre, párosan és páratlanul
    terkep = np.zeros((SOR // 2, 3), np.uint8)
    for t, q in v.PRESEK.items():
        for i, c in enumerate(q):
            terkep[(SOR - t - 2) // 2, i // 4] |= ".AB".find(c) * (c in "AB") << (6 - 2 * (i % 4))
    lyuk = (k == T).any(1).reshape(SOR, 8).any(1)
    m = np.array([np.frombuffer(b, bool).reshape(16, W) for _, b in maszk])
    return lyuk, nap, ej, None, terkep, None, {"sav": sav, "maszk": m, "fele": np.array([a for a, _ in maszk]), "mintak": np.array(mintak)}


SAVOK, SAV_H = 0x6C0000, 96 * 16                # a 4. és az 5. pálya mozgó sávjai a kártyán, 192 x 16-osak
VILLAM = 0x2FA000                               # az 5. főellenség villámoszlopa: három rajz 2000h-nként, mind fölött 240 üres sor
KALAPACS = 400                                  # a kalapács rajza: 160 sor szár, 40 sor fej, 200 üres


def savok(d):
    """-> (a sávok egymás után, az első rajz sorszáma a sáv fajtája szerint, a lámpák első rajza)"""
    v = vilag4
    hosszu = lambda q: np.tile(q, (1, W // q.shape[1]))[:16]    # noqa: E731
    fem = [np.tile(v.fem_kep(p), (1, W // 32)) for p in range(8)]
    k, elso = [], [0]
    for fele, m in [(0, None), (1, None)] + list(zip(d["fele"], d["maszk"])):       # 8 fázis
        elso.append(len(k))
        for p in range(8):
            f = fem[p][fele * 16:fele * 16 + 16]
            k.append(f if m is None else np.where(m, f, T))
    elso.append(len(k))
    sotet = np.array([0, 1, 2, 1, 4, 1, 4, 3])
    sz = [hosszu(np.roll(v.szalag_kep(0), p, 1)) for p in range(16)]                # 16 éjszakai, 16 nappali
    k += [sotet[np.minimum(q, 7)] for q in sz] + sz
    allas = [(0, 0)] + [(a, 0) for a in (1, 2, 3, 4, 5, 7)] + [(0, a) for a in (1, 2, 3, 4, 5, 7)]
    for q in d["mintak"]:                                                           # 13 éjszakai, 13 nappali
        elso.append(len(k))
        for e in (True, False):
            for a, b in allas:
                k.append(np.hstack([v.pres_kep(a if c == "A" else b, e) if c in "AB" else np.full((16, 16), T) for c in str(q)]))
    lampa = len(k)
    for e in (True, False):
        for p in range(8):
            r = np.full((16, W), T)
            r[:, :16] = r[:, -16:] = v.lampa_kep(p, e)
            k.append(r)
    return b"".join(kartya(q) for q in k), elso, lampa


def mag():
    """az 5. pálya: a plazma, az erek, a jelek és a villámkapuk helye átlátszó, mögöttük mozgó sávok vannak 16 képsoronként.
    cella: a sávok 2 x 24 cellája: a mozgó csempe száma, -1: a táj takarja, -2: a mélybe látni"""
    v = vilag5
    lyuk, k, e, _, _, _, moz = v.minden()
    f, v.plazma_kep = v.plazma_kep, lambda p, n=32: np.full((n, n), T)
    nap, ej, _ = v.palya()
    v.plazma_kep = f
    plazma = (nap == T) & (k != T)
    Y, X = np.mgrid[:SOR, :W // 8]
    van = lambda m: m.reshape(SOR, 8, W // 8, 8).any((1, 3))    # noqa: E731
    cella = np.where(van(plazma), Y % 4 * 4 + X % 4, np.where(moz >= v.ER, moz, np.where(van(k == T), -2, -1)))
    veg = SOR - zaro.T0                         # a pálya végén minden a rajzban marad
    cella[:veg] = -1
    assert not (van(plazma) & van(k == T))[veg:].any()
    cs = np.repeat(np.repeat(cella >= v.ER, 8, 0), 8, 1) | plazma
    cs[:veg * 8] = False
    nap, ej = np.where(cs, T, k).astype(np.uint8), np.where(cs, T, e).astype(np.uint8)
    terkep = np.zeros((SOR // 2, 3), np.uint8)
    for t, q in v.KAPUK.items():
        for i, c in enumerate(q):
            terkep[(SOR - t - 2) // 2, i // 4] |= ".AB".find(c) * (c in "AB") << (6 - 2 * (i % 4))
    sav, fajta = np.zeros(SOR // 2, np.uint8), [[], []]     # a tájjal takart cellák mindegyek: ami összefér, közös rajzot kap
    for i, c in enumerate(cella.reshape(-1, 2, W // 8)):
        if (c < 0).all():
            continue
        kapu = int(((c >= v.KAPU) & (c < v.JEL)).any())
        assert not kapu or (c[c >= 0] >= v.KAPU).all() and (c < v.JEL).all()
        for j, q in enumerate(fajta[kapu]):
            if ((c == q) | (c == -1) | (q == -1)).all():
                q[:] = np.where(c == -1, q, c)
                break
        else:
            j = len(fajta[kapu])
            fajta[kapu].append(c.copy())
        sav[i] = 1 + j + 100 * kapu
    sav[sav > 100] -= 100 - len(fajta[0])
    return lyuk, nap, ej, None, terkep, None, {"sav": sav, "maszk": np.array(fajta[0] + fajta[1]), "kapuk": len(fajta[1])}


def magsavok(d):
    """-> (a sávok egymás után, az első rajz sorszáma a sáv fajtája szerint)"""
    v = vilag5
    k, elso, n = [], [0], len(d["maszk"]) - int(d["kapuk"])

    def csempek(p, e, a=0, b=0):
        q = [v.plazma_kep(p)] + [x if not e else np.where((x == 14) | (x == 6), v.EJ[x], x) for x in (v.er_kep(p), v.kapu_kep(a), v.kapu_kep(b), v.jel_kep(p))]
        return [x[y:y + 8, z:z + 8] for x in q for y in range(0, len(x), 8) for z in range(0, len(x), 8)] + [np.full((8, 8), T)] * 2
    allas = [(0, 0)] + [(a, 0) for a in range(1, 8)] + [(0, a) for a in range(1, 8)]
    fazis = [csempek(p, e) for e in (True, False) for p in range(8)]                 # 8 éjszakai, 8 nappali
    kapu = [csempek(0, e, a, b) for e in (True, False) for a, b in allas]           # 15 éjszakai, 15 nappali
    for i, c in enumerate(d["maszk"]):
        elso.append(len(k))
        k += [np.vstack([np.hstack([q[x] for x in s]) for s in c]) for q in (kapu if i >= n else fazis)]
    return b"".join(kartya(q) for q in k), elso


def villamok():
    """a villámoszlop: az előjel és a kisülés két képe; soronként váltakozva két szelet"""
    ures = np.full((240, 32), T)
    return b"".join(kartya(np.vstack([ures, np.tile(foellen5.villam(f), (15, 1))]).astype(np.uint8)).ljust(0x2000, b"\x88") for f in range(3))


def kalapacsok():
    """a 4. főellenség 260000h-tól: a kalapács négy állapota, 64 KB-tal följebb világosban; 280000h: a gerenda a három lendkerék 27 állásával,
    2A0000h: világosban"""
    f = foellen4
    szar, v = np.tile(f.szar(), (20, 1)), foellen.VILAGOS
    kal = [np.vstack([szar, f.fej(a), np.full((200, 48), T)]).astype(np.uint8) for a in range(4)]
    ger = [f.gerenda(i) for i in range(3)]
    gk = []
    for i in range(27):
        g = ger[0].copy()
        for j in range(3):
            x = j * 64 + 16
            g[:32, x:x + 32] = ger[i // 3 ** j % 3][:32, x:x + 32]
        gk.append(g.astype(np.uint8))
    bank = lambda r, h: b"".join(map(kartya, r)).ljust(h, b"\x88")     # noqa: E731
    return bank(kal, 0x10000) + bank([v[q] for q in kal], 0x10000) + bank(gk, 0x20000) + bank([v[q] for q in gk], 0)


def taj(n):
    """-> a táj nappal és éjjel, felhők nélkül; átlátszó sorok; kristálytömbök. Lassú: eltárolva"""
    v = PALYAK[n - 1][0]
    kulcs = hashlib.sha256(b"".join(open(os.path.join(PROBA, x), "rb").read() for x in v.FORRAS) + {3: b"2", 4: b"1", 5: b"1"}.get(n, b"")).hexdigest()
    nev = os.path.join(B, "taj%d-%s.npz" % (n, kulcs[:12]))
    if not os.path.exists(nev):
        f, v.FELHOK = v.FELHOK, []
        lyuk, nap, ej, _, tomb, _, *egyeb = {3: tenger, 4: ontode, 5: mag}.get(n, v.minden)()
        v.FELHOK = f
        np.savez_compressed(nev, nap=nap, ej=ej, lyuk=lyuk, tomb=tomb, **(egyeb[0] if egyeb and n >= 4 else {}))
    d = np.load(nev)
    return [d[q] for q in ("nap", "ej", "lyuk", "tomb")] + [d]


def lezar(n, nap, ej):
    """a pálya vége: letört perem, fölötte már nincs táj; helyben"""
    t0, sv = zaro.T0, zaro.SOROK
    for q in (nap, ej):
        r = q[::-1].copy()                      # alulról fölfelé
        for honnan, hova, x0, x1 in zaro.MASOL.get(n, ()):
            r[hova * 8:hova * 8 + 8, x0 * 8:x1 * 8] = r[honnan * 8:honnan * 8 + 8, x0 * 8:x1 * 8].copy()
        r[(t0 + sv) * 8:] = T
        q[:] = r[::-1]
    a, b = (q[::-1][t0 * 8:(t0 + sv) * 8].copy() for q in (nap, ej))
    zaro.perem(n, a, b)
    for q, k in ((nap, a), (ej, b)):
        q[::-1][t0 * 8:(t0 + sv) * 8] = k


def levag(rajzok):
    """64 rajz, 256 bájtonként; 13 változatban, a jobb szélükről 0-12 képpont levágva (a műszerfal előtt ne látszódjon)"""
    k = []
    for n in range(13):
        for r in rajzok:
            r = np.asarray(r, np.uint8).copy()
            if n:
                r[:, 24 - n:] = T
            k.append(kartya(r).ljust(256, b"\x88"))
    return b"".join(k)


def gepek(f):
    """a főellenség: 32 rajz 3000h-nként (fény, a mag 4 képe, bal, jobb ágyú), mindegyik alatt ugyanannyi üres sor"""
    k = b""
    for i in range(32):
        g = np.asarray(f.gep(i >> 2 & 3, i >> 1 & 1, i & 1))
        k += kartya(foellen.VILAGOS[g] if i & 16 else g).ljust(0x3000, b"\x88")
    return k


def furok():
    """a 2. pálya fúrójának három rajza, kétszer (sötét, világos), alattuk ugyanannyi üres sor"""
    x, y, w, h = (8 * q for q in foellen2.FURO_R)
    k = [np.asarray(foellen2.gep(0, 1, 1, f))[y:y + h, x:x + w] for f in range(3)]
    return b"".join(kartya(q).ljust(0x900, b"\x88") for q in k + [foellen.VILAGOS[q] for q in k])


def nevsor(n):
    """a következő pálya neve: 4 + 6 sprite"""
    if not NEVEK[n - 1]:
        return b"\x88" * 2560
    k = felirat("LEVEL %d" % (n + 1), 2, 8, (15, 14, 6), 96) + felirat(NEVEK[n - 1], 1, 8, (15, 11, 3), 144)
    return b"".join(kartya(q).ljust(256, b"\x88") for q in k)


def nevkep(n):
    """ugyanez egy képben, ahogy a villám mögött látszik: 288 x 47"""
    o = np.full((47, 144), T, np.uint8)
    if NEVEK[n - 1]:
        o[:21, 24:120] = np.hstack(felirat("LEVEL %d" % (n + 1), 2, 8, (15, 14, 6), 96))
        o[26:] = np.hstack(felirat(NEVEK[n - 1], 1, 8, (15, 11, 3), 144))
    return np.repeat(o, 2, 1)


def rajzok(n):
    """a kártya memóriájába kerülő részek; (a nevek helye páratlan és páros pályán más: a váltás alatt még az előző látszik)"""
    v, f, *_, fe, fj = PALYAK[n - 1]
    nap, ej, lyuk, tomb, d = taj(n)
    lezar(n, nap, ej)
    spr = v.spriteok()
    fh, be, _ = vilag.felho()
    felho = [np.where(be, k[fh], T).astype(np.uint8) for k in (fj, fe)]
    reszek = [(0x000000, kartya(ej)), (0x100000, kartya(nap)), (0x200000, levag(spr)),
              (0x240000, b"".join(kartya(q).ljust(4096, b"\x88") for q in felho)), (0x260000, kalapacsok() if n == 4 else gepek(f))]
    k = f.keszlet() if n in (1, 2, 4) else fogep.keszlet(f.gep, f.MAG_R, f.KAROK, (6, 4, 4, 8) if n == 5 else f.HIT_MAG, str(n))
    if n == 5:
        spr[14:16] = spr[16:18]                 # mint a TVC-n: a tüske helyén itt őrszemek keringenek
    foellen.lapok(spr, k[0])                    # a helyükön cseréli le a főellenségnél használt rajzokat
    reszek += [(0x2C0000, levag(spr)), (0x2F8A00 if n & 1 else 0x2F9400, nevsor(n))]
    if n == 2:
        reszek.append((0x2FA000, furok()))
    if n == 3:
        reszek.append((0x700000, vizreteg()))
    if n == 4:
        reszek.append((SAVOK, savok(d)[0]))
    if n == 5:
        reszek += [(VILLAM, villamok()), (SAVOK, magsavok(d)[0])]
    reszek.append((HATTER, b"".join(kartya(k) for k in finom(n))))
    reszek.append((NYILAS, b"".join(kartya(k) for k in villam.kepek(finom(n)[v.HATTEREK[-1]], nevkep(n)))))
    return reszek, lyuk, tomb


def finom(n):
    """a három háttér 384 szélesen, eltárolva"""
    v = PALYAK[n - 1][0]
    kulcs = hashlib.sha256(b"".join(open(q, "rb").read() for q in [os.path.join(HERE, "hatter.py")] + [os.path.join(PROBA, x) for x in v.FORRAS])).hexdigest()
    nev = os.path.join(B, "hatter%d-%s.npy" % (n, kulcs[:12]))
    if not os.path.exists(nev):
        np.save(nev, np.stack([hatter.hatter(v, i) for i in range(3)]))
    return np.load(nev)


def tar(n):
    """a befejezésé (6.) a 3. pálya rétegei után fér el, a menüé (7.) utána"""
    return TAR + (n - 1) * TAR_H if n < 6 else {6: 0x790000, 7: 0x7E8000}[n]


def tomorit(n, reszek):
    """-> (a tömörített adatok, a kibontás parancsai: 6 bájt darabonként)"""
    zx1 = os.path.join(B, "zx1")
    tomor, bont = b"", b""
    for cim, d in reszek:
        nev = os.path.join(B, "p%d_%06x" % (n, cim))
        if not (os.path.exists(nev + ".zx1") and open(nev, "rb").read() == d and os.path.getmtime(nev + ".zx1") > os.path.getmtime(os.path.join(HERE, "zx1.c"))):
            with open(nev, "wb") as q:
                q.write(d)
            subprocess.check_call([zx1, nev, nev + ".zx1", str(DARAB if cim < TAR else len(d))])
        t, p, c = open(nev + ".zx1", "rb").read(), 0, cim
        while p < len(t):
            h, = struct.unpack_from("<I", t, p)
            bont += (tar(n) + len(tomor)).to_bytes(3, "little") + c.to_bytes(3, "little")
            tomor += t[p + 4:p + 4 + h]
            p, c = p + 4 + h, c + DARAB
    assert len(bont) <= 16 * 6 and len(tomor) <= (TAR_H - 0x10000 if n < 6 else {6: 0x58000, 7: 0x18000}[n]), (len(bont) // 6, len(tomor))
    return tomor, bont


def hatterek(n):
    """a NICK képe: csak a műszerfal, a játéktér helyén fekete"""
    m = hud.panelra(vilag.muszer())
    return nick(np.hstack([np.zeros((240, 96), np.uint8), m]))


def fajl(n, ovl, hatter, tomor, bont):
    """NIGHTn.DAT: a cserélhető rész, a hátterek, a kibontás parancsai, a feltöltendő adatok 8 KB-onként"""
    d = ovl + hatter + (bytes([len(bont) // 6]) + bont).ljust(128, b"\0")
    for i in range(0, len(tomor), 8192):
        t = tomor[i:i + 8192]
        d += b"\x80" + (tar(n) + i).to_bytes(3, "little") + struct.pack("<H", len(t)) + t
    return d + bytes(6)


def szikrak(n):
    """a csillanások kezdőhelye és a két színe"""
    a, b, lep = {3: (9, 11, 3), 4: (12, 14, 254), 5: (13, 15, 3)}[n]
    return "SZK_LEP     equ %d\nSZK_SZ1     equ %d\nSZK_SZ2     equ %d\n" % (lep, EP[a] * 16 + 8, EP[b] * 16 + 8) + "szk_v:\n" + "".join(db(bytes((x, y))) for x, y in ((3, 20), (40, 62), (21, 100), (9, 142), (33, 180), (44, 218)))


def sav_tabla(n):
    d = taj(n)[4]
    if n == 5:
        return ("SV_KAPU     equ %d\nVILLAM_LAP  equ %d\nVILLAM_KOZ  equ %d\n" % (1 + len(d["maszk"]) - int(d["kapuk"]), VILLAM >> 16, VILLAM >> 8 & 255)
                + "sav_c:\n" + "".join("            dw %d\n" % ((SAVOK >> 8) + q * (SAV_H >> 8) & 0xFFFF) for q in magsavok(d)[1])
                + "sav_t:\n" + db(d["sav"].tobytes()))
    _, elso, lampa = savok(d)
    lapon = [(SAVOK >> 8) + q * (SAV_H >> 8) & 0xFFFF for q in elso]
    return ("SAV_LAP     equ %d\nSV_SZALAG   equ %d\nSV_LAMPA    equ %d\nLAMPA_C     equ %d\n" % (
        SAVOK >> 16, 3 + len(d["fele"]), 4 + len(d["fele"]) + sum(q[0] + q[-1] == "##" for q in map(str, d["mintak"])), (SAVOK >> 8) + lampa * 6 & 0xFFFF)
        + "sav_c:\n" + "".join("            dw %d\n" % q for q in lapon) + "sav_t:\n" + db(d["sav"].tobytes()))


def adat(n, lyuk, tomb):
    """a pálya cserélhető részének táblái"""
    v, _, hull, zene, fonok, *_ = PALYAK[n - 1]
    t = np.nonzero(lyuk[::-1])[0]
    veg = [a for a, b in zip(t, t[1:]) if b - a > 37]
    assert len(veg) + 1 == len(v.HATTEREK)
    valt = {}
    for a, b, h in zip(veg, [b for a, b in zip(t, t[1:]) if b - a > 37], v.HATTEREK[1:]):
        valt[int(a) + 33], valt[int(b) - 3] = 3, h          # közte egy lyuk sincs a képen: a kártyának nem kell hátteret rajzolnia
    assert v.HATTEREK[0] == 0 and len(valt) == 2 * len(veg)
    hull = hull()
    felhok = sorted(((SOR - t, x) for x, t in v.FELHOK if t < zaro.T0), key=lambda q: -q[0])
    return ("hullamok:\n" + "".join("            db %d, %d, %d\n" % (k, x, (hull[i + 1][0] if i + 1 < len(hull) else 255)) for i, (d, k, x) in enumerate(hull))
            + "h_valt:\n" + "".join("            dw %d\n            db %d\n" % (SOR - t, h) for t, h in sorted(valt.items())) + "            dw 0FFFFh\n"
            + "felhok:\n" + "".join("            dw %d\n            db %d\n" % q for q in felhok) + "            dw 0\n"
            + ("kr_terkep:\n" + db(np.asarray(tomb, np.uint8).tobytes()) if n in (2, 4, 5) else "") + (sav_tabla(n) if n >= 4 else "")
            + (szikrak(n) if n >= 3 else "")
            + zene().asm("zene") + "\n" + fonok().asm("fonok") + "\n")


def gep_tablak(n):
    """a főellenség állandói és a találati térképe (a csempék nélkül)"""
    s = EROK[n - 1]()[1]
    sor = s.split("\n")
    i = next((i for i, q in enumerate(sor) if q.startswith("fo_hit:")), len(sor))
    sor = sor[:next((j for j, q in enumerate(sor) if q.startswith("sz_villam:")), len(sor))]
    return "\n".join([q for q in sor if " equ " in q] + sor[i:]) + "\n"


def keszit(n):
    r, lyuk, tomb = rajzok(n)
    tomor, bont = tomorit(n, r)
    return hatterek(n), tomor, bont, adat(n, lyuk, tomb) + gep_tablak(n)
