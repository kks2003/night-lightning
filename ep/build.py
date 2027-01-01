#!/usr/bin/env python3
"""Night Lightning, Enterprise 128 + 2DFX: futtatható próba az első pályával -> ../ep/build/NIGHTEP.COM, NIGHTEP.DAT

A játék menete ugyanaz a forrás, mint a TVC-n: a ../proba/proba.asm szakaszai kerülnek át (jatek.inc), a gépfüggő rész
az ep.asm-ban van. A grafika a TVC képeiből készül, de a táj itt egyben van, csempék és összevonás nélkül."""
import os
import re
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROBA = os.path.join(HERE, "..", "proba")
sys.path.insert(0, PROBA)
import dave                                     # noqa: E402
import csempe                                   # noqa: E402
import grafika                                  # noqa: E402
import hud                                      # noqa: E402
import hullam                                   # noqa: E402
import vilag                                    # noqa: E402
from domborzat import EJ, EJ_FELHO, T           # noqa: E402

B = os.path.join(HERE, "build")
os.makedirs(B, exist_ok=True)
SOR, W = vilag.SOR, vilag.W

# IRGB szín -> Enterprise színindex: 1-7 a világosak, 8-15 a sötétek (FIXBIAS = 0); 0 fekete, 8 átlátszó
EP = np.array([0] + [8 + (c >> 2 & 1 | c & 2 | (c & 1) << 2) for c in range(1, 8)] + [8] + [c >> 2 & 1 | c & 2 | (c & 1) << 2 for c in range(1, 8)], np.uint8)


def kartya(k):
    """IRGB kép -> a 2dfx képpontjai: az alsó fél bájt a bal"""
    k = EP[k]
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


# ---- a táj, a felhők, a hátterek --------------------------------------------------------------------------------------
def taj():
    nev = os.path.join(B, "palya.npy")
    kell = max(os.path.getmtime(os.path.join(PROBA, q)) for q in vilag.FORRAS)
    if not os.path.exists(nev) or os.path.getmtime(nev) < kell:
        np.save(nev, vilag.palya())
    return np.load(nev)


fold = taj()
cella = vilag.felhokkel(fold)[2]
f, be, _ = vilag.felho()
felho = [np.where(be, k[f], T).astype(np.uint8) for k in (EJ_FELHO, np.arange(16))]
muszer = hud.panelra(vilag.muszer())
hatterek = [nick(np.hstack([vilag.hatter(i), muszer])) for i in range(3)]

lyuk = np.nonzero((fold == T).reshape(SOR, 8, 24, 8).all((1, 3)).any(1)[::-1])[0]
veg = [a for a, b in zip(lyuk, lyuk[1:]) if b - a > 37]
assert len(veg) + 1 == len(vilag.HATTEREK)
valt = {int(a) + csempe.ABLAK + 1: h for a, h in zip(veg, vilag.HATTEREK[1:])}

# ---- sprite-ok: 64 rajz, 256 bájtonként; 13 változatban, a jobb szélükről 0-12 képpont levágva (a műszerfal előtt ne látszódjon)
rajzok = vilag.spriteok()


def levag(n):
    k = []
    for r in rajzok:
        r = np.asarray(r, np.uint8).copy()
        if n:
            r[:, 24 - n:] = T
        k.append(kartya(r).ljust(256, b"\x88"))
    return b"".join(k)


reszek = [(0x000000, kartya(EJ[fold])), (0x100000, kartya(fold)), (0x200000, b"".join(levag(n) for n in range(13))),
          (0x240000, kartya(felho[0]).ljust(4096, b"\x88") + kartya(felho[1]))]
DARAB = 96 * vilag.SOR * 2                       # kicsomagolva ennyi egy darab: összesen legfeljebb 16 kicsomagolás várhat a sorban
zx1 = os.path.join(B, "zx1")
subprocess.check_call(["gcc", "-O2", "-o", zx1, os.path.join(HERE, "zx1.c"), "-lpthread"])
tomor, bont = b"", b""
TAR = 0x300000                                  # a tömörített adatok helye a kártyán
for cim, d in reszek:
    nev = os.path.join(B, "resz%06x" % cim)
    if not (os.path.exists(nev + ".zx1") and open(nev, "rb").read() == d and os.path.getmtime(nev + ".zx1") > max(
            os.path.getmtime(os.path.join(HERE, q)) for q in ("zx1.c", "build.py"))):
        with open(nev, "wb") as q:
            q.write(d)
        subprocess.check_call([zx1, nev, nev + ".zx1", str(DARAB)])
    t, p, c = open(nev + ".zx1", "rb").read(), 0, cim
    while p < len(t):
        n, = struct.unpack_from("<I", t, p)
        bont += b"\x83" + (TAR + len(tomor)).to_bytes(3, "little") + c.to_bytes(3, "little")
        tomor += t[p + 4:p + 4 + n]
        p, c = p + 4 + n, c + DARAB
    print("%06x: %d -> %d" % (cim, len(d), len(t)))
assert len(bont) <= 16 * 7
dat = b"".join(hatterek)
for i in range(0, len(tomor), 16384):
    d = tomor[i:i + 16384]
    dat += b"\x80" + (TAR + i).to_bytes(3, "little") + struct.pack("<H", len(d)) + d
