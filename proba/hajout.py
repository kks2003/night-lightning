"""A befejezés végén a Wisp: a szöveggel együtt úszik be a THE END elé, jobbra-balra leng, és amikor a kép megállt, kirepül.
Az út maga a vegso.asm hajo_v részében; itt a lengés fél periódusa és a kezdet."""
import numpy as np

import betu
import vegso

KILENG = 65
FOLOTTE = 3                                             # ennyi sorral a THE END fölött


def sorok():
    return betu.kod(vegso.SZOVEG["stab"].upper()).split("\n")


def helye():
    """a stáblista sora, amellyel együtt beúszik"""
    return next(i for i, s in enumerate(sorok()) if "THE END" in s) - FOLOTTE


def asm():
    n = (len(sorok()) - helye()) * 32                   # képkocka a megállásig: soronként 16 képpont, kettőnként egy
    x = [int(round(-KILENG * np.cos(np.pi * i / 63))) for i in range(64)]
    return "VH_IDO      equ %d\nVH_Y        equ %d\nVH_KI       equ %d\nvh_x:       db %s\n" % (n, 263 - n // 2, KILENG, ", ".join(map(str, x)))
