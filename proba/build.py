#!/usr/bin/env python3
"""python3 build.py [-DMERES] -> nlproba.cas (kell: sjasmplus, numpy)"""
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "lib")
sys.path[:0] = [HERE, LIB, os.path.join(HERE, "..", "zene")]
import dal  # noqa: E402
import grafika as g  # noqa: E402
import hang  # noqa: E402
import zx7  # noqa: E402
from engine import tvc_text  # noqa: E402

KAPCSOLOK = [a for a in sys.argv[1:] if a.startswith("-D")]
B = os.path.join(HERE, "build")
os.makedirs(os.path.join(B, "build"), exist_ok=True)


def ki(nev, adat):
    with open(os.path.join(B, "build", nev), "wb" if isinstance(adat, bytes) else "w") as f:
        f.write(adat)


ej, feny, terkep, felho0 = g.csempek()
for nev, adat in (("ej", ej), ("feny", feny), ("spr", g.spriteok()[0]), ("terkep", terkep)):
    ki(nev + ".zx7", bytes(zx7.compress(adat)))
sor = ["FELHO0 equ %d" % felho0, "betuk:"]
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
cas = os.path.join(B if KAPCSOLOK else HERE, "nlproba.cas")
subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "-i" + B, "-i" + LIB, "--raw=" + cas,
                       "--sym=" + os.path.join(B, "meres.sym" if KAPCSOLOK else "nlproba.sym"), os.path.join(HERE, "proba.asm")] + KAPCSOLOK, cwd=B)
print("%s: %d bájt" % (os.path.basename(cas), os.path.getsize(cas)))
