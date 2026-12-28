"""A pályák hullámai: melyik gép melyik sornál, hol és hogyan jön. A sorok (m) a megtett út 8 képpontos egységben."""
import vilag
import vilag2
import vilag3
import vilag4
import vilag5

ZUHAN, LENG, IVEL, KOVET, FOLD, SZUR, SAJAT = range(7) # mozgás; a SAJAT pályánként más: a 3.-on a búvár, a 4.-en a futószalag, az 5.-en a teleportáló őrszem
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


def harmadik(raj, parancs):
    """Metántenger: ráják a levegőben, búvárgépek a víz alól"""
    RAJA, BUKAR, BUVAR = SZILANK, GYURU, SAJAT
    # 1. a kikötő, nappal
    parancs(1, NAP, 1)
    parancs(1, TUZ, 46)
    parancs(1, SEB, 8)
    raj(4, RAJA, IVEL, (30, 30, 30, 30), 1)
    raj(14, RAJA, IVEL, (186, 186, 186, 186), 1)
    raj(28, BUKAR, LENG, (60, 130), 2)
    raj(40, BUKAR, BUVAR, (108,))
    raj(52, RAJA, LENG, (50, 90, 130, 170), 1)
    raj(64, BUKAR, BUVAR, (60, 150), 4)
    raj(78, RAJA, KOVET, (40, 170, 100, 40), 2)
    # 2. nyílt tenger
    raj(92, BUKAR, BUVAR, (40, 100, 160), 3)
    raj(106, RAJA, ZUHAN, (170, 140, 110, 80, 50), 1)
    raj(118, RAJA, IVEL, (30, 186, 30, 186), 1)
    raj(130, BUKAR, BUVAR, (130, 60, 170), 3)
    raj(144, BUKAR, LENG, (60, 110, 160), 2)
    raj(158, RAJA, KOVET, (170, 40, 170, 40), 2)
    parancs(170, TUZ, 40)
    raj(172, BUKAR, BUVAR, (80, 140), 2)
    raj(182, RAJA, LENG, (60, 100, 140, 100), 1)
    raj(196, RAJA, IVEL, (30, 30, 30, 30, 30), 1)
    raj(206, BUKAR, BUVAR, (50, 110, 170), 3)
    # 3. a jégmező: itt nincs víz, csak a levegőben jönnek
    parancs(222, SEB, 9)
    raj(224, RAJA, IVEL, (186, 186, 186, 186, 186), 1)
    raj(236, BUKAR, LENG, (50, 90, 130, 170), 1)
    raj(250, RAJA, KOVET, (40, 170, 100, 170), 2)
    raj(262, RAJA, ZUHAN, (50, 70, 90, 150, 130, 110), 1)
    raj(274, BUKAR, LENG, (80, 140), 2)
    # 4. leszakad az ég: vihar
    parancs(286, NAP, 0)
    parancs(288, TUZ, 36)
    raj(292, BUKAR, BUVAR, (60, 100, 140), 2)
    raj(304, RAJA, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(316, BUKAR, BUVAR, (170, 40, 110), 2)
    raj(328, RAJA, KOVET, (40, 170, 40, 170, 100), 1)
    raj(340, BUKAR, LENG, (60, 110, 160), 1)
    raj(352, BUKAR, BUVAR, (50, 130, 90, 170), 2)
    raj(366, RAJA, LENG, (50, 90, 130, 170), 1)
    raj(376, RAJA, ZUHAN, (170, 40, 150, 60, 130, 80), 1)
    raj(388, BUKAR, BUVAR, (100, 60, 150), 2)
    raj(402, RAJA, IVEL, (186, 186, 186, 186, 186), 1)
    raj(412, BUKAR, BUVAR, (40, 90, 140), 1)
    raj(424, RAJA, KOVET, (170, 30, 100, 170, 30), 1)
    # 5. a finomító: kivilágosodik
    parancs(440, NAP, 1)
    parancs(442, TUZ, 32)
    parancs(442, SEB, 10)
    raj(444, BUKAR, BUVAR, (60, 160), 2)
    raj(454, RAJA, IVEL, (30, 30, 30, 186, 186, 186), 1)
    raj(466, BUKAR, LENG, (50, 90, 130, 170), 1)
    raj(480, RAJA, KOVET, (40, 170, 100, 40, 170), 1)
    raj(492, RAJA, ZUHAN, (40, 60, 80, 160, 140, 120), 1)
    # 6. sziklaszigetek
    raj(506, BUKAR, BUVAR, (80, 120, 40, 160), 2)
    raj(520, RAJA, LENG, (60, 100, 140, 80), 1)
    raj(532, BUKAR, BUVAR, (110, 60, 160), 1)
    raj(544, RAJA, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(558, BUKAR, LENG, (60, 110, 160), 1)
    raj(570, BUKAR, BUVAR, (50, 100, 150, 100), 2)
    raj(584, RAJA, KOVET, (170, 40, 170, 40, 100), 1)
    raj(596, BUKAR, BUVAR, (70, 140), 1)
    raj(606, RAJA, ZUHAN, (170, 150, 130, 110, 90, 70), 1)
    raj(618, BUKAR, LENG, (50, 150, 100), 1)
    # 7. az utolsó flotta, megint sötét
    parancs(636, NAP, 0)
    parancs(638, TUZ, 27)
    parancs(638, SEB, 11)
    raj(642, BUKAR, BUVAR, (100, 50, 150, 100), 2)
    raj(656, RAJA, IVEL, (30, 30, 30, 30, 30), 1)
    raj(666, BUKAR, BUVAR, (120, 60, 170), 1)
    raj(678, RAJA, KOVET, (40, 170, 100, 170, 40), 1)
    raj(690, BUKAR, LENG, (60, 110, 160, 110), 1)
    raj(704, BUKAR, BUVAR, (90, 130, 50, 170), 2)
    raj(718, RAJA, LENG, (50, 90, 130, 170), 1)
    raj(728, RAJA, IVEL, (186, 30, 186, 30, 186, 30), 1)
    # 8. jégtorlasz, aztán a kapu
    parancs(742, NAP, 1)
    parancs(744, TUZ, 23)
    raj(746, BUKAR, LENG, (60, 100, 140), 1)
    raj(758, RAJA, KOVET, (170, 40, 170, 40, 100), 1)
    raj(770, RAJA, ZUHAN, (50, 70, 90, 150, 130, 110), 1)
    raj(782, BUKAR, BUVAR, (100, 80), 2)
    raj(794, RAJA, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(806, BUKAR, BUVAR, (60, 150, 110), 1)
    raj(820, RAJA, LENG, (60, 100, 140, 100), 1)
    raj(832, BUKAR, BUVAR, (50, 100, 150), 1)
    raj(844, RAJA, KOVET, (40, 170, 40, 170), 1)
    parancs(880, VEGE, 0)


def palya3():
    return hullamok(harmadik, vilag3.AGYUK)


def negyedik(raj, parancs):
    """Az öntöde: fűrészkorongok és repülő kalapácsok; a futószalagokon lövegek utaznak. A prések előtt kevesebb gép"""
    FURESZ, KALAPACS = SZILANK, GYURU
    for i, t in enumerate(vilag4.SZALAGOK):
        xek = ((14, 70), (40,), (14, 60, 106), (90, 30))[i % 4]
        for x in xek:
            raj(t - 31, AGYU, SAJAT, (x,), jobbra=True)
    # 1. a rakodó
    parancs(1, NAP, 1)
    parancs(1, TUZ, 44)
    parancs(1, SEB, 8)
    raj(4, FURESZ, IVEL, (30, 30, 30, 30), 1)
    raj(16, KALAPACS, LENG, (60, 140), 2)
    raj(28, FURESZ, IVEL, (186, 186, 186, 186), 1)
    raj(44, FURESZ, KOVET, (40, 170, 100), 2)
    raj(64, KALAPACS, SZUR, (60, 150), 2)
    # 2. az első csarnok
    raj(76, FURESZ, LENG, (50, 90, 130, 170), 1)
    raj(104, KALAPACS, LENG, (70, 130), 2)
    raj(116, FURESZ, IVEL, (30, 186, 30, 186), 1)
    raj(134, FURESZ, ZUHAN, (170, 140, 110, 80, 50), 1)
    raj(152, KALAPACS, SZUR, (50, 110, 170), 2)
    raj(166, FURESZ, KOVET, (170, 40, 170, 40), 2)
    # 3. a hengersor
    parancs(180, TUZ, 38)
    parancs(180, SEB, 9)
    raj(184, FURESZ, LENG, (60, 100, 140, 100), 1)
    raj(208, KALAPACS, LENG, (60, 110, 160), 2)
    raj(222, FURESZ, IVEL, (30, 30, 30, 30, 30), 1)
    raj(236, KALAPACS, SZUR, (150, 70), 2)
    raj(250, FURESZ, KOVET, (40, 170, 100, 170), 2)
    # 4. áramszünet: az olvadt tó vörös fényében
    parancs(272, NAP, 0)
    parancs(274, TUZ, 34)
    raj(278, FURESZ, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(294, KALAPACS, LENG, (50, 90, 130, 170), 1)
    raj(312, FURESZ, ZUHAN, (50, 70, 90, 150, 130, 110), 1)
    raj(332, KALAPACS, SZUR, (60, 110, 160), 2)
    raj(342, FURESZ, LENG, (60, 100, 140, 80), 1)
    raj(356, FURESZ, KOVET, (170, 40, 170, 40, 100), 1)
    raj(376, KALAPACS, LENG, (60, 140), 1)
    raj(398, FURESZ, IVEL, (186, 186, 186, 186, 186), 1)
    raj(412, KALAPACS, SZUR, (50, 170, 110), 1)
    # 5. a nagy olvasztó
    parancs(428, NAP, 1)
    parancs(430, TUZ, 30)
    parancs(430, SEB, 10)
    raj(434, FURESZ, LENG, (50, 90, 130, 170), 1)
    raj(446, FURESZ, KOVET, (40, 170, 100, 40, 170), 1)
    raj(472, KALAPACS, SZUR, (60, 100, 140), 1)
    raj(484, FURESZ, IVEL, (30, 30, 30, 186, 186, 186), 1)
    raj(512, KALAPACS, LENG, (60, 110, 160), 1)
    raj(536, FURESZ, ZUHAN, (40, 60, 80, 160, 140, 120), 1)
    raj(552, KALAPACS, SZUR, (150, 50, 100), 1)
    # 6. a futómű
    raj(566, FURESZ, KOVET, (170, 40, 170, 40), 1)
    raj(582, FURESZ, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(600, KALAPACS, LENG, (50, 90, 130, 170), 1)
    raj(626, FURESZ, LENG, (60, 100, 140, 100), 1)
    raj(634, KALAPACS, SZUR, (60, 160, 110), 1)
    # 7. megint sötét
    parancs(650, NAP, 0)
    parancs(652, TUZ, 26)
    parancs(652, SEB, 11)
    raj(656, FURESZ, ZUHAN, (170, 150, 130, 110, 90, 70), 1)
    raj(680, KALAPACS, LENG, (60, 140, 100), 1)
    raj(692, FURESZ, KOVET, (40, 170, 40, 170, 100), 1)
    raj(706, FURESZ, IVEL, (186, 186, 186, 186, 186), 1)
    raj(722, KALAPACS, SZUR, (50, 90, 130, 170), 1)
    raj(738, FURESZ, LENG, (50, 90, 130, 170), 1)
    raj(752, FURESZ, IVEL, (186, 30, 186, 30, 186, 30), 1)
    # 8. a kapu előtt
    parancs(764, NAP, 1)
    parancs(766, TUZ, 23)
    raj(768, KALAPACS, SZUR, (60, 110, 160), 1)
    raj(784, FURESZ, KOVET, (170, 40, 170, 40, 100), 1)
    raj(804, KALAPACS, LENG, (50, 150, 100), 1)
    raj(818, FURESZ, ZUHAN, (50, 70, 90, 150, 130, 110), 1)
    raj(836, FURESZ, IVEL, (30, 186, 30, 186, 30), 1)
    raj(846, KALAPACS, SZUR, (100, 60, 150), 1)
    parancs(880, VEGE, 0)


def palya4():
    return hullamok(negyedik, vilag4.AGYUK)


def otodik(raj, parancs):
    """A Hold szíve: arany tüskék rajban, teleportáló őrszemek"""
    TUSKE, ORSZEM = SZILANK, GYURU
    # 1. a lejárat, sötétben
    parancs(1, TUZ, 40)
    parancs(1, SEB, 9)
    raj(4, TUSKE, IVEL, (30, 30, 30, 30, 30), 1)
    raj(16, TUSKE, IVEL, (186, 186, 186, 186, 186), 1)
    raj(28, ORSZEM, LENG, (60, 140), 2)
    raj(44, ORSZEM, SAJAT, (108,))
    raj(56, TUSKE, ZUHAN, (50, 70, 90, 150, 130, 110), 1)
    raj(76, TUSKE, KOVET, (40, 170, 100, 40), 1)
    # 2. az első terem
    raj(90, ORSZEM, SAJAT, (60, 150), 4)
    raj(104, TUSKE, LENG, (50, 90, 130, 170), 1)
    raj(124, ORSZEM, SZUR, (60, 110, 160), 1)
    raj(138, TUSKE, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(150, ORSZEM, SAJAT, (100, 40), 3)
    raj(172, TUSKE, KOVET, (170, 40, 170, 40), 1)
    raj(186, TUSKE, ZUHAN, (170, 150, 130, 110, 90, 70), 1)
    # 3. a plazmatenger: fölizzik
    parancs(196, NAP, 1)
    parancs(198, TUZ, 34)
    parancs(198, SEB, 10)
    raj(200, ORSZEM, LENG, (50, 90, 130, 170), 1)
    raj(214, TUSKE, IVEL, (186, 186, 186, 186, 186), 1)
    raj(226, ORSZEM, SAJAT, (60, 110, 160), 3)
    raj(242, TUSKE, KOVET, (40, 170, 100, 170, 40), 1)
    raj(258, TUSKE, LENG, (60, 100, 140, 100), 1)
    raj(272, ORSZEM, SZUR, (50, 90, 130, 170), 1)
    raj(286, TUSKE, IVEL, (30, 30, 30, 186, 186, 186), 1)
    raj(304, ORSZEM, SAJAT, (140, 60), 3)
    raj(318, TUSKE, ZUHAN, (40, 60, 80, 160, 140, 120), 1)
    # 4. a nagy tér
    parancs(334, NAP, 0)
    parancs(336, TUZ, 30)
    raj(338, TUSKE, KOVET, (170, 40, 170, 40, 100), 1)
    raj(352, ORSZEM, LENG, (60, 110, 160), 1)
    raj(366, TUSKE, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(376, ORSZEM, SAJAT, (100, 50, 150), 2)
    raj(396, TUSKE, LENG, (50, 90, 130, 170), 1)
    raj(408, ORSZEM, SZUR, (60, 110, 160), 1)
    raj(422, TUSKE, KOVET, (40, 170, 40, 170, 100), 1)
    # 5. kettős kapuk
    raj(442, ORSZEM, SAJAT, (60, 160), 2)
    raj(454, TUSKE, IVEL, (186, 186, 186, 186, 186, 186), 1)
    raj(470, ORSZEM, LENG, (50, 90, 130, 170), 1)
    raj(490, TUSKE, ZUHAN, (170, 40, 150, 60, 130, 80), 1)
    raj(504, ORSZEM, SZUR, (50, 170, 110), 1)
    raj(518, TUSKE, KOVET, (170, 30, 100, 170, 30), 1)
    raj(536, ORSZEM, SAJAT, (110, 60, 150), 2)
    raj(552, TUSKE, LENG, (60, 100, 140, 80), 1)
    # 6. a plazmafolyam
    parancs(568, NAP, 1)
    parancs(570, TUZ, 26)
    parancs(570, SEB, 11)
    raj(574, TUSKE, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(590, ORSZEM, LENG, (50, 90, 130, 170), 1)
    raj(604, TUSKE, KOVET, (40, 170, 100, 40, 170), 1)
    raj(618, ORSZEM, SAJAT, (50, 110, 170), 2)
    raj(634, TUSKE, ZUHAN, (50, 70, 90, 150, 130, 110), 1)
    raj(646, ORSZEM, SZUR, (60, 100, 140, 180), 1)
    raj(664, TUSKE, IVEL, (30, 30, 30, 30, 30, 30), 1)
    raj(680, ORSZEM, SAJAT, (150, 60), 2)
    # 7. az utolsó roham, sötétben
    parancs(696, NAP, 0)
    parancs(698, TUZ, 22)
    raj(700, TUSKE, KOVET, (170, 40, 170, 40, 100), 1)
    raj(714, ORSZEM, LENG, (60, 110, 160, 110), 1)
    raj(730, TUSKE, IVEL, (186, 30, 186, 30, 186, 30), 1)
    raj(742, ORSZEM, SAJAT, (100, 50, 150), 2)
    raj(764, TUSKE, ZUHAN, (170, 150, 130, 110, 90, 70), 1)
    raj(776, ORSZEM, SZUR, (50, 90, 130, 170), 1)
    raj(792, TUSKE, KOVET, (40, 170, 40, 170, 100), 1)
    raj(808, ORSZEM, SAJAT, (60, 160, 110), 2)
    raj(822, TUSKE, IVEL, (30, 186, 30, 186, 30, 186), 1)
    raj(836, ORSZEM, LENG, (50, 90, 130, 170), 1)
    raj(848, TUSKE, KOVET, (170, 40, 170, 40), 1)
    parancs(880, VEGE, 0)


def palya5():
    return hullamok(otodik, vilag5.AGYUK)
