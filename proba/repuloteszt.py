"""A ranglista átrepüléseinek (anim.asm: jel_...) ellenőrzése: minden véletlen eltolással végigszámolja mindegyiket, és szól, ha két gép
egymáshoz ér, ha valaki a képen kívülről nem láthatatlanul vár, vagy ha a lövéskor a Wisp nincs a célja alatt."""
import os
import re

import numpy as np

KOZ = 20                                             # ennél közelebb nem jöhetnek (képpont); a gépek rajza kb. 16-20 széles
SIN = [round(24 * np.sin(2 * np.pi * i / 256)) for i in range(256)]
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "anim.asm"), encoding="utf-8").read()
SEB = int(re.search(r"^J_SEB +equ (\d+)", t, re.M).group(1))
LEP = SEB // 2
rossz = 0
for nev, ido, maszk, test in re.findall(r"^(jel_\w+): +db (\d+), (\d+(?: \| 80h)?).*\n((?: +CSAPAT .*\n)+)", t, re.M):
    ido, fugg, maszk = int(ido), "80h" in maszk, int(maszk.split()[0])
    cs = [[c if c in ("W", "SZ", "GY") else int(c) for c in x.strip()[7:].replace(" ", "").split(",")] for x in test.strip().split("\n")]
    minta, legkozel, hossz = set(), (999,), 0
    for c in range(0, maszk + 1, 2):
        el = 2 * (c - maszk // 2)
        ex, ey = (0, el) if fugg else (el, 0)
        wx = wy = vad = None
        cel = 0
        K = 0
        while True:
            K += 1
            T = K * SEB // 4
            volt, cel, itt, n = cel, None, [], 0
            for db, kes, faz, x0, y0, vx, vy, hx, hy, hs, h0, hl, rob in cs:
                for i in range(db):
                    tn = max(0, K * SEB - i * kes * 4)
                    a = tn * hs // 8 + h0 + hl * i
                    x = 140 + ex + ((x0 * 32 + vx * tn) >> 4) + SIN[a & 255] * hx
                    y = 120 + ey + ((y0 * 32 + vy * tn) >> 4) + SIN[a + 64 & 255] * hy
                    n += 1
                    if faz == "W":
                        if K == 1:
                            wx, wy, vad = x, y, x
                        if rob == 255:
                            if volt is None and K > 1:
                                y = wy - LEP
                            d = vad - wx
                            x = wx + max(-LEP, min(LEP, d))
                        wx, wy = x, y
                    elif rob:
                        if T >= rob:
                            if T >= rob + 8:
                                continue
                        else:
                            if cel is None:
                                cel = vad = x
                            if rob - T < 24 and y + 5 * (rob - T) <= wy - 10 and abs(x - wx) > 5:
                                minta.add("a lövés %d képponttal a Wisp mellől jön (%d. képkocka)" % (abs(x - wx), T))
                            if T in (rob - 1, rob - 2) and y + 24 > wy:
                                minta.add("a célpont a Wisp alatt")
                    if 0 < x < 280 and 0 < y < 256:
                        itt.append((x, y, n, faz))
                        if tn <= SEB and 8 < x < 272 and 8 < y < 250:
                            minta.add("%d. gép a képen vár (%d, %d)" % (n, x, y))
            for i, p in enumerate(itt):
                for q in itt[:i]:
                    d = max(abs(p[0] - q[0]), abs(p[1] - q[1]))
                    legkozel = min(legkozel, (d, T, q[2], p[2]))
            if T >= ido and not itt:
                break
            if T > 900:
                minta.add("nem ér véget")
                break
        hossz = max(hossz, K)
    if legkozel[0] < KOZ:
        minta.add("összeérnek: %d képpont, %d. képkocka, %d. és %d. gép" % legkozel)
    print("%-11s %.1f mp, legkisebb távolság %d  %s" % (nev, hossz / 50, legkozel[0], "; ".join(sorted(minta)[:4]) or "jó"))
    rossz += bool(minta)
raise SystemExit(rossz)
