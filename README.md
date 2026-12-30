# Night Lightning

**1.0** (2026. december 30.). Saját sci-fi lövöldözős játék TVC-re, TVC256k++ kártyával: a Wisp nevű hajó ionviharban, éjszaka
repül a Hollow Moon elnémult bányakolóniája fölött. Öt pálya, öt főellenség, befejezés, ranglista. A játék a [`proba`](proba/) könyvtárban van.

![Night Lightning](bemutato/thumbnail.png)

- **Játék:** [`night_lightning_256k_release.zip`](jatek/night_lightning_256k_release.zip), benne a `nightlightning.cas`, az öt pálya, a befejezés, a zenék és a kézikönyv magyarul, angolul. Mind egy könyvtárba kell a kártya
  meghajtóján, indítás: `LOAD "NIGHTLIGHTNING"`. Tesztváltozat, csalógombokkal:
  [`night_lightning_256k_teszt.zip`](jatek/night_lightning_256k_teszt.zip); ennek a fájljai külön a [`proba`](proba/) könyvtárban vannak. A kettő csak a `nightlightning.cas`-ban tér el.
  A változatok fájljai nem keverhetők: mindig az egész készletet kell fölmásolni. Az előző változat: [`jatek/korabbi`](jatek/korabbi/).
- **Bemutató videó:** [`night_lightning_trailer.mp4`](bemutato/night_lightning_trailer.mp4), a hozzá való szöveg: [`youtube_leiras.txt`](bemutato/youtube_leiras.txt)
  - Újraépítés: `bemutato/program/build.sh`, az eredmény a `bemutato/program/build` könyvtárba kerül (kell: ffmpeg, numpy, scipy, pillow; kb. másfél perc).
  - [`film.py`](bemutato/program/film.py): jelenetek, feliratok, átmenetek és az idővonal (`Q`); [`rajz.py`](bemutato/program/rajz.py): betűk, villám, COMING SOON logó;
    [`hangk.py`](bemutato/program/hangk.py): hang; [`borito.py`](bemutato/program/borito.py): borítókép. A felhasznált játékjelenetek és hangok a `klip` és a `hang` könyvtárban vannak.
