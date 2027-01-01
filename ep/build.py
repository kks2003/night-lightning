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
sys.path[:0] = PROBA, os.path.join(HERE, "..", "zene")
import beszed                                   # noqa: E402
import dave                                     # noqa: E402
import betu                                     # noqa: E402
import csempe                                   # noqa: E402
import foellen                                  # noqa: E402
import grafika                                  # noqa: E402
import hud                                      # noqa: E402
import hullam                                   # noqa: E402
import vilag                                    # noqa: E402
import zaro                                     # noqa: E402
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
nap, ej = fold.copy(), EJ[fold]
cella = vilag.felhokkel(fold)[2]
# a pálya vége: letört perem, fölötte már nincs táj
T0, SV = zaro.T0, zaro.SOROK
for q in (nap, ej):
    r = q[::-1].copy()                          # alulról fölfelé
    for honnan, hova, x0, x1 in zaro.MASOL[1]:
        r[hova * 8:hova * 8 + 8, x0 * 8:x1 * 8] = r[honnan * 8:honnan * 8 + 8, x0 * 8:x1 * 8].copy()
    r[(T0 + SV) * 8:] = T
    q[:] = r[::-1]
a, b = (q[::-1][T0 * 8:(T0 + SV) * 8].copy() for q in (nap, ej))
zaro.perem(1, a, b)
for q, k in ((nap, a), (ej, b)):
    q[::-1][T0 * 8:(T0 + SV) * 8] = k
FELHOK = [q for q in vilag.FELHOK if q[1] < T0]
cella[:SOR - T0 - SV] = False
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


# a főellenség: 32 rajz 3000h-nként (fény, a mag 4 képe, bal, jobb ágyú), mindegyik alatt ugyanannyi üres sor
def gepek():
    k = b""
    for i in range(32):
        g = foellen.gep(i >> 2 & 3, i >> 1 & 1, i & 1)
        k += kartya(np.asarray(foellen.VILAGOS[g] if i & 16 else g)).ljust(0x3000, b"\x88")
    return k


reszek = [(0x000000, kartya(ej)), (0x100000, kartya(nap)), (0x200000, b"".join(levag(n) for n in range(13))),
          (0x240000, kartya(felho[0]).ljust(4096, b"\x88") + kartya(felho[1]))]
