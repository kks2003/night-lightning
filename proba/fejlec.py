"""A ranglista fejléce a címkép stílusában: 256 x 44; 8 = átlátszó. A dőlés pontosan 1 képpont két soronként."""
import os
import numpy as np
from PIL import Image, ImageDraw
H, W, V = 22, 14, 5
P = os.path.dirname(os.path.abspath(__file__))
BAL = [(4, 63), (46, 63), (47, 67), (37, 69), (66, 91), (50, 88), (69, 102), (64, 108), (28, 84), (43, 83)]


def betu(c):
    """álló betű, képpontra"""
    m = np.zeros((H, V + 1 if c == "I" else W), bool)
    if c == "I":
        m[:] = 1
    elif c == "H":
        m[:, :V] = m[:, -V:] = 1
        m[8:13] = 1
    elif c == "R":
        m[:, :V] = m[:5] = m[9:14] = 1
        m[:, -V:] = 1
        m[0, -1] = m[12:14, -1] = 0
        m[13, -2:] = 0
    elif c == "E":
        m[:, :V] = m[:5] = m[8:13] = m[-5:] = 1
    elif c == "S":
        m[:5] = m[8:13] = m[-5:] = 1
        m[:13, :V] = m[8:, -V:] = 1
        m[12, 0] = m[8, -1] = 0
    elif c in "COG":
        m[:, :V] = m[:5] = m[-5:] = 1
        if c == "O":
            m[:, -V:] = 1
        if c == "G":
            m[9:, -V:] = 1
            m[9:13, 7:] = 1
    if c in "COGS":                                     # levágott sarkok, mint a címkép G betűjén
        m[0, :2] = m[1, :1] = 0
        if c != "S":
            m[-1, :2] = m[-2, :1] = 0
        if c in "OS":
            m[-1, -2:] = m[-2, -1:] = 0
        if c == "O":
            m[0, -2:] = m[1, -1:] = 0
    return m


def szo(s, x, y):
    k = np.zeros((44, 256), bool)
    for c in s:
        b = betu(c)
        for i in range(H):
            q = x + (H - 1 - i) // 2
            k[y + i, q:q + b.shape[1]] |= b[i]
        x += b.shape[1] + 3
    return k, x - 3


def tol(m, dy, dx):
    k = np.zeros_like(m)
    h, w = m.shape
    k[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return k


def hiz(m, r):
    k = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if abs(dy) + abs(dx) <= r + r // 2:
                k |= tol(m, dy, dx)
    return k


def fejlec(feny=False, X=46, y=8):
    Y, X_ = np.mgrid[:44, :256]
    sakk = (X_ + Y) % 2 == 0
    r = Y - y                                           # a betű sora
    also = (H - 1 - r) % 2 == 0                         # a lépcső alsó sora
    k = np.full((44, 256), 8, int)
    high, x = szo("HIGH", X, y)
    score, x = szo("SCORES", x + 6, y)
    # sávok
    for yy, a, c in ((2, 50, 206), (41, 34, 222)):
        k[yy, a:c] = 15
        k[yy + 1, a:c] = 11
        for j in range(0, 8, 2):
            for q in (a - 2 - j, c + 1 + j):
                k[yy, q], k[yy + 1, q] = 11, 3
    # a villámok a címképből
    t = np.array(Image.open(os.path.join(P, "title.png")))[60:104]
    im = Image.new("1", (256, 44))
    d = ImageDraw.Draw(im)
    for tk in (0, 1):
        d.polygon([(255 - a if tk else a, b - 60) for a, b in BAL], fill=1)
    v = hiz(np.array(im), 2) & np.isin(t, (4, 6, 12, 14, 15)) & (Y < 34)
    k[hiz(v, 3)] = 11 if feny else 9
    k[hiz(v, 2)] = 0
    k[v] = np.where(t == 12, 14, np.where(t == 4, 12, 15))[v] if feny else t[v]
    # a tábla: a betűkkel párhuzamos
    for i in range(5, 37):
        s = (y + H - 1 - i) // 2
        a, b = X + s - 5, x + s + 6
        k[i, a:b] = 0
        k[i, [a, b - 1]] = 11 if feny else 9
        if i in (5, 36):
            k[i, a:b] = 11 if feny else 9
    for m, vil, sot, fel in ((high, 12, 4, 6), (score, 9, 1, 7)):
        j = tol(m, 0, 1) & ~m
        test = m | j
        le = [tol(test, q, 0) for q in range(1, 4)]
        mely = (le[0] | le[1] | le[2]) & ~test
        if vil == 12:
            k[mely] = sot
            k[le[0] & ~test] = vil
            j2 = tol(m, 0, 2) & ~m & ~j & ~also & ~mely
            k[j] = np.where(also, sot, vil)[j]
            k[j2] = sot
        else:
            k[mely] = 9
            k[mely & ~le[0] & ~le[1]] = 1
            j2 = tol(m, 0, 2) & ~test & ~mely
            k[j2] = 9
            k[j] = 3
        bal = m & ~tol(m, 0, 1)
        if vil == 12:
            f = np.where(r == 0, 15, np.where((r == 1) & sakk, 15, np.where((r >= H - 2) & sakk, 12, 14)))
            f = np.where(bal & ~also, 15, f)
            if feny:
                f = np.where((r < 11) | ((r < 13) & sakk), 15, f)
        else:
            f = np.full_like(k, 15)
            f[np.isin(r, (8, 9, 11)) & sakk] = 11
            f[(r == 10) & (X_ % 4 != 0)] = 11
            f[r == 12] = 9
            f[(r == 13) & sakk] = 9
            f[((r == 13) & ~sakk) | (r == 14) | (r == 15)] = 11
            f[(r == 16) & (X_ % 4 == 0)] = 11
            f = np.where(bal & also, 15, f)
            if feny:
                f[r == 12] = 11
                f[r == 13] = 11
        k[m] = f[m]
        fa = tol(bal, 0, -1) & also & (k == 0)          # félárnyék a lépcső alján
        k[fa] = fel
    return k



def bajtok(feny=False):
    k = fejlec(feny)
    return (k[:, ::2] << 4 | k[:, 1::2]).astype(np.uint8).tobytes()
