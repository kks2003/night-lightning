"""A ranglista fejléce: 256 x 44, HIGH SCORES, mögötte villám; 8 = átlátszó."""
import numpy as np

import grafika as g


def betuk(s, res=1):
    ki = []
    for c in s:
        if c == " ":
            ki.append(np.zeros((15, 3), bool))
            continue
        ki += [np.array([[q == "#" for q in r] for a in g.BETUK[c].split() for r in [a.split(":")[0]] * int(a.split(":")[1])]), np.zeros((15, res), bool)]
    return np.hstack(ki[:-1])


def villam(k, x0, y0, x1, y1, mag, kitores=5, vast=1.6, szin=(15, 13, 5)):
    r = np.random.default_rng(mag)
    n = 11
    s = np.linspace(0, 1, n)
    d = r.uniform(-kitores, kitores, n)
    d[[0, -1]] = 0
    X, Y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s + d
    yy, xx = np.mgrid[:k.shape[0], :k.shape[1]]
    t = np.full(k.shape, 99.)
    for a in range(n - 1):
        vx, vy = X[a + 1] - X[a], Y[a + 1] - Y[a]
        u = np.clip(((xx - X[a]) * vx + (yy - Y[a]) * vy) / (vx * vx + vy * vy), 0, 1)
        t = np.minimum(t, np.hypot(xx - X[a] - u * vx, yy - Y[a] - u * vy))
    k[t < vast * 2] = szin[2]
    k[t < vast * 1.3] = szin[1]
    k[t < vast * .6] = szin[0]


def fejlec(szoveg="HIGH SCORES", feny=False):
    """feny: a villámcsapás pillanatában"""
    k = np.full((44, 256), 8, int)
    villam(k, 0, 24, 256, 20, 4, 11)
    villam(k, 0, 14, 256, 30, 9, 9, 1.0, (13, 5, 1))
    if feny:
        k[:] = 8
        for q in range(4):                      # szerteágazó, vastagabb villámok
            villam(k, 0, 6 + 10 * q, 256, 34 - 8 * q, 20 + q, 12, 1.0, (15, 13, 5))
        villam(k, 0, 24, 256, 20, 4, 11, 2.6, (15, 15, 13))
        villam(k, 0, 14, 256, 30, 9, 9, 1.8, (15, 11, 3))
    m = np.kron(betuk(szoveg), np.ones((2, 2), bool)).astype(bool)
    m = np.pad(m, 3)
    y0, x0 = 4, (256 - m.shape[1]) // 2
    szel = np.zeros_like(m)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            szel |= np.roll(np.roll(m, dy, 0), dx, 1)
    A = k[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
    A[szel] = 0
    sav = np.array([15] * 9 + [14] * 14 + [6] * 13)
    fel, bal = m & ~np.roll(m, 1, 0), m & ~np.roll(m, 1, 1)
    al, jobb = m & ~np.roll(m, -1, 0), m & ~np.roll(m, -1, 1)
    A[m] = np.broadcast_to(sav[:, None], m.shape)[m]
    A[al | jobb] = 6
    if feny:
        A[m] = 15
        A[al | jobb] = 11
    A[fel | bal] = 15
    return (k[:, ::2] << 4 | k[:, 1::2]).astype(np.uint8).tobytes()
