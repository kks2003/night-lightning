"""Zene- és effektfordító a hang.inc-hez: kotta szövegből -> build/hang_adat.inc

    from hang import Dal, ir
    dal = Dal(tempo=51, mintak={"a": "@0 C4/2 E4 G4 -", ...}, szolamok=("a a b", "c", "d", "ritmus"))
    ir("build/hang_adat.inc", dalok={"zene": dal}, hangszerek=[...], dobok=[...], effektek={...})

Kotta: `C4/2` hang és hossza lépésben (a hossz megmarad a következő hangra), `C#4`, `Bb3`, `-` szünet,
`@1` hangszer. A negyedik szólam a dobok: `0`, `1`, ... a dob sorszáma, `-` szünet. A tempo lépés /
képkocka * 256 (51: tizenhatodokkal 150 BPM). A szólamok a mintákat sorolják; `|` után a végtelen ismétlés
része jön (nélküle az egész ismétlődik), a végén `.`: a szólam egyszer szól.
Hangszer: (burkoló, SID, OPL): a burkoló hangerők (0..15) képkockánként, az utolsó kitart;
SID: vezérlőbájt, AD, SR, impulzusszélesség / 256, 0 (1: a hangerőt itt is a burkoló adja); OPL: 20, 40, 60, 80, E0, 23, 63, 83, E3, C0.
Negyedik, elhagyható tag: arpeggio, félhangok, pl. (0, 4, 7): 2 képkockánként a következő fokra lép.
Dob, effekt: (hang, hangerő, képkockák) hármasok, a hang "C4" vagy zajnál "z60"; effektnél elöl a fontosság."""
import re

FELSO = 90                                  # a legmagasabb hang (1 = C1)
KULON = []                                  # a hangsoron kívüli magasságok (Hz): a kottában f602
ALAP = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hang(s):
    if s[0] == "f":
        if int(s[1:]) not in KULON:
            KULON.append(int(s[1:]))
        return FELSO + 1 + KULON.index(int(s[1:]))
    m = re.fullmatch(r"([A-G])([#b]?)(\d)", s)
    if not m:
        raise ValueError("nem hang: " + s)
    n = ALAP[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]] + 12 * (int(m[3]) - 1) + 1
    if not 1 <= n <= FELSO:
        raise ValueError("kívül esik: " + s)
    return n


def tablak():
    out = {k: [0] for k in ("int", "sn", "gc", "saa", "sid", "opl")}

    def oktav(f, lo):
        while f < lo:
            f *= 2
        return f
    for f in [440 * 2 ** ((n + 23 - 69) / 12) for n in range(1, FELSO + 1)] + KULON:
        out["int"].append(round(4096 - 195312.5 / oktav(f, 48)))
        out["sn"].append(round(3579545 / 32 / oktav(f, 110)))
        out["gc"].append(round(3125000 / 32 / oktav(f, 96)))
        okt = next(o for o in range(8) if 15625 * 2 ** o / f >= 256)
        out["saa"].append(okt << 8 | 511 - round(min(511, 15625 * 2 ** okt / f)))
        out["sid"].append(min(65535, round(f * 2 ** 24 / 985337)))
        blk = next(b for b in range(8) if f * 2 ** (20 - b) / 49716 < 1023)
        out["opl"].append((0x20 | blk << 2) << 8 | round(f * 2 ** (20 - blk) / 49716))
    return out


class Dal:
    def __init__(self, tempo, mintak, szolamok):
        self.tempo, self.mintak, self.szolamok = tempo, mintak, szolamok

    def minta(self, nev, dob):
        """-> (bájtok, hossz lépésben)"""
        out, hossz, teljes = [], 1, 0
        for t in self.mintak[nev].split():
            if t[0] == "@":
                out.append(0x80 + int(t[1:]))
                continue
            h, _, d = t.partition("/")
            hossz = int(d) if d else hossz
            assert 1 <= hossz <= 255
            out += [0 if h == "-" else int(h) + 1 if dob else hang(h), hossz]
            teljes += hossz
        return out, teljes

    def asm(self, nev):
        sor = ["hz_%s: db %d\n            dw %s" % (nev, self.tempo, ", ".join("hz_%s_%d" % (nev, i) for i in range(4)))]
        kellenek, hosszak = {}, []
        for i in range(4):
            sz = self.szolamok[i] if i < len(self.szolamok) else ""
            sor.append("hz_%s_%d:" % (nev, i))
            egyszer = sz.endswith(".") or not sz
            eleje, _, ism = sz.rstrip(".").rpartition("|")
            ossz = 0
            for m in eleje.split():
                kellenek[m, i == 3] = 1
                sor.append("            db 0F0h\n            dw hz_%s_%s" % (nev, m))
            sor.append(".ism:")
            for m in ism.split():
                kellenek[m, i == 3] = 1
                ossz += self.minta(m, i == 3)[1]
                sor.append("            db 0F0h\n            dw hz_%s_%s" % (nev, m))
            sor.append("            db 0FEh" if egyszer else "            db 0FFh\n            dw .ism")
            hosszak.append(ossz)
        for m, dob in kellenek:
            sor.append("hz_%s_%s: db %s, 0F1h" % (nev, m, ", ".join(map(str, self.minta(m, dob)[0]))))
        print("dal %s: az ismétlődő rész szólamonként %s lépés" % (nev, hosszak))
        return "\n".join(sor)


