#!/usr/bin/env python3
"""python3 build.py -> nlzene.cas: a Night Lightning első zenéje (kell: sjasmplus)"""
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "lib")
sys.path[:0] = [HERE, LIB]
import dal  # noqa: E402
import hang  # noqa: E402
from engine import tvc_text  # noqa: E402

B = os.path.join(HERE, "build")
os.makedirs(os.path.join(B, "build"), exist_ok=True)
hang.ir(os.path.join(B, "build", "hang_adat.inc"), {"zene": dal.dal()}, dal.HANGSZEREK, dal.DOBOK, dal.EFFEKTEK,
        dobok_sid=dal.DOBOK_SID)
with open(os.path.join(B, "build", "title.bin"), "wb") as f:
    f.write(tvc_text("Night Lightning")[:32].ljust(32))
with open(os.path.join(B, "build", "menu_title.inc"), "w") as f:
    f.write("".join("            db %s\n" % ", ".join(map(str, tvc_text(s) + b"\r\n"))
                    for s in ("NIGHT LIGHTNING: Dead Colony", "Hold SPACE: cloud, release: ARC", "ESC: quit")))
subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "-i" + B, "-i" + LIB,
                       "--raw=" + os.path.join(HERE, "nlzene.cas"), "--sym=" + os.path.join(B, "nlzene.sym"),
                       os.path.join(HERE, "nlzene.asm")], cwd=B)
print("nlzene.cas: %d bájt" % os.path.getsize(os.path.join(HERE, "nlzene.cas")))
