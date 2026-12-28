#!/usr/bin/env python3
"""python3 build.py [-DMERES] -> night.cas és nllevel1.cas (kell: sjasmplus, numpy, scipy)"""
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "lib")
sys.path[:0] = [HERE, LIB, os.path.join(HERE, "..", "zene")]
import dal  # noqa: E402
import csempe  # noqa: E402
import grafika as g  # noqa: E402
import hang  # noqa: E402
import vilag  # noqa: E402
import numpy as np  # noqa: E402
from engine import tvc_text  # noqa: E402

KAPCSOLOK = [a for a in sys.argv[1:] if a.startswith("-D")]
B = os.path.join(HERE, "build")
os.makedirs(os.path.join(B, "build"), exist_ok=True)


def ki(nev, adat):
    with open(os.path.join(B, "build", nev), "wb" if isinstance(adat, bytes) else "w") as f:
        f.write(adat)


def lyukas(kep):
    """a pálya sorai, amelyeken nagyobb átlátszó rész van"""
    return (np.asarray(kep) == 8).reshape(256, 8, 24, 8).all((1, 3)).any(1)


def hatter_valtas(lyuk):
    """-> {belépő sor: háttér}: a váltás 30 képkocka, addig és utána sem látszhat lyuk"""
    ki = {}
    for n, kezdo in enumerate((221, 147, 87)):          # a hasadékok legalsó sora
        r = (kezdo + 1) % 256                           # ennek belépésekor még nem látszik a lyuk
        r = (r + 5) % 256
        lathato = [(r - i) % 256 for i in range(-31, 5)]
        assert not lyuk[lathato].any(), (n, [x for x in lathato if lyuk[x]])
        ki[r] = n
    return ki


palya_kep = vilag.palya()
lyuk = lyukas(palya_kep)
kep, ej, cella = vilag.felhokkel(palya_kep)
csempek, terkep, hely, lista = csempe.keszlet(kep, ej)
valt = hatter_valtas(lyuk)
cim, listak = [], b""
for r in range(256):
    cim.append(0xC000 + 6144 + 512 + 768 + len(listak))
    listak += bytes([10 + valt[r] if r in valt else 255, len(lista[r])])
    listak += b"".join(bytes([h, c & 255, c >> 8]) for h, c in lista[r])
maszk = np.packbits(cella, axis=1).tobytes()
muszer = vilag.muszer()
lapok = [(2, b"".join(csempe.negyes(k).ljust(256, b"\0") for k in vilag.spriteok()))]
tar = csempe.tar_bajtok(csempek)
assert len(csempek) <= 1024
lapok += [(6 + i // 16384, tar[i:i + 16384]) for i in range(0, len(tar), 16384)]
lapok += [(10 + n, csempe.tvc_bajtok(np.hstack([vilag.hatter(n), muszer]))) for n in range(3)]
lapok += [(13, hely.tobytes() + b"".join(c.to_bytes(2, "little") for c in cim) + maszk + listak)]
adat, tabla = b"NIGHT LIGHTNING2", []        # a szám a fájl változata: a programéval egyeznie kell
for l, d in lapok:
    n = -(-len(d) // 2048)
    assert n <= 8, (l, len(d))
    adat += d.ljust(n * 2048, b"\0")
    tabla += [l, n]
blokk = -(-len(adat) // 128)
cas1 = bytes([0x11, 0]) + blokk.to_bytes(2, "little") + bytes([len(adat) % 128 or 128, 0])
if not KAPCSOLOK:
    with open(os.path.join(HERE, "nllevel1.cas"), "wb") as f:
        f.write(cas1.ljust(128, b"\0") + adat)
print("nllevel1.cas: %d bájt" % (len(adat) + 128))
sor = ["KEZDO_SOR equ 224", "tolt_lapok: db " + ", ".join(map(str, tabla + [0])), "betuk:"]
for c in range(32, 91):                         # bájtonként két képpont: bal AAh, jobb 55h
    j = g.JELEK.get(chr(c), "0" * 15)
    b = []
    for y in range(5):
        p = [int(x) for x in j[3 * y:3 * y + 3]] + [0]
        b += [p[0] * 0xAA | p[1] * 0x55, p[2] * 0xAA | p[3] * 0x55]
    sor.append("            db " + ", ".join(map(str, b + [0] * 6)))
ki("betuk.inc", "\n".join(sor) + "\n")
hang.ir(os.path.join(B, "build", "hang_adat.inc"), {"zene": dal.dal()}, dal.HANGSZEREK, dal.DOBOK, dal.EFFEKTEK,
        dobok_sid=dal.DOBOK_SID)
ki("title.bin", tvc_text("Night Lightning")[:32].ljust(32))
cas = os.path.join(B if KAPCSOLOK else HERE, "night.cas")
subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "-i" + B, "-i" + LIB, "--raw=" + cas,
                       "--sym=" + os.path.join(B, "meres.sym" if KAPCSOLOK else "night.sym"), os.path.join(HERE, "proba.asm")] + KAPCSOLOK, cwd=B)
print("%s: %d bájt" % (os.path.basename(cas), os.path.getsize(cas)))
