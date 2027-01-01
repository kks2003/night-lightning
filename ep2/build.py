#!/usr/bin/env python3
"""Night Lightning, Enterprise 128 + 2DFX: -> build/NIGHTEP.COM, NIGHTEP.DAT (bemondás), NIGHT1.DAT ... (pályák)

A játék menete ugyanaz a forrás, mint a TVC-n: a ../proba/proba.asm szakaszai kerülnek át (jatek.inc), a gépfüggő rész
az ep.asm-ban van. A grafika a TVC képeiből készül, de a táj itt egyben van, csempék és összevonás nélkül."""
import os
import re
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROBA = os.path.join(HERE, "..", "proba")
sys.path[:0] = PROBA, os.path.join(HERE, "..", "zene")
import beszed                                   # noqa: E402
import dave                                     # noqa: E402
import betu                                     # noqa: E402
import csempe                                   # noqa: E402
import hud                                      # noqa: E402
import palyak                                   # noqa: E402
import befejezes                                # noqa: E402
import cimlap                                   # noqa: E402
import vilag                                    # noqa: E402
import villam                                   # noqa: E402
import zaro                                     # noqa: E402
from palyak import B, EP, PALYAK, db, ki, nick  # noqa: E402

os.makedirs(B, exist_ok=True)
SOR = vilag.SOR

zx1 = os.path.join(B, "zx1")
if not os.path.exists(zx1) or os.path.getmtime(zx1) < os.path.getmtime(os.path.join(HERE, "zx1.c")):
    subprocess.check_call(["gcc", "-O2", "-o", zx1, os.path.join(HERE, "zx1.c"), "-lpthread"])
ER_TAR = 0x2F8000                               # az értékelés tíz sprite-ja

