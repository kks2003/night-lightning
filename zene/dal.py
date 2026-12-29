"""Night Lightning – a pályák zenéje, saját szerzemény. Az első a Dead Colony; a második (Crystal Shafts) lejjebb.

Egy lépés tizenhatod = 4 képkocka, egy nyolcad 8: 187,5 negyed/perc. d-moll, ütemenként 16 lépés.
Felépítés: bevezető (4 ütem) | A (8) A2 (8) B (8) C, félhangos emelkedés (4)."""
import re

import hang

TEMPO = 64
OPL = [(0x21, 0x1A, 0xF3, 0x25, 0, 0x21, 0xF2, 0x26, 0, 0x08), (0x21, 0x20, 0xF5, 0x57, 0, 0x22, 0xF5, 0x57, 0, 0x04),
       (0x21, 0x14, 0xF4, 0x47, 0, 0x21, 0xF4, 0x47, 0, 0x0A)]
LEAD = [11, 11, 10, 10, 9, 9, 8, 8, 7, 7, 6]
BASSZUS = [15, 15, 14, 13, 12, 11, 9, 7]
# burkoló, SID (vezérlő, AD, SR, impulzusszélesség, 0), OPL
hang.hang("f602")                       # az ir() előtt legyen meg
SZIR_B = [15] * 40 + [14] * 6 + [11] * 4 + [8] * 6 + [4] * 4 + [2] * 2 + [0]


def siklas(hangok):
    """két képkockánként a következő hang, az A4-hez képest, a hang újraindítása nélkül"""
    return tuple(hang.hang(h) - hang.hang("A4") for h in hangok.split())


HANGSZEREK = [
    (LEAD, (0x41, 0x1A, 0x88, 7, 0), OPL[0]),                       # 0 dallam: telt, lágyabb négyszög
    ([8, 7, 6, 5, 4], (0x11, 0x08, 0x88, 0, 0), OPL[1]),            # 1 második dallam: háromszög
    (BASSZUS, (0x21, 0x08, 0xA3, 0, 0), OPL[2]),                    # 2 basszus: fűrész
    (BASSZUS, (0x41, 0x08, 0xA3, 6, 0), OPL[2]),                    # 3 a basszus párja: négyszög, a dob nem vágja el
    ([9, 9, 8, 7, 6, 5, 4, 3], (0x41, 0x07, 0x54, 4, 0), OPL[1]),   # 4 a címzene törtakkordja: pengő, keskeny négyszög
    # 5-7 a riadó szirénája: két, 40 Hz-re egymás mellett sikló háromszög (ettől berreg) és egy álló 602 Hz-es hang
    (SZIR_B, (0x11, 0x20, 0xF4, 0, 1), OPL[0], siklas("G#4 E5 F5 G#5 " + "f921 " * 16 + "G#5 F5 A4 G#4 G#4 G#4 A4 A4 A4 A4 A4 A4")),
    (SZIR_B, (0x11, 0x20, 0xF4, 0, 1), OPL[0], siklas("F#4 D5 E5 G5 " + "A5 " * 16 + "G5 E5 G#4 F#4 F#4 F#4 G4 G4 G4 G4 G4 G4")),
    ([9] * 40 + [8] * 10 + [7] * 8 + [4] * 4 + [2] * 3 + [0], (0x41, 0x30, 0x94, 2, 1), OPL[0]),
]
DOBOK = [
    [("G3", 15, 1), ("C3", 13, 1), ("F2", 10, 1)],                  # 0 lábdob
    [("z62", 13, 1), ("z56", 9, 2)],                # 1 pergő
    [("z78", 7, 1)],                                                # 2 cin
]
# vSID: képkockánként más hullámforma (81h zaj, 41h négyszög, 11h háromszög), frekvencia / 256, SR
DOBOK_SID = [
    [(0x81, 0x40, 0xF0), (0x41, 0x0E, 0xF0), (0x11, 0x0A, 0xF0), (0x11, 0x07, 0xF0), (0x11, 0x05, 0xC0), (0x11, 0x04, 0x70)],
    [(0x81, 0x70, 0xF0), (0x41, 0x10, 0xF0), (0x81, 0x48, 0xE0), (0x81, 0x40, 0xA0), (0x81, 0x3C, 0x60), (0x81, 0x38, 0x20)],
    [(0x81, 0xF0, 0x80), (0x81, 0xF0, 0x30)],
]
EFFEKTEK = {
    # csattanás, aztán egyre mélyebb, hullámzó moraj; a "*" után már csak 2-es fontosságú: egy robbanás elvághatja
    "arc": (5, [("z80", 15, 1), ("C6", 14, 1), ("z72", 15, 2), ("z57", 15, 2), ("z40", 11, 1), ("z60", 15, 2), ("z46", 13, 2),
                ("z34", 15, 5), ("*", 0, 0), ("z30", 14, 6), ("z32", 11, 4), ("z28", 13, 8), ("z29", 9, 6), ("z26", 11, 9),
                ("z25", 7, 12), ("z24", 4, 14), ("z24", 2, 10)]),
    "loves": (1, [("E6", 8, 1), ("A5", 7, 1), ("D5", 5, 1)]),
    "robban": (3, [("z60", 13, 2), ("z44", 12, 3), ("z34", 9, 4), ("z28", 5, 5)]),
    "felho": (2, [("z70", 6, 4), ("z74", 5, 4), ("z70", 3, 4)]),
    "dorges": (5, [("z76", 15, 2), ("z50", 9, 3), ("z70", 15, 2), ("z57", 15, 3), ("z40", 11, 2), ("z60", 15, 2), ("z44", 14, 4),
                   ("z34", 15, 8), ("*", 0, 0), ("z30", 14, 8), ("z32", 11, 5), ("z28", 14, 10), ("z29", 9, 7), ("z26", 12, 12),
                   ("z27", 7, 8), ("z25", 9, 14), ("z24", 5, 16), ("z24", 3, 16)]),
    "scatter": (1, [("z74", 9, 1), ("C5", 8, 1), ("z66", 6, 2)]),
    "raketa": (1, [("z50", 7, 2), ("z58", 7, 2), ("z66", 5, 3)]),
    "talal": (1, [("z78", 8, 1), ("A4", 7, 1)]),
    "fegyver": (4, [("D5", 11, 3), ("A5", 12, 3), ("D6", 13, 3), ("F6", 13, 5), ("F6", 7, 4)]),
    "serul": (5, [("z40", 15, 3), ("D4", 14, 3), ("Bb3", 13, 3), ("z34", 11, 4), ("F3", 9, 5)]),
    "kristaly": (3, [("z88", 12, 1), ("C7", 13, 1), ("z82", 9, 1), ("G6", 11, 1), ("E7", 9, 2), ("B6", 6, 2), ("G6", 3, 3)]),
    "tukor": (2, [("E6", 12, 1), ("B6", 13, 1), ("E7", 10, 2), ("B6", 6, 3), ("E7", 3, 3)]),
    "csobb": (2, [("z84", 10, 1), ("z70", 12, 2), ("z62", 10, 3), ("z66", 8, 3), ("z56", 7, 4), ("z60", 4, 5), ("z52", 3, 5)]),
    "pres": (3, [("z88", 14, 1), ("z40", 15, 2), ("E3", 13, 1), ("z34", 13, 3), ("z72", 6, 2), ("z28", 9, 4), ("z60", 3, 3)]),
    "kapu": (2, [("z88", 10, 1), ("A2", 11, 1), ("z80", 9, 1), ("A2", 10, 1), ("z84", 8, 1), ("Bb2", 9, 2), ("z76", 5, 2), ("A2", 5, 2)]),
    "pancel": (0, [("z88", 6, 1), ("E6", 4, 1)]),
    "hajo": (6, [("z66", 15, 4), ("z48", 15, 6), ("z38", 14, 8), ("z30", 11, 10), ("z26", 7, 12), ("z24", 4, 12)]),
}

