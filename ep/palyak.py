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
import fogep
import hud
import hullam
import vilag
import vilag2
import vilag3
import zaro
from domborzat import EJ_FELHO, T
from grafika import felirat

HERE = os.path.dirname(os.path.abspath(__file__))
PROBA = os.path.join(HERE, "..", "proba")
B = os.path.join(HERE, "build")
SOR, W = vilag.SOR, vilag.W
SIMA = np.arange(16)
dal = dave.dal
# világ, főellenség, hullámok, zene, a főellenség zenéje, név, a felhő színei nappal és éjjel
PALYAK = [(vilag, foellen, hullam.palya1, dal.dal, dal.fonok, "DEAD COLONY", SIMA, EJ_FELHO),
          (vilag2, foellen2, hullam.palya2, dal.furo, dal.fonok2, "CRYSTAL SHAFTS", vilag2.GOZ, vilag2.GOZ_EJ),
          (vilag3, foellen3, hullam.palya3, dal.tenger, dal.fonok3, "METHANE SEA", vilag3.KOD, vilag3.KOD_EJ)]
NEVEK = [p[5] for p in PALYAK][1:] + ["THE FOUNDRY"]        # a pálya végén ezek jönnek
EROK = [foellen.adatok, foellen2.adatok, foellen3.adatok]
TAR, TAR_H = 0x300000, 0xC0000                  # a tömörített adatok a kártyán: pályánként külön helyen, ott is maradnak
DARAB = 96 * SOR * 2                            # kicsomagolva ennyi egy darab: legfeljebb 16 kicsomagolás várhat a sorban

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


def taj(n):
    """-> a táj nappal és éjjel, felhők nélkül; átlátszó sorok; kristálytömbök. Lassú: eltárolva"""
    v = PALYAK[n - 1][0]
    kulcs = hashlib.sha256(b"".join(open(os.path.join(PROBA, x), "rb").read() for x in v.FORRAS) + (b"2" if n == 3 else b"")).hexdigest()
    nev = os.path.join(B, "taj%d-%s.npz" % (n, kulcs[:12]))
    if not os.path.exists(nev):
        f, v.FELHOK = v.FELHOK, []
        lyuk, nap, ej, _, tomb, _ = tenger() if n == 3 else v.minden()
        v.FELHOK = f
        np.savez_compressed(nev, nap=nap, ej=ej, lyuk=lyuk, tomb=tomb)
    d = np.load(nev)
    return [d[q] for q in ("nap", "ej", "lyuk", "tomb")]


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
    k = felirat("LEVEL %d" % (n + 1), 2, 8, (15, 14, 6), 96) + felirat(NEVEK[n - 1], 1, 8, (15, 11, 3), 144)
    return b"".join(kartya(q).ljust(256, b"\x88") for q in k)


def rajzok(n):
    """a kártya memóriájába kerülő részek; (a nevek helye páratlan és páros pályán más: a váltás alatt még az előző látszik)"""
    v, f, *_, fe, fj = PALYAK[n - 1]
    nap, ej, lyuk, tomb = taj(n)
    lezar(n, nap, ej)
    spr = v.spriteok()
    fh, be, _ = vilag.felho()
    felho = [np.where(be, k[fh], T).astype(np.uint8) for k in (fj, fe)]
    reszek = [(0x000000, kartya(ej)), (0x100000, kartya(nap)), (0x200000, levag(spr)),
              (0x240000, kartya(felho[0]).ljust(4096, b"\x88") + kartya(felho[1])), (0x260000, gepek(f))]
    k = f.keszlet() if n < 3 else fogep.keszlet(f.gep, f.MAG_R, f.KAROK, f.HIT_MAG, str(n))
    foellen.lapok(spr, k[0])                    # a helyükön cseréli le a főellenségnél használt rajzokat
    reszek += [(0x2C0000, levag(spr)), (0x2F8A00 if n & 1 else 0x2F9400, nevsor(n))]
    if n == 2:
        reszek.append((0x2FA000, furok()))
    if n == 3:
        reszek.append((0x700000, vizreteg()))
    return reszek, lyuk, tomb


