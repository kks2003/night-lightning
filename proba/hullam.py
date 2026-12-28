"""Az első pálya hullámai: melyik gép melyik sornál, hol és hogyan jön. A sorok (m) a megtett út 8 képpontos egységben."""
from vilag import AGYUK

ZUHAN, LENG, IVEL, KOVET, FOLD = range(5)       # mozgás
SZILANK, GYURU, AGYU = 0, 1, 2                  # fajta
TUZ, NAP, SEB, VEGE = 0xFE, 0xFD, 0xFC, 0xFF    # parancsok: tűzgyorsaság, nappal / éjszaka, lövedéksebesség (negyed képpont), vége


def hullamok():
    e = []

    def raj(m, fajta, mozgas, xek, koz=2, jobbra=None):
        """jobbra: az ívelők iránya; None: a kép közepe felé"""
        for i, x in enumerate(xek):
            j = x < 100 if jobbra is None else jobbra
            e.append((m + i * koz, mozgas | fajta << 3 | (0 if j else 0x20), x))

    def parancs(m, p, ertek):
        e.append((m, p, ertek))

    # 1. éjszaka, a telep széle: ritka, egyszerű
    parancs(1, TUZ, 60)
    parancs(1, SEB, 7)
    raj(5, SZILANK, ZUHAN, (60, 100, 140), 3)
    raj(18, GYURU, LENG, (90,))
    raj(26, SZILANK, IVEL, (30, 30, 30), 2)
    raj(38, GYURU, LENG, (50, 140), 4)
    raj(50, SZILANK, ZUHAN, (160, 130, 100, 70, 40), 2)
    raj(64, SZILANK, IVEL, (186, 186, 186, 186), 2)
    raj(78, GYURU, LENG, (70, 120), 1)
    raj(92, SZILANK, KOVET, (40, 170, 100), 3)
    raj(104, GYURU, LENG, (60, 100, 140), 3)
    # 2. éjszaka, a lakónegyed
    parancs(116, TUZ, 46)
    parancs(116, SEB, 8)
    raj(118, SZILANK, IVEL, (30, 186, 30, 186), 2)
    raj(132, GYURU, LENG, (110, 60, 150), 3)
    raj(146, SZILANK, ZUHAN, (44, 60, 76, 92, 108), 1)
    raj(158, SZILANK, KOVET, (170, 40, 110), 3)
    raj(170, GYURU, LENG, (50, 140), 1)
    raj(176, SZILANK, ZUHAN, (95, 80, 110), 2)
    raj(188, SZILANK, IVEL, (186, 186, 186, 186, 186), 2)
    raj(204, GYURU, LENG, (60, 90, 120, 150), 3)
    raj(222, SZILANK, ZUHAN, (170, 150, 130, 110, 90, 70), 1)
    raj(236, SZILANK, KOVET, (60, 140, 60), 3)
    raj(248, GYURU, LENG, (100,))
    raj(250, SZILANK, IVEL, (30, 30, 30, 30), 2)
    raj(264, GYURU, LENG, (50, 150, 100), 2)
    raj(276, SZILANK, IVEL, (30, 186, 30, 186), 1)
    raj(290, SZILANK, KOVET, (100, 40, 160, 100), 3)
    raj(306, GYURU, LENG, (140, 100, 60), 2)
    raj(318, SZILANK, ZUHAN, (40, 60, 160, 140, 100), 1)
    # 3. villámcsapás, nappal: gyorsabb rajok
    parancs(338, NAP, 1)
    parancs(340, TUZ, 38)
    parancs(340, SEB, 9)
    raj(346, SZILANK, IVEL, (30, 30, 30, 30, 30), 1)
    raj(358, SZILANK, IVEL, (186, 186, 186, 186, 186), 1)
    raj(370, GYURU, LENG, (60, 110, 150), 1)
    raj(382, SZILANK, KOVET, (170, 30, 170, 30), 2)
    raj(396, SZILANK, ZUHAN, (100, 84, 116, 68, 132), 1)
    raj(408, GYURU, LENG, (80, 130), 2)
    raj(416, SZILANK, IVEL, (186, 30, 186, 30), 1)
    raj(428, SZILANK, KOVET, (60, 100, 140, 100), 2)
    raj(442, GYURU, LENG, (50, 90, 130, 170), 2)
    raj(456, SZILANK, ZUHAN, (170, 40, 150, 60, 130, 80), 1)
    raj(468, SZILANK, IVEL, (30, 30, 30, 30), 1)
    raj(478, GYURU, LENG, (110, 60, 160), 2)
    raj(490, SZILANK, KOVET, (40, 170, 40, 170, 100), 2)
    raj(506, SZILANK, IVEL, (186, 186, 186, 186), 1)
    raj(518, GYURU, LENG, (60, 140, 100), 2)
    raj(530, SZILANK, ZUHAN, (50, 70, 90, 110, 130), 1)
    raj(542, SZILANK, KOVET, (160, 50, 110), 2)
    raj(554, GYURU, LENG, (150, 110, 70), 2)
    # 4. nappal, a gyártelep: a legnehezebb
    parancs(576, TUZ, 30)
    parancs(576, SEB, 10)
    raj(578, GYURU, LENG, (50, 90, 130, 170), 1)
    raj(592, SZILANK, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(604, SZILANK, KOVET, (100, 60, 140, 100), 2)
    raj(618, GYURU, LENG, (60, 150, 105, 60), 2)
    raj(632, SZILANK, ZUHAN, (170, 150, 130, 110, 90, 70), 1)
    raj(644, SZILANK, IVEL, (30, 30, 30, 30, 30), 1)
    raj(654, GYURU, LENG, (90, 130), 1)
    raj(660, SZILANK, KOVET, (40, 170, 40, 170), 2)
    raj(674, GYURU, LENG, (70, 110, 150), 2)
    raj(684, SZILANK, IVEL, (186, 186, 186, 186, 186), 1)
    raj(696, SZILANK, ZUHAN, (40, 170, 60, 150, 80, 130), 1)
    raj(708, GYURU, LENG, (100, 60, 140, 100), 2)
    raj(722, SZILANK, KOVET, (170, 40, 110, 170), 2)
    raj(734, SZILANK, IVEL, (30, 186, 30, 186, 30), 1)
    raj(746, GYURU, LENG, (50, 150, 100), 2)
    raj(758, SZILANK, ZUHAN, (100, 80, 120, 60, 140), 1)
    # 5. visszasötétedik: a romváros
    parancs(776, NAP, 0)
    parancs(778, TUZ, 26)
    parancs(778, SEB, 11)
    raj(784, SZILANK, IVEL, (30, 30, 30, 30), 1)
    raj(794, GYURU, LENG, (60, 110, 160), 1)
    raj(806, SZILANK, KOVET, (40, 170, 100, 40, 170), 2)
    raj(820, SZILANK, IVEL, (186, 30, 186, 30, 186), 1)
    raj(832, GYURU, LENG, (50, 90, 130, 170), 2)
    raj(846, SZILANK, ZUHAN, (170, 40, 150, 60, 130, 80), 1)
    parancs(880, VEGE, 0)
    # a lövegek a talapzatukkal együtt gördülnek be (31 sor van a kép alja és a belépő sor között)
    for x, t in AGYUK:
        e.append((t - 31, FOLD | AGYU << 3, x + 24))
    e.sort(key=lambda q: q[0])
    ki, elozo = [], 0
    for m, kod, x in e:
        assert 0 <= m - elozo < 256
        ki.append((m - elozo, kod, x))
        elozo = m
    print("hullámok: %d gép" % sum(k < 0xFC for _, k, _ in ki))
    return ki
