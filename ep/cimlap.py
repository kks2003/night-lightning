"""A menü (NIGHT7.DAT): címkép, ranglista, és a szünet feliratai a 2dfx-re"""
import os
import re
import subprocess

import numpy as np
from PIL import Image

import befejezes
import betu
import fejlec
import grafika as g
import vilag
from domborzat import T
from palyak import B, EP, HERE, NEVEK, PALYAK, dal, db, kartya, nick

PROBA = os.path.join(HERE, "..", "proba")
VILLAM, FOKOZAT, KERDES, FEJLEC, FEHER, SOROK = 0x8000, 0x9000, 0xA000, 0xB000, 0xDC00, 0xE000
CSILLAG, SPR, ALLANDO = 0x020000, 0x200000, 0x6B0000        # az ALLANDO-t egyik pálya sem írja felül: szünet, az 1. pálya neve
SOR_DB = 11                                                 # szövegsorok: oszlopnevek, nyolc helyezés, üzenet; a zenehallgatóé 11
SAV, RFEJLEC = SOROK + SOR_DB * 0x800, SOROK + SOR_DB * 0x800 + 11 * 0x400
LANGOK = 105, 151, 92                                       # mint a ../proba/build.py-ban
IZZIK = [0, 1, 2, 3, 14, 5, 14, 7, 8, 11, 10, 11, 14, 13, 15, 15]


def resze(hossz, *reszek):
    """(hely, adat) párok egy tömbben, a többi átlátszó"""
    k = bytearray(b"\x88" * hossz)
    for h, d in reszek:
        assert k[h:h + len(d)] == b"\x88" * len(d), hex(h)
        k[h:h + len(d)] = d
    return bytes(k)


def halvany(k):
    """a nem kijelölt választás: a sárgából szürke"""
    k = np.asarray(k).copy()
    k[k == 14] = 7
    k[k == 6] = 3
    return k


def rajzok():
    cim = np.array(Image.open(os.path.join(PROBA, "title.png"))).astype(np.uint8)
    lang, k = g.langok(cim, *LANGOK), np.full((240, 256), T, np.uint8)
    k[:len(cim)] = cim
    izzo = np.array(IZZIK, np.uint8)[k]
    f = lambda q: befejezes.felek(np.asarray(q, np.uint8))  # noqa: E731
    fok = [g.fokozat(s, (15, a, {10: 2, 11: 3, 12: 4, 14: 6}[a]), "NORMAL" if i < 3 else "YES")
           for i, (s, a) in enumerate((("EASY", 10), ("NORMAL", 11), ("HARD", 12), ("NO", 11), ("YES", 14)))]
    savok = []                                              # a zenehallgató oszlopai, 0-10 magasan
    for h in range(11):
        o = np.full((40, 40), T, np.uint8)
        for i in range(10):
            o[36 - 4 * i:39 - 4 * i] = 1 if i >= h else 10 if i < 5 else 14 if i < 8 else 12
        savok.append(kartya(o))
    egy = resze(RFEJLEC + 0x1600, *[(SAV + i * 0x400, q) for i, q in enumerate(savok)],
                (RFEJLEC, b"".join(f(fejlec.fejlec(szavak=("WISP", "RADIO"), X=55, szokoz=8, koz=4)))), (0, b"".join(f(k))), (VILLAM, kartya(izzo[60:108, 4:68]) + kartya(izzo[60:108, 190:254])),
                *[(FOKOZAT + i * 0x300, kartya(q)) for i, q in enumerate(fok)], (KERDES, kartya(np.hstack(g.felirat("QUIT GAME?", 1, 8, (15, 14, 6), 144)))),
                (FEJLEC, b"".join(f(fejlec.fejlec()) + f(fejlec.fejlec(feny=True)))), (FEHER, kartya(np.full((2, 128), 15))))
    spr = [np.asarray(q, np.uint8) for q in PALYAK[0][0].spriteok()]
    spr[48:52], spr[56:60] = g.csillan(), lang
    ny = np.full((21, 24), T, np.uint8)                     # a kijelölt sor nyila
    for d, (dy, dx) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1), (0, 0))):
        for y in range(13):
            h = 2 * (6 - abs(y - 6)) + 2
            ny[3 + y + dy, 6 + dx:6 + dx + h] = (15 if y < 3 else 14 if y < 9 else 6) if d == 4 else 0
    sz, c, m = (np.hstack(g.felirat(*q)) for q in (("PAUSE", 2, 8, (15, 13, 5)), ("CONTINUE", 1, 8, (15, 14, 6)), ("MAIN MENU", 1, 5, (15, 14, 6))))
    nev = [np.hstack(q) for q in (g.felirat("LEVEL 1", 2, 8, (15, 14, 6), 96), g.felirat("DEAD COLONY", 1, 8, (15, 11, 3), 144))]
    assert len(NEVEK) == len(PALYAK)
    allando = resze(0x2400, *[(i * 0x400, kartya(q)) for i, q in enumerate((sz, c, halvany(c), m, halvany(m), ny))], (0x1800, kartya(nev[0])), (0x1C00, kartya(nev[1])))
    return [(0, egy), (CSILLAG, b"".join(b"".join(f(q)) for q in befejezes.csillagok())),
            (SPR, b"".join(kartya(q).ljust(256, b"\x88") for q in spr)), (ALLANDO, allando)]