def tomorit(n, reszek):
    """-> (a tömörített adatok, a kibontás parancsai: 6 bájt darabonként)"""
    zx1 = os.path.join(B, "zx1")
    tomor, bont = b"", b""
    tar = TAR + (n - 1) * TAR_H
    for cim, d in reszek:
        nev = os.path.join(B, "p%d_%06x" % (n, cim))
        if not (os.path.exists(nev + ".zx1") and open(nev, "rb").read() == d and os.path.getmtime(nev + ".zx1") > os.path.getmtime(os.path.join(HERE, "zx1.c"))):
            with open(nev, "wb") as q:
                q.write(d)
            subprocess.check_call([zx1, nev, nev + ".zx1", str(DARAB if cim < TAR else len(d))])
        t, p, c = open(nev + ".zx1", "rb").read(), 0, cim
        while p < len(t):
            h, = struct.unpack_from("<I", t, p)
            bont += (tar + len(tomor)).to_bytes(3, "little") + c.to_bytes(3, "little")
            tomor += t[p + 4:p + 4 + h]
            p, c = p + 4 + h, c + DARAB
    assert len(bont) <= 16 * 6 and len(tomor) <= TAR_H, (len(bont) // 6, len(tomor))
    return tomor, bont


def hatterek(n):
    m = hud.panelra(vilag.muszer())
    return b"".join(nick(np.hstack([PALYAK[n - 1][0].hatter(i), m])) for i in range(3))


def fajl(n, ovl, hatter, tomor, bont):
    """NIGHTn.DAT: a cserélhető rész, a hátterek, a kibontás parancsai, a feltöltendő adatok 8 KB-onként"""
    d = ovl + hatter + (bytes([len(bont) // 6]) + bont).ljust(128, b"\0")
    for i in range(0, len(tomor), 8192):
        t = tomor[i:i + 8192]
        d += b"\x80" + (TAR + (n - 1) * TAR_H + i).to_bytes(3, "little") + struct.pack("<H", len(t)) + t
    return d + bytes(6)


def szikrak(n):
    """a csillanások kezdőhelye és rajza"""
    k = nick([[9, 11, 11, 9]]) + nick([[0, 3, 3, 3]])
    return "SZK_LEP     equ 3\nszk_v:\n" + "".join(db(bytes((x, y)) + k + bytes(4)) for x, y in ((3, 20), (40, 62), (21, 100), (9, 142), (33, 180), (44, 218)))


def adat(n, lyuk, tomb):
    """a pálya cserélhető részének táblái"""
    v, _, hull, zene, fonok, *_ = PALYAK[n - 1]
    t = np.nonzero(lyuk[::-1])[0]
    veg = [a for a, b in zip(t, t[1:]) if b - a > 37]
    assert len(veg) + 1 == len(v.HATTEREK)
    valt = {int(a) + 31: h for a, h in zip(veg, v.HATTEREK[1:])}
    assert v.HATTEREK[0] == 0
    hull = hull()
    felhok = sorted(((SOR - t, x) for x, t in v.FELHOK if t < zaro.T0), key=lambda q: -q[0])
    return ("hullamok:\n" + "".join("            db %d, %d, %d\n" % (k, x, (hull[i + 1][0] if i + 1 < len(hull) else 255)) for i, (d, k, x) in enumerate(hull))
            + "h_valt:\n" + "".join("            dw %d\n            db %d\n" % (SOR - t, h) for t, h in sorted(valt.items())) + "            dw 0FFFFh\n"
            + "felhok:\n" + "".join("            dw %d\n            db %d\n" % q for q in felhok) + "            dw 0\n"
            + ("kr_terkep:\n" + db(np.asarray(tomb, np.uint8).tobytes()) if n == 2 else "")
            + (szikrak(n) if n >= 3 else "")
            + zene().asm("zene") + "\n" + fonok().asm("fonok") + "\n")


def gep_tablak(n):
    """a főellenség állandói és a találati térképe (a csempék nélkül)"""
    s = EROK[n - 1]()[1]
    sor = s.split("\n")
    i = next(i for i, q in enumerate(sor) if q.startswith("fo_hit:"))
    return "\n".join([q for q in sor if " equ " in q] + sor[i:]) + "\n"


def keszit(n):
    r, lyuk, tomb = rajzok(n)
    tomor, bont = tomorit(n, r)
    return hatterek(n), tomor, bont, adat(n, lyuk, tomb) + gep_tablak(n)