A = """D5/6 A4/2 D5/2 F5/4 E5/2       D5/4 C5/2 A4/2 -/2 A4/2 C5/2 E5/2
       F5/6 D5/2 F5/2 G5/2 F5/2 D5/2  E5/8 G5/4 E5/4 """
A1 = A + """A5/6 F5/2 D5/4 F5/4           C6/6 A5/2 F5/4 A5/4
            Bb5/4 A5/2 G5/4 D5/2 G5/4     A5/8 C#5/4 E5/4"""
A2 = A + """G5/6 A5/2 Bb5/4 D6/4          C#6/6 A5/2 E5/4 A5/4
            D6/12 A5/4                    F5/2 E5/2 D5/8 -/4"""
B = """C6/8 A5/2 C6/2 F5/4            G5/6 E5/2 G5/2 C6/2 Bb5/2 G5/2
       Bb5/8 A5/2 G5/2 D5/4           F5/6 A5/2 D5/8
       D5/2 F5/2 Bb5/4 A5/4 F5/4      E5/2 G5/2 C6/4 Bb5/4 G5/4
       A5/6 C#6/2 E6/8                E6/2 D6/2 C#6/2 Bb5/2 A5/8"""
C = """D5/2 D5/2 F5/2 D5/2 Bb5/4 F5/4   D5/2 D5/2 F5/2 D5/2 B5/4 G#5/4
       E5/2 E5/2 G5/2 E5/2 C6/4 G5/4   E5/2 G5/2 A5/2 C#6/2 E6/2 -/6"""
# ütemenként egy akkord
AK = {"i": "Dm Dm Dm Dm", "a1": "Dm Dm Bb C Dm F Gm A", "a2": "Dm Dm Bb C Gm A Dm Dm",
      "b": "F C Gm Dm Bb C A A", "c": "Bb Bo C A"}
FOK = {"m": (0, 3, 7), "": (0, 4, 7), "o": (0, 3, 6)}
NEVEK = "C C# D D# E F F# G G# A A# B".split()


def akkord(s):
    m = re.fullmatch(r"([A-G][#b]?)([mo]?)", s)
    return hang.hang(m[1] + "3") - 1, m[2]          # C1 = 0