dat += bont + bytes(6)
with open(os.path.join(B, "NIGHTEP.DAT"), "wb") as q:
    q.write(dat)

# ---- a játék menete a TVC változat forrásából --------------------------------------------------------------------------
src = open(os.path.join(PROBA, "proba.asm"), encoding="utf-8").read().split("\n")


def sor(kezd, tol=0):
    return next(i for i in range(tol, len(src)) if src[i].startswith(kezd))


def resz(a, b):
    i = sor(a)
    return "\n".join(src[i:sor(b, i + 1)]) + "\n"


def csere(s, a, b, db=1):
    assert s.count(a) == db, (s.count(a), a)
    return s.replace(a, b)


jatek = [resz("HANGERO     equ", "start:"), resz("neh_be:", "; a képkockánkénti megszakítás"), resz("hajo:", "; HL = záró zene"),
         resz("serules:", "; B = X, C = Y (sprite-koordináta) -> Z"), resz("felhoben:", "kicsuszott: dw").rsplit("\n", 2)[0] + "\n",
         resz("pont:", "TETLEN"), resz("hud_sem:", "basic_sp:")]
jatek[0] = "\n".join(q for q in jatek[0].split("\n") if not q.startswith("VEGE_IDO")) + "\nVEGE_IDO    equ 768\n"
jatek[3] = csere(jatek[3], "            inc a\n            ld (fo), a\n            ld hl, hz_riado\n            jp hg_zene\n", "")
j4 = csere(jatek[4], ".video:     ld a, 50h\n            out (2), a\n            ret", ".video:     ld a, (hud_lap)\n            out (0B2h), a\n            ret")
j4 = csere(j4, ".vissza:    ld a, 0B0h\n            out (2), a\n            ret", ".vissza:    ret")
# nagy pontnál a számok sárgák: a kék biteket a pirosra (a NICK bájtjában b5-4 -> b7-6)
j4 = csere(j4, "            and 3\n            add a, a\n            add a, a\n            or c\n            and 0FCh\n",
           "            and 30h\n            add a, a\n            add a, a\n            or c\n            and 0CFh\n")
jatek[4] = j4
jatek[5] = csere(csere(jatek[5], "sor:        db KEZDO_SOR", "sor:        dw KEZDO_SOR"), "forras:     db KEZDO_SOR", "forras:     db 0")
s = "".join(jatek)
ki("jatek.inc", s)
dave.ir(B, {"zene": dave.dal.dal(), "gyoz": dave.dal.gyozelem(), "vege": dave.dal.vege()})

# ---- a program adatai -----------------------------------------------------------------------------------------------------
csempe.tvc_bajtok = nick                        # a műszerfal rajzai is a NICK formájában
import zlib                                     # noqa: E402,F401
eredeti = hud.adatok()
cim = re.sub(r"equ (\d+)$", lambda m: "equ h_adat + %d" % (int(m[1]) - 0x8000 - 15360), "\n".join(
    q for q in eredeti[0].split("\n") if re.match(r"h_\w+ +equ", q)), flags=re.M)
tobbi = "\n".join(q for q in eredeti[0].split("\n") if not re.match(r"h_\w+ +equ", q))
szin = [round(24 * np.sin(2 * np.pi * i / 256)) & 255 for i in range(256)]
hull = hullam.palya1()
uj_valt = sorted(valt.items())
felhok = [(SOR - t, x) for x, t in vilag.FELHOK]            # (a "sor" értéke, amikor az alja belép; oszlop)
felhok.sort(key=lambda q: -q[0])
ki("adat.inc", "KEZDO_SOR   equ %d\nSOROK       equ %d\nGYOZ_IDO    equ 420\nH_RESZ      equ %d\n" % (SOR - 30, SOR, len(hatterek[0]))
   + "h_adat:\n" + db(eredeti[1]) + cim + "\n" + tobbi + "\n"
   + "hullamok:\n" + "".join("            db %d, %d, %d\n" % (k, x, (hull[i + 1][0] if i + 1 < len(hull) else 255))
                                 for i, (d, k, x) in enumerate(hull))
   + "h_valt:\n" + "".join("            dw %d\n            db %d\n" % (SOR - t, h) for t, h in uj_valt) + "            dw 0FFFFh\n"
   + "felhok:\n" + "".join("            dw %d\n            db %d\n" % q for q in felhok) + "            dw 0\n"
   + "maszk:\n" + db(np.packbits(cella, axis=1).tobytes())
   + "            align 256\nszinusz:\n" + db(szin, 16))
subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "-i" + B, "--raw=" + os.path.join(B, "ep.bin"), "--sym=" + os.path.join(B, "ep.sym"),
                       os.path.join(HERE, "ep.asm")], cwd=B)
p = open(os.path.join(B, "ep.bin"), "rb").read()
with open(os.path.join(B, "NIGHTEP.COM"), "wb") as q:
    q.write(struct.pack("<BBH12x", 0, 5, len(p)) + p)
print("program: %d bájt, adatok: %d bájt" % (len(p), len(dat)))
