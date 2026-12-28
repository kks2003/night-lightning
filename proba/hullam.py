"""A pályák hullámai: melyik gép melyik sornál, hol és hogyan jön. A sorok (m) a megtett út 8 képpontos egységben."""
import vilag
import vilag2

ZUHAN, LENG, IVEL, KOVET, FOLD, SZUR = range(6) # mozgás
SZILANK, GYURU, AGYU = 0, 1, 2                  # fajta
TUZ, NAP, SEB, VEGE = 0xFE, 0xFD, 0xFC, 0xFF    # parancsok: tűzgyorsaság, nappal / éjszaka, lövedéksebesség (negyed képpont), vége


def hullamok(palya, agyuk):
    e = []

    def raj(m, fajta, mozgas, xek, koz=2, jobbra=None):
        """jobbra: az ívelők iránya; None: a kép közepe felé"""
        for i, x in enumerate(xek):
            j = x < 100 if jobbra is None else jobbra
            e.append((m + i * koz, mozgas | fajta << 3 | (0 if j else 0x20), x))

    def parancs(m, p, ertek):
        e.append((m, p, ertek))

    palya(raj, parancs)
    return kesz(e, agyuk)


def elso(raj, parancs):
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


def masodik(raj, parancs):
    """A kristálygátak közé: a gát előtt kevesebb gép, mert ott a lövés a gátat töri"""
    DENEVER, FURO = SZILANK, GYURU
    # 1. a bánya szája, villámfényben
    parancs(1, NAP, 1)
    parancs(1, TUZ, 50)
    parancs(1, SEB, 8)
    raj(4, DENEVER, LENG, (60, 100, 140), 2)
    raj(24, DENEVER, IVEL, (30, 30, 30, 30), 1)
    raj(38, FURO, SZUR, (108,))
    raj(48, DENEVER, IVEL, (186, 186, 186, 186), 1)
    raj(66, FURO, SZUR, (50, 160), 4)
    raj(86, DENEVER, KOVET, (40, 170, 100), 2)
    # 2. a felvonó
    raj(98, FURO, LENG, (70, 130), 2)
    raj(108, DENEVER, ZUHAN, (170, 140, 110, 80, 50), 1)
    raj(126, FURO, SZUR, (60, 110, 160), 3)
    raj(148, DENEVER, IVEL, (30, 186, 30, 186), 1)
    raj(158, DENEVER, LENG, (60, 100, 140, 100), 2)
    raj(178, FURO, SZUR, (140, 70), 3)
    raj(186, DENEVER, KOVET, (170, 40, 170, 40), 2)
    raj(206, FURO, LENG, (60, 110, 160), 2)
    # 3. leszakad a fény: a kristályerdő
    parancs(222, NAP, 0)
    parancs(224, TUZ, 40)
    parancs(224, SEB, 9)
    raj(230, DENEVER, LENG, (50, 90, 130, 170), 1)
    raj(242, FURO, SZUR, (90, 130), 2)
    raj(252, DENEVER, IVEL, (30, 30, 30, 30, 30), 1)
    raj(264, DENEVER, IVEL, (186, 186, 186, 186, 186), 1)
    raj(284, FURO, SZUR, (50, 110, 170), 2)
    raj(296, DENEVER, KOVET, (40, 100, 170, 100), 2)
    raj(312, FURO, LENG, (80, 140), 2)
    raj(322, DENEVER, ZUHAN, (50, 70, 90, 150, 130), 1)
    raj(346, FURO, SZUR, (60, 160, 110), 2)
    raj(356, DENEVER, LENG, (60, 110, 160), 1)
    # 4. a nagy szakadék
    parancs(372, TUZ, 34)
    raj(374, DENEVER, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(386, FURO, SZUR, (50, 90, 130, 170), 3)
    raj(402, DENEVER, KOVET, (170, 30, 170, 30, 100), 1)
    raj(414, FURO, LENG, (60, 110, 160), 1)
    raj(430, DENEVER, ZUHAN, (170, 150, 130, 110, 90, 70), 1)
    raj(442, FURO, SZUR, (70, 140), 2)
    raj(450, DENEVER, IVEL, (30, 30, 30, 30), 1)
    raj(468, FURO, SZUR, (100, 60, 150), 2)
    raj(480, DENEVER, LENG, (50, 90, 130, 170), 1)
    raj(496, DENEVER, KOVET, (40, 170, 100, 40), 1)
    raj(508, FURO, SZUR, (160, 110, 60), 2)
    # 5. a katedrális: megint fény
    parancs(530, NAP, 1)
    parancs(532, TUZ, 30)
    parancs(532, SEB, 10)
    raj(536, DENEVER, IVEL, (186, 30, 186, 30, 186, 30), 1)
    raj(548, FURO, SZUR, (50, 170, 80, 140), 2)
    raj(562, DENEVER, LENG, (60, 100, 140, 80), 1)
    raj(572, FURO, LENG, (50, 110, 170), 1)
    raj(582, DENEVER, KOVET, (170, 40, 170, 40, 100), 1)
    raj(594, FURO, SZUR, (60, 100, 140), 1)
    raj(602, DENEVER, ZUHAN, (40, 60, 80, 160, 140, 120), 1)
    raj(622, FURO, LENG, (70, 140, 100), 1)
    raj(632, DENEVER, IVEL, (30, 30, 30, 30, 30), 1)
    # 6. a gépterem
    raj(640, FURO, SZUR, (160, 60, 110), 2)
    raj(656, DENEVER, KOVET, (40, 170, 100, 170), 1)
    raj(666, FURO, SZUR, (50, 90, 130, 170), 1)
    raj(676, DENEVER, IVEL, (186, 186, 186, 186), 1)
    raj(692, FURO, LENG, (60, 110, 160), 1)
    raj(710, DENEVER, LENG, (50, 90, 130, 170), 1)
    raj(720, FURO, SZUR, (140, 70), 1)
    # 7. a mélység kapuja: sötét
    parancs(742, NAP, 0)
    parancs(744, TUZ, 24)
    parancs(744, SEB, 11)
    raj(746, DENEVER, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(758, FURO, SZUR, (60, 110, 160), 1)
    raj(766, DENEVER, KOVET, (170, 40, 100, 170, 40), 1)
    raj(784, FURO, SZUR, (50, 90, 130, 170), 1)
    raj(794, DENEVER, LENG, (60, 100, 140, 100), 1)
    raj(802, FURO, LENG, (60, 150, 100), 1)
    raj(820, DENEVER, ZUHAN, (170, 40, 150, 60, 130, 80), 1)
    raj(830, FURO, SZUR, (100, 50, 160), 1)
    raj(842, DENEVER, IVEL, (30, 30, 186, 186), 1)
    parancs(880, VEGE, 0)


def kesz(e, agyuk):
    # a lövegek a talapzatukkal együtt gördülnek be (31 sor van a kép alja és a belépő sor között)
    for x, t in agyuk:
        e.append((t - 31, FOLD | AGYU << 3, x + 24))
    e.sort(key=lambda q: q[0])
    ki, elozo = [], 0
    for m, kod, x in e:
        assert 0 <= m - elozo < 256
        ki.append((m - elozo, kod, x))
        elozo = m
    print("hullámok: %d gép" % sum(k < 0xFC for _, k, _ in ki))
    return ki


def palya1():
    return hullamok(elso, vilag.AGYUK)


def palya2():
    return hullamok(masodik, vilag2.AGYUK)