def hatterek():
    """a NICK képe: soronként egy szín (a menü alatt minden képsor ugyanaz a sor)"""
    return nick(np.repeat(np.arange(16)[:, None] % 16, 128, 1)).ljust(15360, b"\0") + dalok()[0].ljust(2 * 15360, b"\0")


DAL_ITT = 0x4800                                            # radio.inc


def dalok():
    """a zenehallgató: (a 2. háttér helyére kerülő dalok, a nevek és a címek)"""
    lista = [("NIGHT LIGHTNING", "hz_intro")] + [(p[5], p[3]) for p in PALYAK] + [
        ("ESCAPE", dal.szokes), ("ENDING", dal.befejezes), ("HIGH SCORES", "hz_tabla"), ("RED ALERT", "hz_riado")] + [
        (n, p[4]) for n, p in zip(("THE WARDEN", "THE OREBREAKER", "THE LEVIATHAN", "THE HAMMERWORKS", "HEART OF STORM"), PALYAK)] + [
        ("LEVEL CLEAR", "hz_gyoz"), ("GAME OVER", "hz_vege")]
    o, hol = b"", []
    for _, z in lista:
        if isinstance(z, str):
            hol.append(z)
            continue
        with open(os.path.join(B, "dal.asm"), "w") as f:
            f.write("            org %d\n%s\n" % (DAL_ITT, z().asm("dal")))
        subprocess.check_call(["sjasmplus", "--nologo", "--msg=war", "--raw=" + os.path.join(B, "dal.bin"), os.path.join(B, "dal.asm")])
        d = open(os.path.join(B, "dal.bin"), "rb").read()
        assert len(d) <= 0x5000 - DAL_ITT
        hol.append(str(0x8000 + len(o)))
        o += d
    assert len(o) <= 15360 - 2048, len(o)                   # (mindig 2 KB-ot másol)
    return o, "zn_nevek:\n" + "".join('            db " %s", 0\n' % n.ljust(15) for n, _ in lista) + "zn_dalok:\n" + "".join("            dw %s\n" % q for q in hol)


def demo():
    """a DEMO MODE három sprite-ja, az 1. pálya cserélhető részébe"""
    return "demo_kep:\n" + db(b"".join(kartya(k).ljust(256, b"\x88") for k in g.kis_felirat("DEMO MODE", betu.BETU, (15, 14, 6))))


def kivag(s, a, b=None):
    i = s.index(a)
    return s[i:s.index(b, i) if b else len(s)]


def csere(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a)
    return s.replace(a, b)


def olvas(nev):
    return open(os.path.join(PROBA, nev), encoding="utf-8").read()


SZIN = {0xFF: 15, 0x55: 15, 0x51: 11, 0x11: 3, 0x01: 1, 0x41: 9, 0: 0}      # a TVC színbájtja -> szín