t, fo_alap, fo_mag, fo_kar, fo_hit = foellen.keszlet()
foellen.lapok(rajzok, t)                        # a helyükön cseréli le a főellenségnél használt rajzokat
reszek += [(0x260000, gepek()), (0x2C0000, b"".join(levag(n) for n in range(13)))]
ER_TAR = 0x2F8000                               # az értékelés tíz sprite-ja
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
# a bemondás: 4 bites minták, a lejátszó egy képkockában 156-ot vesz
beszedek, besz, cimek = beszed.reszek() + beszed.olvas("gameover.bin"), [b"", b""], []
for i, m in enumerate(beszedek):
    db_ = -(-len(m) // 156) + 1
    m = np.pad(m, (0, (db_ + 2) * 156 - len(m))).astype(np.uint8)
    h = i == 2
    cimek.append((("besz_sz", "puffer")[h], 0xC000 + len(besz[h]), db_))
    besz[h] += (m[::2] << 4 | m[1::2]).tobytes()
assert max(map(len, besz)) <= 16384
dat += bont + bytes(6) + b"".join(besz)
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
j4 = csere(jatek[4], ".video:     ld a, 50h\n            out (2), a\n            ret", ".video:     ld a, (hud_lap)\n            out (0B2h), a\n            ret")
j4 = csere(j4, ".vissza:    ld a, 0B0h\n            out (2), a\n            ret", ".vissza:    ret")
# nagy pontnál a számok sárgák: a kék biteket a pirosra (a NICK bájtjában b5-4 -> b7-6)
j4 = csere(j4, "            and 3\n            add a, a\n            add a, a\n            or c\n            and 0FCh\n",
           "            and 30h\n            add a, a\n            add a, a\n            or c\n            and 0CFh\n")
jatek[4] = j4
jatek[5] = csere(csere(jatek[5], "sor:        db KEZDO_SOR", "sor:        dw KEZDO_SOR"), "forras:     db KEZDO_SOR", "forras:     db 0")
s = "".join(jatek)
ki("jatek.inc", s)
dave.ir(B, {"zene": dave.dal.dal(), "gyoz": dave.dal.gyozelem(), "vege": dave.dal.vege(), "riado": dave.dal.riado(), "fonok": dave.dal.fonok(), "csend": dave.dal.csend()})

# ---- a főellenség és az értékelés ------------------------------------------------------------------------------------------
f = open(os.path.join(PROBA, "fonok.asm"), encoding="utf-8").read()
i, j = f.index("            IF RESZ != 4\n"), f.index("; képkockánként, a lövések és a gépek mozgása után")
f = f[:i] + f[j:]
i, j = f.index("            call bem_potol\n"), f.index(".szir:      inc a")
f = f[:i] + """            call .menet
            ld a, (fo_t)
            cp 8
            jr nc, .szir
            inc a
            ld (fo_t), a
            cp 8
            jr c, .sor
            ld a, 0                 ; a második sprite-készlet
            ld (r_spr), a
            ld a, 8
""" + f[j:]
f = csere(f, ".lap0:      db 9Eh, 0, 0FFh\n", "")
i, j = f.index("; 2: a két csempekészlet az 1. lapra"), f.index("; 3: leereszkedik")
f = f[:i] + "; 2: itt nincs mit tölteni\n.tolt:      ld a, 3\n            ld (fo), a\n            ret\n" + f[j:]
i = f.index("            call fo_gorget.regi     ; a gép eltűnik")
f = f[:i] + f[f.index("            ENDIF", i):]
f = csere(f, "            call nz, fo_ossze.magr\n", "")
f = csere(f, "            cp 2\n            call nz, fo_ossze.karr\n", "")
e = open(os.path.join(PROBA, "ertekel.asm"), encoding="utf-8").read()
i, j = e.index("            call er_faz\n            ld h, a\n            ld l, 0"), e.index(".ir:        push af")
e = e[:i] + "            jp er_torol\n" + e[j:]
e = csere(e, "            call er_faz\n            and 3Fh\n", "            add a, 80h\n")
i, j = e.index("; A = hányadik -> A = a fázisa + 80h"), e.index("; HL = szöveg, C = hányadik betű")
e = e[:i] + e[j:]
e = csere(e, "            push hl\n            push bc\n            xor a\n            call lap\n            pop bc\n", "            push hl\n")
e = csere(e, "            call er_faz\n            ld d, a\n", "            ld (er_hany), a\n            add a, high er_kep\n            ld d, a\n")
e = csere(e, ".p4:        ld (de), a\n", ".p4:        rrca                    ; a 2dfx-en az alsó fél bájt a bal képpont\n            rrca\n            rrca\n            rrca\n            ld (de), a\n")
e = csere(e, "er_lap:     ld a, 3\n            jp lap\n", """; az elkészült sprite a kártyára
er_lap:     ld a, (er_hany)
            add a, high er_kep
            ld h, a
            ld l, 0
            sub high er_kep - 80h
            ld d, a
            ld bc, 0F8h
            di                      ; a képkocka végén a lista is ide ír
            ld a, 80h
            out (c), a
            inc c
            out (c), l
            out (c), d
            ld a, high (ER_TAR >> 8)
            out (c), a
            out (c), l
            ld a, 1
            out (c), a
            otir
            ei
            ret
; A = hányadik: üresre
er_torol:   ld (er_hany), a
            add a, high er_kep
            ld h, a
            ld d, a
            ld l, 0
            ld e, 1
            ld bc, 255
            ld (hl), 88h
            ldir
            jr er_lap
; új játéknál
er_elol:    ld hl, er_v0
            ld de, er_t
            ld bc, er_v - er_t
            ldir
            ret
er_hany:    db 0
""")
i, j = e.index("er_t:       db 0"), e.index('            include "build/ertekel.inc"')
valtozok = csere(e[i:j], "0FFh, 0BBh, 33h", "%d, %d, %d" % tuple(EP[c] * 17 for c in (15, 11, 3)))
e = e[:i] + valtozok + "er_v:\ner_v0:      ds 0\n" + re.sub(r"^er_\w+:", lambda m: " " * len(m[0]), valtozok, flags=re.M) + e[j:]
e = csere(e, 'include "build/ertekel.inc"', 'include "ertekel.inc"')
t = open(os.path.join(PROBA, "build.py"), encoding="utf-8").read()     # a szövegek és a betűik
i = t.index("ERTEKEL = [(100")
t = t[i:t.index('ki("betuk.bin"', i)]
t = csere(t, "c * 17, {14: 6, 10: 2, 11: 3, 13: 5, 15: 7}[c] * 17", "EP[c] * 17, EP[{14: 6, 10: 2, 11: 3, 13: 5, 15: 7}[c]] * 17")
exec(t, globals())
ki("foellen.inc", "ER_TAR      equ %d\n" % ER_TAR + e + foellen.asm({"FO_HP0": 32, "FO_HP1": 32, "FO_HP2": 96, "FO_AX0": 29, "FO_AX1": 123, "FO_AY": 3,
                                                       "FO_SZY": 256 - 37}, fo_hit=fo_hit) + f
   + "bem_reszek:\n" + "".join("            dw %s, %d\n            db %d, 0\n" % q for q in cimek)
   + "            align 256\ner_kep      equ $\n            assert er_kep + 2560 <= 8000h\n")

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
felhok = [(SOR - t, x) for x, t in FELHOK]            # (a "sor" értéke, amikor az alja belép; oszlop)
felhok.sort(key=lambda q: -q[0])
ki("adat.inc", "KEZDO_SOR   equ %d\nSOROK       equ %d\nGYOZ_IDO    equ 420\nH_RESZ      equ %d\nTAJ_VEGE    equ %d\nBESZ_H      equ %d\nGO_H        equ %d\n" % (SOR - 30, SOR, len(hatterek[0]), T0 + SV, *map(len, besz))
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