# a bemondás: 4 bites minták, a lejátszó egy képkockában 156-ot vesz
beszedek, besz, cimek = beszed.reszek() + beszed.olvas("gameover.bin"), [b"", b""], []
for i, m in enumerate(beszedek):
    db_ = -(-len(m) // 156) + 1
    m = np.pad(m, (0, (db_ + 2) * 156 - len(m))).astype(np.uint8)
    h = i == 2
    cimek.append((("besz_sz", "puffer")[h], (0xC000, 0xE000)[h] + len(besz[h]), db_))
    besz[h] += (m[::2] << 4 | m[1::2]).tobytes()
assert len(besz[0]) <= 16384 and len(besz[1]) <= 8192
with open(os.path.join(B, "NIGHTEP.DAT"), "wb") as q:
    q.write(b"".join(besz))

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
s = csere(s, "            jr z, .elo\n            bit 0, (ix + 9)\n            jr nz, .elo\n            inc a\n",
          "            jr z, .e0\n            inc a\n.e0:        bit 0, (ix + 9)\n            jr z, .elo\n            ld a, 2                 ; a víz alatt\n")
ki("jatek.inc", s)
dave.ir(B, {"gyoz": dave.dal.gyozelem(), "vege": dave.dal.vege(), "riado": dave.dal.riado(), "csend": dave.dal.csend()})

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
f = f[:i] + "; 2: itt nincs mit tölteni\n.tolt:      IF RESZ == 4\n            call fo_ossze\n            ENDIF\n            ld a, 3\n            ld (fo), a\n            ret\n" + f[j:]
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
ki("ertek.inc", "ER_TAR      equ %d\n" % ER_TAR + e + "bem_reszek:\n" + "".join("            dw %s, %d\n            db %d, 0\n" % q for q in cimek))
ki("fonok.inc", f)
# ---- a 2. pálya kristályai, a pályák végének villáma -----------------------------------------------------------------------
k = open(os.path.join(PROBA, "kristaly.asm"), encoding="utf-8").read()
i, j = k.index("            ld a, (kr_s)\n            call sor_cim"), k.index("; robbanás, ha van szabad gép-hely")
k = k[:i] + """            call kr_torol           ; a tájból, éjjel és nappal
            ld hl, sor
            ld a, (kr_s)
            sub (hl)
            ld e, a                 ; E = sor a képen
""" + k[j:]
i, j = k.index("; A = a térkép (0, 4), E = sor: két sor"), k.index("; visszavert lövés: B = X")
ki("kristaly.inc", csere(k[:i] + k[j:], "kr_s:       db 0", "kr_s:       dw 0"))
k = open(os.path.join(PROBA, "elo.asm"), encoding="utf-8").read()
k = k[k.index("; ---- 6: búvárgép"):]
ki("elo.inc", k[:k.rindex("            ENDIF")])
# ---- a 4. pálya prései és kalapácsai: a menetük a TVC-é, a rajzuk sprite --------------------------------------------------
k = open(os.path.join(PROBA, "pres.asm"), encoding="utf-8").read()
ki("pres.inc", csere(k, "kr_s:       db 0", "kr_s:       dw 0"))
k = open(os.path.join(PROBA, "kalapacs.asm"), encoding="utf-8").read()


def kivesz(k, a, b, mivel=""):
    i = k.index(a)
    return k[:i] + mivel + k[k.index(b, i):]


k = kivesz(k, "fo_gorget:  ld a, 80h", "fo_ossze:   ld hl, ka")
k = kivesz(k, "            ld b, a                 ; a gerenda alsó B sora", "            ld a, EFF_PANCEL")
k = kivesz(k, "; A = sor, E = oszlop -> HL a látszó térképen", "; a célpontok (rakéta, Arc)", "ka_rajz:    ret                     ; (a kép a ka_kepe)\n\n")
k = kivesz(k, "; a végén minden sor üres", "ka:         ds 3 * KA_MERET", "ka_torol:   ret\n\n")
ki("kalapacs.inc", k)
# ---- az 5. pálya: a villámoszlop egyetlen sprite, a HL itt a rajzának sorszáma (0: nincs) --------------------------------------
k = open(os.path.join(PROBA, "sziv.asm"), encoding="utf-8").read()
k = kivesz(k, "; HL = 2 x 4 csempe: a gömb alatt végig", "; három új őrszem", ".rajz:      ld a, l\n            ld (sz_rajz), a\n            ret\n")
k = csere(k, ".nd:        ld de, 8\n", ".nd:        ld de, 1\n")
k = csere(k, "sz_ures:    ds 8\n", "sz_rajz:    db 0\nsz_ures     equ 0\nsz_villam   equ 1                       ; 1: az előjel, 2, 3: a kisülés\n")
ki("sziv.inc", k)
# ---- a befejezés: a robbanások és a Wisp útja ---------------------------------------------------------------------------------
k = open(os.path.join(PROBA, "vegso.asm"), encoding="utf-8").read()
ki("vegso.inc", "".join(k[k.index(a):k.index(b)] for a, b in (("; robbanások: tíz sprite", "; A = a kártya képének módja"), ("; a Wisp a THE END előtt", "vs_kov:"))))
# ---- a kettényílás: a villám képeinek helye és a szétcsúszás menete ----------------------------------------------------------
ki("nyilas.inc", villam.allandok(palyak.NYILAS))

# ---- a műszerfal apró mozgásai (hudfx.inc) ----------------------------------------------------------------------------------
m = hud.panelra(vilag.muszer())
r = m[168:196, 4:28]
v = np.where(np.isin(r, (6, 14)), 15, np.where(np.isin(r, (1, 3, 9)), 11, r))    # villanás: fehér villám, világos hold
ki("hudkep.inc", "".join("%s:\n" % q + db(nick(k)) for q, k in (("hf_vill", v), ("hf_rend", r), ("hf_szov", m[198:226]), ("hf_ikon", m[72:82, 26:32]))))

# ---- LOADING... --------------------------------------------------------------------------------------------------------------
import grafika
k = np.isin(np.hstack(grafika.felirat("LOADING...", 1, 6, (15, 11, 3))), (15, 11, 3))[3:18]
ki("loading.inc", "LO_SOR      equ %d\n" % len(k) + db(np.packbits(k, axis=1).tobytes(), 12))

# ---- a program adatai -----------------------------------------------------------------------------------------------------
csempe.tvc_bajtok = nick                        # a műszerfal rajzai is a NICK formájában
import zlib                                     # noqa: E402,F401
eredeti = hud.adatok()
cim = re.sub(r"equ (\d+)$", lambda m: "equ h_adat + %d" % (int(m[1]) - 0x8000 - 15360), "\n".join(
    q for q in eredeti[0].split("\n") if re.match(r"h_\w+ +equ", q)), flags=re.M)
tobbi = "\n".join(q for q in eredeti[0].split("\n") if not re.match(r"h_\w+ +equ", q))
szin = [round(24 * np.sin(2 * np.pi * i / 256)) & 255 for i in range(256)]
ki("adat.inc", "KEZDO_SOR   equ %d\nSOROK       equ %d\nGYOZ_IDO    equ 420\nH_RESZ      equ 15360\nTAJ_VEGE    equ %d\nVIZ_VEGE    equ %d\nBESZ_H      equ %d\nGO_H        equ %d\nPALYAK      equ %d\n" % (
    SOR - 30, SOR, zaro.T0 + zaro.SOROK, zaro.T0, *map(len, besz), len(PALYAK))
   + "felho_m:\n" + db(np.packbits((vilag.felho()[2].reshape(7, 8, 10, 8) > .35).mean((1, 3)) > .5, axis=1).tobytes()) + "h_adat:\n" + db(eredeti[1]) + cim + "\n" + tobbi + "\n" + "            align 256\nszinusz:\n" + db(szin, 16))

ki("menu_tvc.inc", cimlap.forras())
d = cimlap.olvas("demo.asm")
i, j = d.index("            ld a, 2\n            call lap\n"), d.index("            ld hl, DEMO_IDO\n")
d = d[:i] + "            call demo_rajz\n" + d[j:]
d = csere(d, "            jp ujcim\n", "            jp menube\n")
d = csere(d, 'demo_kep:   incbin "build/demo.zx7"', """; a felirat a GAME OVER sprite-jainak helyére, a kártya memóriájába
demo_rajz:  ld a, 80h
            out (0F8h), a
            ld hl, .c
            ld bc, 5 * 256 + 0F9h
            otir
            ld hl, demo_kep
            otir
            otir
            otir
            ret
.c:         db 0, K_SZOV, 20h, 0, 3
""")
ki("demo.inc", d + cimlap.demo())
URES = "".join("%-11s equ 0\n" % q for q in ("FO_HP0", "FO_HP1", "FO_HP2", "hullamok", "felhok", "h_valt"))
with ProcessPoolExecutor(4) as tobb:
    keszek = list(tobb.map(palyak.keszit, range(1, len(PALYAK) + 1)))
keszek.append((befejezes.hatterek(), *palyak.tomorit(len(PALYAK) + 1, befejezes.rajzok()), befejezes.adat()
               + URES + "hz_zene     equ hz_szokes\n"))
keszek.append((cimlap.hatterek(), *palyak.tomorit(len(PALYAK) + 2, cimlap.rajzok()), cimlap.adat() + URES + "hz_zene     equ hz_intro\n"))
kozos = None
for n, (hatter, tomor, bont, tablak) in enumerate(keszek, 1):
    ki("palya.inc", tablak)
    nev = os.path.join(B, "ep%d" % n)
    subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "-DRESZ=%d" % n, "-i" + B, "-i" + PROBA, "--raw=" + nev + ".bin", "--sym=" + nev + ".sym",
                           os.path.join(HERE, "ep.asm")], cwd=B)
    p = open(nev + ".bin", "rb").read()
    jel = dict(q.split(": EQU ") for q in open(nev + ".sym").read().splitlines() if ": EQU " in q)
    ovl = int(jel["OVL"], 16) - 0x100
    assert kozos in (None, p[:ovl]), "a közös rész eltér"
    kozos = p[:ovl]
    assert len(p) == 0x7F00, len(p)
    d = palyak.fajl(n, p[ovl:], hatter, tomor, bont)
    with open(os.path.join(B, "NIGHT%d.DAT" % n), "wb") as q:
        q.write(d)
    print("NIGHT%d.DAT: %d bájt, a cserélhető rész %d (legfeljebb %d), %d kibontás" % (n, len(d), int(jel["ovl_v"], 16) - ovl - 0x100, 0x7F00 - ovl, len(bont) // 6))
with open(os.path.join(B, "NIGHTEP.COM"), "wb") as q:
    q.write(struct.pack("<BBH12x", 0, 5, len(kozos)) + kozos)
# a tesztváltozat: csak a közös program más, a pályák fájljai ugyanazok
ki("palya.inc", keszek[0][3])
subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "-DRESZ=1", "-DTESZT", "-i" + B, "-i" + PROBA, "--raw=" + os.path.join(B, "teszt.bin"),
                       "--sym=" + os.path.join(B, "teszt.sym"), os.path.join(HERE, "ep.asm")], cwd=B)
p = open(os.path.join(B, "teszt.bin"), "rb").read()
assert p[ovl:] == open(os.path.join(B, "ep1.bin"), "rb").read()[ovl:], "a cserélhető rész eltér"
with open(os.path.join(B, "NIGHTEPT.COM"), "wb") as q:
    q.write(struct.pack("<BBH12x", 0, 5, ovl) + p[:ovl])
print("program: %d bájt; a cserélhető rész előtt szabad: %d" % (len(kozos), int(jel["OVL"], 16) - int(jel["kozos_v"], 16)))
