"""A Night Lightning zenéje a DAVE-en: a dave.inc táblái. A kották a ../zene/dal.py-ban vannak, ugyanazok, mint a TVC-n."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "zene"), os.path.join(HERE, "..", "lib")]
import hang  # noqa: E402
import dal  # noqa: E402

SQ, P4 = 0x00, 0x10                     # tiszta négyszög; a 4 bites számlálóval érdes, sok felhangú
# hangszerenként: bal, jobb erő (0..63), a megütés hossza képkockában és módja, a hang módja, a vibrató kezdete (0: nincs),
# elhangolás (osztóban)
HANGSZEREK = [
    (63, 52, 0, SQ, SQ, 13, 0),         # 0 dallam
    (26, 42, 0, SQ, SQ, 0, 0),          # 1 második dallam
    (46, 46, 2, P4, SQ, 0, 0),          # 2 basszus: érdes megütés, aztán tiszta, mély négyszög
    (22, 30, 0, P4, P4, 0, 0),          # 3 a basszus párja: végig érdes
    (22, 32, 0, SQ, SQ, 0, 0),          # 4 a címzene törtakkordja
    (40, 40, 0, SQ, SQ, 0, 0), (40, 40, 0, SQ, SQ, 0, 0),       # 5-6 sziréna
    (34, 34, 0, SQ, SQ, 0, 0),          # 7 a sziréna álló hangja
]


# a DAVE tiszta négyszögjele magasan sípol: a lövés itt zajos, mély pukkanás, a többi effekt magas hangjai lejjebb kerülnek
EFFEKTEK = dal.EFFEKTEK | {
    "loves": (1, [("z74", 8, 1), ("F4", 8, 1), ("A3", 6, 1)]),
    "talal": (1, [("z66", 8, 1), ("E4", 7, 1)]),
    "robban": (3, [("z40", 13, 2), ("z35", 13, 3), ("z29", 11, 4), ("z25", 7, 5)]),      # tompa puffanás
    # buggyanás: mély, fölfelé szaladó hang, utána lágy hullámverés
    "csobb": (2, [("z36", 9, 1), ("C3", 11, 1), ("E3", 11, 1), ("G#3", 10, 1), ("C4", 8, 1), ("z38", 9, 3), ("z34", 8, 4), ("z31", 6, 5),
                  ("z28", 4, 6)]),
    # a villám: nem csattan, hanem reccsen és morajlik
    "arc": (5, [("z44", 15, 2), ("z34", 13, 2), ("z42", 15, 3), ("z36", 12, 2), ("z38", 14, 3), ("z30", 15, 5), ("*", 0, 0), ("z28", 14, 6),
                ("z30", 11, 4), ("z26", 13, 8), ("z27", 9, 6), ("z24", 11, 9), ("z23", 7, 12), ("z22", 4, 14), ("z22", 2, 10)]),
    "dorges": (5, [("z44", 15, 2), ("z34", 11, 3), ("z42", 15, 2), ("z38", 15, 3), ("z31", 12, 3), ("z37", 14, 3), ("z32", 15, 4),
                   ("z29", 15, 8), ("*", 0, 0), ("z27", 14, 8), ("z29", 11, 5), ("z25", 14, 10), ("z26", 9, 7), ("z24", 12, 12),
                   ("z25", 7, 8), ("z23", 9, 14), ("z22", 5, 16), ("z22", 3, 16)]),
}


def melyebb(h):
    while h[0] not in "z*f" and hang.hang(h) > hang.hang("G#5"):
        h = h[:-1] + str(int(h[-1]) - 1)
    return h


# a zajok teteje itt élesen csattan: legfeljebb ZAJ_MAX magasan indulnak
ZAJ_MAX = 46


def tompa(h):
    return "z%d" % min(int(h[1:]), ZAJ_MAX) if h[0] == "z" else melyebb(h)


EFFEKTEK = {k: (f, [(tompa(h), v, n) for h, v, n in l]) for k, (f, l) in EFFEKTEK.items()}


def dobtest(f):
    return round(125000 / f) - 1


# képkockánként: a zajcsatorna módja, zaj bal, jobb, a test ereje (0: nincs), frekvenciája
DOBOK = [
    [(0x00, 26, 26, 63, 210), (0, 0, 0, 63, 130), (0, 0, 0, 62, 88), (0, 0, 0, 56, 64), (0, 0, 0, 46, 52), (0, 0, 0, 30, 46)],
    [(0x00, 32, 32, 58, 240), (0, 27, 27, 50, 185), (0, 19, 19, 34, 160), (0, 13, 13, 0, 1e3), (0, 8, 8, 0, 1e3), (0, 4, 4, 0, 1e3),
     (0, 2, 2, 0, 1e3)],
    [(0x00, 7, 12, 0, 1e3), (0, 3, 5, 0, 1e3)],
]


def frekvencia(n):
    return 440 * 2 ** ((n + 23 - 69) / 12) if n <= hang.FELSO else hang.KULON[n - hang.FELSO - 1]


def tablak():
    return {"sid": [0] + [min(4095, round(125000 / frekvencia(n)) - 1) for n in range(1, hang.FELSO + len(hang.KULON) + 1)]}


def poly4(f):
    """a 15 ütemű számláló csak a 15-höz relatív prím osztóknál adja ki a teljes sorát, és akkor mindig ugyanolyan színű"""
    x = 250000 / 15 / f
    return min((n for n in range(max(2, int(x) - 4), int(x) + 6) if n % 3 and n % 5), key=lambda n: abs(n / x - 1)) - 1


def db(nev, lista):
    return "%-11s db %s\n" % (nev + ":", ", ".join(str(int(x) & 255) for x in lista))


def ir(konyvtar, dalok):
    hang.tablak = tablak
    mag = open(os.path.join(HERE, "..", "lib", "hang.inc"), encoding="utf-8").read()
    with open(os.path.join(konyvtar, "hangmag.inc"), "w") as q:
        q.write(mag[mag.index("; egy dallamszólam"):mag.index("; ---- felismerés")]
                + mag[mag.index("; ---- vezérlés"):mag.index("; melyik csatornára kerül")])
    ut = os.path.join(konyvtar, "dave_adat.inc")
    hang.ir(ut, dalok, dal.HANGSZEREK, dal.DOBOK, EFFEKTEK)
    s = open(ut).read()
    s += "dv_poly:    dw 0, " + ", ".join(str(poly4(frekvencia(n))) for n in range(1, hang.FELSO + len(hang.KULON) + 1)) + "\n"
    s += "dv_ins:\n" + "".join(
        "            db %s, 0\n" % ", ".join(str(x & 255) for x in h) for h in HANGSZEREK)
    s += db("dv_gorbe", [round(255 * (v / 15) ** 1.35) for v in range(16)])
    s += db("dv_g_eff", [round(40 * (v / 15) ** 1.35) for v in range(16)])
    s += db("dv_g_zaj", [round(60 * (v / 15) ** 1.2) for v in range(16)])
    s += db("dv_vib", [0, 1, 2, 1, 0, -1, -2, -1])
    s += "dv_dobok:   dw " + ", ".join("dd_%d" % i for i in range(len(DOBOK))) + "\n"
    for i, d in enumerate(DOBOK):
        s += db("dd_%d" % i, [x for m, b, j, t, f in d for x in (m, b, j, t, dobtest(f) & 255, dobtest(f) >> 8)] + [255])
    with open(ut, "w") as q:
        q.write(s)
