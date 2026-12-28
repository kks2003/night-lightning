#!/usr/bin/env python3
"""python3 build.py [-DMERES] -> night.cas és nllevel1.lvl (kell: sjasmplus, numpy, scipy, pillow)"""
import hashlib
import os
import pickle
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "lib")
sys.path[:0] = [HERE, LIB, os.path.join(HERE, "..", "zene")]
import dal  # noqa: E402
import csempe  # noqa: E402
import beszed  # noqa: E402
import foellen  # noqa: E402
import grafika as g  # noqa: E402
import hang  # noqa: E402
import hud
import hullam  # noqa: E402
import vilag  # noqa: E402
import zx7  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from engine import tvc_text  # noqa: E402

KAPCSOLOK = [a for a in sys.argv[1:] if a.startswith("-D")]
B = os.path.join(HERE, "build")
os.makedirs(os.path.join(B, "build"), exist_ok=True)


def ki(nev, adat):
    with open(os.path.join(B, "build", nev), "wb" if isinstance(adat, bytes) else "w") as f:
        f.write(adat)


HATTEREK = (0, 1, 0, 2, 1, 2)                   # a lyukas részek háttere sorban; az első már indításkor a helyén van
KOZ = 37                                        # ennyi lyuk nélküli sor kell egy háttércseréhez (30 képkocka)


def hatter_valtas(lyuk):
    """lyuk: t szerint, van-e a sorban átlátszó rész -> {belépő sor: háttér}"""
    t = np.nonzero(lyuk)[0]
    veg = [a for a, b in zip(t, t[1:]) if b - a > KOZ]
    assert len(veg) + 1 == len(HATTEREK), [int(x) for x in veg]
    return {int(a) + csempe.ABLAK + 1: h for a, h in zip(veg, HATTEREK[1:])}


def szakasz(b, csempek, hely, lista, maszk, valt):
    """egy pályaszakasz: 32 KB csempe, 8 KB térkép (3072), listacímek (256), felhőmaszk (384), cserelisták"""
    fel = b & 1                                 # a 256 soros körben az alsó vagy a felső fél (sor = SOR - 1 - t)
    fel = 1 - fel if vilag.SOR // csempe.SZAK % 2 == 0 else fel
    cim, listak = [], b""
    for i in reversed(range(csempe.SZAK)):
        t = b * csempe.SZAK + i
        cim.append(0xC000 + 0x2000 * fel + 0xE80 + len(listak))
        listak += bytes([10 + valt[t] if t in valt else 255, len(lista[i])])
        listak += b"".join(bytes([h]) + (c + 512 * fel).to_bytes(2, "little") for h, c in lista[i])
    d = hely[::-1].tobytes() + b"".join(c.to_bytes(2, "little") for c in cim) + maszk
    assert len(d) == 0xE80 and len(d + listak) <= 8192, (b, len(listak))
    return csempe.tar_bajtok(csempek).ljust(32768, b"\0") + (d + listak).ljust(8192, b"\0")


# a pálya számolása lassú: csak akkor fut újra, ha a rajza változott
kulcs = hashlib.sha256(b"".join(open(os.path.join(HERE, f), "rb").read() for f in ("vilag.py", "domborzat.py", "csempe.py"))).hexdigest()
tarolt = os.path.join(B, "palya.pickle")
try:
    with open(tarolt, "rb") as f:
        regi, szakaszok, cella, valt = pickle.load(f)
except FileNotFoundError:
    regi = None
if regi != kulcs:
    palya_kep = vilag.palya()
    lyuk = (palya_kep == 8).reshape(vilag.SOR, 8, 24, 8).all((1, 3)).any(1)[::-1]
    kep, ej, cella = vilag.felhokkel(palya_kep)
    valt = hatter_valtas(lyuk)
    szakaszok = csempe.keszlet(kep, ej, vilag.VEDETT)
    with open(tarolt, "wb") as f:
        pickle.dump((kulcs, szakaszok, cella, valt), f)
