"""Night Lightning – az első pálya (Dead Colony) zenéje, saját szerzemény.

Egy lépés tizenhatod = 4 képkocka, egy nyolcad 8: 187,5 negyed/perc. d-moll, ütemenként 16 lépés.
Felépítés: bevezető (4 ütem) | A (8) A2 (8) B (8) C, félhangos emelkedés (4)."""
import re

import hang

TEMPO = 64
OPL = [(0x21, 0x1A, 0xF3, 0x25, 0, 0x21, 0xF2, 0x26, 0, 0x08), (0x21, 0x20, 0xF5, 0x57, 0, 0x22, 0xF5, 0x57, 0, 0x04),
       (0x21, 0x14, 0xF4, 0x47, 0, 0x21, 0xF4, 0x47, 0, 0x0A)]
LEAD = [13, 13, 12, 12, 11, 11, 10, 10, 9, 9, 8, 8, 7]
HALK = [9, 8, 7, 6, 5, 4, 4, 3]
# burkoló, SID (vezérlő, AD, SR, impulzusszélesség, 0), OPL, arpeggio
HANGSZEREK = [
    (LEAD, (0x41, 0x09, 0xA9, 5, 0), OPL[0]),                       # 0 dallam: négyszög
    ([10, 9, 8, 7, 6, 5], (0x41, 0x08, 0x78, 3, 0), OPL[1]),        # 1 második dallam: vékony négyszög
    ([14, 13, 11, 9, 7, 5, 3, 2], (0x21, 0x07, 0x42, 0, 0), OPL[2]),  # 2 basszus: fűrész
    (HALK, (0x41, 0x07, 0x46, 2, 0), OPL[1], (0, 3, 7, 12)),        # 3 moll arpeggio
    (HALK, (0x41, 0x07, 0x46, 2, 0), OPL[1], (0, 4, 7, 12)),        # 4 dúr arpeggio
    (HALK, (0x41, 0x07, 0x46, 2, 0), OPL[1], (0, 3, 6, 9)),         # 5 szűkített arpeggio
]
DOBOK = [
    [("G3", 15, 1), ("C3", 13, 1), ("F2", 10, 1)],                  # 0 lábdob
    [("z66", 14, 1), ("z60", 11, 2), ("z62", 6, 2)],                # 1 pergő
    [("z78", 7, 1)],                                                # 2 cin
]
EFFEKTEK = {
    "arc": (5, [("z80", 15, 2), ("C6", 14, 1), ("z70", 15, 2), ("F#5", 14, 1), ("z60", 14, 3), ("C5", 12, 1),
                ("z48", 13, 5), ("z36", 11, 8), ("z30", 8, 8), ("z26", 4, 8)]),
    "felho": (2, [("z70", 6, 4), ("z74", 5, 4), ("z70", 3, 4)]),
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
    return "@2 " + " ".join(nev(x) + "/2" for x in ki)


def kiseret(dallam, akkordok):
    """hosszú hang alatt arpeggio, a mozgó hangok alatt a legközelebbi akkordhang"""
    ak, ki, t, volt = akkordok.split(), [], 0, None
    for x in dallam.split():
        h, d = x.split("/")
        d = int(d)
        g, f = akkord(ak[t // 16])
        if d >= 8 or h == "-":
            hsz, ki_h = {"m": 3, "": 4, "o": 5}[f], nev(g + 12)
            r = ["%s/2" % ki_h] * (d // 2)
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


def arp(akkordok, minta):
    ki = []
    for a in akkordok.split():
        g, f = akkord(a)
        ki.append("@%d " % {"m": 3, "": 4, "o": 5}[f] + " ".join(("-/2" if c == "." else nev(g + 12) + "/2") for c in minta))
    return " ".join(ki)


def dal():
    m = {"a1": "@0 " + A1, "a2": "@0 " + A2, "b": "@0 " + B, "c": "@0 " + C, "csend": "-/64",
         "ki": arp(AK["i"], "x.xx.xx."), "ka1": kiseret(A1, AK["a1"]), "ka2": kiseret(A2, AK["a2"]),
         "kb": kiseret(B, AK["b"]), "kc": arp(AK["c"], "xxxxxxxx"),
         "bi": basszus(AK["i"]), "ba1": basszus(AK["a1"]), "ba2": basszus(AK["a2"]), "bb": basszus(AK["b"]),
         "bc": basszus(AK["c"], False),
         # lábdob 1. és 3. negyed előtt is; pergő 2, 4; cin a közökben
         "d": "0/2 2/2 1/2 0/2 2/2 0/2 1/2 2/2", "dt": "0/2 2/2 1/2 0/2 0/2 1/2 1/1 1/1 1/1 1/1",
         "di": "0/4 2/2 0/2 0/4 2/2 2/2", "dc": "0/2 1/2 0/2 1/2 0/2 1/2 0/2 1/2", "dv": "1/1 1/1 1/1 1/1 1/2 1/2 0/2 1/2 -/4"}
    negy = " d d d dt"
    return hang.Dal(TEMPO, m, ("csend | a1 a2 b c", "ki | ka1 ka2 kb kc", "bi | ba1 ba2 bb bc",
                               "di di di dt |" + negy * 6 + " dc dc dc dv"))
