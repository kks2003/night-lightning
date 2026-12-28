"""Night Lightning: a képpontonként rajzolt apróságok: lövés, villám, betűk. Szín: IRGB, 8 = átlátszó."""
import numpy as np

T = 8                                           # átlátszó


def loves():
    k = np.full((21, 24), T, np.uint8)
    for x in (4, 18):
        k[3:13, x:x + 2] = 11
        k[1:8, x:x + 2] = 15
        k[13:16, x:x + 2] = 9
    return k


def villam(irany, f):
    k = np.full((21, 24), T, np.uint8)
    n = 7
    s = np.linspace(0, 1, n)
    kit = np.array([0, 4, -3, 2, -4, 3, 0]) * (1 if f else -1)
    veg = {0: ((0, 12), (20, 12)), 1: ((0, 1), (20, 22)), 2: ((0, 22), (20, 1)), 3: ((10, 0), (10, 23))}[irany]
    p = np.outer(1 - s, veg[0]) + np.outer(s, veg[1])
    m = np.array(veg[1], float) - veg[0]
    m /= np.hypot(*m)
    p += np.outer(kit, (-m[1], m[0]))
    utak = [(p[i] * (1 - q) + p[i + 1] * q) for i in range(n - 1) for q in np.linspace(0, 1, 12)]
    for vast, c in ((1, 13), (0, 15)):
        for y, x in utak:
            y, x = int(round(y)), int(round(x))
            for dy in range(-vast, vast + 1):
                for dx in range(-vast, vast + 1):
                    if 0 <= y + dy < 21 and 0 <= x + dx < 24:
                        k[y + dy, x + dx] = c
    return k


JELEK = {
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001",
    "5": "111100111001111", "6": "111100111101111", "7": "111001001001001", "8": "111101111101111", "9": "111101111001111",
    "A": "111101111101101", "C": "111100100100111", "D": "110101101101110", "E": "111100111100111", "I": "111010010010111",
    "L": "100100100100111", "M": "101111111101101", "N": "111101101101101", "O": "111101101101111", "P": "111101111100100",
    "R": "110101110101101", "S": "111100111001111", "T": "111010010010010", "W": "101101111111101", " ": "0" * 15,
    "H": "101101111101101", "G": "111100101101111"}
