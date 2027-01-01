"""A befejezés (NIGHT6.DAT): a ../proba/vegso.py képei a 2dfx-re. Ami a TVC-n csempe vagy képlap volt, itt egy-egy nagy sprite"""
import hashlib
import os

import numpy as np

import betu
import hajout
import vegso
from domborzat import T
from palyak import B, EP, dal, db, kartya

KEP_H, FEL = 0x7800, 0x3C00                     # egy teljes kép (256 x 240) két 128 széles félben
AKNA, SPR, FELIRAT, SZOVEG, UT, HATTER = 0x069000, 0x200000, 0x204000, 0x080000, 0x6C0000, 0x240000
UT_DB, UT_H = 60, 0x3200                        # a hold útja: képkockánként egy 160 x 160-as rajz
SZ_LEP, SZ_FEL = 0x40000, 0x20000               # a szövegek fokozatonként, a jobb felük
CSERE = [("A game for the Videoton TVC\nand the TVC256K++ card", "A game for the\nENTERPRISE 128\nand the 2DFX card"),
         ("*Zoltán Vass\nfor creating\nthe TVC256K++ card", "*Károly Vaczkó\nfor creating\nthe 2DFX card"),
         ("turns on a TVC", "turns on an ENTERPRISE")]
FOKOZATOK = (("konnyu", "stab"), ("tort", "stab"), ("tort", "nehez", "stab"))


def sorok():
    """fokozatonként a szöveg sorai; a stáblista kezdete"""
    sz = dict(vegso.SZOVEG)
    for a, b in CSERE:
        assert sz["stab"].count(a) == 1, a
        sz["stab"] = sz["stab"].replace(a, b)
    ki = []
    for f in FOKOZATOK:
        l = [betu.kod(sz[n].upper()).split("\n") for n in f]
        ki.append((sum(l, []), sum(map(len, l[:-1]))))
    return ki


def nagybetus(s, szin):
    """egy 256 széles sor, középen"""
    k = np.full((16, 256), T, np.uint8)
    x = (32 - len(s)) // 2
    for i, c in enumerate(s):
        if c != " ":
            k[:, (x + i) * 8:(x + i) * 8 + 8] = betu.jel(c, szin)
    return k


def felek(k):
    return kartya(k[:, :128]), kartya(k[:, 128:])


def szovegek():
    ki = b""
    for l, _ in sorok():
        k = [np.full((240, 256), T, np.uint8)]
        for s in l:
            ar, s = s.startswith("*"), s.lstrip("*")
            assert len(s) <= 32 and all(c in betu.BETU or c in betu.EKEZET or c in "# " for c in s), s
            k.append(nagybetus("" if s.startswith("#") else s, "arany" if ar else "feher"))
        a, b = felek(np.vstack(k))
        assert len(a) <= SZ_FEL
        ki += a.ljust(SZ_FEL, b"\x88") + b.ljust(SZ_FEL, b"\x88")
    return ki


def utja():
    """a csendes hold a kigyúlt lámpákkal a jobb felső sarokba úszik, és a negyedére megy össze -> [(x * 2, y, kép)]"""
    ki, L = [], vegso.fenyek()
    for i in range(1, UT_DB + 1):
        u = i / UT_DB
        m = .25 ** (.6 * u * u * (3 - 2 * u) + .4 * u)
        q = (1 - m) / .75
        k = vegso.hold(m, csend=True)[0].astype(np.uint8)[36:196, 48:208]
        w = 2 if m > .7 else 1
        for j, (x, y, b) in enumerate(L):
            if j * 17 % len(L) < 8 + (len(L) - 8) * (m - .25) / .75:
                X, Y = int(80 + (2 * x + 1 - 128) * m), int(80 + (y + 1 - 116) * m)
                k[Y:Y + w, X:X + w] = b & 15
        ki.append((round(2 * (128 + 84 * q)) - 160, round(116 - 72 * q) - 80, k))
    return ki


def kepek():
    """lassú: eltárolva"""
    kulcs = hashlib.sha256(b"".join(open(q, "rb").read() for q in (vegso.__file__, __file__))).hexdigest()
    nev = os.path.join(B, "veg-%s.npz" % kulcs[:12])
    if not os.path.exists(nev):
        ut = utja()
        np.savez_compressed(nev, kepek=np.array(vegso.kepek(), np.uint8), akna=vegso.akna(), ut=np.array([q[2] for q in ut]),
                            hely=np.array([q[:2] for q in ut]))
    return np.load(nev)


