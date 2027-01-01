# Night Lightning – Enterprise 128 + 2dfx (próba)

Az első pálya a hajóval, az ellenfelekkel, a felhőkkel és a villámlással, zenével és hangeffektekkel, a végén a riadóval, a THE WARDEN főellenséggel
és a kiértékeléssel. Menü és a többi pálya még nincs.

- Kell hozzá: Enterprise 128, 2dfx kártya, és a két fájl (`NIGHTEP.COM`, `NIGHTEP.DAT`) egy meghajtón.
- SD-kártyáról (SDEXT, FAT12-es partíció): `:F:`, aztán `LOAD "NIGHTEP.COM"`.
- Irányítás: nyilak, WASD vagy joystick; SPACE lövés; CTRL, ALT vagy ENTER Arc; ESC kilép.
- Fordítás: `python3 ep/build.py` (kell: sjasmplus, gcc, numpy, pillow, scipy) → `ep/build/`.

A táj egyetlen nagy 2dfx sprite, a felhők és a gépek fölötte külön sprite-ok; a műszerfal a NICK 16 színű képe.
A játék logikája a TVC-s [`proba.asm`](../proba/proba.asm)-ból jön, a fordító emeli át.
A zene a DAVE-en szól, ugyanazokból a kottákból, mint a TVC-n ([`dal.py`](../zene/dal.py)); a hangszerek és a dobok a [`dave.py`](dave.py)-ban,
a meghajtó a [`dave.inc`](dave.inc)-ben.
A bemondás a DAVE D/A módján szól ([`beszed.inc`](beszed.inc)), 7812 Hz-en. A főellenség egyetlen 128 × 96-os sprite, minden állapota előre
megrajzolva a kártyán; a logikája ([`fonok.asm`](../proba/fonok.asm), [`ertekel.asm`](../proba/ertekel.asm)) szintén a TVC-é.