- **Játékbemutató videó:** [YouTube](https://www.youtube.com/watch?v=dJKZ7jywTOI) (a megjelenésig privát), fájlban: [`night_lightning_bemutato.mp4`](bemutato/night_lightning_bemutato.mp4), a hozzá való szöveg: [`bemutato_leiras.txt`](bemutato/bemutato_leiras.txt), a magyar felirat
  időbélyegekkel: [`bemutato_magyar.srt`](bemutato/bemutato_magyar.srt), a borítókép: [`bemutato_thumbnail.png`](bemutato/bemutato_thumbnail.png)
  - Újraépítés: `bemutato/jatekvideo/build.sh` (kb. négy perc). A szövegek és az idővonal: [`tartalom.py`](bemutato/jatekvideo/tartalom.py), a rajz: [`video.py`](bemutato/jatekvideo/video.py), a hang: [`hangk.py`](bemutato/jatekvideo/hangk.py).
  - A játékos a jelenetekben: [`jatekos.cpp`](bemutato/jatekvideo/jatekos.cpp) (Ep128web-maghoz). Negyed másodpercenként több tucat mozdulatot kipróbál a gép egy másolatán, másfél másodpercre előre, és a legjobbat
    lépi meg; a fölösleges irányváltás pontlevonás, ezért nem remeg.

## Zene: Dead Colony (első pálya)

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
[`lib/hang.inc`](lib/hang.inc). Az Ep128web magjával, vSID-del kipróbálva és valódi gépen, a játékban is.

## Kézikönyv

Történet, képek, használati útmutató: [`Night_Lightning_kezikonyv.pdf`](konyv/Night_Lightning_kezikonyv.pdf) (magyar),
[`Night_Lightning_manual.pdf`](konyv/Night_Lightning_manual.pdf) (angol). Fordítás: `python3 konyv/build.py`.

## Könyvtárak

- [`zene`](zene/): a játék zenéi
- [`lib`](lib/): a hanglejátszó, a hangkártya-választó menü és a `.cas` fejléce; másolat a
  [TVC-Programok](https://github.com/kks2003/TVC-Programok) `jatekkeszlet` és `zenemotor` könyvtárából. Eltérés: a vSID-en a doboknak képkockánként
  változó hullámformája van (`dobok_sid`)

GNU GPL 2 vagy későbbi ([COPYING](COPYING)).

## A játék programja (`proba/`)

Egy könyvtárba kell a [`nightlightning.cas`](proba/nightlightning.cas) (`LOAD "NIGHTLIGHTNING"`) és a pályák: [`nllevel1.lvl`](proba/nllevel1.lvl), [`nllevel2.lvl`](proba/nllevel2.lvl), [`nllevel3.lvl`](proba/nllevel3.lvl),
[`nllevel4.lvl`](proba/nllevel4.lvl), [`nllevel5.lvl`](proba/nllevel5.lvl), a befejezés: [`nlending.lvl`](proba/nlending.lvl) és a zenék: [`nlmusics.lvl`](proba/nlmusics.lvl). A pályafájlok ZX7-tel tömörítettek, a kártya bontja ki őket. A ranglistát a program maga írja ide: `NLSCORES.DAT`.
TVC256k++ kártyával fut. Videó: [`night.mp4`](proba/night.mp4). Fordítás: `python3 proba/build.py` (kell: sjasmplus, numpy, scipy, pillow). A pályák kiszámolt csempéi a [`szamolt`](proba/szamolt/) könyvtárban vannak,
ezért a fordítás gyors, és minden gépen ugyanazt adja; ha egy pálya rajza változik, magától újraszámolja (pár perc).

- Irányítás: botkormány, kurzorbillentyűk (belső botkormány) vagy **W, A, S, D**; tűz: tűzgomb vagy szóköz; **Arc: CTRL**, illetve a botkormány második gombja; **M: zene ki/be** (a hangeffektek maradnak; a címképen és játék közben is). **ESC** játék közben: szünet, benne CONTINUE és MAIN MENU; a címképen: QUIT GAME? kérdés, és csak a YES lép ki a BASIC-be.
- **USB-egér:** induláskor `USE MOUSE?`. YES: minden fájl előre betöltődik a kártya lassú memóriájába, aztán a program kéri, hogy a pendrive helyére kerüljön
  az egér. Mozgatás: repülés; a végsebesség játék közben az **1-5** gombokkal állítható (képkockánként 2-6 képpont, alapból a 4-es: 5; a billentyűkkel 2); bal gomb: tűz, jobb: Arc, középső: szünet. A billentyűk és a botkormány is élnek. ESC-re egér nélkül megy tovább, de minden a memóriában marad: így a pályák között nincs töltés. Kilépéskor, ha van
  új eredmény a ranglistán, visszakéri a pendrive-ot a mentéshez. Az alapsebesség: `EG_MAX` az [`eger.asm`](proba/eger.asm) elején; a kérdés és a csere: [`egerbe.asm`](proba/egerbe.asm).
- **Csak a tesztváltozatban:** a címképről **Í**-vel indítva a Wisp sérthetetlen (`csalas`); a **2**-**5** a megfelelő pályát indítja, a **6** a befejezést.
  Együtt is megy: Í + 2. Tűzzel indítva minden a régi. A kiadásban nincs benne: `build.py -DKIADAS` (a `proba/build` könyvtárba készül).
- **Nehézség:** a címképen balra-jobbra állítható: EASY, NORMAL, HARD. Mindháromban három hajó van. EASY: több bónusz, ritkább és lassabb tűz, gyengébb
  főellenség; HARD: kevés bónusz, gyors és sűrű tűz, erősen követő gépek, a szétrepült Core-ból egy marad és hamar eltűnik, dupla pont. Minden szám egy
  táblában van (`neh_t`).
- **Két réteg:** elöl a kártya görgő csempés képe, mögötte a TVC saját 16 színű képe. A hasadékokon és aknákon át ez látszik; ha
  nincs lyuk a képernyőn, a program kicseréli (három háttér van).
- **A pályák vége** (`zaro.py`): a táj a főellenség előtt letört peremmel ér véget. A belseje a bent lévő csempékből áll, csak a perem csempéi újak; soronként legfeljebb
  hat töltődik be, mert ilyenkor már a sziréna és a bemondás is dolgozik.
- **A Wisp a THE END előtt** (`hajout.py`, `hajo_v` a `vegso.asm`-ban): a stáblista végén a szöveggel úszik be, leng, és amikor a kép megállt, kirepül; a PRESS FIRE csak utána jön.
- **A grafika számolt domborzat** (`domborzat.py`, `vilag.py`): magasság és anyag, ebből fény, vetett árnyék, 16 színű rácsozás.
  Minden csempének éjszakai és villámfényes képe is van; a váltás egyetlen kártyaregiszter.
- **Az első pálya (Dead Colony)** 2 perc 20 másodperc: éjszakai telepszél, lakótelep, villámcsapás után nappali sivatag, gyár, végül besötétedik, és egy
  ősi csatorna következik. Ennek a végén jön a főellenség.
- **A második pálya (Crystal Shafts)** (`vilag2.py`, `kristaly.asm`): lila sziklafalak közt a mélybe. Kristálygátak zárják az utat: a kék
  kövek három sebzés után szétrobbannak, az aranyak visszaverik a lövést, és a Wisp mindkettőnek nekiütközik. Az Arc a képen lévő összes kéket
  szétrázza. Új gép a fúró: megáll, a Wisp fölé áll, aztán lecsap. A lövegek helyén kristálytornyok vannak.
- **A harmadik pálya (Methane Sea)** (`vilag3.py`, `elo.asm`): sötétkék metántenger hullámzó csempékkel (8 fázis, képkockánként 128 bájt a
  gyors RAM 5. lapjáról), tankhajókkal, jégtáblákkal, kikötőkkel. A búvárgépek a víz alatt jönnek: ott csak az Arc éri őket, aztán
  fölbukkannak és lőnek. A főellenség **THE LEVIATHAN** (`foellen3.py`): csukott maggal alámerül, a Wisp fölé úszik, és szórva bukkan föl.
- **A negyedik pálya (The Foundry)** (`vilag4.py`, `pres.asm`): kohók, öntősorok, izzó acél. Az utat ütemre csapódó présfejek zárják el; a
  futószalagokon lövegek vándorolnak. A főellenség **THE HAMMERWORKS** (`foellen4.py`, `kalapacs.asm`): a kép teljes szélességében három kalapács, egyenként
  kell kilőni őket.
- **Az ötödik pálya (The Core)** (`vilag5.py`, `sziv.asm`): az építők obszidián és arany csarnokai a plazmamag körül. Villámkapuk zárnak és nyílnak; az Arc négy
  másodpercre kioltja őket. Az őrszemek eltűnnek, és máshol bukkannak elő. A főellenség **THE HEART OF THE STORM** (`foellen5.py`): három őrszem kering
  körülötte, a gömb csak akkor nyílik ki, ha mind elpusztult; közben villámoszloppal csap le.
- **Befejezés** (`vegso.py`, `vegso.asm`): menekülés az aknában (a háttér csíkjai állnak: háromszínű szakaszokból épülnek, és a TVC palettájának léptetésétől futnak lefelé, a falakkal együtt gyorsulva), a távolodó hold, az utolsó villám, a kolónia fényei, felúszó szöveg. A képek teljes
  képernyősek, a kártya a lassú memóriából másolja őket. EASY-n más a szöveg, HARD-on van benne egy mondattal több.
- **Pontszám:** hét jegy. **Ranglista** (`fejlec.py`, `tabla.asm`; a felirat a címkép stílusában): nyolc hely; a név a billentyűzetről vagy botkormánnyal írható be, az állás a kártya
  meghajtójára kerül (`NLSCORES.DAT`). Játék után gombnyomásra vár; a címképről 20 másodperc tétlenség után magától jön és megy, közben szól tovább a címkép zenéje. A programja a lassú memóriában vár (480000h).
- **Bemutató** (`demo.asm`): ha senki nem nyúl a géphez, a negyedik ranglista helyett (kb. 2 perc után) elindul az első pálya, és 34 másodpercig a gép játszik, villogó DEMO MODE felirattal.
  Nem felvétel: négy képkockánként dönt (kitér a lövedékek és a gépek elől, a felvehetőkért megy, vagy egy gép alá áll), és mindig más fegyverrel kezd. Bármelyik játékgombra vissza a címképre.
- **A ranglista mozgása** (`anim.asm`): a sorok felváltva balról és jobbról csúsznak be (tűzre azonnal a helyükre kerülnek; névbeíráskor nincs berepülés, rögtön lehet írni),
  utána néhány másodpercenként villámlik, közben gépek repülnek át a kép egész szélességében: kilenc jelenet (vadászat, kígyó, ék, üldözés, olló, körzés...), az első véletlen, és bármelyik
  jöhet tükrözve is. Egy jelenet csapatokból áll, soronként egy `CSAPAT`: honnan, milyen gyorsan, mekkora hullámmal repülnek. Egy jelenet akkor ér véget, amikor mindenki kiért a képről; a `repuloteszt.py` ellenőrzi, hogy közben senki nem ér a másikhoz. A sebességük: `J_SEB`. A kész kép két példányban áll a gyors memóriában, a második fejléce villámfényes
  (`fejlec.py`: `fejlec(feny=True)`), és a kártya egy regiszterrel vált köztük; az ég a TVC palettájával villan. Ez a rész az első pálya fájljában utazik (a bemondás előtti üres 8 KB-ban).
- **Szétnyíló kép az 1-4. pálya végén** (`nyilas.asm`, a pályák saját részében): villámcsapás alatt a TVC képéről másolat készül a kártya gyors RAM-jába,
  a villám végigszalad, és a kép két fele a műszerfallal együtt szétcsúszik. A Z80 soronként LDI-kkel rakja ki a két felet és a rést, nyolc egyre nagyobb
  lépésben. A következő pálya neve sprite-okból áll, ugyanott, ahol utána a kártya képén; a váltás alatt végig látszik.
- **Villámcsapás** (`szunet.asm`: `csapas`): az ötödik pálya végén, a GAME OVER után és a befejezés szövege után is.
- **A hold útja** (`vegso.py`: `ut_kepek`): a befejezésben a nagy hold 14 képen át úszik a sarokba, közben összemegy; ahol megáll, onnan a sprite-ok adják. A képekből csak a változó sáv van meg, tömörítve,
  a fájl addig üres helyein.
- **Szünet** (`szunet.asm`): a feliratok 12 sprite-ja a 3. gyors lap szabad felén kap helyet, a játék képe mögötte marad; a zene, a sziréna és a bemondás ott folytatódik, ahol megállt.
- **Értékelés a pálya végén** (`ertekel.asm`, a pályák saját részében): a LEVEL CLEAR alatt felpörög, a megjelent gépek hány százaléka robbant fel, aztán egy szöveg: PERFECT! (100),
  STORM ACE! (90), WELL DONE, WISP (75), NOT BAD, PILOT (55), THEY GOT AWAY (35), WAKE UP, PILOT! A 100% bónusza 10 000, 15 000 vagy 20 000 pont a fokozat szerint. A főellenség
  kísérői nem számítanak. A határok és a szövegek: `ERTEKEL` a `build.py`-ban.
- **Több pálya:** LEVEL CLEAR és egy villámcsapás után jön a következő; a fegyver, a szint, a hajók és a pontok megmaradnak. Minden pályafájl egészben a lassú memóriába
  kerül (780000h, a továbbiak 80000h-val lejjebb), és ott is marad, ezért egy pályát csak egyszer kell a meghajtóról tölteni. A befejezés fájlja is ilyen. A fájlban benne van a
  pálya saját kódja és adata is (zene, hullámok, főellenség, kristályok): ez a program végén, az `OVL` címtől cserélődik (`-DRESZ=n`).
- **Csempék** (`csempe.py`): a pályán kb. 2500-féle van, egyszerre 250 látszhat; a belépő sorokhoz kellőket a program menet közben
  másolja a kártya memóriájában. Ahol egyszerre túl sok kellene, ott a hasonlókat vonja össze a fordító, először a sziklán.
- **Szakaszok:** a pálya 128 soros darabjai a kártya lassú memóriájában várnak, kettő van egyszerre a gyors RAM-ban.
  A következőt játék közben a kártya másolja át, képkockánként 2 KB-ot, ezért a pálya hossza nem függ a gyors RAM-tól.
- **Hullámok** (`hullam.py`): 278 és 249 gép, előre megírt sorrendben, hatféle mozgással (zuhanó, kígyózó, visszaforduló, követő, talajhoz
  kötött, lecsapó). A lövegek a talapzatukon állnak, és a Wisp felé fordulnak. A tűzgyorsaság és a napszak is ebben a táblában van.
- **Zene:** külön szám szól a játék végén (a főtéma lassan, ereszkedő basszussal) és a pálya teljesítésekor.
- **Töltés:** a pályát a kártya saját fájlfüggvényei olvassák, egyenesen a gyors RAM-ba, felirat nélkül. Ha a fájl nem a kártya
  meghajtóján van, a rendszer szokásos kazettahívásai töltik be.
- A program maga állítja a képmegszakítást a kép utolsó sorára, mert a kártya regisztereit csak a képen kívül szabad átírni.
- A felhőben a zene kissé lehalkul, a felhőből kiérve visszatér.
- **Fegyverek**, négy-négy szint: Pulse (egyenes sugár), Scatter (2-5 lövés legyezőben), Seeker (1-3 célkövető rakéta). A Core azonnal
  egy szintet ad, a negyediken az Arcot tölti fel; a színes kapszula fegyvert vált, a szint marad. Minden nyolcadik kilőtt gép hagy
  valamit, felváltva Core-t és kapszulát.
- **Találat:** minden találat egy hajó. A Wisp szétrobban, a fegyver az első szintre esik, és a fejlesztéseiből legfeljebb két Core
  szétrepül: 8 másodpercig pattognak a képen, az új hajó összeszedheti őket. Három hajó van, minden 20 000. pontnál jön egy (háromig).
  A gyűrűk és a lövegek lőnek, a pálya második felében a szilánkok is, de a felhőben rejtőző hajóra senki; az Arc a lövedékeket is
  elsöpri. A lövedékek szakaszonként gyorsulnak.
- **Indulás:** a program semmit sem ír ki BASIC-ből; fekete képen LOADING... látszik, aztán a címkép is. A címkép villámcsapással jön be
  (`bejon.asm`): középről nyílik szét, közben a sorai remegnek; képsoronként írt kártyaregiszterek, a kép maga nem mozog. A játék végén (tűzre, vagy 20 mp után
  magától) a címképernyő jön vissza. Ennek saját zenéje van (`zene/dal.py`: intro), 28 ütem ismétlődik.
- **Címképernyő** (`title.png`; Prievara Zsolt, PZsolt képe): 256 x 216-os, 16 színű kártyakép átlátszó háttérrel, alatta 24 üres sor a feliratoknak. A program fájljának végén utazik
  ZX7-tel tömörítve (8000h fölé töltődik), induláskor a kártya bontja ki; onnantól a lassú memóriában áll (488000h), és onnan jön vissza, a feliratok alá is. Már a töltés
  alatt látszik. Mögötte a TVC 4 színű képén csillagok vannak, a pislákolásuk csak palettaírás.
  A két láng lüktet (sprite-ok, `grafika.py`: `langok`), a logó 16 fényes pontjának egyikén néha felcsillan egy csillag (`csillan`), és 8-10 másodpercenként villámlik: a kártya a két
  sárga villám sorait egy fehéren izzó másolatból írja a képre (4A0000h, induláskor készül: `vi_fest`), közben az ég és a keret is felvillan.
- **Műszerfal** (`hud.py`): a TVC saját 16 színű képén van. A logó, a SCORE és az ARC felirat a háttérképek része (a pályafájlban), a számok,
  a fegyvernevek, a szintjelek és a tartalék hajók képei a háttérképpel együtt töltődnek be, a TVC képének nem látszó végére (a 240. sortól).
  Eseményekre rövid animáció fut (`hud_anim`): a logó villáma fehéren izzik, ha az Arc elsüthető, tele van vagy elsült, és pirosan, ha a Wisp találatot kap; az
  elveszett hajó felvillan és szétesik, az új kirajzolódik; új szintnél a jele, új fegyvernél a neve villan; az Arc csíkja fokozatosan ürül; nagy pontnál a
  pontszám sárga. Képkockánként legfeljebb egy részlet rajzolódik, és csak ha az előző képkockából elég idő maradt.
- A Wisp képpontonként rajzolt (`grafika.py`), öt fokozatban dől. A gépek helye és sebessége 1/256 képpontos. **Sprite-ok:** 6 ellenség, 3 lövedék, 5 lövés, 1 felvehető, 1 hajó; a rajzkészletben mind a 64 hely foglalt.
- A pályafájl fejében változatszám van: a program csak a vele együtt készült pályát tölti be.
- Mérés (`build.py -DMERES`, emulátorban): három, egyenként a teljes pályát lefedő futásban játék közben nem maradt ki képkocka.
- **Éjszaka és nappal:** a pálya harmadánál egy nagy villámcsapás nappalra vált, a vége előtt visszasötétedik. Az Arc mindig az ellenkezőjére vált: éjjel világít, nappal sötétít.
- **Főellenség: THE WARDEN** (`foellen.py`, `fonok.asm`): 128 x 96 képpontos, csempékből rakott gép a táj helyén. A pálya
  végén üres sorok görögnek be, közben a kártya a lassú memóriából áthozza a második sprite-készletet és a gép két
  csempekészletét (rendes és fehéren villanó). A mozgás a két térkép váltásából és a kártya finom eltolásából áll össze.
  Előbb a két ágyút érdemes kilőni (Core esik belőlük), a szem csak nyitva sebezhető. A páncél elnyeli a lövést.
- **A második főellenség: THE OREBREAKER** (`foellen2.py`): ősi óriásfúró. A fúrófeje forog, és csukott maggal időnként a Wisp fölé áll és lezúdul.
  A vállán lévő kristálypáncél minden negyedik lövést visszaveri. A mag itt is csak nyitva sebezhető.
- **Bemondás** a WARNING felirat alatt (`zene/beszed.py`, `beszed.asm`): "Attention! Attention! You must all clear this area!"
  A TVC saját hangjának 16 fokozatú hangereje játssza, 7812,5 Hz-cel, a hangáramkör megszakításával; a 4 bites minta a
  kártya 14-15. lapjáról folyamatosan töltődik. A vSID közben a sziréna kottáját játssza (`dal.riado`), utána indul a
  főellenség rövid, körbejáró zenéje (`dal.fonok`). A minta (`zene/beszed.bin`) egy kapott felvételből készült; nyilvános
  kiadás előtt a felvétel felhasználási feltételeit meg kell nézni.
- **GAME OVER bemondás** (`zene/gameover.bin`; `beszed.asm`: `go_kezd`, `go_mond`): ugyanaz a lejátszó, alatta a záró zene (`dal.vege`) első üteme, egy lefelé
  lépkedő basszus. A hang és a zene 16 KB-ja az első pálya fájljában utazik, és az utolsó hajó után a WARNING, illetve a pálya zenéjének a helyére kerül. A beszéd
  mellett nem jutna minden kép elkészítésére idő, ezért közben minden pontosan fele sebességgel mozog (`go_var`). A felvétel: Universfield, "Game Over, deep male
  voice clip"; a felhasználási feltételeit nyilvános kiadás előtt ennek is meg kell nézni.
