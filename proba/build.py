#!/usr/bin/env python3
"""python3 build.py [-DMERES] -> nightlightning.cas és nllevel1.lvl, nllevel2.lvl (kell: sjasmplus, numpy, scipy, pillow)"""
import hashlib
import lzma
import os
import pickle
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "lib")
sys.path[:0] = [HERE, LIB, os.path.join(HERE, "..", "zene")]
import dal  # noqa: E402
import csempe  # noqa: E402
import grafika  # noqa: E402
import beszed  # noqa: E402
import betu  # noqa: E402
import fejlec  # noqa: E402
import vegso  # noqa: E402
import hajout  # noqa: E402
import foellen  # noqa: E402
import foellen2  # noqa: E402
import foellen3  # noqa: E402
import foellen4  # noqa: E402
import foellen5  # noqa: E402
import vilag5  # noqa: E402
import vilag4  # noqa: E402
import grafika as g  # noqa: E402
import hang  # noqa: E402
import hud
import hullam  # noqa: E402
import vilag  # noqa: E402
import vilag2  # noqa: E402
import vilag3  # noqa: E402
import zaro  # noqa: E402
import zx7  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from engine import tvc_text  # noqa: E402

# világ, főellenség, hullámok, zenék, név
PALYAK = [(vilag, foellen, hullam.palya1, {"zene": dal.dal(), "fonok": dal.fonok()}, "DEAD COLONY"),
          (vilag2, foellen2, hullam.palya2, {"zene": dal.furo(), "fonok": dal.fonok2()}, "CRYSTAL SHAFTS"),
          (vilag3, foellen3, hullam.palya3, {"zene": dal.tenger(), "fonok": dal.fonok3()}, "METHANE SEA"),
          (vilag4, foellen4, hullam.palya4, {"zene": dal.koho(), "fonok": dal.fonok4()}, "THE FOUNDRY"),
          (vilag5, foellen5, hullam.palya5, {"zene": dal.mag_zene(), "fonok": dal.fonok5()}, "THE CORE")]
KAPCSOLOK = [a for a in sys.argv[1:] if a.startswith("-D")]
B = os.path.join(HERE, "build")
os.makedirs(os.path.join(B, "build"), exist_ok=True)
os.makedirs(os.path.join(B, "darab"), exist_ok=True)


def ki(nev, adat):
    with open(os.path.join(B, "build", nev), "wb" if isinstance(adat, bytes) else "w") as f:
        f.write(adat)


KOZ = 37                                        # ennyi lyuk nélküli sor kell egy háttércseréhez (30 képkocka)


def hatter_valtas(lyuk, hatterek):
    """lyuk: t szerint, van-e a sorban átlátszó rész; hatterek: sorban, az első már indításkor a helyén van
    -> {belépő sor: háttér}"""
    t = np.nonzero(lyuk)[0]
    veg = [a for a, b in zip(t, t[1:]) if b - a > KOZ]
    assert len(veg) + 1 == len(hatterek), [int(x) for x in veg]
    return {int(a) + csempe.ABLAK + 1: h for a, h in zip(veg, hatterek[1:])}


def szakasz(b, csempek, hely, lista, maszk, valt):
    """egy pályaszakasz: 32 KB csempe, 8 KB térkép (3072), listacímek (256), felhőmaszk (384), kristálytömbök (192), cserelisták"""
    fel = b & 1                                 # a 256 soros körben az alsó vagy a felső fél (sor = SOR - 1 - t)
    fel = 1 - fel if vilag.SOR // csempe.SZAK % 2 == 0 else fel
    cim, listak = [], b""
    for i in reversed(range(csempe.SZAK)):
        t = b * csempe.SZAK + i
        cim.append(0xC000 + 0x2000 * fel + 0xF40 + len(listak))
        listak += bytes([10 + valt[t] if t in valt else 255, len(lista[i])])
        listak += b"".join(bytes([h]) + (c + 512 * fel).to_bytes(2, "little") for h, c in lista[i])
    d = hely[::-1].tobytes() + b"".join(c.to_bytes(2, "little") for c in cim) + maszk
    assert len(d) == 0xF40 and len(d + listak) <= 8192, (b, len(listak))
    return csempe.tar_bajtok(csempek).ljust(32768, b"\0") + (d + listak).ljust(8192, b"\0")