def kockak(lista):
    out = []
    for h, v, n in lista:
        if h == "*":                          # innen a hangeffekt fontossága 2
            out.append(254)
            continue
        kod = 0x80 | int(h[1:]) if h[0] == "z" else hang(h)
        while n > 0:
            out += [kod, (min(n, 16) - 1) << 4 | v]
            n -= 16
    return ", ".join(map(str, out + [255]))


def ir(fajl, dalok, hangszerek, dobok, effektek, dalfajl=None, dobok_sid=()):
    """dalfajl: a dalok külön fájlba, ha máshová (például belapozandó memóriába) kerülnek
    dobok_sid: dobonként (vezérlőbájt, frekvencia / 256, SR) képkockánként, legalább olyan hosszan, mint a dobok-ban"""
    sor = ["; hang.py írta, ne szerkeszd"]
    for k, t in tablak().items():
        if k != "sid":
            sor.append("            IFNDEF CSAK_SID")
        sor.append("hp_%s:" % k)
        sor += ["            dw " + ", ".join(map(str, t[i:i + 12])) for i in range(0, len(t), 12)]
        if k != "sid":
            sor.append("            ENDIF")
    sor.append("hang_burkok: dw " + ", ".join("hb_%d" % i for i in range(len(hangszerek))))
    arp = [h[3] if len(h) > 3 else () for h in hangszerek]
    sor.append("hang_arp: dw " + ", ".join("ha_%d" % i if a else "0" for i, a in enumerate(arp)))
    sor += ["ha_%d: db %d, %s" % (i, len(a), ", ".join(str(x & 255) for x in a)) for i, a in enumerate(arp) if a]
    assert len(hangszerek) <= 64
    megvan = {}                                 # az egyforma burkolókból egy elég
    for i, (b, *_) in enumerate(hangszerek):
        if tuple(b) in megvan:
            sor.append("hb_%d equ hb_%d" % (i, megvan[tuple(b)]))
            continue
        megvan[tuple(b)] = i
        sor.append("hb_%d: db %d, %s" % (i, len(b) - 1, ", ".join(map(str, b))))
    sor.append("hang_sid:")
    sor += ["            db " + ", ".join(map(str, s)) for _, s, *_ in hangszerek]
    sor.append("            IFNDEF CSAK_SID")
    sor.append("hang_opl:")
    sor += ["            db " + ", ".join(map(str, o)) for _, _, o, *_ in hangszerek]
    sor.append("hang_opl_eff: db 21h, 1Ah, 0F0h, 0Fh, 0, 21h, 0F0h, 0Fh, 0, 0Ah")
    sor.append("hang_opl_zaj: db 0Fh, 00h, 0F0h, 0Fh, 0, 01h, 0F0h, 0Fh, 0, 0Eh")
    sor.append("            ENDIF")
    sor.append("hang_dobok: dw " + ", ".join("hd_%d" % i for i in range(len(dobok))))
    sor += ["hd_%d: db %s" % (i, kockak(d)) for i, d in enumerate(dobok)]
    sor.append("hang_dobok_sid: dw " + ", ".join("hds_%d" % i if i < len(dobok_sid) else "0" for i in range(len(dobok))))
    for i, d in enumerate(dobok_sid):
        assert len(d) >= sum(n for _, _, n in dobok[i])
        sor.append("hds_%d: db %s, 255" % (i, ", ".join(str(x) for k in d for x in k)))
    sor.append("hang_effektek: dw " + ", ".join("he_%s" % n for n in effektek))
    for i, (n, (fontos, adat)) in enumerate(effektek.items()):
        sor.append("EFF_%s equ %d\nhe_%s: db %d, %s" % (n.upper(), i, n, fontos, kockak(adat)))
    dal = [d.asm(n) for n, d in dalok.items()]
    if dalfajl:
        with open(dalfajl, "w") as f:
            f.write("\n".join(dal) + "\n")
    else:
        sor += dal
    with open(fajl, "w") as f:
        f.write("\n".join(sor) + "\n")