def forras():
    """a TVC menüjének gépfüggetlen részei"""
    t, a, p = olvas("tabla.asm"), olvas("anim.asm"), olvas("proba.asm")
    # ---- a ranglista: a pont helye, a név beírása
    k = kivag(t, "; HL = négy színsáv", "uzenet:") + kivag(t, "; A = hányadik -> IX", "; A = hányadik -> DE = a sora a képen")
    s = kivag(t, "; az A. sor kiírása", "; a lista a pendrive-ra")
    s = csere(s, "            ld a, (melyik)\n            call sor_de\n            ld hl, sorv\n            jp szoveg\n",
              "            ld hl, sorv\n            ld a, (melyik)\n            inc a\n            jp szoveg\n")
    s = csere(s, "            ld a, (palya)\n            inc a\n", "            ld a, (volt_palya)\n            inc a\n")
    i, j = s.index(".bot:       ld a, (0B11h)"), s.index(".bill:      ld hl, botv")
    s = s[:i] + ".bot:       call bot_be\n            ld d, a\n" + s[j:]
    s = csere(s, "            ldir\n.k:         call nev_ki\n", "            ldir\n            ld a, (uj)\n            call sor_ki\n.k:         call nev_ki\n")
    k += s + "            jp ment\n" + kivag(t, "nev_hl:     ld a, (uj)", "; a név a helyére, a kurzor villog")
    v = kivag(t, "kurz:       db 0", "            include \"betu.asm\"")
    k += re.sub(r"(szin_\w+: +db|EDUP\n|DUP SC_DB - 1\n +db) ([0-9A-Fh, ]+)", lambda m: m[1] + " " + ", ".join(
        str(EP[int(q.strip()[:-1], 16) & 15] * 17) for q in m[2].split(",")), v)
    # ---- betűk
    b = kivag(olvas("betu.asm"), "; A = jel, DE = hová", "sorok_t:")
    b = csere(b, ".p2:        ld (de), a\n", ".p2:        rrca                    ; a 2dfx-en az alsó fél bájt a bal képpont\n            rrca\n            rrca\n            rrca\n            ld (de), a\n")
    k += b + "sorok_t:    db 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3\nszin:       ds 4\nbetuk:\n" + db(betu.bitek())
    # ---- a ranglista mozgása
    a = a[a.index("; egy képkocka a kész táblázattal"):]
    i, j = a.index("vi_kep:     ld hl, (an_p)"), a.index("; véletlen út fentről lefelé")
    m = a[i:j]
    m = m[:m.index("            push bc\n")] + "            ld a, c\n            ld (eg), a\n            call fej_be\n" + m[m.index("            ld a, b\n            or a\n"):m.index("vi_elozo:")]
    a = a[:i] + csere(m, "            jr z, an_kesz\n", "            jp z, an_kesz\n") + a[j:]
    a = re.sub(r"(vi_(?:nagy|tavol): +db) ([^\n]+)", lambda m: m[1] + " " + ", ".join(
        str(SZIN[int(q.strip().rstrip("h"), 16 if q.strip().endswith("h") else 10)]) if i % 2 else q.strip() for i, q in enumerate(m[2].split(","))), a)
    k += a
    # ---- a címkép: lángok, villám, csillogás
    c = kivag(p, "S_LANG      equ 3", "csill_kep:  incbin")
    i, j = c.index("            ld de, 4A00h\n"), c.index(".cs:        ld hl, cs_ido")
    c = c[:i] + """            cp 0C0h
            jr c, .eg
            and 1                   ; 0C1h: a két villám izzik, 0C0h: vissza
            rrca
            ld (cim_izzo), a
            jr z, .eg
            add a, 20h
            ld (cim_izzo + 7), a
            jr .cs
.eg:        ld (eg), a
            or a
            jr nz, .cs
            ld a, (cim_izzo)        ; (a második a jobb oldalon van)
            or a
            jr nz, .cs
            ld (cim_izzo + 7), a
""" + c[j:]
    c = re.sub(r"(vi_t: +db) ([^\n]+)", lambda m: m[1] + " " + ", ".join(
        q.strip() if q.strip().startswith("0C") else str(SZIN[int(q.strip().rstrip("h"), 16)]) for q in m[2].split(",")), c)
    return (k + "LANG_X1     equ %d\nLANG_X2     equ %d\nLANG_Y      equ %d\nS_CSILL     equ 5\n" % LANGOK + c)


def adat():
    s = "".join("%-11s equ %d\n" % (n, v) for n, v in (("CSILL_C", CSILLAG >> 8), ("IZZO_C", VILLAM >> 8), ("FOK_C", FOKOZAT >> 8), ("KERD_C", KERDES >> 8),
                                                        ("FEJ_C", FEJLEC >> 8), ("FEHER_C", FEHER >> 8), ("SOR_C", SOROK >> 8), ("SAV_C", SAV >> 8), ("RFEJ_C", RFEJLEC >> 8)))
    for n, c in (("szin", (11, 11, 3, 3, 15, 15, 15, 7, 14, 14, 6, 6, 15, 14, 14, 12)), ("kek", (15, 11, 11, 3)), ("lila", (15, 13, 13, 5))):
        s += "zn_%s:\n" % n + db(bytes(EP[q] * 17 for q in c))
    return s + dalok()[1] + "keret_t:\n" + db(bytes([0, 73, 146, 219, 36, 109, 182, 255][c] if c < 8 else c - 8 for c in EP)) + dal.intro().asm("intro") + "\n" + dal.tabla().asm("tabla") + "\n"