def tomor(d):
    """egy 16 KB-os darab ZX7-tel; a kész tömörítések a build könyvtárban megmaradnak"""
    nev = os.path.join(B, "darab", hashlib.sha256(d).hexdigest()[:24])
    if not os.path.exists(nev):
        with open(nev + str(os.getpid()), "wb") as q:
            q.write(zx7.compress(d))
        os.replace(q.name, nev)
    return open(nev, "rb").read()


def fajl(nev, adat, tobb):
    """16 KB-os darabok -> a betölthető fájl; az azonosító vége a fájl változata: a programéval (fej) egyeznie kell"""
    d = list(tobb.map(tomor, [adat[i:i + 16384] for i in range(0, len(adat), 16384)]))
    assert len(adat) % 16384 == 0 and len(d) <= 32 and max(map(len, d)) <= 16384
    ki = b"NIGHT LIGHTNINGR" + b"".join(len(x).to_bytes(2, "little") for x in d).ljust(66, b"\0") + b"".join(d)
    with open(os.path.join(B if KAPCSOLOK else HERE, nev), "wb") as q:
        q.write(ki)
    return len(ki)


S = csempe.SZAK
muszer = hud.panelra(vilag.muszer())


def szamol(n):
    """az n. pálya rajza csempékre bontva: a szakaszok, a maszkok és a háttércserék; a főellenség adatai, a sprite-ok, a hátterek, a mozgó csempék"""
    v, f = PALYAK[n - 1][:2]
    # a pálya számolása lassú, és az összevont csempék a processzor kerekítésétől is függnek: a kész eredmény a repóban van
    # (szamolt/), és csak akkor fut újra, ha a pálya rajza változott
    kulcs = hashlib.sha256(b"".join(open(os.path.join(HERE, x), "rb").read() for x in v.FORRAS)).hexdigest()
    tarolt = os.path.join(HERE, "szamolt", "palya%d.pickle.xz" % n)
    try:
        with lzma.open(tarolt) as q:
            regi, szakaszok, maszk, valt = pickle.load(q)
    except FileNotFoundError:
        regi = None
    if regi != kulcs:
        lyuk, kep, ej, felhok, tomb, vedett, *mozgo = v.minden()
        valt = hatter_valtas(lyuk[::-1], v.HATTEREK)
        szakaszok = csempe.keszlet(kep, ej, vedett, v.SZIKLA, v.SZIKLA_SULY, mozgo[0] if mozgo else None, getattr(v, "MOZGO", 0))
        maszk = np.packbits(felhok, axis=1), tomb
        os.makedirs(os.path.dirname(tarolt), exist_ok=True)
        with lzma.open(tarolt, "wb") as q:
            pickle.dump((kulcs, szakaszok, maszk, valt), q)
    szakaszok = zaro.lezar(n, szakaszok, getattr(v, "MOZGO", 0), zaro.elso_fazis(v if hasattr(v, "mozgo_csempek") else None))[0]
    maszk[0][:vilag.SOR - zaro.T0] = 0          # a perem fölött nincs felhő
    kepek = b"".join(csempe.negyes(k).ljust(256, b"\0") for k in v.spriteok()) + b"".join(
        (csempe.tvc_bajtok(np.hstack([v.hatter(i), muszer])) + (hud.adatok()[1] if i == 0 else b"")).ljust(16384, b"\0") for i in range(3)) + (
        v.mozgo_csempek() if hasattr(v, "mozgo_csempek") else bytes(16384))
    return szakaszok, maszk, valt, f.adatok(), kepek


