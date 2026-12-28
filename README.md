# Night Lightning

Készülő, saját sci-fi lövöldözős játék TVC-re, TVC256k++ kártyával: a Wisp nevű hajó ionviharban, éjszaka
repül a Hollow Moon elnémult bányakolóniája fölött. Egyelőre a zenei vázlat van kész.

## Zene: Dead Colony (első pálya, vázlat)

Saját szerzemény. Hangminta a vSID-en: [`dead_colony.mp3`](zene/dead_colony.mp3). A program:
[`nlzene.cas`](zene/nlzene.cas), `LOAD "NLZENE"`, 10 másodperc után magától a kártyán indul.

| Gomb | Mit csinál |
|---|---|
| szóköz nyomva | ionfelhő: csak a basszus és a dob lüktet |
| szóköz elengedve | **Arc**: kisül a villám, visszatér az egész zene |
| ESC | kilépés |

d-moll, 50 Hz-en 187,5 negyed/perc (egy nyolcad 8 képkocka). Bevezető 5 másodperc, utána 36 másodperces
hurok: A, A2, B és egy félhangokkal emelkedő átvezető. Szólamok: dallam; második dallam, a hosszú
hangok alatt a basszus párja (innen vesznek el az effektek); basszus a dobbal közösen. A basszus párja miatt a dob
nem vágja el a lüktetést.

A kotta a [`dal.py`](zene/dal.py)-ban van, fordítás: `python3 zene/build.py` (kell: sjasmplus). A lejátszó a
[`lib/hang.inc`](lib/hang.inc). Az Ep128web magjával, vSID-del kipróbálva; valódi gépen még nem futott.

## Könyvtárak

- [`zene`](zene/): a játék zenéi
- [`lib`](lib/): a hanglejátszó, a hangkártya-választó menü és a `.cas` fejléce; másolat a
  [TVC-Programok](https://github.com/kks2003/TVC-Programok) `jatekkeszlet` és `zenemotor` könyvtárából. Eltérés: a vSID-en a doboknak képkockánként
  változó hullámformája van (`dobok_sid`)

GNU GPL 2 vagy későbbi ([COPYING](COPYING)).

## Görgetős próba (`proba/`)

Két fájl kell egy könyvtárba: [`night.cas`](proba/night.cas) (`LOAD "NIGHT"`) és a pálya, [`nllevel1.cas`](proba/nllevel1.cas).
TVC256k++ kártyával fut. Videó: [`night.mp4`](proba/night.mp4). Fordítás: `python3 proba/build.py` (kell: sjasmplus, numpy, scipy).

- Irányítás: botkormány vagy kurzorbillentyűk; tűz: tűzgomb vagy szóköz; **Arc: M** vagy a botkormány második gombja; kilépés: ESC.
- **Két réteg:** elöl a kártya görgő csempés képe, mögötte a TVC saját 16 színű képe. A hasadékokon és aknákon át ez látszik; ha
  nincs lyuk a képernyőn, a program kicseréli (három háttér van).
- **A grafika számolt domborzat** (`domborzat.py`, `vilag.py`): magasság és anyag, ebből fény, vetett árnyék, 16 színű rácsozás.
  Minden csempének éjszakai és villámfényes képe is van; a váltás egyetlen kártyaregiszter.
- **Csempék** (`csempe.py`): a pályán közel ezerféle van, egyszerre 256 látszhat; a belépő sorokhoz kellőket a program menet közben
  másolja a kártya memóriájában.
- **Töltés:** a pályát a kártya saját fájlfüggvényei olvassák, egyenesen a gyors RAM-ba, felirat nélkül. Ha a fájl nem a kártya
  meghajtóján van, a rendszer szokásos kazettahívásai töltik be.
- A program maga állítja a képmegszakítást a kép utolsó sorára, mert a kártya regisztereit csak a képen kívül szabad átírni.
- A felhőben a zene lehalkul és elhallgat a dob; a felhőből kiérve visszatér.
- **Fegyverek**, négy-négy szint: Pulse (egyenes sugár), Scatter (2-5 lövés legyezőben), Seeker (1-3 célkövető rakéta). A Core azonnal
  egy szintet ad, a negyediken az Arcot tölti fel; a színes kapszula fegyvert vált, a szint marad. Minden ötödik kilőtt gép hagy
  valamit, felváltva Core-t és kapszulát.
- **Találat:** egy fegyverszint, az első szinten a hajó; három hajó van. Találat után 2 másodperc sérthetetlenség (villog). A gyűrűk
  lőnek, de a felhőben rejtőző hajóra nem; az Arc a lövedékeket is elsöpri. A játék végén tűzre indul az új.
- A Wisp öt fokozatban dől. **Sprite-ok:** 6 ellenség, 3 lövedék, 5 lövés, 1 felvehető, 1 hajó; a rajzkészletben 64-ből 56 foglalt.
- A pályafájl fejében változatszám van: a program csak a vele együtt készült pályát tölti be.
- Mérés (`build.py -DMERES`, emulátorban): több 44 másodperces futásban játék közben nem maradt ki képkocka; a kb. 62 000
  órajelből átlagosan kb. 37 000, a legrosszabb képkockában kb. 13 000 marad szabadon.
- **Éjszaka és nappal:** a pálya felénél (kb. 20 másodperc) egy nagy villámcsapás nappalra vált, a pálya újrakezdődésekor vissza
  éjszakára. Az Arc mindig az ellenkezőjére vált: éjjel világít, nappal sötétít.
- Még nincs benne: pályavég, főellenség, a további pályák.
