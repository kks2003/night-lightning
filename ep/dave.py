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
}


def melyebb(h):
    while h[0] not in "z*f" and hang.hang(h) > hang.hang("G#5"):
        h = h[:-1] + str(int(h[-1]) - 1)
    return h


# a zajok teteje itt élesen csattan: legfeljebb ZAJ_MAX magasan indulnak (a felhő halk susogása maradhat)
ZAJ_MAX = 48


def tompa(h):
    return "z%d" % min(int(h[1:]), ZAJ_MAX) if h[0] == "z" else melyebb(h)


EFFEKTEK = {k: (f, [(h if k == "felho" else tompa(h), v, n) for h, v, n in l]) for k, (f, l) in EFFEKTEK.items()}


def dobtest(f):
    return round(125000 / f) - 1


# képkockánként: a zajcsatorna módja, zaj bal, jobb, a test ereje (0: nincs), frekvenciája
DOBOK = [
    [(0x00, 26, 26, 63, 210), (0, 0, 0, 63, 130), (0, 0, 0, 62, 88), (0, 0, 0, 56, 64), (0, 0, 0, 46, 52), (0, 0, 0, 30, 46)],
    [(0x00, 42, 42, 56, 240), (0, 36, 36, 46, 185), (0, 26, 26, 30, 160), (0, 18, 18, 0, 1e3), (0, 11, 11, 0, 1e3), (0, 6, 6, 0, 1e3),
     (0, 3, 3, 0, 1e3)],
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