def palyafajl(szamolt, v, f):
    """v: a pálya világa, f: a főellensége -> kész fájl, még a cserélhető programrész nélkül"""
    szakaszok, maszk, valt, gep, kepek = szamolt
    ki = []
    for b, sz in enumerate(szakaszok):
        s = slice(vilag.SOR - (b + 1) * S, vilag.SOR - b * S)
        ki.append(szakasz(b, *sz, maszk[0][s].tobytes() + maszk[1][s.start // 2:s.stop // 2].tobytes(), valt))
    ki.append(gep[0])                    # a főellenség: sprite-lap és két csempekészlet
    b = beszed.adatok()[0]                      # és a bemondás; a végén 8 KB hely a főellenség harmadik csempekészletének
    if len(gep) > 2:
        assert not any(b[0x6000:])
        b = b[:0x6000] + gep[2]
    ki.append(b)
    assert sum(map(len, ki)) == vilag.SOR // S * 40960 + 65536
    return b"".join(ki), kepek


LANGOK = 105, 151, 92                                 # a címkép két lángjának közepe: X1, X2, Y
# a címkép: title.png (palettás, a színek IRGB számok, 8 = átlátszó)
cimkep = np.array(Image.open(os.path.join(HERE, "title.png")))
adat_c = (cimkep[:, ::2] << 4 | cimkep[:, 1::2]).astype(np.uint8).tobytes()
if not os.path.exists(os.path.join(B, "title.raw")) or open(os.path.join(B, "title.raw"), "rb").read() != adat_c:
    with open(os.path.join(B, "title.zx7"), "wb") as f:
        f.write(zx7.compress(adat_c))
    with open(os.path.join(B, "title.raw"), "wb") as f:
        f.write(adat_c)
with open(os.path.join(B, "loading.zx7"), "wb") as f:      # töltés közben, a PRESS FIRE helyén
    k = np.hstack(g.felirat("LOADING...", 1, 6, (15, 11, 3)))
    f.write(zx7.compress((k[:, ::2] << 4 | k[:, 1::2]).astype(np.uint8).tobytes()))
for i, (s, a) in enumerate((("< EASY >", 10), ("< NORMAL >", 11), ("< HARD >", 12), ("< NO >", 11), ("< YES >", 14))):
    k = hud.szo(s, (15, a, {10: 2, 11: 3, 12: 4, 14: 6}[a]))
    k = np.repeat(k, 2, 1)
    x = (96 - k.shape[1]) // 2
    k = np.pad(np.where(k == 0, 8, k), ((0, 0), (x, 96 - x - k.shape[1])), constant_values=8)
    with open(os.path.join(B, "neh%d.zx7" % i if i < 3 else "kerd%d.zx7" % (i - 3)), "wb") as f:
        f.write(zx7.compress((k[:, ::2] << 4 | k[:, 1::2]).astype(np.uint8).tobytes()))
with open(os.path.join(B, "kerdes.zx7"), "wb") as f:       # a címképen, ESC-re
    k = np.hstack(g.felirat("QUIT GAME?", 1, 8, (15, 14, 6), 144))
    f.write(zx7.compress((k[:, ::2] << 4 | k[:, 1::2]).astype(np.uint8).tobytes()))
with open(os.path.join(B, "szunet.zx7"), "wb") as f:       # a szünet feliratai: 12 sprite
    k = g.felirat("PAUSE", 2, 8, (15, 13, 5)) + g.felirat("CONTINUE", 1, 8, (15, 14, 6)) + g.felirat("MAIN MENU", 1, 5, (15, 14, 6))
    ny = np.full((21, 24), 8)                               # a 13. a kijelölt sor nyila
    for d, (dy, dx) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1), (0, 0))):
        for y in range(13):
            h = 2 * (6 - abs(y - 6)) + 2
            ny[3 + y + dy, 6 + dx:6 + dx + h] = (15 if y < 3 else 14 if y < 9 else 6) if d == 4 else 0
    f.write(zx7.compress(b"".join(csempe.negyes(x).ljust(256, b"\0") for x in k + [ny])))