S = csempe.SZAK
tar = b"".join(szakasz(b, *sz, np.packbits(cella[vilag.SOR - (b + 1) * S:vilag.SOR - b * S], axis=1).tobytes(), valt)
               for b, sz in enumerate(szakaszok))
tar += foellen.adatok()[0]                      # a főellenség: sprite-lap és két csempekészlet
bem = beszed.bajtok()                           # és a bemondás
assert len(bem) <= 1792
tar += bem.ljust(2048, b"\0")
muszer = hud.panelra(vilag.muszer())
lapok = [(2, b"".join(csempe.negyes(k).ljust(256, b"\0") for k in vilag.spriteok()))]
lapok += [(10 + n, csempe.tvc_bajtok(np.hstack([vilag.hatter(n), muszer]))) for n in range(3)]
lapok += [(128 + i // 16384, tar[i:i + 16384]) for i in range(0, len(tar), 16384)]      # 128-tól: a lassú memória
adat, tabla = b"NIGHT LIGHTNING6", []        # a szám a fájl változata: a programéval egyeznie kell
for l, d in lapok:
    n = -(-len(d) // 2048)
    assert n <= 8, (l, len(d))
    adat += d.ljust(n * 2048, b"\0")
    tabla += [l, n]
if not KAPCSOLOK:
    with open(os.path.join(HERE, "nllevel1.lvl"), "wb") as f:
        f.write(adat)
print("nllevel1.lvl: %d bájt" % len(adat))
# a címkép: title.png (palettás, a színek IRGB számok, 8 = átlátszó)
cimkep = np.array(Image.open(os.path.join(HERE, "title.png")))
adat_c = (cimkep[:, ::2] << 4 | cimkep[:, 1::2]).astype(np.uint8).tobytes()
if not os.path.exists(os.path.join(B, "title.raw")) or open(os.path.join(B, "title.raw"), "rb").read() != adat_c:
    with open(os.path.join(B, "title.zx7"), "wb") as f:
        f.write(zx7.compress(adat_c))
    with open(os.path.join(B, "title.raw"), "wb") as f:
        f.write(adat_c)
with open(os.path.join(B, "loading.zx7"), "wb") as f:      # töltés közben, a PRESS FIRE helyén; itt a háttere fekete
    k = np.hstack(g.felirat("LOADING...", 1, 6, (15, 11, 3)))
    k[k == 8] = 0
    f.write(zx7.compress((k[:, ::2] << 4 | k[:, 1::2]).astype(np.uint8).tobytes()))
szin = "".join("            db %s\n" % ", ".join(str(round(24 * np.sin(2 * np.pi * i / 256)) & 255) for i in range(j, j + 16)) for j in range(0, 256, 16))
ki("hullam.inc", "            align 256\nszinusz:\n" + szin + "hullam:\n" + "".join("            db %d, %d, %d\n" % q for q in hullam.hullamok()))
sor = ["KEZDO_SOR equ %d" % ((vilag.SOR - 32) % 256), "SZAKASZOK equ %d" % len(szakaszok), "tolt_lapok: db " + ", ".join(map(str, tabla + [0]))]
ki("hud.inc", "\n".join(sor) + "\n" + hud.adatok() + foellen.adatok()[1] + "BEM_HOSSZ   equ %d\n" % len(bem))
hang.ir(os.path.join(B, "build", "hang_adat.inc"), {"zene": dal.dal(), "vege": dal.vege(), "gyoz": dal.gyozelem(), "intro": dal.intro(), "fonok": dal.fonok(), "csend": dal.csend()}, dal.HANGSZEREK, dal.DOBOK, dal.EFFEKTEK,
        dobok_sid=dal.DOBOK_SID)
ki("title.bin", tvc_text("Night Lightning")[:32].ljust(32))
cas = os.path.join(B if KAPCSOLOK else HERE, "night.cas")
subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "-i" + B, "-i" + LIB, "--raw=" + cas,
                       "--sym=" + os.path.join(B, "meres.sym" if KAPCSOLOK else "night.sym"), os.path.join(HERE, "proba.asm")] + KAPCSOLOK, cwd=B)
print("%s: %d bájt" % (os.path.basename(cas), os.path.getsize(cas)))
