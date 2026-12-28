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
    return hang.Dal(38, m, ("d .", "k .", "b .", "sz sz sz sz sz sz u cs ."))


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


# A második pálya: e-moll, ugyanaz a lüktető basszus, fölötte hidegen csilingelő törtakkordok.
KRISTALY = {
    "a1": """B5/6 E5/2 G5/2 B5/4 A5/2      B5/4 G5/2 E5/2 -/2 E5/2 F#5/2 G5/2   C6/6 B5/2 G5/2 E5/4 G5/2   A5/8 F#5/4 D5/4
             G5/6 F#5/2 E5/4 B4/4          D5/6 G5/2 B5/4 D6/4                  C6/6 B5/2 A5/4 C6/4        B5/8 D#5/4 F#5/4""",
    "a2": """B5/6 E5/2 G5/2 B5/4 A5/2      B5/4 G5/2 E5/2 -/2 E5/2 F#5/2 G5/2   C6/6 B5/2 G5/2 E5/4 G5/2   A5/8 F#5/4 D5/4
             E6/6 D6/2 B5/4 G5/4           A5/6 B5/2 C6/4 E6/4                  D#6/6 C6/2 B5/4 F#5/4      E5/12 -/4""",
    "b": """E5/2 G5/2 B5/2 E6/2 D6/4 B5/4  D6/2 B5/2 G5/2 D5/2 G5/4 A5/4        C6/6 D6/2 E6/4 C6/4        B5/12 G5/4
            A5/2 C6/2 E6/2 A6/2 G6/4 E6/4  F#6/6 E6/2 D6/4 A5/4                 G6/4 F#6/2 E6/2 D#6/4 B5/4 F#6/8 D#6/8""",
    "c": "B5/12 -/4  C6/12 -/4  A5/12 -/4  F#5/4 A5/4 B5/4 D#6/4"}
KRISTALY_AK = {"i": "Em Em C B", "a1": "Em Em C D Em G Am B", "a2": "Em Em C D G Am B Em", "b": "Em G C Em Am D B B", "c": "Em C Am B"}


def kristaly():
    m = {k: "@0 " + le(v) for k, v in KRISTALY.items()}
    m["csend"] = "-/64"
    for a in "Em C D G Am B".split():
        g, f = akkord(a)
        g += 12 - (12 if g % 12 >= 7 else 0)
        q = [g + x for x in FOK[f]] + [g + 12, g + 12 + FOK[f][1]]
        m["t" + a] = "@4 " + " ".join(nev(q[i]) + "/1" for i in (4, 2, 3, 1, 2, 3, 0, 2, 4, 2, 3, 1, 2, 3, 1, 2))
    m |= {"k" + k: kiseret(m[k][3:], KRISTALY_AK[k]) for k in ("a1", "a2")}
    m |= {"b" + k: nyolcadok(basszus(v, k != "c"), 2) for k, v in KRISTALY_AK.items()}
    m |= {"d": "0/2 2/2 1/2 0/2 2/2 0/2 1/2 2/2", "dt": "0/2 2/2 1/2 0/2 0/2 1/2 1/1 1/1 1/1 1/1", "di": "0/4 2/2 0/2 0/4 2/2 2/2",
          "dc": "0/2 2/1 2/1 2/2 0/2 0/2 2/1 2/1 1/2 2/2"}
    cs = lambda k: " ".join("t" + a for a in KRISTALY_AK[k].split())  # noqa: E731
    return hang.Dal(TEMPO, m, ("csend | a1 a2 b c", cs("i") + " | ka1 ka2 " + cs("b") + " " + cs("c"), "bi | ba1 ba2 bb bc",
                               "di di di dt |" + " d d d dt" * 6 + " dc dc dc dt"))


# A második főellenség: e-fríg, szaggatottabb menet.
FONOK2_A = """E5/2 E5/2 -/2 E5/2 F5/4 E5/2 B4/2       E5/2 E5/2 -/2 E5/2 G5/2 F5/2 D#5/4
              E5/2 E5/2 -/2 E5/2 A#5/4 A5/2 F5/2      D#5/2 F#5/2 A5/2 C6/2 B5/8"""
FONOK2_B = """E5/6 G5/2 C6/4 B5/4   A5/6 F#5/2 D5/4 F#5/4  G5/4 B5/2 E6/2 D6/4 B5/4     G5/8 E5/8
              C6/6 B5/2 A5/4 E5/4   A5/4 C6/4 F5/8         F#5/2 A5/2 B5/2 D#6/2 F#6/8  D#6/4 B5/4 A5/4 F#5/4"""


def fonok2():
    return fonok(FONOK2_A, FONOK2_B, "C D Em Em Am F B B", "E2")