nevek, kepek = [], []
for i, nev in enumerate([p[4] for p in PALYAK] + ["NOW GET OUT!"]):
    nevek.append("            dw nev_n%d, nev_m%d\n" % (i, i))
    for q, s, w in (("n", "LEVEL %d" % (i + 1) if i < len(PALYAK) else "WELL DONE", 96), ("m", nev, 144)):
        k = np.hstack(g.felirat(s, 2 if q == "n" else 1, 8, (15, 14, 6) if q == "n" else (15, 11, 3), w))
        k[k == 8] = 0
        x = os.path.join(B, "%s%d.zx7" % (q, i))
        with open(x, "wb") as f:
            f.write(zx7.compress((k[:, ::2] << 4 | k[:, 1::2]).astype(np.uint8).tobytes()))
        kepek.append('nev_%s%d:     incbin "%s"\n' % (q, i, x))
ki("nevek.inc", "".join(nevek + kepek))
szin = "".join("            db %s\n" % ", ".join(str(round(24 * np.sin(2 * np.pi * i / 256)) & 255) for i in range(j, j + 16)) for j in range(0, 256, 16))
ki("szinusz.inc", "            align 256\nszinusz:\n" + szin)
ki("hud.inc", "LANG_X1 equ %d\nLANG_X2 equ %d\nLANG_Y equ %d\n" % LANGOK + "CIM_SOR equ %d\nKEZDO_SOR equ %d\nSZAKASZOK equ %d\nPALYAK equ %d\n" % (len(cimkep), (vilag.SOR - 32) % 256, vilag.SOR // S, len(PALYAK)) + hud.adatok()[0] + beszed.adatok()[1]
   + "GYOZ_IDO    equ 420\n")              # a LEVEL CLEAR dallama 80 lépés, egyenként 4 képkocka; utána az értékelés még látszik
hang.ir(os.path.join(B, "build", "hang_adat.inc"), {"gyoz": dal.gyozelem(), "riado": dal.riado(), "csend": dal.csend()},
        dal.HANGSZEREK, dal.DOBOK, dal.EFFEKTEK, dobok_sid=dal.DOBOK_SID)
ki("intro.inc", dal.intro().asm("intro") + "\n")
ki("title.bin", tvc_text("Night Lightning")[:32].ljust(32))


def dal_bajtok(z, org):
    """egy dal a megadott címre fordítva"""
    ki("dal.asm", "            org %d\n%s\n" % (org, z.asm("dal")))
    subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "--raw=" + os.path.join(B, "dal.bin"), os.path.join(B, "build", "dal.asm")])
    with open(os.path.join(B, "dal.bin"), "rb") as q:
        return q.read()


# a záró zene a GAME OVER-kor kerül a pálya zenéjének a helyére (beszed.asm: go_kezd)
ki("vegezene.inc", "VEGE_ITT    equ OVL + 600h\nVEGE_H      equ %d\n" % len(dal_bajtok(dal.vege(), 0x6000)) + beszed.gameover(b"")[1])


def fordit(n):
    """n = 0: a program, 1-től: a pályák része -> (a közös program, az OVL-től)"""
    raw, sym = os.path.join(B, "ovl%d.bin" % n), os.path.join(B, ("meres" if KAPCSOLOK else "night") + (str(n) if n > 1 else "p" if not n else "") + ".sym")
    subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "-i" + B, "-i" + LIB, "-i" + HERE, "--raw=" + raw, "--sym=" + sym, "-DRESZ=%d" % n,
                           os.path.join(HERE, "proba.asm")] + KAPCSOLOK, cwd=B)
    jel = dict(q.split(": EQU ") for q in open(sym).read().splitlines() if ": EQU " in q)
    a, o = (int(jel[x], 16) for x in ("start", "OVL"))
    d = open(raw, "rb").read()
    k = a - (0x19EF - 144)
    return d[k:k + o - a], d[k + o - a:], d


