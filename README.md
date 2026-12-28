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
