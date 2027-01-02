# Night Lightning – Enterprise 128 + 2dfx, 2dfx-háttérrel (próba)

Az [`ep/`](../ep/README.md) továbbvitele. A kettő `.COM` és `.DAT` fájljait ne keverjük: a nevük azonos, a tartalmuk nem. Ami más:

- **A táj mögötti hátteret is a kártya rajzolja** (háttér-2DPT, `BLIT`), 384 × 240-ben, négyszer olyan finoman, mint a NICK. A képeket a
  [`hatter.py`](hatter.py) számolja, a kezelésük a [`hatter.inc`](hatter.inc). Ahol a táj mindent eltakar, a háttér kikapcsol.
- A csillogás ([`szikra.inc`](szikra.inc)) és a villámmal szétnyíló kép ([`nyil.inc`](nyil.inc)) is háttér-2DPT-vel készül.
  A villám és a vágás két széle előre megrajzolt kép ([`villam.py`](villam.py)), képkockánként négy `CROP_BLIT` húzza szét.
- A NICK csak a műszerfalat rajzolja, ezért egy videoszegmens elég: a program összesen 3 szegmenst tart meg.
- **LOADING...** (`lo_be`, `lo_ki`): induláskor középen, pályaváltáskor a pálya neve alatt. Egy sprite a kártyán, 6B2C00h-n, ahová más nem ír.
  Ha hiányzik egy fájl, a hibaüzenethez visszakapcsol a rendszer képére (LP_POINTER).
- **Apró mozgások a műszerfalon** ([`hudfx.inc`](hudfx.inc)): a logó villanása és a feliraton végigfutó fény, a teli ARC csíkjában futó fény, a hajók
  lángja. Csak akkor rajzol, ha az előző képkockából maradt rá idő.
- A megszakítás 25 sorral a képváltás előtt jön, hogy a sprite-lista kiérjen. Az `ep/`-ben a lista vége egy képpel később látszott.
- A tesztváltozatban be van kapcsolva a kártya villogó felkiáltójele (`render_overrun`), a rendes játékban nincs.

Mind az öt pálya (DEAD COLONY, CRYSTAL SHAFTS, METHANE SEA, THE FOUNDRY, THE CORE) a főellenségekkel, zenével, bemondással, kiértékeléssel és a villámmal kettényíló
pályaváltással. Utána jön a befejezés a görgetett szöveggel. Van címkép három nehézséggel, szünet, ranglista és bemutató.

- Kell hozzá: Enterprise 128, 2dfx kártya, és a kilenc fájl (`NIGHTEP.COM`, `NIGHTEP.DAT`, `NIGHT1.DAT`, `NIGHT2.DAT`, `NIGHT3.DAT`, `NIGHT4.DAT`, `NIGHT5.DAT`, `NIGHT6.DAT`, `NIGHT7.DAT`) egy meghajtón.
- SD-kártyáról (SDEXT, FAT12-es partíció): `:F:`, aztán `LOAD "NIGHTEP.COM"`.
- Irányítás: nyilak, WASD vagy joystick; SPACE lövés; CTRL, ALT vagy ENTER Arc; ESC szünet, a címképen kilépés. A nevet a ranglistába billentyűről vagy
  a nyilakkal, joystickkal lehet beírni, a SPACE vagy az ENTER fejezi be.
- A ranglista a `NIGHTEP.SCR` fájlba mentődik ugyanarra a meghajtóra; ha nem lehet írni, kikapcsolásig marad meg.
- A 2dfx kártyát Vaczkó Károly készítette.
- **Letöltés:** [`night_lightning_ep128_2dfx_hatter_teszt.zip`](../jatek/night_lightning_ep128_2dfx_hatter_teszt.zip), benne a rendes játék és a tesztváltozat.
- **Tesztváltozat:** `NIGHTEPT.COM`, a `NIGHT*.DAT` fájlok közösek. A gombjai a [`TESZT.TXT`](TESZT.TXT)-ben (1-6 a címképen, I B N U K G játék közben), a kódja a
  [`teszt.inc`](teszt.inc)-ben. A `NIGHTEP.COM`-ban ezek nincsenek benne.
- A RESET gomb és a kilépés is a BASIC-be visz vissza.
- Fordítás: `python3 ep2/build.py` (kell: sjasmplus, gcc, numpy, pillow, scipy) → `ep2/build/`.

A táj egyetlen nagy 2dfx sprite, a felhők és a gépek fölötte külön sprite-ok; a műszerfal a NICK 16 színű képe.
A játék logikája a TVC-s [`proba.asm`](../proba/proba.asm)-ból jön, a fordító emeli át.
A zene a DAVE-en szól, ugyanazokból a kottákból, mint a TVC-n ([`dal.py`](../zene/dal.py)); a hangszerek és a dobok a [`dave.py`](dave.py)-ban,
a meghajtó a [`dave.inc`](dave.inc)-ben.
A bemondás a DAVE D/A módján szól ([`beszed.inc`](beszed.inc)), 7812 Hz-en. A főellenség egyetlen 128 × 96-os sprite, minden állapota előre
megrajzolva a kártyán; a logikája ([`fonok.asm`](../proba/fonok.asm), [`ertekel.asm`](../proba/ertekel.asm)) szintén a TVC-é.

Pályánként egy fájl van ([`palyak.py`](palyak.py)): a program cserélhető része (az 5000h címtől: hullámok, zene, főellenség, a pálya
saját kódja), a műszerfal és a kártya tömörített rajzai a három háttérrel. Ami egyszer felkerült a kártyára, ott marad, újra csak kibontani kell.
A 2. pálya kristályait a program a kártyán lévő tájból törli ki ([`palya2.inc`](palya2.inc)). A 3. pálya
tengere külön, 8 fázisban mozgó réteg a táj mögött, a víz alatti búvárgépek e mögött a réteg mögött vannak ([`palya3.inc`](palya3.inc)).
A 4. pályán a táj mögött 16 soronként egy-egy sáv-sprite mozog (folyó fém, futószalag, prések), a főellenség kalapácsai is sprite-ok
([`palya4.inc`](palya4.inc)). Az 5. pálya plazmája, villámkapui és forgó jelei ugyanilyen sávok, a villámoszlop egy sprite
([`palya5.inc`](palya5.inc)). A befejezés ugyanilyen
fájl, mint egy pálya: a képei a [`befejezes.py`](befejezes.py)-ban készülnek, a menete a [`palya6.inc`](palya6.inc). A pályaváltás: [`nyil.inc`](nyil.inc).
A menü is ilyen fájl (`NIGHT7.DAT`): a képei a [`cimlap.py`](cimlap.py)-ban, a menete a [`menu.inc`](menu.inc)-ben; a szünet a [`szunet.inc`](szunet.inc).

## Valódi gépen

2027. január 2.: Enterprise 128 és 2dfx kártya, a tesztváltozat. Elindul, gyorsan tölt, a kép a helyén van, a mozgás sima, a zene és a bemondás jó, a túlfutást jelző
felkiáltójel nem jelent meg. Még nincs kipróbálva: megmarad-e a ranglista kikapcsolás után, és a RESET gomb. Az EXOS verziója még kérdés.
A töltés gyors, ezért a pálya nevének kb. 0,8 mp-es várakozása marad.