def rajzok():
    d = kepek()
    k = b"".join(sum(map(felek, d["kepek"]), ()))
    assert len(k) == 14 * KEP_H
    a = felek(np.vstack([d["akna"]] * 3)[:368])
    vil = felek(np.vstack([nagybetus(s, "feher") for s in ("THE STORM IS OVER.", "THE MOON IS NO LONGER SILENT.")]))
    return [(0, k.ljust(AKNA, b"\x88") + b"".join(a)), (SZOVEG, szovegek()),
            (SPR, b"".join(kartya(q).ljust(256, b"\x88") for q in vegso.spriteok()).ljust(FELIRAT - SPR, b"\x88") + b"".join(vil)),
            (HATTER, b"".join(b"".join(felek(q)) for h in (csillagok(), csikok()) for q in h)),
            (UT, b"".join(kartya(q).ljust(UT_H, b"\x88") for q in d["ut"]))]


def csikok():
    """az akna mélye: minden oszlop egyforma szakaszokra oszlik (vegso.asm: csik_rajz); három állás: világít, alatta sötét, csóva"""
    k = np.full((3, 240, 256), T, np.uint8)
    for x, p, h, e in ((16, 1, 40, 10), (18, 0, 20, 2), (20, 3, 56, 53), (23, 3, 28, 12), (25, 3, 16, 7), (27, 3, 48, 6), (29, 0, 24, 14), (32, 3, 36, 16),
                       (34, 3, 18, 18), (36, 0, 52, 4), (38, 3, 32, 15), (40, 3, 22, 19), (43, 0, 44, 4), (45, 2, 26, 2), (47, 2, 60, 19)):
        sz = np.where(np.arange(240) < e, 0, (1 + (np.arange(240) - e) // h) % 3)
        for f in range(3):
            k[f, :, x * 4 + p] = np.array([15, T, 1], np.uint8)[(sz + f) % 3]
    return k


def csillagok():
    """három csillagcsoport, 16 állásban pislákol, mint a TVC-n"""
    r = np.random.default_rng(7)
    l = [(r.integers(240), r.integers(256), i % 3) for i in range(142)]
    feny = (7, 7, 15, 15, 7, 7, 1, 1, 1, 7, 7, 11, 15, 7, 1, 1, 7, 7, 15, 15, 7, 7, 1, 1, 1, 7)
    k = np.full((16, 240, 256), T, np.uint8)
    for f in range(16):
        for y, x, g in l:
            k[f, y, x] = feny[f + 5 * g]
    return k


def hatterek():
    """a NICK képe: egy fekete, egy fehér, egy kék képsor (mindig az egyik ismétlődik)"""
    from palyak import nick
    return b"".join(nick(np.full((1, 128), c)) for c in (0, 15, 11)).ljust(15360, b"\0")


def adat():
    d = kepek()
    s = "CSILL_C     equ %d\nCSIK_C      equ %d\n" % (HATTER >> 8, (HATTER >> 8) + 16 * 0x78)
    s += "AKNA_C      equ %d\nAKNA_FEL    equ %d\nUT_DB       equ %d\n" % (AKNA >> 8, 368 * 64 >> 8, UT_DB)
    n = len(sorok()[0][0]) - sorok()[0][1]
    h = next(i for i, q in enumerate(sorok()[0][0][sorok()[0][1]:]) if "THE END" in q) - hajout.FOLOTTE
    s += "VH_IDO      equ %d\n" % ((n - h) * 32) + "".join(q + "\n" for q in hajout.asm().split("\n") if q and not q.startswith(("VH_IDO", "VH_Y")))
    s += "VH_Y        equ %d\n" % (263 - (n - h) * 16)
    s += "vs_tab:\n"
    for i, (l, st) in enumerate(sorok()):       # a szöveg címe, a Wisp indulása és a vége képpontban, a pontszám helye
        p = next(j for j, q in enumerate(l) if q.startswith("#"))
        s += "            db %d\n            dw %d, %d, %d\n" % ((SZOVEG + i * SZ_LEP) >> 16, (st + h) * 16 + 1, len(l) * 16, 4 * (15 + p))
    s += "vs_ut:\n" + "".join("            db %d, %d, %d\n" % q for q in vegso.ut()) + "            db 0\n"
    L = vegso.fenyek()
    s += "FENYEK      equ %d\nvs_fenyek:\n" % len(L)
    for x, y, b in L:                           # a 13. képbe: két képpont, két sorban
        c = 13 * KEP_H + (FEL if x >= 64 else 0) + y * 64 + x % 64
        assert c >> 16 == (c + 64) >> 16 == 6
        s += "            dw %d\n            db %d\n" % (c & 0xFFFF, EP[b >> 4] | EP[b & 15] << 4)
    s += "vs_utja:\n" + "".join("            dw %d\n            db %d\n" % (188 + x, 41 + y) for x, y in d["hely"])
    s += "vs_szam:\n" + db(b"".join(kartya(betu.jel(c, "feher")) for c in "0123456789"))
    return s + dal.szokes().asm("szokes") + "\n" + dal.befejezes().asm("vege_z") + "\n"