ERTEKEL = [(100, "PERFECT! +10000", 14), (90, "STORM ACE!", 14), (75, "WELL DONE, WISP", 10), (55, "NOT BAD, PILOT", 11), (35, "THEY GOT AWAY", 13), (0, "WAKE UP, PILOT!", 15)]
ej = "0123456789% " + "".join(sorted(set("".join(q[1] for q in ERTEKEL) + "DESTROYED") - set("0123456789% ")))
szazalek = np.array([[c == "#" for c in q] for q in "....... ##...#. ##..##. ...##.. ...##.. ..##... .##.... .##.... ##..##. #...##. .......".split()])
be = lambda s: ", ".join(str(ej.index(c)) for c in s)
ki("ertekel.inc", "er_cim:     db %s\ner_t2:\n" % be("DESTROYED    %") + "".join(        # határ, első hely, X, színek, szöveg
    "            db %d, %d, %d, 255, %d, %d\n%s            db %s, 255\n" % (
        h, 15 + (15 - len(s)) // 2, 60 + 4 * ((15 - len(s)) % 2), c * 17, {14: 6, 10: 2, 11: 3, 13: 5, 15: 7}[c] * 17, "er_100:\n" if h == 100 else "", be(s))
    for h, s, c in ERTEKEL) + "er_betuk:\n" + "".join("            db %s\n" % ", ".join(map(str, np.packbits(szazalek if c == "%" else betu.BETU[c], axis=1).ravel())) for c in ej))
ki("betuk.bin", betu.bitek())                   # a ranglista: saját program, a cas végén utazik
FEJ = zx7.compress(fejlec.bajtok())           # a vége az első pálya fájljában, a mozgás mögött
ki("tabla.zx7", FEJ[:-512])
lang = grafika.langok(cimkep, *LANGOK)            # a címkép két lángja, kétszer két méretben
ki("lang.zx7", zx7.compress(b"".join(csempe.negyes(k).ljust(256, b"\0") for k in lang)))
ki("csillan.zx7", zx7.compress(b"".join(csempe.negyes(k).ljust(256, b"\0") for k in grafika.csillan())))
ki("demo.zx7", zx7.compress(b"".join(csempe.negyes(k).ljust(256, b"\0") for k in grafika.kis_felirat("DEMO MODE", betu.BETU, (15, 14, 6)))))
ki("tabla_zene.inc", dal.tabla().asm("tabla") + "\n")
kozos_t, ranglista, _ = fordit(9)
jel = dict(q.split(": EQU ") for q in open(os.path.join(B, ("meres" if KAPCSOLOK else "night") + "9.sym")).read().splitlines() if ": EQU " in q)
MOZGAS, ranglista = ranglista[0x1800:], ranglista[:int(jel["tabla_v"], 16) - int(jel["OVL"], 16)]      # (anim.asm: az első pálya fájljában)
print("ranglista: a mozgása %d bájt" % len(MOZGAS))
assert len(MOZGAS) <= 2048
MOZGAS = MOZGAS.ljust(2048, b"\0") + fejlec.bajtok(feny=True) + FEJ[-512:]
assert len(MOZGAS) == 8192
# a titkos zenehallgató: név, zene (a közös programban lévőnek a címkéje)
ZENEK = [("NIGHT LIGHTNING", "hz_intro")] + [(p[4], p[3]["zene"]) for p in PALYAK] + [
    ("ESCAPE", dal.szokes()), ("ENDING", dal.befejezes()), ("HIGH SCORES", dal.tabla()), ("RED ALERT", "hz_riado")] + [
    (n, p[3]["fonok"]) for n, p in zip(("THE WARDEN", "THE OREBREAKER", "THE LEVIATHAN", "THE HAMMERWORKS", "HEART OF STORM"), PALYAK)] + [
    ("LEVEL CLEAR", "hz_gyoz"), ("GAME OVER", dal.vege())]
ZN_ITT = 0xD00                                              # a fájlban a program után jönnek a tömörített dalok, 256 bájtos határon
OVL_CIM = [int(q.split("EQU")[1], 16) for q in open(os.path.join(B, ("meres" if KAPCSOLOK else "night") + "9.sym")) if q.startswith("OVL:")][0]
GAMEOVER = beszed.gameover(dal_bajtok(dal.vege(), OVL_CIM + 0x600))[0]
dalok = b""
for i, (n, z) in enumerate(ZENEK):
    if not isinstance(z, str):
        d = dal_bajtok(z, OVL_CIM + 0x1800)
        c = zx7.compress(d)
        assert len(d) <= 2048 and len(c) <= 2048
        ZENEK[i] = n, (ZN_ITT + len(dalok)) // 256
        dalok += c.ljust(-(-len(c) // 256) * 256, b"\0")
ki("zenek.inc", "".join('            db " %s", 0\n' % n.ljust(15) for n, _ in ZENEK) + "zn_dalok:\n" + "".join(
    "            dw %s\n" % (z) for _, z in ZENEK))
ki("radio.zx7", zx7.compress(fejlec.bajtok(szavak=("WISP", "RADIO"), X=55, szokoz=8, koz=4)))
with open(os.path.join(B, "tabla.bin"), "wb") as f:
    f.write(ranglista)
ki("ranglista.zx7", zx7.compress(ranglista))
print("ranglista: %d bájt" % len(ranglista))
kozos, _, cas = fordit(0)
assert kozos == kozos_t
k, o, _ = fordit(8)
assert k == kozos
assert len(o) <= ZN_ITT and len(dalok) <= 16384 - ZN_ITT
radio = o.ljust(ZN_ITT, b"\0") + dalok
print("nlmusics.lvl: a program %d, a dalok %d" % (len(o), len(dalok)))
with open(os.path.join(B if KAPCSOLOK else HERE, "nightlightning.cas"), "wb") as f:
    f.write(cas)
print("nightlightning.cas: %d bájt; a közös program %d, a címképernyő %d bájt" % (len(cas), len(kozos), len(_)))
with ProcessPoolExecutor(4) as tobb:
    rajzok = list(tobb.map(szamol, range(1, len(PALYAK) + 1)))
    print("nlmusics.lvl: %d bájt" % fajl("nlmusics.lvl", radio.ljust(16384, b"\0"), tobb))
    for n, (v, f, h, z, _) in enumerate(PALYAK, 1):
        ki("palya.inc", rajzok[n - 1][3][1] + "hullam:\n" + "".join("            db %d, %d, %d\n" % q for q in h()) + "\n".join(d.asm(k) for k, d in z.items()) + "\n")
        tar, veg = palyafajl(rajzok[n - 1], v, f)
        k, o, _ = fordit(n)
        assert k == kozos, "a közös rész eltér"
        adat = tar + o.ljust(8192, b"\0") + veg
        if n == 1:                              # a mozgó csempék helye itt üres: ez a fájl mindig betöltődik
            assert not any(adat[-16384:])
            i = vilag.SOR // S * 0xA000 + 32768 + 0x6000     # a bemondás előtt: a ranglista mozgása
            assert not any(adat[i:i + 8192])
            adat = adat[:i] + MOZGAS.ljust(8192, b"\0") + adat[i + 8192:-16384] + GAMEOVER
        assert len(adat) == 32 * 16384, len(adat)
        nev = "nllevel%d.lvl" % n
        print("%s: %d bájt, a saját programja %d" % (nev, fajl(nev, adat, tobb), len(o)))
    sz = vegso.szoveg_asm().split("\n")
    i = sz.index("vs_stab:") + 2 + hajout.helye()       # ennek a sornak a beúszásakor indul a Wisp (a pontszám két sor)
    ki("vegso.inc", "\n".join(sz[:i] + ["vh_sor:"] + sz[i:]) + hajout.asm())
    ki("vegso_zene.inc", dal.szokes().asm("szokes") + "\n" + dal.befejezes().asm("vege_z") + "\n")
    k, o, _ = fordit(len(PALYAK) + 1)
    assert k == kozos
    assert len(o) <= 8192, len(o)
    adat = vegso.fajl(o)
    assert len(adat) == 32 * 16384, len(adat)
    print("nlending.lvl: %d bájt, a saját programja %d" % (fajl("nlending.lvl", adat, tobb), len(o)))
