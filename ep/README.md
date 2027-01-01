# Night Lightning – Enterprise 128 + 2dfx (próba)

Az első pálya a hajóval, az ellenfelekkel, a felhőkkel és a villámlással. Zene, hang, főellenség és menü még nincs.

- Kell hozzá: Enterprise 128, 2dfx kártya, és a két fájl (`NIGHTEP.COM`, `NIGHTEP.DAT`) egy meghajtón.
- SD-kártyáról (SDEXT, FAT12-es partíció): `:F:`, aztán `LOAD "NIGHTEP.COM"`.
- Irányítás: nyilak, WASD vagy joystick; SPACE lövés; CTRL, ALT vagy ENTER Arc; ESC kilép.
- Fordítás: `python3 ep/build.py` (kell: sjasmplus, gcc, numpy, pillow, scipy) → `ep/build/`.

A táj egyetlen nagy 2dfx sprite, a felhők és a gépek fölötte külön sprite-ok; a műszerfal a NICK 16 színű képe.
A játék logikája a TVC-s [`proba.asm`](../proba/proba.asm)-ból jön, a fordító emeli át.
