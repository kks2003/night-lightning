"""A 3. pályától a főellenségek közös készlete: rajzból csempék, alaptérkép, a mag és a karok képei, találati térkép."""
import numpy as np
import foellen
from foellen import OSZ, SOR, csempek
from domborzat import T


def keszlet(gep, mag_r, karok, hit_mag, nev, keret=256):
    """gep(mag, bal, jobb) -> kép; hit_mag: (x, y, w, h) cellák, ahol a nyitott mag eltalálható (alulról is)"""
    tar = [bytes([T] * 64)]

    def terkep(k, r=(0, 0, OSZ, SOR)):
        c = csempek(k)
        t = np.zeros((SOR, OSZ), np.uint8)
        for y in range(r[1], r[1] + r[3]):
            for x in range(r[0], r[0] + r[2]):
                b = c[y, x].astype(np.uint8).tobytes()
                if b not in tar:
                    tar.append(b)
                t[y, x] = tar.index(b)
        return t[r[1]:r[1] + r[3], r[0]:r[0] + r[2]]
    ep = gep(0, 1, 1)
    alap = terkep(ep)
    mag = [terkep(gep(m, 1, 1), mag_r) for m in range(4)]
    roncs = gep(0, 0, 0)
    kar = [terkep(roncs, r) for r in karok]
    print("főellenség %s: %d csempe" % (nev, len(tar)))
    assert len(tar) <= keret, len(tar)
    be = (csempek(ep) != T).mean(2) > .35
    hit = be.astype(np.uint8)
    for i, (x, y, w, h) in enumerate(karok):
        hit[y:y + h, x:x + w][be[y:y + h, x:x + w]] = 2 + i
    x, y, w, h = hit_mag
    hit[y:y + h, x:x + w][be[y:y + h, x:x + w]] = 4
    return np.frombuffer(b"".join(tar), np.uint8).reshape(-1, 64), alap, mag, kar, hit


def adatok(spr, k, hp, agyu, szem, mag_r, karok):
    """agyu: a két célpont, szem: a mag közepe (képpont a gépen)"""
    t, alap, mag, kar, hit = k
    y = lambda q: (q + 11 - 96 + 256) % 256  # noqa: E731    képpont -> a fo_y-hoz adandó
    allando = {"FO_HP0": hp[0], "FO_HP1": hp[1], "FO_HP2": hp[2], "FO_AX0": agyu[0][0] + 12, "FO_AX1": agyu[1][0] + 12, "FO_AY": y(agyu[0][1]),
               "FO_SZY": y(szem[1]), "FO_MAGH": mag_r[1] * 16 + mag_r[0], "FO_MAGS": mag_r[3], "FO_KARH": karok[0][1] * 16}
    return foellen.lapok(spr, t), foellen.asm(allando, fo_alap=alap, fo_mag=mag, fo_kar=kar, fo_hit=hit)


def elonezet(gep, fajl):
    from domborzat import RGB
    from foellen import VILAGOS
    from PIL import Image
    k = [gep(0, 1, 1), gep(1, 1, 1), gep(3, 1, 0), VILAGOS[gep(2, 0, 0)]]
    im = np.vstack([np.hstack(k[:2]), np.hstack(k[2:])])
    r = RGB[im]
    r[im == T] = (0, 0, 70)
    Image.fromarray(r).resize((im.shape[1] * 3, im.shape[0] * 3), 0).save(fajl)