def nev(n):
    return "%s%d" % (NEVEK[n % 12], n // 12 + 1)


def basszus(akkordok, vege=True):
    """nyolcadok: alaphang, oktávval feljebb ugró negyedik, és négyütemenként felfutás"""
    ki = []
    for i, a in enumerate(akkordok.split()):
        g, f = akkord(a)
        g -= 12
        if g % 12 >= 9:                             # A, Bb, B lent marad
            g -= 12
        k, q = FOK[f][1:]
        fut = i % 4 == 3 and vege
        ki += [g, g, g, g + 12] + ([g, g + k, g + q, g + 12] if fut else [g, g, g + q, g])
    return ki


def nyolcadok(hangok, hangszer):
    return "@%d " % hangszer + " ".join(nev(x) + "/2" for x in hangok)


def le(dallam):
    """egy oktávval lejjebb"""
    return re.sub(r"([A-G][#b]?)(\d)/", lambda m: "%s%d/" % (m[1], int(m[2]) - 1), dallam)


def kiseret(dallam, akkordok):
    """hosszú hang alatt a basszus párja lüktet, a mozgó hangok alatt a legközelebbi akkordhang szól"""
    ak, bas, ki, t, volt = akkordok.split(), basszus(akkordok), [], 0, None
    for x in dallam.split():
        h, d = x.split("/")
        d = int(d)
        g, f = akkord(ak[t // 16])
        if d >= 6 or h == "-":
            hsz, r = 3, [nev(b) + "/2" for b in bas[t // 2:(t + d) // 2]]
        else:
            n = hang.hang(h) - 1
            hsz, r = 1, ["%s/%d" % (nev(max(m for m in range(n - 12, n - 2) if (m - g) % 12 in FOK[f])), d)]
        if hsz != volt:
            ki.append("@%d" % hsz)
            volt = hsz
        ki += r
        t += d
    assert t == 16 * len(ak), t
    return " ".join(ki)


def dal():
    a1, a2, b, c = map(le, (A1, A2, B, C))
    bas = {k: basszus(v, k != "c") for k, v in AK.items()}
    m = {"a1": "@0 " + a1, "a2": "@0 " + a2, "b": "@0 " + b, "c": "@0 " + c, "csend": "-/64",
         "ki": nyolcadok(bas["i"], 3), "ka1": kiseret(a1, AK["a1"]), "ka2": kiseret(a2, AK["a2"]),
         "kb": kiseret(b, AK["b"]), "kc": nyolcadok(bas["c"], 3),
         "bi": nyolcadok(bas["i"], 2), "ba1": nyolcadok(bas["a1"], 2), "ba2": nyolcadok(bas["a2"], 2),
         "bb": nyolcadok(bas["b"], 2), "bc": nyolcadok(bas["c"], 2),
         # lábdob 1. és 3. negyed előtt is; pergő 2, 4; cin a közökben
         "d": "0/2 2/2 1/2 0/2 2/2 0/2 1/2 2/2", "dt": "0/2 2/2 1/2 0/2 0/2 1/2 1/1 1/1 1/1 1/1",
         "di": "0/4 2/2 0/2 0/4 2/2 2/2", "dc": "0/2 1/2 0/2 1/2 0/2 1/2 0/2 1/2", "dv": "1/1 1/1 1/1 1/1 1/2 1/2 0/2 1/2 -/4"}
    negy = " d d d dt"
    return hang.Dal(TEMPO, m, ("csend | a1 a2 b c", "ki | ka1 ka2 kb kc", "bi | ba1 ba2 bb bc",
                               "di di di dt |" + negy * 6 + " dc dc dc dv"))


# A játék vége: a fő téma fele tempóban, egyre ereszkedő basszussal; alatta szívverés, a végén megáll. Egyszer szól.
VEGE = ("D5/6 A4/2 D5/2 F5/4 E5/2", "D5/4 C5/2 A4/6 F4/2 A4/2", "Bb4/6 C5/2 D5/4 G4/4", "A4/6 Bb4/2 A4/4 C#5/4",
        "D5/4 C5/2 Bb4/2 A4/8", "G4/4 F4/2 E4/2 D4/8", "D4/16", "-/16")
VEGE_AK = "Dm F Gm A Bb Gm Dm Dm"


def vege():
    ives, bas = [], []
    for i, a in enumerate(VEGE_AK.split()):
        g, f = akkord(a)
        q = [g + x for x in FOK[f]] + [g + 12]
        ives.append("@1 " + " ".join(nev(x) + "/2" for x in (q[0], q[1], q[2], q[3], q[2], q[1], q[2], q[1])) if i < 6 else
                    "@1 %s/4 %s/4 %s/8" % (nev(q[2]), nev(q[1]), nev(q[0])) if i == 6 else "-/16")
        b = g - 12 - (12 if (g - 12) % 12 >= 7 else 0)
        bas.append("@2 %s/6 %s/2 %s/4 %s/4" % (nev(b), nev(b), nev(b + 12), nev(b)) if i < 6 else
                   "@2 %s/16" % nev(b) if i == 6 else "-/16")
    m = {"d": "@0 " + " ".join(VEGE), "k": " ".join(ives), "b": " ".join(bas),
         "sz": "0/2 0/6 0/2 0/6", "u": "0/2 0/14", "cs": "-/16"}
    # egy ütem a bemondás alá: lefelé lépkedő basszus, egyre sűrűbb dob
    m.update(ed="-/16", ek="@1 D3/2 C#3/2 C3/2 B2/2 Bb2/2 A2/2 A2/4", eb="@2 D2/2 C#2/2 C2/2 B1/2 Bb1/2 A1/6",
             es="0/2 0/2 0/2 0/2 0/2 1/1 1/1 1/1 1/1 1/1 1/1")
    return hang.Dal(38, m, ("ed d .", "ek k .", "eb b .", "es sz sz sz sz sz sz u cs ."))


# A pálya teljesítve: ugyanaz a téma dúrban, felfelé kinyílva. Egyszer szól.
GYOZ = "D5/6 A4/2 D5/2 F#5/4 G5/2  A5/6 F#5/2 D5/4 A5/4  B5/6 A5/2 G5/4 B5/4  C#6/6 B5/2 A5/4 C#6/4  D6/16 -/16"


def gyozelem():
    ak = "D D G A D"
    bas = basszus(ak, False)
    m = {"d": "@0 " + le(GYOZ), "b": nyolcadok(bas, 2) + " -/16",
         "k": " ".join("@1 " + " ".join(nev(akkord(a)[0] + x) + "/1" for x in (0, 4, 7, 12) * 4) for a in ak.split()) + " -/16",
         "r": "0/2 2/2 1/2 0/2 2/2 0/2 1/2 2/2", "v": "0/4 1/4 0/2 1/2 1/1 1/1 1/1 1/1", "z": "0/16 -/16"}
    return hang.Dal(TEMPO, m, ("d .", "k .", "b .", "r r r v z ."))


# A címképernyő zenéje, 125 negyed/perc: a pálya motívuma (D A D F E) szélesen, vágtázó basszussal. 4 ütem bevezető, aztán 28 ismétlődik.
INTRO = {
    "a": """A4/4 D5/8 E5/4           F5/12 E5/2 D5/2          C5/8 A4/4 C5/4      E5/12 D5/2 E5/2
            F5/8 E5/4 D5/4           Bb4/4 D5/4 F5/8          G5/6 F5/2 D5/4 Bb4/4  A4/4 C#5/4 E5/8""",
    "b": """F5/6 D5/2 F5/4 Bb5/4     G5/6 E5/2 G5/4 C6/4      A5/12 G5/2 F5/2     D5/4 E5/4 F5/4 A5/4
            Bb5/6 A5/2 F5/4 D5/4     G5/6 F5/2 E5/4 C5/4      A5/8 F5/4 C5/4      C#5/4 E5/4 A5/8""",
    "c": "D5/8 Bb4/8  A4/12 D5/4  F5/8 D5/8  C#5/4 E5/4 G5/4 E5/4"}
INTRO_AK = {"i": "Dm Dm Bb A", "a": "Dm Bb F C Dm Bb Gm A", "b": "Bb C Dm Dm Bb C F A", "c": "Gm Dm Bb A"}


def intro():
    m = {k: "@0 " + le(v) for k, v in INTRO.items()}
    m["csend"] = "-/64"
    for a in "Dm Bb F C Gm A".split():
        g, f = akkord(a)
        q = [g + x for x in FOK[f]] + [g + 12]
        b = g - 12 - (12 if g % 12 >= 9 else 0)
        # 3 + 3 + 3 + 3 + 4 tizenhatod; a negyedeken a mély alaphang, mert ott a dob a basszust elvágja
        t = [q[i] for i in (0, 2, 3, 0, 2, 3, 0, 2, 3, 0, 2, 3, 0, 3, 2, 1)]
        m["t" + a] = "@4 " + " ".join(nev(x) + "/1" for x in t)
        m["v" + a] = "@2 " + " ".join("%s/2 %s/1 %s/1" % (nev(x), nev(b), nev(y)) for x, y in ((b, b), (b, b + 12), (b, b), (b + 12, b)))
        m["h" + a] = "@2 %s/6 %s/2 %s/6 %s/2" % (nev(b), nev(b), nev(b), nev(b + 12))
    m |= {"sz": "0/2 0/14", "r": "0/2 2/2 1/2 2/2 0/2 0/2 1/2 2/2", "rp": "0/2 2/2 1/2 2/2 0/2 1/2 1/1 1/1 1/1 1/1",
          "e": "0/4 2/4 0/4 2/4", "ep": "0/4 2/4 1/2 1/2 1/1 1/1 1/1 1/1"}
    s = lambda j, r: " ".join(j + a for k in r for a in INTRO_AK[k].split())  # noqa: E731
    return hang.Dal(43, m, ("csend | a b a c", s("t", "i") + " | " + s("t", "abac"), s("h", "i") + " | " + s("v", "aba") + " " + s("h", "c"),
                            "sz sz e ep | " + "r r r rp " * 6 + "e e e ep"))


# A főellenség zenéje: sötét, fríg basszusmenet. A 4 ütemes bevezető alatt fut ki a pálya és villog a WARNING.
FONOK_A = """D5/2 -/2 D5/2 Eb5/2 D5/2 -/2 Ab4/4   A4/2 -/2 A4/2 Bb4/2 A4/2 F4/2 E4/4
             D5/2 -/2 D5/2 Eb5/2 F5/2 Eb5/2 D5/4  Ab4/2 A4/2 D5/2 C5/2 Bb4/2 A4/2 E4/4"""
FONOK_B = """D5/6 A4/2 D5/2 F5/4 E5/2  E5/6 C5/2 E5/2 G5/4 F5/2  F5/6 D5/2 A5/4 G5/2 F5/2  Eb5/8 D5/8
             Bb4/4 D5/4 G5/6 F5/2      Eb5/4 G5/4 Bb5/6 G5/2   A5/4 G5/2 F5/2 E5/4 C#5/4  A4/2 C#5/2 E5/2 G5/2 A5/8"""
FONOK_AK = "Bb C Dm Dm Gm Eb A A"


def fonok(a=FONOK_A, b=FONOK_B, ak=FONOK_AK, gyok="D2"):
    def bas(g, l=(0, 0, 12, 0, 1, 0, 7, 6)):
        return "@2 " + " ".join(nev(g + x) + "/2" for x in l)
    d = hang.hang(gyok) - 1
    m = {"a": "@0 " + le(a), "b": "@0 " + le(b), "ba": bas(d), "bb": nyolcadok(basszus(ak), 2),
         "k": "@4 " + " ".join(nev(d + 12 + x) + "/1" for x in (0, 3, 6, 12, 6, 3) * 2 + (0, 1, 6, 7)),
         "kb": kiseret(le(b), ak),
         "d": "0/2 0/2 1/2 2/2 0/2 0/2 1/2 0/2", "dt": "0/2 0/2 1/2 0/2 1/1 1/1 0/2 1/1 1/1 1/2"}
    return hang.Dal(TEMPO, m, ("a a b", "k " * 8 + "kb", "ba " * 8 + "bb", "d d d dt " * 4))


def riado():
    """A riadó szirénája kottából: 2 másodperces kör, lépésenként 2 képkocka; a siklás a hangszerekben van."""
    m = {"a": "@5 A4/32 -/18", "b": "@6 A4/32 -/18", "c": "@7 f602/34 -/16", "z": "-/50"}
    return hang.Dal(128, m, ("a", "b", "c", "z"))


def csend():
    return hang.Dal(TEMPO, {"c": "-/16", "z": "-/16"}, ("c .", "c .", "c .", "z ."))


# A második pálya: e-moll, zakatoló gépház. Szaggatott tizenhatodos basszus (a párjával), kopogó dob, fölötte rövid, mély feleletek.
FURO_BASSZUS = {"E": "E2 E3 G2 D3", "F": "F2 F3 A2 E3", "C": "C2 C3 E2 B2", "B": "B1 B2 D#2 A2", "G": "G2 G3 B2 F3"}
FURO_AK = {"i": "E E E E", "a": "E E E E F F B B", "b": "E E G G C C F B"}
FURO = {
    "a": """-/16  -/4 E3/2 G3/2 A3/2 A#3/2 B3/4    -/16  -/4 E4/2 D4/2 B3/2 A3/2 G3/2 -/2
            -/16  -/4 F3/2 A3/2 C4/2 B3/2 A3/4     -/16  B3/2 -/2 B3/2 -/2 D#4/2 F#4/2 A4/4""",
    "b": """E4/2 -/2 E4/2 F4/2 E4/2 -/2 B3/4       -/16  D4/2 -/2 D4/2 E4/2 D4/2 -/2 A3/4  -/16
            C4/2 -/2 C4/2 D4/2 C4/2 -/2 G3/4       -/16  F4/2 -/2 E4/2 -/2 D#4/2 -/2 C4/4  B3/12 -/4"""}


def furo():
    m = {k: "@0 " + v for k, v in FURO.items()}
    m["csend"] = "-/64"
    for k, ak in FURO_AK.items():
        s = " ".join("{0}/1 {0}/1 -/1 {0}/1 {0}/2 {1}/1 -/1 {0}/1 {0}/1 -/1 {0}/1 {2}/2 {3}/1 {1}/1".format(*FURO_BASSZUS[a].split())
                     for a in ak.split())
        m |= {"p" + k: "@3 " + s, "b" + k: "@2 " + s}
    m |= {"d": "0/2 2/1 2/1 1/2 2/2 0/1 0/1 2/2 1/2 2/2", "dt": "0/2 2/1 2/1 1/2 1/1 1/1 0/1 0/1 1/2 1/1 1/1 1/1 1/1"}
    return hang.Dal(TEMPO, m, ("csend | a a b", "pi | pa pa pb", "bi | ba ba bb", "d d d dt | " + "d d d dt " * 6))


# A második főellenség: e-fríg, szaggatottabb menet.
FONOK2_A = """E5/2 E5/2 -/2 E5/2 F5/4 E5/2 B4/2       E5/2 E5/2 -/2 E5/2 G5/2 F5/2 D#5/4
              E5/2 E5/2 -/2 E5/2 A#5/4 A5/2 F5/2      D#5/2 F#5/2 A5/2 C6/2 B5/8"""
FONOK2_B = """E5/6 G5/2 C6/4 B5/4   A5/6 F#5/2 D5/4 F#5/4  G5/4 B5/2 E6/2 D6/4 B5/4     G5/8 E5/8
              C6/6 B5/2 A5/4 E5/4   A5/4 C6/4 F5/8         F#5/2 A5/2 B5/2 D#6/2 F#6/8  D#6/4 B5/4 A5/4 F#5/4"""


def fonok2():
    return fonok(FONOK2_A, FONOK2_B, "C D Em Em Am F B B", "E2")


def menet(tempo, bev, forma, dallam, ak, bas, dob, kiseret_=None):
    """elöl a bevezető (basszus és dob), aztán a forma szakaszai ismétlődnek. bas: akkord -> egy ütem basszus "/hossz"-szal,
    a 2. szólam a párja, kivéve ahol a kiseret_ mást ad; dob: (minták, sorrend)"""
    m = {"csend": "-/%d" % (16 * len(ak[bev].split()))}
    hossz = lambda s: sum(int(x.split("/")[1]) for x in s.split() if "/" in x)  # noqa: E731
    for k, a in ak.items():
        n = 16 * len(a.split())
        s = " ".join(bas(x) for x in a.split())
        m["p" + k], m["b" + k] = (kiseret_ or {}).get(k, "@3 " + s), "@2 " + s
        if k in dallam:
            m[k] = "@0 " + dallam[k]
            assert hossz(m[k]) == n, (k, "dallam", hossz(m[k]), n)
        assert hossz(s) == n and hossz(m["p" + k]) == n, k
    m |= dob[0]
    f = lambda e: e + bev + " | " + " ".join(e + k for k in forma.split())  # noqa: E731
    return hang.Dal(tempo, m, ("csend | " + forma, f("p"), f("b"), dob[1]))


def _alap(a):
    """az akkord alaphangja a mély oktávban (A1..G#2), a kvintje és a terce"""
    g, f = akkord(a)
    g -= 12 + (12 if g % 12 >= 9 else 0)
    return g, FOK[f]


# A harmadik pálya: a-moll, hömpölygő, vágtázó basszus; fölötte hosszan kitartott, mély hívás, mint egy ködkürt.
TENGER_AK = {"i": "Am Am F G", "a": "Am Am F F Dm Dm E E", "b": "F G Am Am F G E E", "u": "Am Am Am Am"}
TENGER = {
    "a": """A3/12 C4/4   E4/12 D4/2 C4/2   C4/8 A3/8       F3/16
            D4/12 F4/4   E4/6 D4/2 A3/8    B3/8 E4/8       G#3/12 -/4""",
    "b": """A4/6 G4/2 F4/4 C4/4   B3/8 D4/4 G4/4    E4/12 C4/4   A3/12 -/4
            F4/6 G4/2 A4/4 F4/4   D4/8 B3/4 D4/4    E4/8 F4/4 E4/4   D4/4 B3/4 G#3/8""",
    "u": "-/8 A3/2 -/2 A3/2 -/2  G3/2 A3/6 -/8    -/8 A3/2 -/2 C4/2 -/2   D4/2 C4/2 A3/4 -/8"}


def tenger():
    def bas(a):
        g, f = _alap(a)
        o, k = nev(g + 12), nev(g + f[2])
        return "{0}/2 {0}/1 {0}/1 {1}/2 {0}/2 {2}/2 {0}/1 {0}/1 {1}/2 {2}/2".format(nev(g), o, k)
    d = {"d": "0/2 2/1 2/1 1/2 2/2 0/2 0/1 2/1 1/2 2/2", "dt": "0/2 2/1 2/1 1/2 2/2 0/2 0/1 1/1 1/1 1/1 1/1 1/1",
         "di": "0/2 2/2 2/2 2/2 0/2 0/2 2/2 2/2"}
    return menet(TEMPO, "i", "a a b u", TENGER, TENGER_AK, bas, (d, "di di di dt | " + "d d d dt " * 7))


FONOK3_A = """A4/2 -/2 A4/2 Bb4/2 A4/4 E4/4            A4/2 -/2 A4/2 C5/2 Bb4/4 A4/4
              A4/2 -/2 A4/2 Bb4/2 D#5/4 D5/4           C5/2 Bb4/2 A4/2 G#4/2 A4/8"""
FONOK3_B = """F5/6 E5/2 D5/4 A4/4   G5/6 F5/2 E5/4 B4/4   A5/8 E5/8   C5/4 D5/4 E5/8
              F5/4 A5/4 G5/4 F5/4   E5/4 G5/4 D5/8        E5/2 F5/2 E5/2 D5/2 B4/8   G#4/4 B4/4 E5/8"""


def fonok3():
    return fonok(FONOK3_A, FONOK3_B, "Dm Em Am Am F G E E", "A1")


# A negyedik pálya: d-fríg, kalapáló kohó. Négynegyedes lábdob, üllőként csattanó pergő, kétütemes, nehéz riff.
KOHO_AK = {"i": "Dm Dm Dm Dm", "a": "Dm Dm Eb Dm Dm Dm Bb A", "b": "Gm Gm Dm Dm Eb Eb A A"}
KOHO = {
    "a": """D3/2 -/2 D3/2 -/2 F3/2 D3/2 G#3/4     G3/2 F3/2 D3/4 -/8
            D#3/2 -/2 D#3/2 -/2 G3/2 D#3/2 A#3/4  A3/2 G3/2 D3/4 -/8
            D3/2 -/2 D3/2 -/2 F3/2 D3/2 G#3/4     A3/2 C4/2 D4/4 -/8
            D4/4 C4/2 A#3/2 F3/4 G3/4             A3/4 G3/2 E3/2 C#3/8""",
    "b": """A#3/8 G3/4 A#3/4     D4/12 C4/2 A#3/2     A3/16               -/4 D3/2 F3/2 A3/4 D4/4
            D#4/8 A#3/4 G3/4     D#4/4 F4/4 G4/8      E4/12 C#4/4         A3/4 E3/4 C#3/4 -/4"""}


def koho():
    def bas(a):
        g, f = _alap(a)
        n, o, e = nev(g), nev(g + 12), nev(g + 1)
        return "{0}/1 -/1 {0}/1 {0}/1 {1}/1 -/1 {0}/2 {0}/1 -/1 {0}/1 {0}/1 {2}/2 {1}/2".format(n, o, e if a == "Dm" else nev(g + f[2]))
    d = {"d": "0/2 2/2 1/1 2/1 0/2 0/2 2/2 1/2 2/2", "dt": "0/2 2/2 1/1 2/1 0/2 0/2 1/1 1/1 1/2 1/1 1/1",
         "di": "0/4 0/4 0/4 1/4"}
    return menet(TEMPO, "i", "a a b", KOHO, KOHO_AK, bas, (d, "di di di dt | " + "d d d dt " * 6))


FONOK4_A = """D5/2 D5/2 Eb5/2 D5/2 -/2 D5/2 Ab5/4     G5/2 F5/2 Eb5/2 D5/2 -/4 D5/4
              D5/2 D5/2 Eb5/2 D5/2 -/2 D5/2 Bb5/4     A5/2 Ab5/2 F5/2 Eb5/2 D5/8"""
FONOK4_B = """G5/6 Bb5/2 A5/4 G5/4  D5/8 G5/8    F5/6 A5/2 G5/4 F5/4   D5/12 F5/4
              Eb5/6 G5/2 Bb5/8      A5/4 G5/4 Eb5/8    E5/2 C#5/2 A4/4 E5/8    G5/4 E5/4 C#5/8"""


def fonok4():
    return fonok(FONOK4_A, FONOK4_B, "Gm Gm Dm Dm Eb Eb A A", "D2")


# Az utolsó pálya: c-moll, szívverésként dobogó basszus, a főcím motívuma sötéten, széles hangokkal.
MAG_AK = {"i": "Cm Cm Ab G", "a": "Cm Cm Ab Bb Cm Cm Fm G", "b": "Ab Bb Cm Cm Ab Bb G G", "c": "Fm Fm Cm Cm Ab Ab G G"}
MAG = {
    "a": """G3/4 C4/8 D4/4       D#4/12 D4/2 C4/2     C4/8 G#3/4 C4/4      D4/8 A#3/8
            G3/4 C4/8 D4/4       D#4/8 G4/8           F4/6 D#4/2 C4/4 G#3/4  B3/8 D4/8""",
    "b": """C5/8 G#4/4 D#4/4     D5/8 A#4/4 F4/4      D#4/4 G4/4 C5/8      A#4/4 G4/4 D#4/8
            C5/8 G#4/4 C5/4      D5/6 C5/2 A#4/4 F4/4  G4/12 F4/4          D4/8 B3/8""",
    "c": """G#3/2 -/2 G#3/2 C4/2 F4/8    D#4/4 C4/4 G#3/8     G3/2 -/2 G3/2 C4/2 D#4/8    D4/4 C4/4 G3/8
            G#3/2 -/2 C4/2 D#4/2 G#4/8   G4/4 F4/4 D#4/8      D4/12 D#4/4                 D4/4 B3/4 G3/8"""}


def mag_zene():
    def bas(a):
        g, f = _alap(a)
        n, o, k = nev(g), nev(g + 12), nev(g + f[2])
        return "{0}/1 {0}/1 {1}/1 {0}/1 {0}/1 {0}/1 {1}/2 {0}/1 {0}/1 {2}/1 {0}/1 {0}/2 {1}/2".format(n, o, k)
    d = {"d": "0/2 0/2 1/2 2/2 0/2 2/2 1/2 0/1 2/1", "dt": "0/2 0/2 1/2 2/2 0/2 1/2 1/1 1/1 1/1 1/1", "di": "0/2 0/6 0/2 0/6"}
    return menet(TEMPO, "i", "a a b c b", MAG, MAG_AK, bas, (d, "di di di dt | " + "d d d dt " * 10))


FONOK5_A = """C5/2 -/2 C5/2 Db5/2 C5/2 G4/2 Gb5/4      F5/2 Eb5/2 Db5/2 C5/2 G4/4 Bb4/4
              C5/2 -/2 C5/2 Db5/2 Eb5/2 F5/2 Gb5/4     Ab5/4 G5/4 Eb5/4 Db5/4"""
FONOK5_B = """G4/4 C5/8 D5/4     Eb5/12 D5/2 C5/2     C5/8 Ab4/4 C5/4      D5/8 Bb4/8
              G4/4 C5/8 D5/4     Eb5/8 G5/8           Ab5/6 G5/2 F5/4 C5/4   B4/4 D5/4 G5/8"""


def fonok5():
    return fonok(FONOK5_A, FONOK5_B, "Cm Cm Ab Bb Cm Cm Fm G", "C2")


# A ranglista: a főcím hangneme; csak a lüktető basszus, halk dob és egy lassú, mély ének.
TABLA_AK = "Dm Dm Bb C Dm Dm Gm A"


def tabla():
    b = basszus(TABLA_AK)
    m = {"a": "@0 D3/12 F3/4 A3/12 G3/2 F3/2 F3/8 D3/8 E3/12 -/4 D3/12 F3/4 A3/8 C4/8 A#3/8 G3/8 A3/8 E3/4 C#3/4",
         "csend": "-/128", "p": nyolcadok(b, 3), "b": nyolcadok(b, 2), "d": "0/2 2/2 2/2 2/2 0/2 2/2 1/2 2/2"}
    return hang.Dal(TEMPO, m, ("csend a", "p p", "b b", "d " * 16))


# A befejezés. Menekülés: emelkedő, kapkodó menet. Aztán a főcímdal témája lassan: előbb dob nélkül, végül visszajön a lüktető basszus.
SZOKES_AK = "Dm Eb F Gb Gm Ab A A"


def szokes():
    m = {"a": "@0 D4/2 D4/2 A4/4 D5/4 F5/4  Eb4/2 Eb4/2 Bb4/4 Eb5/4 G5/4  F4/2 F4/2 C5/4 F5/4 A5/4  F#4/2 F#4/2 C#5/4 F#5/4 A#5/4 "
              "G4/2 G4/2 D5/4 G5/4 Bb5/4  Ab4/2 Ab4/2 Eb5/4 Ab5/4 C6/4  A4/2 A4/2 E5/4 A5/4 C#6/4  A5/2 G5/2 E5/2 C#5/2 A4/2 G4/2 E4/2 C#4/2"}
    b = []
    for a in SZOKES_AK.split():
        g, f = _alap(a)
        b += [g, g + 12, g, g + 12, g, g + 12, g + f[2], g + 12]
    m |= {"p": nyolcadok(b, 3), "b": nyolcadok(b, 2), "d": "0/2 2/2 1/2 0/1 0/1 0/2 2/2 1/2 1/1 1/1"}
    return hang.Dal(TEMPO + 6, m, ("a", "p", "b", "d " * 8))


def befejezes():
    a1, a2, b = map(le, (A1, A2, B))
    def tart(k, hsz, m, hossz):                                         # hosszan kitartott akkordhangok
        ki = []
        for a in AK[k].split():
            g, f = _alap(a)
            ki += ["%s/%d" % (nev(g + x), hossz) for x in m(f)]
        return "@%d " % hsz + " ".join(ki)
    m = {"a1": "@0 " + a1, "a2": "@0 " + a2, "b": "@0 " + b, "elo": "-/32",
         "p0": "@1 D3/16 A3/16", "b0": "@2 D2/32",
         "p1": tart("a1", 1, lambda f: (f[2] + 12, f[1] + 24), 8), "b1": tart("a1", 2, lambda f: (0,), 16),
         "p2": tart("a2", 1, lambda f: (12, f[2] + 12, f[1] + 24, f[2] + 12), 4), "b2": tart("a2", 2, lambda f: (0, 0, 12, 0), 4),
         "kb": kiseret(b, AK["b"]), "bb": nyolcadok(basszus(AK["b"]), 2), "ka": kiseret(a2, AK["a2"]), "ba": nyolcadok(basszus(AK["a2"]), 2),
         "cs": "-/160", "e": "0/4 2/4 2/4 2/4", "d": "0/4 1/4 0/2 0/2 1/2 2/2"}
    return hang.Dal(28, m, ("elo a1 a2 | b a2", "p0 p1 p2 | kb ka", "b0 b1 b2 | bb ba", "cs " + "e " * 8 + "| " + "d " * 16))
