; ============================================================================
; Night Lightning - görgetős próba: táj, Wisp, ionfelhő, Arc (TVC + TVC256k++)
; Copyright (C) 2026 kks2003 és a közreműködők. GNU GPL 2 vagy későbbi (../COPYING).
;
; Két réteg: elöl a kártya csempés, görgő képe, mögötte a TVC saját 16 színű képe. A táj átlátszó részein
; (hasadékok, aknák) a TVC képe látszik; ha épp nincs ilyen rész a képernyőn, a háttér kicserélődik.
; Minden pálya külön fájl (NLLEVEL1.LVL ...), egészben a kártya lassú memóriájába töltődik, és ott is marad: újra kezdve
; már nem kell tölteni. Induláskor onnan kerül a gyors RAM-ba, illetve a program OVL címére, ami a pályához tartozik.
; A gyors RAM lapjai:
;   1: látszó csempék (éjszakai, villámfényes), 2: sprite-ok, 3: két térkép (villanásmentes váltás), 10-12: háttérképek
;   4: a függvények paraméterei, átmenő hely, és a címképernyő adatai (az OVL-en kívül itt várnak)
;   A pálya 128 soros szakaszokból áll. Kettő van egyszerre a gyors RAM-ban:
;   6-7, 8-9: a csempéik, 13: a térképük, cserelistáik, felhőmaszkjuk. Amelyik elhagyta a képet, annak a helyére a
;   kártya másolja a következőt, képkockánként 2 KB-ot (folyam). Az utolsó kettő körbejár.
; Egyszerre 256-féle csempe látszhat; a belépő sorokhoz kellőket menet közben másolja be.
; A kártya grafikus regisztereit a megszakítás írja, a kép alján.
; ============================================================================
            DEFINE CIM_NELKUL
            IFNDEF RESZ            ; build.py: 0 a program, benne a címkép; 1-től a pályák cserélhető része (OVL)
            DEFINE RESZ 0
            ENDIF
            DEFINE CSAK_SID
            include "cas.inc"
P_SAVE      equ 0003h
F_EJ        equ 8                   ; csempekészletek kezdete / 2 KB
F_FENY      equ 12
F_TERKEP    equ 48                  ; 0C000h / 1 KB
TERKEP      equ 8000h
; a 13. lapon két 8 KB-os szakasz; a "sor" alsó bájtja 256 soros körben jár, a 7. bitje a szakasz fele
PALYA       equ 0C000h              ; 128 x 24 bájt; a másik félé +2000h
SOR_DB      equ SZAKASZOK * 128
TAJ_VEGE    equ 928 + 6             ; az első üres sor (zaro.py: T0 + SOROK)
L_CSERE     equ PALYA + 0C00h       ; soronként a cserelista címe
L_MASZK     equ PALYA + 0D00h       ; soronként 24 bit: felhő
L_EXTRA     equ 48h                 ; a lassú memóriában a ranglista programja
L_ZENEK     equ 49h                 ; a zenehallgató fájlja (NLMUSICS.LVL)
LASSU       equ 78h                 ; az első pálya helye a lassú memóriában: 780000h; a többié 80000h-val lejjebb
; a fájl részei a lassú memóriában, 256 bájtban: szakaszok, a főellenség (32 KB), bemondás (32 KB), OVL, sprite-ok, hátterek
FO_TAR      equ SZAKASZOK * 0A0h
H_OVL       equ FO_TAR + 100h
H_SPRITE    equ H_OVL + 20h
DARAB       equ 32                  ; 16 KB-os darab egy fájlban
H_MOZGO     equ H_SPRITE + 4 * 40h      ; a mozgó csempék (a 3. pályától), az 5. lapra
            assert H_MOZGO + 40h == DARAB * 40h
; az OVL eleje: a pálya belépési pontjai
ovl_zene    equ OVL                 ; a pálya zenéje
ovl_hull    equ OVL + 2             ; a hullámok
ovl_hp      equ OVL + 4             ; a főellenség részeinek ereje
ovl_gorget  equ OVL + 7
ovl_fonok   equ OVL + 10
ovl_arc     equ OVL + 13
ovl_kris    equ OVL + 16            ; képkockánként, a lövések után
ovl_mozg    equ OVL + 19            ; a 6-7. mozgásfajta, mint a mozgas
ovl_kezd    equ OVL + 22            ; a pálya elején egyszer
ov_ossz     equ OVL + 25            ; az értékeléshez: a pályán eddig ennyi gép jött,
ov_lott     equ OVL + 27            ; és ennyi robbant fel
ovl_demo    equ OVL + 29            ; csak az első pályán: a bemutató irányítása
ovl_demoir  equ OVL + 32            ; és a felirata
ovl_nyilas  equ OVL + 35            ; a pálya végének villámcsapása
CIM_ITT     equ 8000h + 2C00h       ; a 4. lapon: a címképernyő adatai (a kép nélkül)
CIM_HOSSZ   equ 1400h
cim_elso    equ OVL + 10            ; indulás: LOADING, a címkép kibontása és megjelenése
cim_csill   equ OVL + 16            ; a rajza a helyére; és képkockánként a felcsillanó csillag
cim_csilla  equ OVL + 19
cim_fedo    equ OVL + 13            ; a belapozott címkép átlátszó képpontjai feketére
CIM_ZX7     equ 8440h               ; a program fájljának vége: a címkép; betöltéskor ez is a 4. lap
OVL_ITT     equ 8000h + 400h        ; és az átmenő hely
L_PALYA     equ 13
L_CSEMPE    equ 6
L_HATTER    equ 10
HANGERO     equ 15
HALK        equ 6                   ; a zene a bemondás alatt
FELHO_HANG  equ 9                   ; és a felhőben
; sprite-ok: 0-5 ellenség, 6-8 lövedék, 9-13 lövés (8-13 a láncvillám is), 14 felvehető, 15 a Wisp
N_ELL       equ 6
N_GOL       equ 3
S_GOL       equ 6
N_GOL2      equ 3                   ; a főellenség magjának lövedékei: a 0-2. sprite-on
N_LOV       equ 5
S_LOV       equ 9
S_VIL       equ 8
S_TARGY     equ 14
S_SZOV      equ 6                   ; a játék végén: 8 sprite felirat
K_ELL       equ 10                  ; fázisok (vilag.py: spriteok); 0-9 a Wisp, dőlésenként két láng
K_ROB       equ 18
K_VIL       equ 21
K_PULSE     equ 29
K_SCAT      equ 33
K_SEEK      equ 35
K_GOL       equ 38
K_CORE      equ 40
K_SZOV      equ 48
K_AGYU      equ 60
K_ORB       equ 12                  ; a második sprite-lapon (0.) a gyűrűk helyén
K_WARN      equ 60
AGYU_Y      equ 5                   ; itt indul a löveg, hogy a talapzatán álljon
HAJOK       equ 3
VEDETT      equ 120                 ; az új hajó ennyi képkockáig sérthetetlen
TOLTES_MAX  equ 96
TOLTES_KELL equ 28
VEGE_IDO    equ 1024                ; 20 mp, a záró zene 19

start:      push ix
            push iy
            exx
            push bc
            push de
            push hl
            exx
            ld (basic_sp), sp
            ld hl, name_256k
            call find_card
            jr z, .van
            ld hl, sz_nincs
            ld bc, sz_nincs_v - sz_nincs
.ir:        push hl
            pop de                  ; DE = szöveg, BC = hossz
            rst 30h
            db 22h                  ; ED_BKOUT
            jp kilep.regi
.van:       ld (card_port), a
            add a, 4
            ld (gfx), a
            ld a, CARD_SID
            ld (card_type), a
            call cim_elso           ; LOADING, aztán a címkép is, már a töltés alatt
            call extra_el
            call eger_ker           ; USE MOUSE?
            ld a, (megvan)
            or a
            jr nz, .kesz
            call tolt
            jp nz, tolt_hiba
            ld a, 1
            ld (megvan), a
.kesz:      ld a, 1
            ld (gomb_v), a
            di
            ld sp, verem
            ld hl, 0038h
            ld de, mentve
            ld bc, 3
            ldir
            ld a, (P_SAVE)
            ld (de), a
            ld hl, valt
            ld de, valt_m
            ld bc, valt_v - valt
            ldir
            jp cim
; a TVC képe fekete, aztán 16 színű mód: előbb a törlés, hogy a régi kép ne villanjon fel a másik módban
fekete:     xor a
            out (0), a
            ld a, 90h
            out (2), a
            ld hl, 8000h
            ld de, 8001h
            ld bc, 3FFFh
            ld (hl), l
            ldir
            ld a, 0B0h
            out (2), a
            ld a, (0B13h)
            and 0FCh
            or 2
            out (6), a
            ret
indul:      call fekete
            ld a, (palya)
            cp PALYAK
            jp z, vegso
            ld hl, crtc_ki          ; amíg a kép összeáll, a TVC egy sort se mutasson
            call crtc
            ld hl, zaro
            call regs
            call sprite_be
            ld de, H_SPRITE + 40h   ; a három háttér
            ld hl, L_HATTER * 40h
            ld b, 3
.h:         push bc
            push de
            push hl
            call masol16
            pop hl
            pop de
            ld bc, 40h
            add hl, bc
            ex de, hl
            add hl, bc
            ex de, hl
            pop bc
            djnz .h
            ld de, H_OVL            ; a pálya saját része
            call ovl_be
            ld de, H_MOZGO
            ld hl, 5 * 40h
            call masol16
            call ovl_kezd
            ld hl, (ovl_hull)
            ld (hull_p), hl
            call neh_be             ; a nehézségi fokozat
            ld hl, ovl_hp
            ld de, fo_hp
            ld b, 3
.hp:        push bc
            push de
            ld c, (hl)
            inc hl
            push hl
            ld a, (n_ero)
            call skala
            pop hl
            pop de
            ld (de), a
            inc de
            pop bc
            djnz .hp
            ld a, L_PALYA
            call lap3
            ld a, 3
            call lap
            ld hl, TERKEP
            ld de, TERKEP + 1
            ld bc, 7FFh
            ld (hl), 0
            ldir
            ld b, 0                 ; az első két szakasz a lassú memóriából
            call szakasz_be
            ld b, 1
            call szakasz_be
            ld a, 1                 ; a 0. csempe átlátszó
            call lap
            ld hl, 8000h
            ld de, 0A000h
            ld b, 32
.t0:        ld (hl), 88h
            ld a, 88h
            ld (de), a
            inc hl
            inc de
            djnz .t0
            ld a, 3
            call lap
            ld b, 32                ; az első 32 sor cseréi: minden látszó csempe a helyére kerül
            ld a, (KEZDO_SOR + 32) & 255
.elo:       push bc
            dec a
            push af
            call csere_be
.cs:        call cserel
            ld a, (csere_db)
            or a
            jr nz, .cs
            pop af
            pop bc
            djnz .elo               ; a vége: ugyanaz a sor

            xor a                   ; az első két térkép
            ld (cel_lap), a
            ld b, 30
            call sorok
            ld a, 4
            ld (cel_lap), a
            call uj_cel
            ld b, 4                 ; a váltásig csak 7 képkocka van hátra
            call sorok
            call cserel
            ld a, 90h               ; videomemória és U3
            out (2), a
            ld a, L_HATTER          ; az első háttér, benne a műszerfal képe is
            call lap3
            ld hl, 0C000h
            ld de, 8000h
            ld bc, 240 * 64 + H_ADAT ; (a műszerfal rajzai a látható kép alatt)
            ldir
            ld a, 0B0h
            out (2), a
            ld a, L_PALYA
            call lap3
            call zene_init
            ld hl, (ovl_zene)
            call hg_zene
            ld hl, kezdo
            call regs
            ld hl, crtc_be
            call crtc
            call it_be
            jp kor

; a választott fokozat számai
neh_be:     ld a, (nehezseg)
            ld l, a
            ld h, 0
            ld d, h
            ld e, l
            add hl, hl              ; * 12
            add hl, de
            add hl, hl
            add hl, hl
            ld de, neh_t
            add hl, de
            ld de, n_targy
            ld bc, 12
            ldir
            ret
; A = C * A / 16, legfeljebb 255; B, DE, HL elromlik
skala:      ld e, c
            ld d, 0
            ld hl, 0
            ld b, 8
.k:         add hl, hl
            rla
            jr nc, .n
            add hl, de
.n:         djnz .k
            ld b, 4
.o:         srl h
            rr l
            djnz .o
            ld a, h
            or a
            ld a, l
            ret z
            ld a, 255
            ret
; bónusz ennyi gépenként, tűz ideje, lövedék sebessége, követés, a fúró remegése innen, a Core-ok száma, ideje,
; a főellenség ereje, csukva, nyitva, pont szorzója (fél), új hajó (száz pont, a szorzó előtt)
neh_t:      db 5, 24, 13, 9, 70, 2, 250, 12, 21, 21, 0, 100
            db 8, 16, 16, 14, 84, 2, 200, 16, 16, 16, 1, 200
            db 12, 10, 21, 22, 93, 1, 110, 22, 11, 12, 2, 250
n_targy:    db 0                    ; a mostani fokozaté
n_tuz:      db 0
n_seb:      db 0
n_kov:      db 0
n_rem:      db 0
n_ron:      db 0
n_ronido:   db 0
n_ero:      db 0
n_zar:      db 0
n_nyit:     db 0
n_pont:     db 0
n_hajo:     db 0
nehezseg:   db 1                    ; 0 EASY, 1 NORMAL, 2 HARD; a címképen állítható

; a képkockánkénti megszakítás bekapcsolása
it_be:
            ld hl, crtc_it          ; a megszakítás a kép utolsó sorában jöjjön, bármit hagyott is ott más
            call crtc
            ld a, 0C3h
            ld (0038h), a
            ld hl, irq
            ld (0039h), hl
            ld (irq_be), a          ; (A nem 0)
            out (7), a
            ei
            ret

; a befejezés és a ranglista: a saját része mindent maga csinál
vegso:      ld de, H_OVL
            call ovl_be
            jp OVL
; a ranglista; A: 0 a címképről, 1 játék után
tabla_be:   ld (valasz), a
            ld a, L_EXTRA
; a lassú memória A. 64 KB-jának elejéről az OVL-re, és indul
lassu_ovl:  ld hl, lassu
            ld b, (hl)
            ld (hl), a
            push bc
            ld de, 0
            call ovl_be
            pop bc
            ld a, b
            ld (lassu), a
            ld a, (valasz)
            jp OVL
; 8 KB a lassú memóriából (DE) az OVL-re
ovl_be:     ld hl, 104h
            ld a, 20h
            call masol
            ld a, 4
            call lap
            ld hl, OVL_ITT
            ld de, OVL
            ld bc, 2000h
            ldir
            ret
; induláskor: a ranglista programja a lassú memóriába, az állása a fájljából
extra_el:   call kartya_be
            xor a
            call lap
            ld hl, EXTRA
            ld de, 8000h
            call dzx7_standard
            ld a, 4
            call lap
            ld a, L_EXTRA
            ld (lassu), a
            xor a
            call lassuba
            ld a, LASSU
            ld (lassu), a
            ld hl, pontfajl
            ld a, 1                 ; olvasásra
            call fajl_nyit
            jr nz, .v
            ld hl, 16 + SC_DB * SC_MERET
            ld de, FV_FEJ
            ld a, 1
            call olvas
            jr nz, .z
            ld hl, FV_PAR + FV_FEJ
            ld de, sc_fej
            ld b, 16
.f:         ld a, (de)
            cp (hl)
            jr nz, .z
            inc hl
            inc de
            djnz .f
            ld bc, SC_DB * SC_MERET
            ldir
.z:         ld a, FV_ZAR
            call fv
.v:         ld a, (P_SAVE)
            out (2), a
            ei
            ret
; a kártya függvényeinek paraméterei a 4. lap elején, az a 8000h-n
kartya_be:  di
            ld a, 0B0h
            out (2), a
            ld a, 4
            call lap
            xor a
            jp fv_hely
; HL = név, A = mód -> Z: megnyílt
fajl_nyit:  ld de, FV_PAR
            ld (de), a
            inc de
            ld a, 1
            ld (de), a
            inc de
            ld bc, 13
            ldir
            ld a, FV_NYIT
            jp fv
; a mostani pálya sprite-jai a 2. lapra
sprite_be:  ld de, H_SPRITE
            ld hl, 2 * 40h
; 16 KB a pálya fájljának DE helyéről a gyors RAM HL helyére (256 bájtban)
masol16:    ld a, 40h
masol:      push af
            ld a, (lassu)
            add a, d
            ld d, a
            pop af
.m:         ld (foly_par + 7), a
            ld (foly_par + 1), hl
            ld (foly_par + 4), de
            call foly_kuld
            ld a, 8
            ld (foly_par + 7), a
            ret
; a címképernyő adatai vissza az OVL-re
ovl_cim:    ld a, 4
            call lap
            ld hl, CIM_ITT
            ld de, OVL
            ld bc, CIM_HOSSZ
            ldir
            ret

; ---- egy pálya eleje: a neve, és ha még nincs bent, a betöltése -----------------------------------------------
palya_be:   call ovl_cim
            call ures_kep
            ld a, (palya)
            ld b, a
            ld c, 1
            inc b
            ld a, LASSU + 8
.l:         sub 8
            rlc c
            djnz .l
            rrc c
            ld (lassu), a
            ld a, c
            ld (kell), a
            ld a, (palya)           ; LEVEL n, alatta a neve
            cp PALYAK
            ld hl, fajl_v
            jr z, .fn
            ld hl, fajl_p
.fn:        ld de, fajlnev + 3
            ld bc, 5
            ldir
            add a, '1'
            cp '1' + PALYAK
            jr nz, .fd
            ld a, 'G'
.fd:
            ld (fajlnev + 8), a
            ld hl, fajlnev + 1
            ld de, sz_hiba + 12
            ld bc, 8
            ldir
            ld a, (palya)
            add a, a
            add a, a
            ld e, a
            ld d, 0
            ld ix, nevek
            add ix, de
            ld l, (ix)
            ld h, (ix + 1)
            ld de, 8000h + 86 * 128 + 40
            ld c, 48
            call kiir
            ld l, (ix + 2)
            ld h, (ix + 3)
            ld de, 8000h + 112 * 128 + 28
            ld c, 72
            call kiir
            ld a, (megvan)
            ld hl, kell
            and (hl)
            push af
            call z, tolt_felirat
            ld hl, cim_reg1
            call regs
            pop af
            jr z, .be
.mutat:     ld b, 3                 ; bent van: még kb. 1,7 mp-ig látszik a neve, gyors töltés után is
            ld hl, 0
.v:         dec hl
            ld a, h
            or l
            jr nz, .v
            djnz .v
            jp indul
.be:        ld sp, (basic_sp)       ; a rendszer töltője a puffert használja, ott a veremnek most nincs helye
            call os_be
            call tolt
            jp nz, tolt_hiba
            di
            ld sp, verem
            ld a, (megvan)
            ld hl, kell
            or (hl)
            ld (megvan), a
            ld a, 0B0h
            out (2), a
            ld a, 3                 ; a LOADING... már nem kell
            call lap3
            ld hl, 8000h + 201 * 128
            ld de, 8001h + 201 * 128
            ld bc, 21 * 128 - 1
            ld (hl), 0
            ldir
            jr .mutat
; a rendszer megszakítása
os_be:      ld hl, mentve
            ld de, 0038h
            ld bc, 3
            ldir
            ld a, (hl)
            ld (P_SAVE), a
            ret
; fekete kártyakép a 2-3. lapon
ures_kep:   xor a                   ; (a címkép villámától a keret is világíthat)
            out (0), a
            ld a, 2
            call lap
            ld a, 3
            call lap3
            ld hl, 8000h
            ld de, 8001h
            ld bc, 77FFh
            ld (hl), l
            ldir
            ret

; ---- címképernyő: 256 x 240-es, 16 színű kép a 6-7. lapon (oda induláskor a pálya kerül) -----------------------
; LOADING... a belapozott képre, a későbbi PRESS FIRE helyére
; a fokozat neve a címképre, a PRESS FIRE alá: 96 x 11 képpont
neh_ir:     ld a, (nehezseg)
; A = hányadik felirat (3, 4: a kilépés kérdésének két válasza)
.a:         push af
            ld a, 113               ; előbb a kép a helyére
            call cim_resz
            call cim_lapok
            pop af
            add a, a
            ld e, a
            ld d, 0
            ld hl, (cim_neh)
            add hl, de
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld de, 8000h + 227 * 128 + 40
            ld bc, 11 * 256 + 48
            call kiir.b
lap_vissza: ld a, L_PALYA           ; ahogy a játék és a címkép ciklusa várja
            call lap3
            ld a, 3
            jp lap
cim_lapok:  ld a, 6
            call lap
            ld a, 7
            jp lap3
tolt_felirat:
            ld hl, (cim_load)
            ld de, 8000h + 201 * 128 + 40
            ld c, 48
; HL = tömörített, 21 soros felirat, DE = hová, C = bájt / sor; a képernyő alatti 2 KB-on bomlik ki. IX marad
kiir:       ld b, 21
.b:         push bc
            push de
            ld de, 0F800h
            call dzx7_standard
            pop de
            pop bc
            ld hl, 0F800h
            ld a, b
.s:         push bc
            push de
            push af
            ld b, c
.m:         ld a, (hl)              ; az átlátszó képpontok helyén a kép marad
            inc hl
            xor 88h
            ld c, a
            and 0F0h
            jr nz, .m1
            ld a, (de)
            xor 88h
            and 0F0h
            or c
            ld c, a
.m1:        ld a, c
            and 0Fh
            jr nz, .m2
            ld a, (de)
            xor 88h
            and 0Fh
            or c
            ld c, a
.m2:        ld a, c
            xor 88h
            ld (de), a
            inc de
            djnz .m
            pop af
            pop de
            ex de, hl
            ld c, 128
            add hl, bc
            ex de, hl
            pop bc
            dec a
            jr nz, .s
            ret
; a címkép a lassú memóriából (L_EXTRA, +8000h); cim_resz: a 2 * A. sortól
cim_bont:   ld a, 0B0h
            out (2), a
            xor a
cim_resz:   ld c, a
            add a, 80h
            ld l, a
            ld h, 1
            ld e, a
            ld d, L_EXTRA
            ld a, 78h
            sub c
            jp masol.m
cim_reg1:   db 90h, 0, 91h, 0, 0A4h, 1, 0A5h, 0, 0A6h, 0, 0A7h, 0, 0A0h, 3, 0FFh
cim_reg:    db 90h, 0, 91h, 0, 0A4h, 3, 0A5h, 0, 0A6h, 0, 0A7h, 0, 0A0h, 3, 0FFh
CSILLAG     equ 190
csillagok:  db 80h, 08h, 88h
; HL = ütem (0-15): a három csillagcsoport fénye
csill_pal:  ld de, csill_t
            add hl, de
            xor a
            out (60h), a
            ld a, (hl)
            out (61h), a
            ld de, 5
            add hl, de
            ld a, (hl)
            out (62h), a
            add hl, de
            ld a, (hl)
            out (63h), a
            ret
csill_t:    db 15h, 15h, 55h, 55h, 15h, 15h, 01h, 01h, 01h, 15h, 15h, 51h, 55h, 15h, 01h, 01h
            db 15h, 15h, 55h, 55h, 15h, 15h, 01h, 01h, 01h, 15h
; csillagos ég a TVC képére (90h), utána B0h
csillagos:
            ld b, CSILLAG
.cs:        call veletlen
            ld a, (mag)
            ld e, a
            ld a, (mag + 1)
            ld c, a
            and 3Fh
            cp 3Ch
            jr nc, .cs
            or 80h
            ld d, a
            ld a, b
            and 3
            jr z, .cs1
            ld hl, csillagok - 1
            add a, l
            ld l, a
            jr nc, .cs2
            inc h
.cs2:       ld a, (hl)              ; a négy képpont egyike
            bit 7, c
            jr z, .cs3
            rrca
.cs3:       bit 6, c
            jr z, .cs4
            rrca
            rrca
.cs4:       ld (de), a
.cs1:       djnz .cs
            ld a, 0B0h
            out (2), a
            ret
cim_reg2:   db 9Eh, 2, 94h, 255, 95h, 255, 0FFh
; a pálya már bent van: zene, villogó PRESS FIRE
cim:        ld a, (zene_el)         ; a ranglistáról vagy a zenéktől jövünk vissza: a zene szól, az ég a helyén van
            or a
            jr z, .teljes
            call kep_el
            call ovl_cim
            call cim_bont
            jr .kozos
.teljes:    call fekete             ; (a címkép eltakarja)
            call ovl_cim
            ld a, LASSU             ; az első pálya sprite-jai: a ranglistán is ezek repülnek (a befejezésé törmelék)
            ld (lassu), a
            call sprite_be
            ld hl, 0
            call csill_pal
            call mod4               ; mögötte csillagos ég a TVC 4 színű képén: a három szín három csoport,
                                    ; a palettájuk pislákol
            ld a, 90h
            out (2), a
            call csillagos
            call cim_bont           ; most már az átlátszó háttérrel
            ld a, (bejott)
            or a
            call nz, bejon
.kozos:     call cim_kepre
            ld hl, 0
            ld (tetlen), hl
            ld hl, s_x + 2 * S_SZOV
            ld a, 104
            ld b, 4
.x:         ld (hl), a
            inc hl
            inc hl
            add a, 24
            djnz .x
            ld hl, s_y + 2 * S_SZOV
            ld b, 4
.y:         ld (hl), 226
            inc hl
            inc hl
            djnz .y
            ld hl, s_faz + S_SZOV
            ld a, K_SZOV + 4
            ld b, 4
.f:         ld (hl), a
            inc hl
            inc a
            djnz .f
            call cim_csill
            call neh_ir
            ld hl, zene_el
            ld a, (hl)
            ld (hl), 0
            or a
            jr nz, .k
            call zene_init
            ld hl, hz_intro
            call hg_zene
            call it_be
.k:         ld a, (kesz)
            or a
            jr nz, .k
            ld hl, ido
            inc (hl)
            ld a, (hl)
            and 20h
            jr z, .v
            ld a, 1
.v:         ld hl, s_be + S_SZOV
            ld b, 4
.b:         ld (hl), a
            inc hl
            djnz .b
            ld a, 1
            ld (kesz), a
            ld hl, (tetlen)         ; egy idő után a ranglista
            inc hl
            ld (tetlen), hl
            ld a, h
            cp high TETLEN
            jp nc, cim_tabla
            ld a, (ido)
            rrca
            rrca
            rrca
            and 0Fh
            ld l, a
            ld h, 0
            call csill_pal
            call cim_csilla
            call bemenet
            ld hl, uj_gomb
            bit 3, (hl)
            jp nz, kerdes
            ld c, a
            call lock_e
            jp nz, zenek
            ld a, (uj_gomb)
            and 3
            jr z, .nn
            ld hl, nehezseg
            rrca                    ; balra könnyebb, jobbra nehezebb
            ld a, (hl)
            jr c, .jobb
            dec a
            dec a
.jobb:      inc a
            cp 3                    ; (a 0 előtti a 255)
            jr nc, .hat
            ld (hl), a
            call neh_ir
            ld a, EFF_FEGYVER
            call hg_effekt
.hat:       jp cim_megint           ; a tétlenség ideje elölről: ne jöjjön a ranglista, amíg választ
            ds 3                    ; (a pályafájlok címei ne változzanak)
.nn:        ld a, c
            and 20h
            ld c, a
            ld a, (0B11h)           ; IDEIGLENES, a teszteléshez: a 0. sorban Í (5. bit): sérthetetlen, 2, 3, 4, 5 (2., 1., 7., 0. bit): pálya, 6 (4. bit): a befejezés
            and 0F0h
            out (3), a
            in a, (58h)
            cpl
            IFDEF KIADAS
            and 0                   ; (ugyanolyan hosszú, így a pályafájlok közösek)
            ELSE
            and 0B7h
            ENDIF
            ld b, a
            ld hl, vege_t           ; előbb fel kell engedni; az első gomb után még 12 képkockáig gyűjti a többit
            ld a, (hl)
            cp 2
            jr nc, .gy
            ld a, b
            or c
            jr nz, .le
            ld (hl), 1
            jp .k
.le:        ld a, (hl)
            or a
            jp z, .k
            xor a
            ld (cim_gomb), a
.gy:        inc (hl)
            ld a, (hl)
            ld hl, cim_gomb
            ld c, a
            ld a, (hl)
            or b
            ld (hl), a
            ld b, a
            ld a, c
            cp 14
            jp c, .k
            ld a, b
            and 20h
            ld (csalas), a
            xor a
            bit 2, b
            jr z, .p3
            inc a
.p3:        bit 1, b
            jr z, .p4
            ld a, 2
.p4:        bit 7, b
            jr z, .p5
            ld a, 3
.p5:        bit 0, b
            jr z, .p
            ld a, 4
.p:         bit 4, b                ; 6: a befejezés
            jr z, .pj
            ld a, PALYAK
.pj:        ld (palya), a
            xor a
            ld (demo), a
            jp ujra

; ---- a pályafájl: 16 bájt fej, a darabok hossza (2 bájt, a végén 0), aztán a darabok: 16 KB-onként ZX7-tel tömörítve ----
;      Egy darab a T_LAP lapra töltődik, a kártya kibontja a 0. lapra, onnan megy a lassú memóriába. -> NZ: hiba
;      Ha a fájl a kártya meghajtóján van, a kártya saját függvényei töltik, egyenesen a gyors RAM-ba:
;      felirat nélkül. Különben (más fájlkezelőnél) a rendszer kazettahívásai.
T_LAP       equ 13
FEJ_H       equ 16 + 2 * (DARAB + 1)
FV_NYIT     equ 81h
FV_ZAR      equ 82h
FV_OLVAS    equ 89h                 ; olvasás a gyors RAM-ba
FV_IR       equ 88h                 ; írás a gyors RAM-ból
FV_ZX7      equ 14h                 ; ZX7 kibontása
FV_PAR      equ 8000h               ; a 4. lap: a függvények paraméterei
FV_PAR2     equ FV_PAR + 128
FV_FEJ      equ 100h                ; itt a 4. lapon: a fájl feje
tolt:       call kartya_be          ; (a rendszer megszakítása átlapozná a memóriát)
            ld hl, fajlnev
            ld a, 1
            call fajl_nyit
            jr nz, .nincs
            ld hl, FEJ_H
            ld de, FV_FEJ
            ld a, 1                 ; a 4. lap: 10000h
            call olvas
            jr nz, .zar
            ld hl, FV_PAR + FV_FEJ
            ld de, puffer
            ld bc, FEJ_H
            ldir
            call fej_jo
            jr nz, .zar
.l:         call kov_db
            jr z, .zar              ; a végén: kész (Z)
            ld de, (T_LAP & 3) << 14
            ld a, T_LAP >> 2
            call olvas
            jr nz, .zar
            call kibont
            jr z, .l
.zar:       push af
            ld a, FV_ZAR
            call fv
            pop af
            push af
            ld a, (P_SAVE)
            out (2), a
            pop af
            ei
            ret
.nincs:     ld a, (P_SAVE)
            out (2), a
            ei
            jp tolt_os
fej:        db "NIGHT LIGHTNINGS"
; a pufferben a fej -> Z: ehhez a programhoz való
fej_jo:     xor a
            ld (t_lap), a
            ld hl, fej
            ld de, puffer
            ld b, 16
.f:         ld a, (de)
            cp (hl)
            ret nz
            inc hl
            inc de
            djnz .f
            ret
; -> HL: a következő darab hossza; Z: nincs több
kov_db:     ld a, (t_lap)
            add a, a
            add a, 16
            ld l, a
            ld h, puffer >> 8
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            or h
            ret
; a T_LAP lapról a 0.-ra, onnan a lassú memória következő 16 KB-jába -> Z: jó; a 8000h-n a 4. lap látszik
kibont:     ld hl, 0                ; cél (3), forrás (3), aztán a kártya ideírja a kibontott hosszt
            ld (FV_PAR2), hl
            ld h, (T_LAP & 3) << 6
            ld (FV_PAR2 + 3), hl
            xor a
            ld (FV_PAR2 + 2), a
            ld a, T_LAP >> 2
            ld (FV_PAR2 + 5), a
            ld a, 1
            call fv_hely
            ld a, FV_ZX7
            call fv
            ret nz
            ld a, (FV_PAR2 + 7)
            cp 40h
            ret nz
            ld hl, t_lap
            ld a, (hl)
            inc (hl)
; a 0. lap a lassú memória A. 16 KB-jába (LASSU-tól) -> Z: jó; a 8000h-n a 4. lap látszik
lassuba:    ld l, a
            ld h, 0                 ; A * 4000h = (A * 64) * 100h
            REPT 6
            add hl, hl
            ENDR
            ld a, (lassu)
            add a, h
            ld h, a
            ld (FV_PAR2 + 1), hl    ; cél (3), forrás (3), hossz (3)
            xor a
            ld (FV_PAR2), a
            ld (FV_PAR2 + 5), a
            ld (FV_PAR2 + 8), a
            ld h, a
            ld l, a
            ld (FV_PAR2 + 3), hl
            ld hl, 4000h
            ld (FV_PAR2 + 6), hl
            ld a, 1                 ; a fájl azonosítója a 8000h-n van, ezért itt 128 bájttal feljebb
            call fv_hely
            ld a, 0Eh
            call fv
            push af
            xor a
            call fv_hely
            pop af
            ret
; HL = hossz, A:DE = cél a gyors RAM-ban -> Z: mind megjött
olvas:      ld (.f + 1), a
            ld a, FV_OLVAS
.k:         ld (.g + 1), a          ; (írásnál FV_IR: ugyanezek a paraméterei)
            ld (FV_PAR + 4), hl
            ld (FV_PAR + 7), de
.f:         ld a, 0
            ld (FV_PAR + 9), a
            xor a
            ld (FV_PAR + 6), a
            push hl
.g:         ld a, 0
            call fv
            pop de
            ret nz
            ld hl, (FV_PAR + 4)     ; ennyi jött meg
            or a
            sbc hl, de
            ret
; a függvények paraméterei A * 128-tól
fv_hely:    ld b, a
            ld a, (gfx)
            ld c, a
            ld a, 0C1h
            out (c), a
            inc c
            out (c), b
            ret
; A = függvény -> Z: jó. A kártya másik magja futtatja: addig semmihez nem szabad nyúlni, amíg a C0h nem 255
fv:         ld b, a
            ld a, (gfx)
            ld c, a
            ld a, 0C0h
            out (c), a
            inc c
            out (c), b
            dec c
            ld e, 8                 ; időkorlát: kb. 10 s
            ld hl, 0
.v:         ld a, 0C0h              ; olvasás előtt mindig újra ki kell választani
            out (c), a
            inc c
            in a, (c)
            dec c
            inc a
            jr z, .kesz
            dec hl
            ld a, h
            or l
            jr nz, .v
            dec e
            jr nz, .v
            inc a                   ; lejárt: NZ
            ret
.kesz:      ld a, 0C2h
            out (c), a
            inc c
            in a, (c)
            or a
            ret
tolt_os:    ld de, fajlnev
            rst 30h
            db 0D3h                 ; megnyitás olvasásra
            or a
            ret nz
            ld de, puffer
            ld bc, FEJ_H
            rst 30h
            db 0D2h
            or a
            jr nz, .hiba
            call fej_jo
            jr nz, .hiba
.l:         call kov_db
            jr z, .kesz
            ld de, 0C000h
.d:         push hl
            push de
            ld bc, PUFFER_H
            or a
            sbc hl, bc
            jr nc, .t
            add hl, bc
            ld b, h
            ld c, l
.t:         push bc                 ; ennyi jön most
            ld de, puffer + PUFFER_E
            rst 30h
            db 0D2h
            pop bc
            pop de
            or a
            jr nz, .hiba2
            di                      ; a rendszer a 3. lapon a saját ROM-ját látja: csak a másolás idejére U3
            ld a, 0B0h
            out (2), a
            push bc
            ld a, T_LAP
            call lap3
            pop bc
            push bc
            ld hl, puffer + PUFFER_E
            ldir
            ld a, 5
            call lap3
            ld a, (P_SAVE)
            out (2), a
            ei
            pop bc
            pop hl
            or a
            sbc hl, bc
            jr nz, .d
            di
            ld a, 0B0h
            out (2), a
            ld a, 4                 ; a függvény paraméterei
            call lap
            call kibont
            ld b, a
            ld a, (P_SAVE)
            out (2), a
            ei
            ld a, b
            jr z, .l
            jr .hiba
.kesz:      rst 30h
            db 0D4h
            xor a
            ret
.hiba2:     pop hl
.hiba:      push af
            rst 30h
            db 0D4h
            pop af
            ret
tolt_hiba:  di
            ld hl, zaro
            call regs
            call fekete
            ld a, (P_SAVE)
            out (2), a
            ld a, (0B13h)
            out (6), a
            ei
            ld c, 1
            rst 30h
            db 04h                  ; VMODE
            ld hl, sz_hiba
            ld bc, sz_hiba_v - sz_hiba
            jp start.ir
t_lap:      db 0
fajlnev:    db 12, "NLLEVEL1.LVL"
fajl_p:     db "LEVEL"
fajl_v:     db "ENDIN"
fajl_z:     db "MUSIC"
sz_hiba:    db "Cannot load NLLEVEL1.LVL", 0Dh, 0Ah
sz_hiba_v:
sz_ment:    db "High scores saved", 0Dh, 0Ah
sz_ment_v:
sz_kosz:    db "Thanks for playing", 0Dh, 0Ah, "NIGHT LIGHTNING!", 0Dh, 0Ah
sz_kosz_v:

; ---- főciklus: 50 képkocka/s ------------------------------------------------------------
kor:        ld hl, 0                ; HL méri a szabad időt (35 órajel körönként)
.v:         inc hl
            ld a, (kesz)
            or a
            jr nz, .v
            ld (szabad), hl
            IFDEF MERES
            call meres
            ENDIF
            ld a, (allapot)
            cp 2
            call z, go_mond
            ld a, (fo)
            cp 2
            push af
            call c, gorget
            pop af
            call nc, ovl_gorget
            call bemenet
            ld (nyers), a
            ld a, (demo)
            rlca
            call c, ovl_demo
            ld a, (allapot)
            or a
            jr z, .j
            xor a                   ; nincs hajó: nincs irányítás
            ld (gombok), a
.j:         call hajo
            call felhoben
            call arc
            call lovesek
            call ovl_kris
            call roncs
            call ellenseg
            call golyok
            call ovl_fonok
            call targy
            call villam
            call vege
            call go_var
            ld a, (demo)
            rlca
            call c, ovl_demoir
            ld a, 1
            ld (kesz), a
            call kijelzo_frissit
            ld a, (uj_gomb)
            bit 3, a
            call nz, szunet
            jp kor

; vissza a címképernyőre, illetve új játék a pálya elejéről: a változók a kezdőértékükre
cimre:      ld a, (allapot)         ; ha a pálya megvan, jön a következő: a fegyver, a hajók és a pontok maradnak
            cp 3
            jr nz, .cim
            ld a, (palya)
            inc a
            ld (palya), a
            ld hl, fegyver
            ld de, atvitt
            ld bc, 3
            ldir
            di
            ld sp, verem
            call jatek_vege
            call alaphelyzet
            ld hl, atvitt
            ld de, fegyver
            ld bc, 3
            ldir
            jp palya_be
.cim:       di
            ld sp, verem
            call jatek_vege
            call alaphelyzet
            ld a, 1
            jp tabla_be
cim_vissza: xor a
            ld (vege_t), a
            ld sp, verem
            jp cim
ujcim:      ld hl, cim
            jr ujra.k
cim_tabla:  ld sp, verem            ; közben végig szól a címkép zenéje
            ld hl, demo             ; minden negyedik alkalommal bemutató
            inc (hl)
            bit 2, (hl)
            jr z, .t
            ld (hl), 80h
            xor a
            ld (palya), a
            jr ujra
.t:
            ld a, 1
            ld (zene_el), a
            call kep_el
            xor a
            jp tabla_be
ujra:       ld hl, palya_be
.k:         di
            ld sp, verem
            push hl
            call jatek_vege
            call alaphelyzet
            xor a
            ld (zene_el), a
            ld hl, pont
            ld b, 7
.p:         ld (hl), '0'
            inc hl
            djnz .p
            ret
; csend, sötét
jatek_vege: call bem_allj
            call hg_csend
            call hg_tick
            call fekete             ; amíg a kártya képe még takarja
            ld hl, zaro
            jp regs
alaphelyzet:
            ld a, 1
            ld (bejott), a
            ld hl, valt_m
            ld de, valt
            ld bc, valt_v - valt
            ldir
            ret

kilep:      di
            ld sp, verem
            call jatek_vege
            call os_be
            out (2), a
            ld a, (0B13h)
            out (6), a
            ld sp, (basic_sp)
            out (7), a
            ei
            ld c, 1
            rst 30h
            db 04h
            ld a, (mentett)
            or a
            jr z, .kosz
            ld de, sz_ment
            ld bc, sz_ment_v - sz_ment
            rst 30h
            db 22h
.kosz:      ld hl, sz_kosz
            ld bc, sz_kosz_v - sz_kosz
            jp start.ir
.regi:      exx
            pop hl
            pop de
            pop bc
            exx
            pop iy
            pop ix
            ld hl, 0
            ret

; ---- a kártya -----------------------------------------------------------------------------
; A = a 8000h-n (lap) vagy a 0C000h-n (lap3) látszó gyors RAM lap; B, C elromlik.
; A két portírást nem szakíthatja meg a zene: az is ezeket a portokat használja.
lap3:       ld b, a
            ld a, 0B1h
            jr lap.k
lap:        ld b, a
            ld a, 0B0h
.k:         push af
            ld a, (gfx)
            ld c, a
            pop af
            di
            out (c), a
            inc c
            out (c), b
            ld b, a
            ld a, (irq_be)
            or a
            ret z
            ei
            ret
; HL = CRTC regiszter, érték párok, 0FFh: vége
crtc:       ld a, (hl)
            inc hl
            cp 0FFh
            ret z
            out (70h), a
            ld a, (hl)
            inc hl
            out (71h), a
            jr crtc
crtc_ki:    db 6, 0, 0FFh
crtc_be:    db 6, 60, 0FFh
crtc_it:    db 10, 3, 11, 3, 14, 0Eh, 15, 0FFh, 0FFh
; HL = regiszter, érték párok, 0FFh: vége
regs:       ld a, (gfx)
            ld c, a
.k:         ld a, (hl)
            inc hl
            cp 0FFh
            ret z
            out (c), a
            inc c
            ld a, (hl)
            inc hl
            out (c), a
            dec c
            jr .k
kezdo:      db 0A2h, 0, 0A3h, F_EJ, 0A1h, F_TERKEP, 9Eh, 2, 0A5h, 0, 0A6h, 80h, 0A7h, 0, 94h, 255, 95h, 255, 0A0h, 2, 0FFh
zaro:       db 90h, 0, 91h, 0, 0A0h, 0, 0A4h, 1, 0A6h, 0, 9Eh, 0, 0A1h, 1, 0A2h, 2, 0A3h, 2, 0B0h, 4, 0B1h, 5, 0FFh

irq:        push af
            push bc
            push de
            push hl
            out (7), a
            ld a, (bem_ker)
            or a
            call nz, bem_indit
irq_kep:    ld a, (kesz)
            or a
            jr nz, .uj
            ld hl, (kicsuszott)
            inc hl
            ld (kicsuszott), hl
            jr .zene
.uj:        ld a, (gfx)
            ld c, a
            xor a                   ; 00h-3Fh: X, Y
            out (c), a
            inc c
            ld hl, s_x
            ld b, 64
            otir
            dec c
            ld a, 50h               ; 50h-7Fh: fázis, előtér, bekapcsolva
            out (c), a
            inc c
            ld b, 48
            otir
            dec c
            ld a, 0A1h
            out (c), a
            inc c
            ld a, (r_terkep)
            out (c), a
            dec c
            ld a, 0A3h
            out (c), a
            inc c
            ld a, (r_font)
            out (c), a
            dec c
            ld a, 0A5h
            out (c), a
            inc c
            ld a, (r_sx)
            out (c), a
            dec c
            ld a, 0A6h
            out (c), a
            inc c
            ld a, (r_scroll)
            out (c), a
            xor a
            ld (kesz), a
.zene:      ld a, (szun)            ; szünetben néma, és nem lép tovább
            or a
            jr z, .szol
            ld hl, nulla
            jr .h2
.szol:      call hg_tick
            ld a, (cel_hang)        ; a hangerő lépésenként ér a céljához
            ld b, a
            ld hl, hangero
            ld a, (hl)
            cp b
            jr z, .h
            inc (hl)
            jr c, .h2
            dec (hl)
            dec (hl)
.h2:        ld a, (gfx)
            ld c, a
            ld a, 0F8h              ; a vSID 24. regisztere
            out (c), a
            inc c
            ld a, (hl)
            out (c), a
.h:
            pop hl
            pop de
            pop bc
            pop af
            ei
            ret

; ---- görgetés: képkockánként 1 képpont; a következő térkép 8 képkocka alatt készül el -------
gorget:     ld a, (finom)
            inc a
            and 7
            ld (finom), a
            jr nz, .n
            ld a, 80h
            ld (r_scroll), a
            call hatter             ; (a már futó háttércsere nem állhat meg)
            ld hl, sor              ; kész a másik térkép: váltás
            dec (hl)
            ld hl, (megtett)
            inc hl
            ld (megtett), hl
            ld a, 1
            ld (uj_sor), a
            ld a, l                 ; 128 soronként egy szakasz elhagyta a képet: jöhet a helyére az új
            and 7Fh
            jr nz, .ns
            add hl, hl
            ld a, h
            inc a
            cp SZAKASZOK
            jr nc, .ns
            ld (foly_b), a
            ld a, 20
            ld (foly_db), a
.ns:
            ld a, (cel_lap)
            rrca
            rrca
            add a, F_TERKEP
            ld (r_terkep), a
            ld a, (cel_lap)
            xor 4
            ld (cel_lap), a
            jp uj_cel               ; a régi térkép és csempéi még egy képkockáig látszanak: ekkor nem szabad írni
.n:         ld a, (finom)
            or 80h
            ld (r_scroll), a
            call cserel
            call hatter
            call folyam
            ld b, 5                 ; 7 x 5 sor >= 30
; B sor másolása a készülő térképbe
sorok:      push bc
            ld a, (cel_db)
            or a
            jr z, .kesz
            dec a
            ld (cel_db), a
            ld hl, ures             ; a táj vége után: felül már üres sorok jönnek
            add a, (hl)
            cp 30
            jr c, .van
            ld hl, (cel)
            ld d, h
            ld e, l
            inc de
            ld (hl), 0
            ld bc, 23
            ldir
            jr .ures
.van:       ld a, (forras)          ; a pálya sora
            call sor_cim
            ld de, (cel)
            ld bc, 24
            ldir
.ures:
            ld hl, 8
            add hl, de
            ld (cel), hl
            ld hl, forras
            inc (hl)
.kesz:      pop bc
            djnz sorok
            ret
uj_cel:     ld a, (cel_lap)
            add a, high TERKEP
            ld h, a
            ld l, 0
            ld (cel), hl
            ld a, 30
            ld (cel_db), a
            ld a, (sor)
            dec a
            ld (forras), a
            ld hl, ures             ; a táj vége: a pereme (zaro.py) után már csak üres sorok jönnek
            inc (hl)
            dec (hl)
            jr nz, .ur
            cp low (SOR_DB - 1 - TAJ_VEGE)
            jr nz, csere_be
            ld c, a
            ld a, (megtett + 1)
            cp high (TAJ_VEGE - 31)
            ld a, c
            jr nz, csere_be
.ur:        bit 7, (hl)
            jr nz, .tele
            inc (hl)
.tele:      xor a
            ld (csere_db), a
            ret
; A = belépő sor: a cserelistája és a háttérváltása
csere_be:   add a, a
            ld l, a
            ld h, high L_CSERE
            jr nc, .fel
            set 5, h
.fel:
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld a, (hl)              ; háttér: 0FFh marad
            inc hl
            cp 0FFh
            jr z, .n
            ld (hatter_lap), a
            ld a, 240
            ld (hatter_db), a
            push hl
            ld hl, 0C000h
            ld (hatter_cim), hl
            pop hl
.n:         ld a, (hl)
            inc hl
            ld (csere_db), a
            ld (csere_cim), hl
            cp 7                    ; ha kevés van, képkockánként csak egy
            ld a, 1
            jr c, .kv
            ld a, 3
.kv:        ld (csere_b), a
            ret
; A = pályasor -> HL = a címe
sor_cim:    ld l, a
            res 7, l
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            ld d, h
            ld e, l
            add hl, hl
            add hl, de
            ld de, PALYA
            add hl, de
            rlca
            ret nc
            set 5, h
            ret

; a B. szakasz teljes betöltése (indításkor)
szakasz_be: ld a, b
            ld (foly_b), a
            ld a, 20
            ld (foly_db), a
.k:         call folyam
            ld a, (foly_db)
            or a
            jr nz, .k
            di
            ret
; a készülő szakasz következő 2 KB-ja: 16 darab csempe, 4 darab térkép; a kártya függvénye másolja
folyam:     ld a, (foly_db)
            or a
            ret z
            dec a
            ld (foly_db), a
            ld b, a
            ld a, 19
            sub b
            ld c, a                 ; hányadik darab
            ld a, (foly_b)
            and 1
            ld e, a
            ld a, c
            cp 16
            ld a, e
            jr nc, .adat
            add a, a
            add a, a
            add a, a
            add a, a
            add a, L_CSEMPE * 8
            jr .cel
.adat:      add a, a
            add a, a
            add a, L_PALYA * 8 - 16
.cel:       add a, c
            ld l, a                 ; 2 KB-os egységből cím: * 8 * 100h
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            ld (foly_par + 1), hl
            ld a, (foly_b)
            ld l, a
            ld h, 0
            ld d, h
            ld e, l
            add hl, hl
            add hl, hl
            add hl, de
            add hl, hl
            add hl, hl              ; * 20
            ld b, 0
            add hl, bc
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, (lassu)
            add a, h
            ld h, a
            ld (foly_par + 4), hl
foly_kuld:  ld a, 4
            call lap
            ld hl, foly_par
            ld de, FV_PAR
            ld bc, 9
            ldir
            di                      ; amíg a függvény fut, a megszakítás se nyúljon a kártyához
            ld a, 0Dh
            call fv
            ld a, 3
            jp lap                  ; (ez engedélyezi újra)
foly_par:   db 0, 0, 0, 0, 0, 0, 0, 8, 0    ; cél, forrás, hossz

; 1 vagy 3 csempe cseréje: 32 bájt az éjszakai, 32 a villámfényes készletbe
cserel:     ld a, (csere_db)
            or a
            ret z
            ld a, 1
            call lap
            ld a, (csere_b)
            ld b, a
.k:         push bc
            ld hl, (csere_cim)
            ld a, (hl)              ; hely
            inc hl
            ld c, (hl)              ; csempe
            inc hl
            ld b, (hl)
            inc hl
            ld (csere_cim), hl
            ld l, a                 ; cél: 8000h + hely * 32
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            set 7, h
            push hl
            ld l, 0                 ; forrás: lap + csempe / 256, 0C000h + (csempe & 255) * 64
            ld h, c
            srl h
            rr l
            srl h
            rr l
            ld a, h
            or 0C0h
            ld h, a
            ld a, b
            add a, L_CSEMPE
            call lap3
            pop de
            push de
            call .m32
            pop de
            set 5, d                ; 0A000h
            call .m32
            ld a, L_PALYA
            call lap3
            pop bc
            ld hl, csere_db
            dec (hl)
            jr z, .v
            djnz .k
.v:         ld a, 3
            jp lap
.m32:       REPT 32
            ldi
            ENDR
            ret

; háttércsere: képkockánként 8 képsor a TVC képernyőjére, amíg a táj sehol sem átlátszó
hatter:     ld a, (hatter_db)
            or a
            ret z
            sub 8
            ld (hatter_db), a
            ld a, 90h
            out (2), a
            ld a, (hatter_lap)
            call lap3
            ld hl, (hatter_cim)
            ld a, 8
.s:         ld d, h
            ld e, l
            res 6, d                ; 0C000h -> 8000h
            REPT 48
            ldi
            ENDR
            ld bc, 16
            add hl, bc
            dec a
            jp nz, .s
            ld (hatter_cim), hl
            ld a, L_PALYA
            call lap3
            ld a, 0B0h
            out (2), a
            ret

; ---- irányítás -> A, (gombok): b0 jobbra, b1 balra, b2 fel, b3 ESC, b4 le, b5 tűz, b6 Arc ----
bemenet:    ld a, (0B11h)
            and 0F0h
            ld b, a
            ld d, 0
            or 8
            call .sor
            ld a, b
            or 9
            call .sor
            ld a, b
            or 2                    ; W
            out (3), a
            in a, (58h)
            bit 2, a
            jr nz, .w
            set 2, d
.w:         ld a, b
            or 4                    ; A, S, D
            out (3), a
            in a, (58h)
            bit 6, a
            jr nz, .a
            set 1, d
.a:         bit 2, a
            jr nz, .s
            set 4, d
.s:         bit 1, a
            jr nz, .d
            set 0, d
.d:         ld a, b
            or 7
            out (3), a
            in a, (58h)
            bit 3, a
            jr nz, .e
            set 3, d
.e:         bit 5, a
            jr nz, .c
            set 5, d
.c:         bit 4, a                ; CTRL
            jr nz, .m
            set 6, d
.m:         cpl                     ; M: a zene ki vagy be, a hangeffektek maradnak
            and 80h
            ld hl, m_volt
            cp (hl)
            ld (hl), a
            jr z, .t
            or a
            jr z, .t
            ld hl, zene_szol
            ld a, (hl)
            xor 0Fh
            ld (hl), a
            ld (hg_reteg), a
.t:         call eger_be
            ld hl, gomb_v           ; (uj_gomb): ami az előző hívás óta lett lenyomva
            ld a, (hl)
            cpl
            and d
            ld (hl), d
            ld hl, eg_lep
            or (hl)
            ld (uj_gomb), a
            ld a, d
            ld (gombok), a
            ret
.sor:       out (3), a
            in a, (58h)
            bit 5, a
            jr nz, .s1
            set 0, d
.s1:        bit 6, a
            jr nz, .s2
            set 1, d
.s2:        bit 1, a
            jr nz, .s3
            set 2, d
.s3:        bit 2, a
            jr nz, .s4
            set 4, d
.s4:        bit 4, a
            jr nz, .s5
            set 6, d
.s5:        bit 3, a
            ret nz
            set 5, d
            ret

zene_init:  call hg_init
            ld a, (zene_szol)
            ld (hg_reteg), a
            ret
zene_szol:  db 0Fh                  ; a lejátszó rétegei: 0Fh vagy 0; új játéknál és pályánál is marad
m_volt:     db 0
gomb_v:     db 0
uj_gomb:    db 0
nulla:      db 0

; ---- a Wisp --------------------------------------------------------------------------------
hajo:       ld a, (allapot)
            or a
            jp nz, hajo_vege
            call eg_gyors
            ld a, (gombok)
            ld c, a
            ld e, 4                 ; cél-dőlés * 2: 0 balra, 4 egyenes, 8 jobbra
            ld a, (haj_x)
            bit 1, c
            jr z, .j
            ld e, 0
            sub 2
            cp 24
            jr nc, .j
            ld a, 24
.j:         bit 0, c
            jr z, .x
            ld e, 8
            add a, 2
            cp 193
            jr c, .x
            ld a, 192
.x:         push bc
            ld bc, 24 * 256 + 193
            ld hl, eg_px
            call eg_told
            pop bc
            ld (haj_x), a
            ld (s_x + 30), a
            ld a, d
            or a
            jr z, .xn
            ld e, 8
            jp p, .xn
            ld e, 0
.xn:
            ld a, (haj_y)
            bit 2, c
            jr z, .l
            sub 2
            cp 48
            jr nc, .l
            ld a, 48
.l:         bit 4, c
            jr z, .y
            add a, 2
            cp 231
            jr c, .y
            ld a, 230
.y:         ld bc, 48 * 256 + 231
            ld hl, eg_py
            call eg_told
            ld (haj_y), a
            ld (s_y + 30), a
            ld a, (ido)
            inc a
            ld (ido), a
            ld b, a
            and 3                   ; négy képkockánként egy fokot dől
            ld hl, dol
            ld a, (hl)
            jr nz, .d
            cp e
            jr z, .d
            jr c, .dn
            sub 4
.dn:        add a, 2
            ld (hl), a
.d:         ld c, a
            ld a, b
            rrca
            and 1
            add a, c
            ld (s_faz + 15), a
            ld hl, vedett
            ld a, (hl)
            or a
            jr z, .lat
            dec (hl)
            and 4                   ; sérthetetlen: villog
            jr z, .lat
            xor a
            jr .be
.lat:       ld a, 1
.be:        ld (s_be + 15), a
            ret

; a hajó felrobban, aztán új hajó vagy a játék vége
hajo_vege:  ld hl, ido
            inc (hl)
            cp 3
            jr z, .el
            cp 1
            ret nz                  ; vége: a felirat a vege-ben
            ld hl, rob_t
            inc (hl)
            ld a, (hl)
            cp 75
            jr z, .uj
            ld c, 0
            cp 27
            jr nc, .rejt
            ld b, K_ROB - 1
.r:         inc b
            sub 9
            jr nc, .r
            ld a, b
            ld (s_faz + 15), a
            ld a, 1
            ld (s_elo + 15), a
            ld c, 1
.rejt:      ld a, c
            ld (s_be + 15), a
            ret
.el:        ld a, 4                 ; a pálya teljesítve: elrepül
            ld (s_faz + 15), a
            ld a, (haj_y)
            sub 3
            cp 12
            jr c, .elt
            ld (haj_y), a
            ld (s_y + 30), a
            ld a, 1
            ld (s_be + 15), a
            ret
.elt:       xor a
            ld (s_be + 15), a
            ret
.uj:        ld a, (hajok)
            or a
            ld a, 2
            jr z, .a
            ld a, 108
            ld (haj_x), a
            ld a, 200
            ld (haj_y), a
            ld a, VEDETT
            ld (vedett), a
            ld a, 4
            ld (dol), a
            xor a
.a:         ld (allapot), a
            or a
            ret z
            call go_kezd
; HL = záró zene, teljes hangerővel (a hajó a felhőben is lehetett)
zaro_zene:  push hl
            ld a, HANGERO
            ld (cel_hang), a
            pop hl
            jp hg_zene

; találat a Wispen: felrobban, a fejlesztései elszállnak; legfeljebb két Core-t lehet visszaszerezni belőlük
serules:    ld a, (allapot)
            ld hl, vedett
            or (hl)
            ld hl, csalas
            or (hl)
            ret nz
            push de
            push bc
            ld a, 1
            ld (fegy_uj), a
            ld (allapot), a
            ld (hajo_uj), a
            xor a
            ld (rob_t), a
            ld (ron), a
            ld (ron + G_MERET), a
            ld hl, lov
            ld b, L_MERET * N_LOV
.t:         ld (hl), a
            inc hl
            djnz .t
            ld hl, szint
            ld c, (hl)
            ld (hl), a
            ld hl, hajok
            dec (hl)
            call hud_talalat        ; (a jelzőbitet nem őrzi meg)
            ld a, (hajok)
            or a
            jr z, .hang
            ld hl, ron
            ld de, ron_v
            ld a, (n_ron)
            ld b, a
.r:         ld a, c
            or a
            jr z, .hang
            dec c
            ld a, (n_ronido)        ; két képkockánként fogy
            ld (hl), a
            inc hl
            ld (hl), 0
            inc hl
            ld a, (haj_x)
            ld (hl), a
            inc hl
            ld (hl), 0
            inc hl
            ld a, (haj_y)
            ld (hl), a
            inc hl
            push bc
            ex de, hl
            ld bc, 4
            ldir
            ex de, hl
            pop bc
            djnz .r
.hang:      ld a, EFF_HAJO
            call hg_effekt
            pop bc
            pop de
            ret
ron_v:      dw -0130h, -01A0h, 0168h, -0118h

; a robbanás szikrái és az elszállt Core-ok: +0 idő, a többi mint a lövedékeknél; a 12-13. sprite (az utolsó két lövésé)
N_RON       equ 2
S_RON       equ 12
roncs:      ld a, (allapot)
            cp 2
            ret nc
            or a
            jr z, .core
            ld a, (rob_t)
            cp 40
            jr nc, .core
            ld e, a                 ; három lángnyelv repül szét
            srl a
            add a, 4
            ld d, a                 ; D = távolság
            ld a, e
            rrca
            rrca
            and 0Fh
            ld e, a                 ; 0..9
            ld a, (haj_x)
            sub d
            ld b, a
            ld a, d
            srl a
            ld c, a
            ld a, (haj_y)
            sub c
            ld c, a
            ld hl, s_be + S_LOV
            ld ix, s_x + 2 * S_LOV
            call .szikra
            ld a, (haj_x)
            add a, d
            ld b, a
            inc e
            call .szikra
            ld a, (haj_x)
            ld b, a
            ld a, (haj_y)
            add a, d
            ld c, a
            inc e
            call .szikra
.core:      ld ix, ron
            ld iy, s_x + 2 * S_RON
            ld de, s_be + S_RON
            ld b, N_RON
.k:         ld a, (ix)
            or a
            jp z, .kov
            push bc
            push de
            ld a, (ido)
            rrca
            jr nc, .m
            dec (ix)
.m:         ld l, (ix + 1)
            ld h, (ix + 2)
            ld e, (ix + 5)
            ld d, (ix + 6)
            add hl, de
            ld a, h
            sub 26
            cp 191 - 26
            jr c, .xj
            call .fordul            ; visszapattan a kép széléről
            ld (ix + 5), e
            ld (ix + 6), d
            jr .yn
.xj:        ld (ix + 1), l
            ld (ix + 2), h
.yn:        ld l, (ix + 3)
            ld h, (ix + 4)
            ld e, (ix + 7)
            ld d, (ix + 8)
            add hl, de
            ld a, h
            sub 50
            cp 226 - 50
            jr c, .yj
            call .fordul
            ld (ix + 7), e
            ld (ix + 8), d
            jr .rajz
.yj:        ld (ix + 3), l
            ld (ix + 4), h
.rajz:      pop de
            ld b, (ix + 2)
            ld c, (ix + 4)
            ld (iy), b
            ld (iy + 32), c
            ld hl, -32
            add hl, de
            ld a, (ido)
            rrca
            rrca
            rrca
            and 1
            add a, K_CORE
            ld (hl), a
            ld a, (ix)              ; a végén villog
            cp 45
            ld a, 1
            jr nc, .lat
            ld a, (ido)
            rrca
            rrca
            and 1
.lat:       ld (de), a
            ld a, (allapot)
            or a
            jr nz, .kk
            ld a, (haj_x)
            sub b
            add a, 18
            cp 37
            jr nc, .kk
            ld a, (haj_y)
            sub c
            add a, 17
            cp 35
            jr nc, .kk
            ld (ix), 0
            xor a
            ld (de), a
            push de
            call core_fel
            pop de
.kk:        pop bc
.kov:       push de
            ld de, G_MERET
            add ix, de
            pop de
            inc de
            inc iy
            inc iy
            dec b
            jp nz, .k
            ret
.fordul:    xor a
            sub e
            ld e, a
            ld a, 0
            sbc a, d
            ld d, a
            ret
.szikra:    ld (ix), b              ; HL = s_be +, IX = s_x +, B, C = hely, E = ütem
            ld (ix + 32), c
            inc ix
            inc ix
            ld a, b
            sub 24
            cp 169
            ld a, 0
            jr nc, .sn
            inc a
.sn:        ld (hl), a
            push hl
            push de
            ld a, e
            ld de, -32
            add hl, de
            srl a
            srl a
            cp 3
            jr c, .sf
            ld a, 2
.sf:        add a, K_ROB
            ld (hl), a
            pop de
            pop hl
            inc hl
            ret

; a játék vége: felirat, aztán tűzre vagy a záró zene végén vissza a címképernyőre
vege:       ld a, (allapot)
            or a
            jr nz, .v
            ld a, (vege_jon)        ; elfogyott a pálya: ha minden gép eltűnt, jön a főellenség
            or a
            ret z
            ld a, (fo)
            cp 6
            jr z, .kesz
            or a
            ret nz
            ld hl, ell
            ld de, E_MERET
            ld b, N_ELL
            xor a
.e:         or (hl)
            add hl, de
            djnz .e
            or a
            ret nz
            inc a
            ld (fo), a
            ld hl, hz_riado
            jp hg_zene
.kesz:      ld a, 3
            ld (allapot), a
            ld b, 100
            call pontok
            ld hl, hz_gyoz
            jp zaro_zene
.v:         cp 2
            ret c
            ld hl, s_x + 2 * S_SZOV
            ld de, s_be + S_SZOV
            ld bc, 4 * 256 + 72     ; (gomb nélkül is továbbmegy, ezért nincs alatta PRESS FIRE)
.k:         ld (hl), c              ; X
            push hl
            push bc
            ld bc, 32
            add hl, bc
            pop bc
            ld (hl), 104
            ld hl, -32
            add hl, de
            ld a, (allapot)
            cp 3                    ; GAME OVER vagy LEVEL CLEAR
            ld a, K_SZOV + 4
            jr nz, .go
            add a, 8
.go:        sub b
            ld (hl), a
            ld a, 1
            ld (de), a
            pop hl
            inc hl
            inc hl
            inc de
            ld a, c
            add a, 24
            ld c, a
            djnz .k
            ld hl, (vege_ido)
            inc hl
            ld (vege_ido), hl
            ld a, (allapot)
            cp 3
            jr nz, .go2
            ld de, GYOZ_IDO         ; a LEVEL CLEAR dallamának vége: villámcsapás
            push hl
            or a
            sbc hl, de
            pop hl
            jp nc, csapas
.go2:
            ld a, h
            cp high VEGE_IDO
            jp z, csapas
            ld hl, vege_t
            ld a, (hl)
            cp 60
            jr nc, .var
            inc (hl)
            ld a, (ido)             ; (a tűz még a játékból maradt lenyomva)
            ret
.var:       ld a, (nyers)
            and 20h
            jr nz, .le
            ld (hl), 61             ; felengedte
            ret
.le:        ld a, (hl)
            cp 61
            ret nz
            jp csapas

; B = X, C = Y (sprite-koordináta) -> Z: a sprite közepe felhőben van; A, B, DE, HL elromlik
felho_e:    ld a, (fo)              ; a főellenségnél már nincs felhő
            or a
            ret nz
            ld a, (finom)
            ld e, a
            ld a, c                 ; a kép sora: Y - 21 + 10
            sub 11
            jr c, .nem
            sub e
            jr c, .nem
            rrca
            rrca
            rrca
            and 1Fh
            ld hl, sor
            add a, (hl)
            ld e, a
            ld hl, L_MASZK
            res 7, e
            rlca
            jr nc, .fel
            set 5, h
.fel:       ld d, 0
            add hl, de
            add hl, de
            add hl, de
            ld a, b                 ; X - 24 + 12
            sub 12
            rlca
            rlca
            and 3
            ld e, a
            add hl, de              ; 64 képpontonként egy bájt
            ld a, b
            sub 12
            rrca
            rrca
            rrca
            and 7
            ld b, a
            inc b
            ld a, (hl)
.b:         rlca
            djnz .b
            ccf
            sbc a, a                ; felhő: 0
            ret
.nem:       or 1
            ret

; a felhőben a Wisp a felhő mögé kerül, töltődik, és a zene kissé lehalkul
felhoben:   ld a, (allapot)
            or a
            ret nz
            ld a, (haj_x)
            ld b, a
            ld a, (haj_y)
            ld c, a
            call felho_e
            ld a, 0
            jr z, .be
            inc a
.be:        ld (s_elo + 15), a
            ld hl, bent
            cp (hl)
            ld (hl), a
            jr z, .maradt
            or a
            ld c, HANGERO
            jr nz, .r
            ld a, EFF_FELHO
            call hg_effekt
            ld c, FELHO_HANG
.r:         ld a, c
            ld (cel_hang), a
.maradt:    ld a, (bent)
            or a
            ret nz
            ld hl, toltes
            ld a, (hl)
            cp TOLTES_MAX
            ret nc
            inc (hl)
            cp TOLTES_KELL - 1      ; mostantól elsüthető, illetve tele van
            jp z, hud_tele
            cp TOLTES_MAX - 1
            jp z, hud_tele
            ret

; ---- Arc: láncvillám legfeljebb három gépre, közben világos van -------------------------------
arc:        ld a, (cel_nap)         ; éjszaka vagy nappal: a hullámok táblája mondja meg
            ld hl, nappal
            cp (hl)
            jr z, .nv
            ld (hl), a              ; váltás: nagy villámcsapás, kétszer visszavillan
            ld a, 24
            ld (nap_t), a
            ld a, EFF_DORGES
            call hg_effekt
.nv:        ld a, (nappal)
            ld b, a                 ; B: b0 = világos
            ld hl, nap_t
            ld a, (hl)
            or a
            jr z, .a
            dec (hl)
            cp 21
            jr nc, .a
            cp 15
            jr nc, .vv
            cp 12
            jr nc, .a
            cp 5
            jr c, .a
.vv:        inc b
.a:         ld hl, feny             ; az Arc az ellenkezőjére váltja: éjjel világít, nappal sötétít
            ld a, (hl)
            or a
            jr z, .kesz
            dec (hl)
            cp 34                   ; villanás, egy rövid visszaváltás, aztán végig
            jr c, .fo
            cp 37
            jr c, .kesz
.fo:        inc b
.kesz:      bit 0, b
            ld a, F_EJ
            jr z, .f
            ld a, F_FENY
.f:         ld (r_font), a
            ld a, (gombok)
            and 40h
            ld hl, arc_volt
            cp (hl)
            ld (hl), a
            ret z
            or a
            ret z
            ld a, (toltes)
            cp TOLTES_KELL
            ret c
            xor a
            ld (toltes), a
            ld a, 40
            ld (feny), a
            call hud_arc
            ld a, EFF_ARC
            call hg_effekt
            xor a                   ; célpontok: háromszor a legközelebbi élő gép, az előzőtől mérve
            ld (lanc_n), a
            ld iy, lanc
            ld a, (haj_x)
            ld d, a
            ld a, (haj_y)
            ld e, a
.szem:      ld ix, ell
            ld b, N_ELL
            ld c, 255               ; C = a legkisebb távolság, HL = a gépe
.c:         ld a, (ix)
            cp 1
            jr nz, .k
            ld a, (ix + 3)
            cp 30                   ; még nem látszik
            jr c, .k
            sub e
            jr nc, .y
            neg
.y:         ld (tav), a
            ld a, (ix + 2)
            sub d
            jr nc, .x
            neg
.x:         push hl
            ld hl, tav
            add a, (hl)
            pop hl
            jr c, .k                ; 255-nél messzebb
            cp c
            jr nc, .k
            ld c, a
            push ix
            pop hl
.k:         push de
            ld de, E_MERET
            add ix, de
            pop de
            djnz .c
            inc c
            jr z, .v                ; nincs több
            push hl
            pop ix
            ld d, (ix + 2)
            ld e, (ix + 3)
            ld (iy), d
            ld (iy + 1), e
            inc iy
            inc iy
            call talalat
            push de
            call golyo_torol        ; az Arc a lövedékeket is elsöpri
            pop de
            ld hl, lanc_n
            inc (hl)
            ld a, (hl)
            cp 3
            jr nz, .szem
.v:         ld a, 12
            ld (villam_t), a
            ret

; a lánc rajza: szakaszonként két villám-sprite a lövések helyén
villam:     ld hl, villam_t
            ld a, (hl)
            or a
            ret z
            dec (hl)
            ld a, (lanc_n)
            or a
            ret z
            ld c, a
            ld a, (haj_x)
            ld d, a
            ld a, (haj_y)
            ld e, a                 ; D, E: a szakasz eleje
            ld hl, lanc
            ld ix, s_be + S_VIL     ; +0: be, -16: előtér, -32: fázis
            ld iy, s_x + 2 * S_VIL  ; +0: X, +32: Y
.sz:        push bc
            ld b, (hl)
            inc hl
            ld c, (hl)
            inc hl
            push hl
            ld h, 0                 ; irány: H = |dx|, L = |dy|, előjelek
            ld a, b
            sub d
            jr nc, .dx
            neg
            inc h
.dx:        ld l, a
            ld a, c
            sub e
            jr nc, .dy
            neg
            inc h
.dy:        push de
            ld e, a                 ; |dy|
            ld d, l                 ; |dx|
            ld a, d
            add a, a
            jr c, .nf
            cp e
            ld a, K_VIL             ; függőleges
            jr c, .irany
.nf:        ld a, e
            add a, a
            jr c, .fd
            cp d
            ld a, K_VIL + 6         ; vízszintes
            jr c, .irany
.fd:        ld a, K_VIL + 2
            bit 0, h
            jr z, .irany
            ld a, K_VIL + 4
.irany:     ld l, a
            ld a, (ido)
            rrca
            and 1
            add a, l
            pop de
            ld h, a                 ; H = fázis
            call felezo             ; a szakasz harmadánál és kétharmadánál
            pop hl
            ld d, b                 ; a következő innen indul
            ld e, c
            pop bc
            dec c
            jr nz, .sz
            ret
; D, E -> B, C között a közép és a két negyed: két sprite
felezo:     push bc
            push de
            ld a, d
            call .kozep_b
            ld l, a                 ; L = közép X
            ld a, e
            push bc
            ld b, c
            call .kozep_b
            pop bc
            ld c, a                 ; C = közép Y
            ld b, l                 ; B, C = közép
            ld a, d
            call .kozep_b
            ld (iy), a
            ld a, e
            push bc
            ld b, c
            call .kozep_b
            pop bc
            ld (iy + 32), a
            call .be
            pop de
            ld l, b                 ; most a közép és a vége
            ld a, c
            pop bc
            push bc
            push de
            ld e, a
            ld a, l
            call .kozep_b
            ld (iy), a
            ld a, e
            ld b, c
            call .kozep_b
            ld (iy + 32), a
            call .be
            pop de
            pop bc
            ret
.kozep_b:   add a, b
            rra
            ret
.be:        ld (ix), 1
            ld (ix - 16), 1
            ld (ix - 32), h
            inc ix
            inc iy
            inc iy
            ret

; ---- lövések ------------------------------------------------------------------------------------
; +0: fázis (0 nincs), +1 X, +2 Y, +3 sebzés, +4 fajta (0 Pulse, 1 Scatter, 2 Seeker), +5 dX vagy a célpont
L_MERET     equ 6
lovesek:    ld a, (allapot)
            cp 2
            ret nc
            ld hl, lov_ido
            ld a, (hl)
            or a
            jr z, .kesz
            dec (hl)
            jr .mozog
.kesz:      ld a, (gombok)
            and 20h
            call nz, tuz
.mozog:     ld ix, lov
            ld iy, s_x + 2 * S_LOV
            ld hl, s_be + S_LOV
            ld b, N_LOV
.m:         push bc
            push hl
            ld a, (ix)
            or a
            jr z, .rejt
            ld a, (ix + 4)
            or a
            ld c, 7
            jr z, .fel
            dec a
            jr z, .sz
            call kovet
            ld c, 5
            jr .fel
.sz:        ld a, (ix + 1)
            add a, (ix + 5)
            ld (ix + 1), a
            ld c, 10
.fel:       ld a, (ix + 1)          ; kiment oldalt?
            cp 14
            jr c, .el
            cp 204
            jr nc, .el
            ld (iy), a
            ld a, (ix + 2)
            sub c
            ld (ix + 2), a
            ld (iy + 32), a
            cp 20
            jr c, .el
            pop hl
            push hl
            ld (hl), 1
            ld de, -32
            add hl, de
            ld a, (ix)
            ld (hl), a
            jr .kov
.el:        ld (ix), 0
.rejt:      pop hl
            push hl
            ld (hl), 0
.kov:       ld de, L_MERET
            add ix, de
            inc iy
            inc iy
            pop hl
            inc hl
            pop bc
            djnz .m
            ret

; IX = rakéta: a célja felé fordul; ha a célja elveszett, a következő élő gépet keresi
kovet:      ld a, (ix + 5)
            call ell_cim
            ld a, (hl)
            cp 1
            jr nz, .mas
            inc hl
            inc hl
            ld a, (hl)              ; X
            inc hl
            ld e, (hl)              ; Y
            ld d, a
            ld a, (ix + 2)
            cp e
            jr c, .mas              ; már elment mellette
            ld a, d
            sub (ix + 1)
            ld c, 3
            jr nc, .jobb
            neg
            cp c
            jr c, .egy
            ld a, (ix + 1)
            sub c
            ld (ix + 1), a
            ld (ix), K_SEEK
            ret
.jobb:      cp c
            jr c, .egy
            ld a, (ix + 1)
            add a, c
            ld (ix + 1), a
            ld (ix), K_SEEK + 2
            ret
.mas:       ld a, (ix + 5)
            inc a
            cp N_ELL
            jr c, .c
            xor a
.c:         ld (ix + 5), a
.egy:       ld (ix), K_SEEK + 1
            ret
; A = sorszám -> HL = az ellenség címe; A, DE elromlik
ell_cim:    add a, a
            add a, a
            add a, a
            add a, a
            ld e, a
            ld d, 0
            ld hl, ell
            add hl, de
            ret

; tüzelés: a fegyver és a szint táblája szerint, ha van elég szabad lövés
tuz:        ld bc, N_LOV * 256       ; B = ennyi lövés lehet; amíg elszállt Core repül, az övé az utolsó egy-két hely
            ld a, (ron + G_MERET)
            or a
            jr z, .r0
            dec b
.r0:        ld a, (ron)
            or a
            jr z, .r1
            ld b, 3
.r1:        ld hl, szint            ; és addig a szint is legfeljebb ehhez való
            ld a, b
            sub 2
            cp (hl)
            jr c, .sm
            ld a, (hl)
.sm:        ld e, a
            ld a, (fegyver)
            add a, a
            add a, a
            add a, e
            add a, a
            ld e, a
            ld d, 0
            ld hl, fegyverek
            add hl, de
            ld e, (hl)
            inc hl
            ld d, (hl)
            ex de, hl
            ld ix, lov
            ld de, L_MERET
.sz:        ld a, (ix)
            or a
            jr nz, .f
            inc c
.f:         add ix, de
            djnz .sz
            ld a, c
            cp (hl)
            ret c
            ld b, (hl)              ; ennyi lövés
            inc hl
            ld a, (hl)
            ld (lov_ido), a
            inc hl
            ld a, (hl)
            ld (t_hang), a
            inc hl
            ld (t_adat), hl         ; sebzés, fázis, fajta
            inc hl
            inc hl
            ld a, (hl)
            inc hl
            cp 2
            call z, celpont
            ld ix, lov
            ld de, L_MERET
.l:         ld a, (ix)
            or a
            jr z, .szabad
            add ix, de
            jr .l
.szabad:    ld a, (haj_x)
            add a, (hl)
            inc hl
            ld (ix + 1), a
            ld a, (haj_y)
            sub 10
            ld (ix + 2), a
            push hl
            ld hl, (t_adat)
            ld a, (hl)
            ld (ix + 3), a
            inc hl
            ld a, (hl)
            ld (ix), a
            inc hl
            ld a, (hl)
            ld (ix + 4), a
            pop hl
            cp 2
            ld a, (hl)
            jr nz, .dx
            ld a, (cel_k)           ; rakéták: más-más célpont
            ld (ix + 5), a
            inc a
            cp N_ELL
            jr c, .ck
            xor a
.ck:        ld (cel_k), a
            jr .kesz
.dx:        ld (ix + 5), a
.kesz:      inc hl
            djnz .l
            ld a, (t_hang)
            ld e, a
            ld a, (fo)
            dec a
            ld a, e
            jp nz, hg_effekt        ; (a riadó alatt a lövés nem vágja el a szirénát)
            ret
; a vízszintesen legközelebbi élő gép sorszáma -> cel_k; HL, B marad
celpont:    push hl
            push bc
            ld ix, ell
            ld bc, N_ELL * 256
            ld de, 255              ; E = a legkisebb távolság
.l:         ld a, (ix)
            cp 1
            jr nz, .k
            ld a, (haj_x)
            sub (ix + 2)
            jr nc, .p
            neg
.p:         cp e
            jr nc, .k
            ld e, a
            ld a, c
            ld (cel_k), a
.k:         push de
            ld de, E_MERET
            add ix, de
            pop de
            inc c
            djnz .l
            pop bc
            pop hl
            ret
; lövésszám, szünet, hang, sebzés, fázis, fajta; lövésenként: X eltolás, dX
fegyverek:  dw fp1, fp2, fp3, fp4, fs1, fs2, fs3, fs4, fk1, fk2, fk3, fk4
fp1:        db 1, 9, EFF_LOVES, 1, K_PULSE, 0, 0, 0
fp2:        db 1, 6, EFF_LOVES, 1, K_PULSE + 1, 0, 0, 0
fp3:        db 1, 6, EFF_LOVES, 2, K_PULSE + 2, 0, 0, 0
fp4:        db 1, 6, EFF_LOVES, 3, K_PULSE + 3, 0, 0, 0
fs1:        db 2, 11, EFF_SCATTER, 1, K_SCAT, 1, -5, -1, 5, 1
fs2:        db 3, 13, EFF_SCATTER, 1, K_SCAT, 1, -5, -2, 0, 0, 5, 2
fs3:        db 3, 11, EFF_SCATTER, 2, K_SCAT + 1, 1, -5, -2, 0, 0, 5, 2
fs4:        db 5, 13, EFF_SCATTER, 2, K_SCAT + 1, 1, -8, -4, -5, -2, 0, 0, 5, 2, 8, 4
fk1:        db 1, 18, EFF_RAKETA, 2, K_SEEK + 1, 2, 0, 0
fk2:        db 2, 20, EFF_RAKETA, 2, K_SEEK + 1, 2, -9, 0, 9, 0
fk3:        db 2, 15, EFF_RAKETA, 3, K_SEEK + 1, 2, -9, 0, 9, 0
fk4:        db 3, 16, EFF_RAKETA, 3, K_SEEK + 1, 2, -9, 0, 0, 0, 9, 0

; ---- ellenségek ------------------------------------------------------------------------------------
; +0: 0 nincs, 1 él, 2.. robban; +1 fajta (0 szilánk, 2 gyűrű, 4 löveg); +2 X, +3 Y; +4 X közepe; +5 szög vagy idő
; +6 élet; +7 felvillan; +8 mozgás (hullam.py)
; +10 X és +11 Y törtrésze; +12 dX, +14 dY (8.8)
E_MERET     equ 16                  ; (ell_cim)
ellenseg:   ld hl, uj_sor
            ld a, (hl)
            or a
            jp z, .mozog
            ld (hl), 0
            ld a, (vege_jon)
            or a
            jp nz, .mozog
            ld hl, hull_d
            dec (hl)
            jp nz, .mozog
.hul:       ld hl, (hull_p)
            ld a, (hl)
            inc hl
            ld c, (hl)
            inc hl
            ld b, (hl)              ; ennyi sor a következőig
            inc hl
            ld (hull_p), hl
            ld hl, hull_d
            ld (hl), b
            push bc
            call hull_egy
            pop bc
            ld a, (vege_jon)
            or b
            jr z, .hul
.mozog:     ld ix, ell
            ld iy, s_x
            ld hl, s_be
            ld b, N_ELL
.m:         push bc
            push hl
            ld a, (ix)
            or a
            jp z, .rejt
            cp 1
            jp nz, .robban
            bit 3, (ix + 1)         ; a főellenség része: csak célpont
            jp nz, .rejt
            call mozgas
            jr c, .elt
            ld (ix + 3), a
            cp 252
            jr c, .y
.elt:       ld (ix), 0
            jp .rejt
.y:
            ld a, (ix + 9)          ; a víz alatt nem érhet semmihez
            or a
            jr nz, .alatt
            call utkozes
            call hajoba
.alatt:     ld a, (ido)
            rrca
            rrca
            rrca
            and 1
            add a, (ix + 1)
            add a, K_ELL
            bit 2, (ix + 1)
            jr z, .nl
            ld a, (haj_x)           ; a löveg csöve a Wisp felé fordul
            cp (ix + 2)
            ld a, K_AGYU + 1
            sbc a, 0
.nl:        ld c, a
            ld a, (r_font)          ; világosban a világos rajz, találatkor a másik
            and F_EJ ^ F_FENY       ; 0 vagy 4
            ld b, a
            ld a, (ix + 7)
            or a
            ld a, b
            jr z, .f
            dec (ix + 7)
            xor 4
.f:         bit 2, (ix + 1)
            jr z, .fk
            rrca                    ; a lövegnek csak két-két rajza van
.fk:        add a, c
            jr .rajz
.robban:    inc a
            ld (ix), a
            cp 17
            jr c, .r
            ld (ix), 0
            jr .rejt
.r:         sub 2
            ld e, a                 ; 1..14 -> 0..2
            ld a, K_ROB - 1
.ro:        inc a
            ld d, a
            ld a, e
            sub 5
            ld e, a
            ld a, d
            jr nc, .ro
.rajz:      pop hl
            push hl
            ld (hl), 1
            ld de, -32
            add hl, de
            ld (hl), a              ; fázis
            ld e, 16
            ld d, 0
            add hl, de
            push hl
            ld b, (ix + 2)
            ld c, (ix + 3)
            ld (iy), b
            ld (iy + 32), c
            call felho_e
            pop hl
            ld a, 0
            jr z, .elo
            bit 0, (ix + 9)
            jr nz, .elo
            inc a
.elo:       ld (hl), a
            jr .kov
.rejt:      pop hl                  ; (a mozgas a HL-t elrontja)
            push hl
            ld (hl), 0
.kov:       ld de, E_MERET
            add ix, de
            inc iy
            inc iy
            pop hl
            inc hl
            pop bc
            dec b
            jp nz, .m
            ret

; IX = élő ellenség -> A = új Y; átvitel: oldalt kiment. (+2) = X
mozgas:     ld a, (ix + 8)
            cp 4
            jr nz, .rep
            ld a, (ix + 3)          ; a talajjal együtt
            inc a
            ret
.rep:       cp 5
            jp z, .szur
            jp nc, ovl_mozg
.repk:      ld l, (ix + 11)         ; Y += dY (8.8)
            ld h, (ix + 3)
            ld e, (ix + 14)
            ld d, (ix + 15)
            add hl, de
            ld (ix + 11), l
            ld c, h
            cp 5
            ld a, c
            jp z, .egyen
            ld a, (ix + 8)
            cp 2
            jr z, .ivel
            jr nc, .kovet
            ld b, 2                 ; kígyózik
            or a
            jr nz, .l
            inc b
.l:         ld a, (ix + 5)
            add a, b
            ld (ix + 5), a
            ld l, a
            ld h, high szinusz
            ld a, (hl)
            add a, (ix + 4)
            ld (ix + 2), a
            ld a, c
            or a
            ret
.ivel:      ld hl, -9               ; lecsap, átível a képen, és felfelé távozik
            add hl, de
            ld (ix + 14), l
            ld (ix + 15), h
.oldal:     ld l, (ix + 12)
            ld h, (ix + 13)
.old:       ld e, (ix + 10)
            ld d, (ix + 2)
            add hl, de
            ld (ix + 10), l
            ld (ix + 2), h
            ld a, h
            cp 14
            ret c
            cp 203
            ccf
            ret c
            ld a, c
            or a
            ret
.kovet:     ld a, (haj_y)           ; amíg fölötte van, a Wisp felé gyorsul
            cp c
            jr c, .oldal
            ld a, (n_kov)
            ld e, a
            ld d, 0
            ld a, (haj_x)
            cp (ix + 2)
            jr nc, .j
            xor a
            sub e
            ld e, a
            dec d
.j:         ld l, (ix + 12)
            ld h, (ix + 13)
            add hl, de
            ld a, h                 ; legfeljebb 2 képpont
            cp 2
            jr nz, .nf
            ld hl, 01FFh
.nf:        cp -3
            jr nz, .na
            ld hl, -0200h
.na:        ld (ix + 12), l
            ld (ix + 13), h
            jr .old
; fúrógép: bejön, megáll, a Wisp fölé áll, aztán lecsap
.szur:      ld a, (ix + 5)
            cp 100
            jr nc, .ki
            inc a
            ld (ix + 5), a
            cp 38
            ld b, a
            ld a, 5
            jp c, .repk
            ld a, b
            cp 99
            jr nz, .cel
            ld (ix + 14), 60h       ; 4,4 képpont
            ld (ix + 15), 4
.cel:       ld c, (ix + 2)
            ld hl, n_rem
            cp (hl)                 ; az utolsó pillanatokban már csak remeg
            jr nc, .rem
            ld a, (haj_x)
            cp c
            jr z, .all
            inc c
            jr nc, .all
            dec c
            dec c
            jr .all
.rem:       and 1
            add a, a
            dec a
            add a, c
            ld c, a
.all:       ld (ix + 2), c
            ld a, (ix + 3)
            or a
            ret
.ki:        ld a, 5
            jp .repk
.egyen:     or a
            ret
; mozgásonként dX, dY (8.8)
mozg_t:     dw 0, 0280h, 0, 0140h, 0180h, 0380h, 0, 0240h, 0, 0100h, 0, 0180h
            dw 0, 0100h, 0, 0100h

; egy bejegyzés a hullámok táblájából: A = kód, C = X vagy érték
hull_egy:   cp 0FCh
            jr c, .gep
            jr z, .seb
            cp 0FDh
            jr z, .nap
            inc a
            jr z, .veg
            ld a, (n_tuz)
            call skala
            ld (tuz_alap), a
            ret
.nap:       ld a, c
            ld (cel_nap), a
            ret
.seb:       ld a, (n_seb)
            call skala
            ld (gol_seb), a
            ret
.veg:       ld a, 1
            ld (vege_jon), a
            ret
.gep:       ld l, a
            ld b, N_ELL
            ld ix, ell
            ld a, (fo)
            or a
            jr z, .g0
            ld b, 3                 ; az első három a főellenségé
            ld ix, ell + 3 * E_MERET
.g0:        ld de, E_MERET
.ker:       ld a, (ix)
            or a
            jr z, .uj
            add ix, de
            djnz .ker
            ret                     ; nincs hely: ez kimarad
.uj:        ld de, (ov_ossz)
            inc de
            ld (ov_ossz), de
            ld (ix + 2), c
            ld (ix + 4), c
            ld (ix + 7), a
            ld (ix + 9), a
            ld a, l
            and 7
            ld (ix + 8), a
            ld e, a
            ld a, l
            rrca
            rrca
            and 6
            ld (ix + 1), a
            inc a
            ld (ix + 6), a          ; élet: 1, 3, 5
            ld b, l
            ld a, e                 ; a kezdősebesség
            add a, a
            add a, a
            ld hl, mozg_t
            add a, l
            ld l, a
            jr nc, .mt
            inc h
.mt:        ld a, e
            ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            bit 5, b
            jr z, .ir
            ex de, hl               ; balra
            ld b, a
            xor a
            sub l
            ld l, a
            ld a, 0
            sbc a, h
            ld h, a
            ld a, b
            ex de, hl
.ir:        ld (ix + 12), e
            ld (ix + 13), d
            ld e, a
            ld a, (hl)
            ld (ix + 14), a
            inc hl
            ld a, (hl)
            ld (ix + 15), a
            ld (ix + 10), 0
            ld (ix + 11), 0
            ld (ix), 1
            ld (ix + 3), 8
            ld (ix + 5), 0
            ld a, e
            cp 4
            jr nz, .nf
            ld (ix + 3), AGYU_Y
            ret
.nf:        cp 2
            ret nc
            call veletlen           ; kígyózó: a lengés véletlen pontján lép be, rögtön a jó helyen
            ld (ix + 5), a
            ld l, a
            ld h, high szinusz
            ld a, (hl)
            add a, c
            ld (ix + 2), a
            ret

; IX = élő ellenség: eltalálta-e lövés
utkozes:    ld hl, lov
            ld b, N_LOV
            ld d, (ix + 2)
            ld e, (ix + 3)
.l:         ld a, (hl)
            inc hl
            or a
            jr z, .k5
            ld a, (hl)
            sub d
            add a, 17
            cp 35
            jr nc, .k5
            inc hl
            ld a, (hl)
            sub e
            add a, 10
            cp 24
            jr nc, .k4
            inc hl
            ld c, (hl)              ; sebzés
            dec hl
            dec hl
            dec hl
            ld (hl), 0
            ld a, (ix + 6)
            sub c
            jr z, talalat
            jr c, talalat
            ld (ix + 6), a
            ld (ix + 7), 3
            ld a, EFF_TALAL
            jp hg_effekt
.k5:        inc hl
.k4:        inc hl
            inc hl
            inc hl
            inc hl
            djnz .l
            ret
; IX = ellenség: felrobban, pontot ér, minden nyolcadik hagy valamit
talalat:    bit 3, (ix + 1)
            jp nz, ovl_arc
            ld (ix), 2
            push hl
            push de
            push bc
            ld hl, (ov_lott)
            inc hl
            ld (ov_lott), hl
            ld a, EFF_ROBBAN
            call hg_effekt
            ld b, (ix + 1)          ; szilánk 100, gyűrű 300
            inc b
            call pontok
            ld hl, targy_db
            dec (hl)
            jr nz, .v
            ld (hl), 1              ; ha most nem fér el, a következőnél
            ld a, (targy_f)
            or a
            jr nz, .v
            ld a, (n_targy)
            ld (hl), a
            ld hl, targy_n          ; sorrend: Core, kapszula, Core, kapszula, ...
            inc (hl)
            bit 0, (hl)
            ld a, 1
            jr nz, .f
            ld a, (fegyver)         ; nem a mostani fegyver kapszulája
            ld c, a
            call veletlen
            and 1
            inc a
            add a, c
            cp 3
            jr c, .m
            sub 3
.m:         add a, 2
.f:         ld (targy_f), a
            ld a, (ix + 2)
            ld (targy_x), a
            ld a, (ix + 3)
            ld (targy_y), a
.v:         pop bc
            pop de
            pop hl
            ret
; B * 100 pont, a fokozat szorzójával (1, 1,5, 2); HL, B, AF elromlik
pontok:     ld a, b
            cp 20
            jr c, .kicsi
            ld a, 50                ; nagy pont: a kijelzőn sárgán villan
            ld (pt_sarga), a
.kicsi:     ld a, (ujhajo_db)       ; ennyi (szorzó előtti) pontonként egy hajó, legfeljebb háromig
            sub b
            ld (ujhajo_db), a
            jr z, .uj
            jr nc, .sz
.uj:        ld hl, n_hajo
            add a, (hl)
            ld (ujhajo_db), a
            ld a, (hajok)
            cp HAJOK
            jr nc, .sz
            inc a
            ld (hajok), a
            ld a, 1
            ld (hajo_uj), a
            call hud_ujhajo
            push bc
            push de
            ld a, EFF_SERUL
            call hg_effekt
            pop de
            pop bc
.sz:        ld a, (n_pont)
            or a
            jr z, .p0
            dec a
            ld a, b
            jr nz, .ketto
            srl a                   ; másfélszeres: a maradék fél a következőhöz számít
            jr nc, .ketto
            ld hl, pont_fel
            inc (hl)
            bit 0, (hl)
            jr nz, .ketto
            inc a
.ketto:     add a, b
            ld b, a
.p0:        ld hl, pont + 4
.p:         inc (hl)
            ld a, (hl)
            cp '9' + 1
            jr c, .n
            ld (hl), '0'
            dec hl
            jr .p
.n:         djnz .p0
            ld a, 1
            ld (pont_uj), a
            ret

; IX = ellenség: nekiment-e a Wispnek
hajoba:     ld a, (ix)
            dec a
            ret nz
            bit 2, (ix + 1)         ; a löveg a földön van
            ret nz
            ld a, (haj_x)
            sub (ix + 2)
            add a, 13
            cp 27
            ret nc
            ld a, (haj_y)
            sub (ix + 3)
            add a, 11
            cp 23
            ret nc
            ld a, (allapot)
            ld hl, vedett
            or (hl)
            ld hl, csalas
            or (hl)
            ret nz
            call talalat
            jp serules

; ---- az ellenség lövedékei: +0 él, +1 X (8.8), +3 Y (8.8), +5 dX, +7 dY --------------------------------------
G_MERET     equ 9
golyok:     ld a, (allapot)
            cp 2
            ret nc
            ld hl, tuz_ido
            dec (hl)
            call z, ell_tuz
            ld ix, golyo
            ld iy, s_x + 2 * S_GOL
            ld de, s_be + S_GOL
            ld b, N_GOL
            call .m
            ld a, (fo)
            cp 3
            ret c
            cp 6
            ret nc
            ld iy, s_x
            ld de, s_be
            ld b, N_GOL2
.m:         ld a, (ix)
            or a
            jr z, .rejt
            push de
            ld l, (ix + 1)
            ld h, (ix + 2)
            ld e, (ix + 5)
            ld d, (ix + 6)
            add hl, de
            ld (ix + 1), l
            ld (ix + 2), h
            ld c, h                 ; C = X
            ld l, (ix + 3)
            ld h, (ix + 4)
            ld e, (ix + 7)
            ld d, (ix + 8)
            add hl, de
            ld (ix + 3), l
            ld (ix + 4), h          ; H = Y
            pop de
            ld a, c
            cp 14
            jr c, .el
            cp 202
            jr nc, .el
            ld a, h
            cp 252
            jr nc, .el
            ld (iy), c
            ld (iy + 32), h
            ld a, (haj_x)           ; a Wisp kicsi: a közepét kell eltalálni
            sub c
            add a, 7
            cp 15
            jr nc, .rajz
            ld a, (haj_y)
            sub h
            add a, 8
            cp 17
            jr nc, .rajz
            push bc
            call serules
            pop bc
.el:        ld (ix), 0
.rejt:      xor a
            ld (de), a
            jr .kov
.rajz:      ld hl, -32
            add hl, de
            ld a, (ido)
            rrca
            rrca
            and 1
            add a, K_GOL
            ld c, a
            ld a, e                 ; a 0-2. sprite a mag lövedéke
            sub low s_be
            cp S_GOL
            ld a, c
            jr nc, .kis
            add a, K_ORB - K_GOL
.kis:       ld (hl), a
            ld a, 1
            ld (de), a
            ld a, 16                ; (a gépek a felhő mögé is kerülhettek)
            add a, l
            ld l, a
            jr nc, .el2
            inc h
.el2:       ld (hl), 1
.kov:       push de
            ld de, G_MERET
            add ix, de
            pop de
            inc de
            inc iy
            inc iy
            dec b
            jp nz, .m
            ret
golyo_torol:
            xor a
            ld (golyo), a
            ld (golyo + G_MERET), a
            ld (golyo + 2 * G_MERET), a
            ld (golyo + 3 * G_MERET), a
            ld (golyo + 4 * G_MERET), a
            ld (golyo + 5 * G_MERET), a
            ret

; egy gyűrű a Wispre lő, ha az nincs elbújva a felhőben
ell_tuz:    ld (hl), 5              ; ha most nem lehet, hamar újra próbálja
            ld a, (allapot)
            ld hl, villam_t
            or (hl)
            ret nz
            ld a, (bent)
            or a
            ret z
            ld ix, golyo
            ld de, G_MERET
            ld b, N_GOL
.sz:        ld a, (ix)
            or a
            jr z, .van
            add ix, de
            djnz .sz
            ret
.van:       call veletlen           ; véletlen géptől kezdve az első, amelyik lőhet
            and 7
            cp N_ELL
            jr c, .v0
            sub N_ELL
.v0:        ld c, a
            ld b, N_ELL
.ker:       inc c
            ld a, c
            cp N_ELL
            jr c, .v1
            ld c, 0
.v1:        ld a, c
            call ell_cim
            ld a, (hl)
            dec a
            jr nz, .nem
            inc hl
            ld a, (hl)
            or a
            jr nz, .fajta
            ld a, (gol_seb)         ; a szilánk csak a pálya második felétől lő
            cp 9
            jr c, .nem
.fajta:     push hl
            ld de, 8                ; a víz alól nem lő
            add hl, de
            bit 0, (hl)
            pop hl
            jr nz, .nem
            push hl
            inc hl
            inc hl
            ld a, (haj_y)           ; közelről nem lő
            sub 45
            jr c, .kozel
            cp (hl)
            jr c, .kozel
            ld a, (hl)
            cp 34
.kozel:     pop hl
            jr nc, .lo
.nem:       djnz .ker
            ret
.lo:
            inc hl
            ld d, (hl)              ; X
            inc hl
            ld e, (hl)              ; Y
            ld a, (tuz_alap)
            ld (tuz_ido), a
            ld (ix), 1
            ld (ix + 1), 0
            ld (ix + 2), d
            ld (ix + 3), 0
            ld (ix + 4), e
            ld a, (haj_y)
            sub e
            ld b, a                 ; B = |dY| (mindig lefelé)
            ld a, (haj_x)
            sub d
            push af                 ; átvitel: balra
            jr nc, .p
            neg
.p:         ld c, a                 ; C = |dX|
            cp b
            jr nc, .lapos
            call arany              ; dY a nagyobb: dX = arány
            ex de, hl
            call .teljes
            ld (ix + 7), l
            ld (ix + 8), h
            ex de, hl
            jr .elo
.lapos:     ld a, b
            ld b, c
            call arany
            ld (ix + 7), l
            ld (ix + 8), h
            call .teljes
.elo:       pop af
            jr nc, .t
            xor a                   ; HL = -HL
            sub l
            ld l, a
            sbc a, a
            sub h
            ld h, a
.t:         ld (ix + 5), l
            ld (ix + 6), h
            ret
; -> HL = a lövedék sebessége (8.8)
.teljes:    ld a, (gol_seb)
            ld h, a
            ld l, 0
            srl h
            rr l
            srl h
            rr l
            ret
; A <= B, B > 0 -> HL = A / B * a lövedék sebessége; A, C, DE, B elromlik
arany:      ld c, b
            ld b, 8
            ld l, 0
.o:         add a, a
            jr c, .v
            cp c
            jr c, .n
.v:         sub c
            scf
            jr .b
.n:         or a
.b:         rl l
            djnz .o
            ld d, 0
            ld e, l
            ld hl, 0
            ld a, (gol_seb)
            ld b, a
.sz:        add hl, de
            djnz .sz
            srl h
            rr l
            srl h
            rr l
            ret

; ---- Core és fegyverkapszula ---------------------------------------------------------------------------------
targy:      ld a, (allapot)
            cp 2
            jp nc, .rejt
            ld a, (targy_f)         ; 0 nincs, 1 Core, 2-4 kapszula
            or a
            jr z, .rejt
            ld c, a
            ld a, (targy_x)
            ld b, a
            ld (s_x + 2 * S_TARGY), a
            ld hl, targy_y
            inc (hl)                ; a tájjal együtt mozog
            ld a, (hl)
            ld (s_y + 2 * S_TARGY), a
            cp 252
            jr nc, .el
            ld a, (ido)
            rrca
            rrca
            rrca
            and 1
            add a, c
            add a, c
            add a, K_CORE - 2
            ld (s_faz + S_TARGY), a
            ld a, 1
            ld (s_be + S_TARGY), a
            ld a, (allapot)
            or a
            ret nz
            ld a, (haj_x)
            sub b
            add a, 18
            cp 37
            ret nc
            ld a, (haj_y)
            sub (hl)
            add a, 17
            cp 35
            ret nc
            ld a, c
            dec a
            jr nz, .kap
            call core_fel
            jr .el
.kap:       dec a                   ; kapszula: másik fegyver, a szint marad
            ld (fegyver), a
            call hud_nev
            call core_fel.fel
.el:        xor a
            ld (targy_f), a
.rejt:      xor a
            ld (s_be + S_TARGY), a
            ret

; Core: azonnal egy szint, a negyediken az Arc töltődik fel; AF, B, DE, HL elromlik
core_fel:   ld hl, szint
            ld a, (hl)
            cp 3
            jr z, .arc
            inc (hl)
            call hud_szint
            jr .fel
.arc:       ld a, TOLTES_MAX
            ld (toltes), a
            call hud_tele
.fel:       ld a, 1
            ld (fegy_uj), a
            ld b, 5
            call pontok
            ld a, EFF_FEGYVER
            jp hg_effekt

veletlen:   push hl
            ld hl, (mag)
            ld a, h
            rra
            ld a, l
            rra
            xor h
            ld h, a
            ld a, l
            rra
            ld a, h
            rra
            xor l
            ld l, a
            xor h
            ld h, a
            ld (mag), hl
            pop hl
            ret

; ---- kijelző a TVC saját képén ------------------------------------------------------------------------
; HL = kép, DE = videocím, B = sorok, C = bájt / sor
rajz:       push bc
            push de
            ld b, 0
            ldir
            pop de
            ld a, e
            add a, 64
            ld e, a
            jr nc, .n
            inc d
.n:         pop bc
            djnz rajz
            ret
; képkockánként legfeljebb egy dolog: a pontszám, a fegyver, a hajók vagy a töltéscsík
kijelzo_frissit:
            ld a, (pont_uj)
            or a
            jp z, .toltes
            inc a                   ; két képkocka alatt, három-három jegy (1 -> 2 -> 0)
            and 3
            cp 3
            jr nz, .pu
            xor a
.pu:        ld (pont_uj), a
            or a
            push af
            call .video
            pop af
            ld de, 8000h + 28 * 64 + 49 ; hat jegy, 4 képpontonként; a hetedik mindig 0, az a háttérben van
            ld hl, pont
            ld b, 3
            jr nz, .jegy
            ld e, low (8000h + 28 * 64 + 49 + 6)
            ld hl, pont + 3
            ld a, (pt_sarga)        ; az utolsó 0 is sárgul, aztán vissza
            or a
            jr z, .jegy
            inc b
.jegy:      push bc
            ld a, (hl)
            sub '0'
            inc hl
            push hl
            push de
            ld hl, h_szam
            ld bc, 13 * 256 + 2
            call .hol
            ld a, (pt_sarga)        ; nagy pontnál sárgák
            or a
            jr z, .feher
            cp 3
            jr c, .feher
            call .sarga
            jr .jk
.feher:     call rajz
.jk:
            pop de
            inc de
            inc de
            pop hl
            pop bc
            djnz .jegy
            jp .vissza
; mint a rajz, két bájt széles, de a kék helyett piros: fehér, cián -> sárga, sötétcián -> sötétsárga
.sarga:     push de
.sg:        ld a, (hl)
            ld c, a
            and 3
            add a, a
            add a, a
            or c
            and 0FCh
            ld (de), a
            inc hl
            bit 0, e                ; (a jegyek páratlan címen kezdődnek)
            inc de
            jr nz, .sg
            ld a, e
            add a, 62
            ld e, a
            jr nc, .sn
            inc d
.sn:        djnz .sg
            pop de
            ret
; A = hányadik kép, HL = az első, BC, DE mint a rajznál
.egy:       call .hol
            jp rajz
.hol:       push de
            push bc
            ex de, hl
            ld h, 0                 ; C * B bájt egy kép
            ld l, h
.szor:      push af
            ld a, l
            add a, c
            ld l, a
            pop af
            djnz .szor
            ld b, h
            ld c, l
            ex de, hl
            or a
.lep:       jr z, .kesz
            add hl, bc
            dec a
            jr .lep
.kesz:      pop bc
            pop de
            ret
.toltes:    ld a, (fegy_uj)
            or a
            jr z, .hajok
            inc a                   ; két lépésben: a név, aztán a szint
            and 3
            cp 3
            jr nz, .fu
            xor a
.fu:        ld (fegy_uj), a
            ld b, a
            call .video
            ld a, b
            or a
            jr z, .szint
            ld a, (fegyver)
            ld hl, h_nev
            ld de, 8000h + 98 * 64 + 49
            ld bc, 12 * 256 + 14
            call .egy
            jp .vissza
.szint:     ld a, (szint)
            inc a
            ld b, a                 ; ennyi ég
            ld c, 4
            ld de, 8000h + 114 * 64 + 49
.sz:        push bc
            push de
            ld a, b
            or a
            ld a, 3
            jr z, .so
            ld a, (fegyver)
.so:        ld hl, h_szint
            ld bc, 8 * 256 + 2
            call .egy
            pop de
            inc de
            inc de
            inc de
            pop bc
            ld a, b
            or a
            jr z, .sk
            dec b
.sk:        dec c
            jr nz, .sz
            jp .vissza
.hajok:     ld a, (hajo_uj)
            or a
            jp z, .mozog
            xor a
            ld (hajo_uj), a
            call .video
            ld a, (hajok)
            ld b, a
            ld c, HAJOK
            ld de, 8000h + 141 * 64 + 49
.hk:        push bc
            push de
            ld a, b
            or a
            jr z, .hu
            ld a, 1
.hu:        ld hl, h_hajo
            ld bc, 15 * 256 + 4
            call .egy
            pop de
            ld hl, 5
            add hl, de
            ex de, hl
            pop bc
            ld a, b
            or a
            jr z, .hn
            dec b
.hn:        dec c
            jr nz, .hk
            jp .vissza
.mozog:     ld hl, pt_sarga
            ld a, (hl)
            or a
            jr z, .an
            dec (hl)
            cp 3
            jr nz, .an
            ld a, 1                 ; vissza a rendes színére
            ld (pont_uj), a
.an:        call hud_anim
            ret c                   ; már rajzolt
.arc:       ld a, (toltes)
            rrca
            rrca
            rrca
            and 1Fh
            ld hl, csik_volt
            cp (hl)
            ret z
            jr nc, .cs
            ld c, a                 ; elsütötték: nem egyszerre, hanem lépésenként ürül ki
            ld a, (hl)
            cp 13
            ld a, c
            jr nc, .cs
            ld a, (hl)
            dec a
.cs:        ld (hl), a
            ld c, a
            call .video
            ld de, 8000h + 72 * 64 + 49
            ld hl, h_csik
            ld b, 10
.s:         push bc
            push de
            ld b, c
            ld a, 12
            sub c
            ld c, a
            ld a, (hl)              ; tele
            inc hl
            inc b
            jr .t
.o:         ld (de), a
            inc e
.t:         djnz .o
            ld a, c
            cp 12
            jr z, .u
            dec e                   ; a vége fehér
            ld a, SZ_15
            ld (de), a
            inc e
.u:         ld b, c
            ld a, (hl)              ; üres
            inc hl
            inc b
            jr .v
.w:         ld (de), a
            inc e
.v:         djnz .w
            pop de
            ld a, e
            add a, 64
            ld e, a
            jr nc, .x
            inc d
.x:         pop bc
            djnz .s
.vissza:    ld a, 0B0h
            out (2), a
            ret
.video:     ld a, 50h
            out (2), a
            ret

; ---- a műszerfal animációi: egy eseményre lefutó színváltások a kész rajzokon ----
; mint a rajz, de az üres bájtokat kihagyja, a többit átszínezi: (rajz & A | minden képpont & O) & D
atir:       push bc
            push de
.b:         ld a, (hl)
            or a
            jr z, .n
            and 0AAh                ; melyik képpont nem üres
            jr z, .j
            ld a, 0AAh
.j:         ld b, a
            ld a, (hl)
            and 55h
            jr z, .k
            ld a, 55h
.k:         or b
.o:         and 0
            ld b, a
            ld a, (hl)
.a:         and 0
            or b
.d:         and 0
            ld (de), a
.n:         inc hl
            inc de
            dec c
            jr nz, .b
            ld a, (.d + 1)          ; a szétesés rácsa soronként vált
            cp 255
            jr z, .t
            cpl
            ld (.d + 1), a
.t:         pop de
            ld a, e
            add a, 64
            ld e, a
            jr nc, .s
            inc d
.s:         pop bc
            djnz atir
            ret
; HL -> A, O, D
atir_be:    ld a, (hl)
            ld (atir.a + 1), a
            inc hl
            ld a, (hl)
            ld (atir.o + 1), a
            inc hl
            ld a, (hl)
            ld (atir.d + 1), a
            inc hl
            ret
; egy képkockában legfeljebb egy rajz egy része; C: rajzolt
hud_anim:   ld a, (ha_van)
            or a
            ret z
            ld ix, ha
            ld bc, HA_DB * 256
.k:         ld l, (ix + HA_FORG)
            ld h, (ix + HA_FORG + 1)
            ld a, h
            or a
            jr z, .kov
            ld c, b
            ld a, (ix + HA_IDO)
            or a
            jr nz, .var
            ld a, (szabad + 1)      ; zsúfolt pillanatban vár: csak ha az előző képkockából legalább 9000 órajel megmaradt
            or a
            jr nz, .most
            jr .kov
.var:       dec (ix + HA_IDO)
.kov:       ld de, HA_MERET
            add ix, de
            djnz .k
            ld a, c
            ld (ha_van), a          ; 0: már egyik sem megy
            or a
            ret
.most:      ld a, (hl)
            or a
            jr z, .vege
            inc hl
            call atir_be
            push hl
            ld l, (ix + HA_KEP)
            ld h, (ix + HA_KEP + 1)
            ld e, (ix + HA_HOVA)
            ld d, (ix + HA_HOVA + 1)
            ld c, (ix + HA_BAJT)
            ld b, (ix + HA_SOR)
            call kijelzo_frissit.video
            call atir
            call kijelzo_frissit.vissza
            ld (ix + HA_KEP), l
            ld (ix + HA_KEP + 1), h
            ld (ix + HA_HOVA), e
            ld (ix + HA_HOVA + 1), d
            pop hl
            dec (ix + HA_RESZ)
            scf
            ret nz
            ld (ix + HA_FORG), l    ; megvan az egész: a következő szín ennyi képkocka múlva
            ld (ix + HA_FORG + 1), h
            ld de, -4
            add hl, de
            ld a, (hl)
            ld (ix + HA_IDO), a
            call .elol
            scf
            ret
.vege:      ld (ix + HA_FORG + 1), a
            ld l, (ix + HA_JEL)     ; a végén rendesen is kirajzolja
            ld h, (ix + HA_JEL + 1)
            ld (hl), 1
            ret
.elol:      push ix
            pop hl
            ld de, HA_KEP0
            add hl, de
            push ix
            pop de
            inc de
            inc de
            inc de
            ld bc, 5
            ldir
            ret
; IX = melyik, DE = a színei, HL = a rajz, BC = a helye
ha_ind:     ld (ix + HA_KEP0 + 1), l
            ld (ix + HA_KEP0 + 2), h
            ld (ix + HA_KEP0 + 3), c
            ld (ix + HA_KEP0 + 4), b
            ld (ix + HA_FORG), e
            ld (ix + HA_FORG + 1), d
            ld (ix + HA_IDO), 0
            ld a, h
            ld (ha_van), a
            jr hud_anim.elol
; az események: AF-en és IX-en kívül minden regiszter megmarad
hud_arc:    push de
            ld de, ha_sut
            jr hud_vill
hud_vm:     push de
            jr hud_vill
hud_tele:   push de
            ld de, ha_tele
hud_vill:   push hl
            push bc
            push ix
            ld ix, ha
            ld hl, h_villam
            ld bc, V_HELY
hud_ki:     call ha_ind
            pop ix
            pop bc
            pop hl
            pop de
            ret
hud_talalat:
            push de
            ld de, ha_talal
            call hud_vm
            ld de, ha_vesz
            jr hud_hajo
hud_ujhajo: push de
            ld de, ha_ujhajo
hud_hajo:   push hl
            push bc
            push ix
            ld a, (hajok)           ; találatnál már az elveszett, új hajónál az utolsó
            ld hl, ha_vesz
            or a
            sbc hl, de
            jr z, .h
            dec a
.h:         ld c, a
            add a, a
            add a, a
            add a, c
            add a, low (8000h + 141 * 64 + 49)
            ld c, a
            ld b, high (8000h + 141 * 64 + 49)
            ld hl, h_hajo + 60
            ld ix, ha + HA_MERET
            jr hud_ki
hud_nev:    push de                 ; másik fegyver
            push hl
            push bc
            push ix
            ld a, (fegyver)
            ld hl, h_nev
            ld bc, 12 * 256 + 14
            call kijelzo_frissit.hol
            ld bc, 8000h + 98 * 64 + 49
            ld de, ha_fegy
            ld ix, ha + 2 * HA_MERET
            jr hud_ki
hud_szint:  push de                 ; még egy szint
            push hl
            push bc
            push ix
            ld a, (fegyver)
            ld hl, h_szint
            ld bc, 8 * 256 + 2
            call kijelzo_frissit.hol
            ld a, (szint)
            ld c, a
            add a, a
            add a, c
            add a, low (8000h + 114 * 64 + 49)
            ld c, a
            ld b, high (8000h + 114 * 64 + 49)
            ld de, ha_fegy
            ld ix, ha + 3 * HA_MERET
            jr hud_ki
; idő, A, O, D; a végén 0
ha_sut:     db 6, 0, SZ_15, 255,  5, 255, SZ_1, 255,  4, 0, SZ_15, 255,  8, 255, SZ_1, 255,  1, 255, 0, 255,  0
ha_tele:    db 5, 0, SZ_15, 255,  6, 255, 0, 255,  5, 0, SZ_15, 255,  6, 255, SZ_1, 255,  1, 255, 0, 255,  0
ha_talal:   db 7, 0, SZ_12, 255,  5, 0, SZ_4, 255,  7, 0, SZ_12, 255,  9, 0, SZ_4, 255,  1, 255, 0, 255,  0
ha_vesz:    db 4, 0, SZ_15, 255,  5, 0, SZ_12, 255,  4, 0, SZ_15, 255,  6, 0, SZ_12, 255
            db 6, 0, SZ_12, 0AAh,  6, 0, SZ_4, 55h,  5, 0, SZ_4, 88h,  0
ha_ujhajo:  db 5, 0, SZ_3, 88h,  5, 0, SZ_11, 0AAh,  5, 0, SZ_11, 255,  5, 0, SZ_15, 255,  5, 0, SZ_11, 255,  4, 0, SZ_15, 255,  0
ha_fegy:    db 5, 0, SZ_15, 255,  5, 255, 0, 255,  5, 0, SZ_15, 255,  0

            IFNDEF MERES
kicsuszott: dw 0
            ENDIF

; ---- adatok ----------------------------------------------------------------------------------------------
sz_nincs:   db "TVC256k++ card needed!", 0Dh, 0Ah
sz_nincs_v:
pont:       db "0000000"
gfx:        db 0
mag:        dw 2387
t_adat:     dw 0
t_hang:     db 0
; ezek új játéknál a kezdőértékükre állnak
valt:
r_spr:      db 2                    ; a látszó sprite-lap
szun:       db 0                    ; nem 0: szünet
irq_be:     db 0
hangero:    db HANGERO
cel_hang:   db HANGERO
csere_db:   db 0
csere_b:    db 3                    ; ennyi csere képkockánként
csere_cim:  dw 0
hatter_lap: db 0
hatter_db:  db 0
hatter_cim: dw 0
finom:      db 0
sor:        db KEZDO_SOR
cel_lap:    db 0
cel:        dw TERKEP
cel_db:     db 30
forras:     db KEZDO_SOR
gombok:     db 0
haj_x:         db 108
haj_y:         db 200
ido:        db 0
bent:       db 1
toltes:     db 0
csik_volt:  db 0FFh
pont_uj:    db 1
pt_sarga:   db 0                    ; ennyi képkockáig sárga a pontszám
feny:       db 0
nappal:     db 0
nap_t:      db 0
arc_volt:   db 0
lanc_n:     db 0
tav:        db 0
lanc:       ds 6
villam_t:   db 0
lov_ido:    db 0
lov:        ds L_MERET * N_LOV
megtett:    dw 0                    ; ennyi sort haladt
uj_sor:     db 0
hull_p:     dw 0
hull_d:     db 1                    ; (az első bejegyzés az 1. sornál van)
vege_jon:   db 0
foly_db:    db 0
foly_b:     db 0
cel_nap:    db 0
tuz_alap:   db 60
gol_seb:    db 7                     ; negyed képpont
ron:        ds G_MERET * N_RON
ell:        ds E_MERET * N_ELL
szabad:     dw 0
kesz:       db 0
r_terkep:   db F_TERKEP
r_font:     db F_EJ
r_scroll:   db 80h
s_x:        ds 32                   ; a sprite-regiszterek másolata, ebben a sorrendben
s_y:        ds 32
s_faz:      ds 16
s_elo:      ds 16, 1
s_be:       ds 16
allapot:    db 0                    ; 0 játék, 1 robban a hajó, 2 vége
nyers:      db 0
dol:        db 4
vedett:     db VEDETT
rob_t:      db 0
vege_t:     db 0
fegyver:    db 0
szint:      db 0
hajok:      db HAJOK                ; a mostanival együtt
fegy_uj:    db 1
hajo_uj:    db 1
cel_k:      db 0
golyo:      ds G_MERET * (N_GOL + N_GOL2)
tuz_ido:    db 120
targy_f:    db 0
targy_x:    db 0
targy_y:    db 0
targy_n:    db 0
targy_db:   db 4
pont_fel:   db 0
ujhajo_db:  db 200
vege_ido:   dw 0
tetlen:     dw 0
r_sx:       db 0
; a főellenség; fo: 0 nincs, 1 kifut a táj, 2 töltés, 3 belép, 4 harc, 5 robban, 6 vége
fo:         db 0
ures:       db 0                    ; ennyi üres sor jött már be felül
fo_t:       db 0
fo_x:       db 32                   ; a bal széle a képen
fo_y:       db 0                    ; a teteje + 96
fo_faz:     db 0
fo_faz2:    db 160
fo_m:       db 0                    ; a mag képe
fo_st:      db 0                    ; zárva, nyílik, nyitva, záródik
fo_c:       db 150                  ; ennyi képkocka a váltásig
bem_db:     db 0                    ; a bemondásból ennyi darab van a helyén
fo_ut:      db 0                    ; a riadó ideje, két képkockánként
fo_hp:      db 0, 0, 0
fo_vill:    db 0
fo_uj:      db 1
fo_ujhely:  dw 0
fo_most:    dw 0                    ; ahová rajzolva van (cella)
fo_regi:    dw 0FFFFh, 0FFFFh       ; a két térképen (0FFFFh: sehol)
valt_v:
TETLEN      equ 400h                ; 20 mp gombnyomás nélkül: a címképről a ranglistára
valt_m:     ds valt_v - valt
mentve:     ds 4
utnev:      ds 8, " "               ; az utoljára beírt név
; a ranglista: név, pont, pálya (6: végigjátszva), fokozat
SC_DB       equ 8
SC_MERET    equ 17
pontfajl:   db 12, "NLSCORES.DAT"
sc_fej:     db "NIGHT LIGHTNING!"
sc:         db "KKS2003 ", "0500000", 5, 1
            db "BERY    ", "0350000", 5, 1
            db "DOBERDO ", "0250000", 4, 1
            db "FAF     ", "0180000", 3, 1
            db "ANYSTONE", "0120000", 3, 0
            db "GECO    ", "0080000", 2, 1
            db "PZSOLT  ", "0050000", 1, 1
            db "MIROLI  ", "0020000", 1, 0
            assert $ - sc == SC_DB * SC_MERET
hud_sem:    db 0
ha_van:     db 0                    ; megy-e valamelyik
; a műszerfal animációi (új játéknál sem kell törölni, maguktól lefutnak): a logó villáma, egy hajó, a fegyver neve, egy szintjel
HA_FORG     equ 0                   ; a színei (a felső bájt 0: áll)
HA_IDO      equ 2
HA_RESZ     equ 3                   ; ennyi része van még hátra
HA_KEP      equ 4
HA_HOVA     equ 6
HA_KEP0     equ 8                   ; ugyanez az öt bájt az elejéről
HA_BAJT     equ 13
HA_SOR      equ 14
HA_JEL      equ 15
HA_MERET    equ 17
HA_DB       equ 4
ha:         db 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 5, 9
            dw hud_sem
            db 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 4, 15
            dw hajo_uj
            db 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 14, 4
            dw fegy_uj
            db 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 2, 8
            dw fegy_uj
basic_sp:   dw 0
csalas:     db 0                    ; IDEIGLENES: nem 0: sérthetetlen
            include "build/hud.inc"
            db 4, GO_KEP            ; (a bem_reszek folytatása)
            include "build/vegezene.inc"
palya:      db 0
lassu:      db LASSU
megvan:     db 0                    ; bitenként: melyik pálya van már a lassú memóriában
kell:       db 0
cim_gomb:   db 0
zene_el:    db 0                    ; nem 0: a címkép zenéje a képváltás alatt is szól
atvitt:     ds 3                    ; fegyver, szint, hajók
demo:       db 0                    ; ennyi ranglista volt már gombnyomás nélkül; 80h: megy a bemutató
            include "build/szinusz.inc"
            IFDEF MERES
; 128 képkocka után: a legkisebb szabad idő, az összeg és a darab
meres:      ld a, (m_var)
            or a
            jr z, .m
            dec a
            ld (m_var), a
            ld de, 0
            ld (kicsuszott), de
            ret
.m:         ld de, (m_min)
            ld hl, (szabad)
            or a
            sbc hl, de
            jr nc, .o
            ld hl, (szabad)
            ld (m_min), hl
.o:         ld hl, (szabad)
            ld de, (m_ossz)
            add hl, de
            ld (m_ossz), hl
            jr nc, .d
            ld hl, m_ossz + 2
            inc (hl)
.d:         ld hl, (m_db)
            inc hl
            ld (m_db), hl
            ret
m_var:      db 128
m_adat:
m_min:      dw 0FFFFh
m_ossz:     dw 0, 0
m_db:       dw 0
kicsuszott: dw 0
            ENDIF
            include "../lib/zx7.inc"
            include "beszed.asm"
            include "bejon.asm"
            include "szunet.asm"
            include "eger.asm"
            include "hang.inc"
            include "build/intro.inc"
fo_kozos_v:
; ---- innentől pályánként más; a program fájljában a címképernyő adatai ----------------------------------------
OVL:
            IF RESZ >= 6
            IF RESZ == 6
            include "vegso.asm"
            ENDIF
            IF RESZ == 8
            include "zenek.asm"
            ENDIF
            IF RESZ == 9
            include "tabla.asm"
            include "egerbe.asm"
tb_fej:     incbin "build/tabla.zx7"    ; az utolsó 512 bájtja a tabla_v-re töltődik
tabla_v:
            assert tabla_v + 200h <= AN_ITT
            ds AN_ITT - $
            include "anim.asm"
            ENDIF
            ENDIF
            IF RESZ == 0
            dw 0
cim_load:   dw cim_l
cim_neh:    dw neh_k
cim_kerd:   dw kd_kep
cim_szun:   dw sz_kep
            jp cim_ki
            jp cim_fed
            jp csill_be
            jp csill_ra
nevek:      include "build/nevek.inc"
cim_l:      incbin "build/loading.zx7"
neh_k:      dw neh_0, neh_1, neh_2, kd_0, kd_1
neh_0:      incbin "build/neh0.zx7"
neh_1:      incbin "build/neh1.zx7"
neh_2:      incbin "build/neh2.zx7"
kd_kep:     incbin "build/kerdes.zx7"
kd_0:       incbin "build/kerd0.zx7"
kd_1:       incbin "build/kerd1.zx7"
sz_kep:     incbin "build/szunet.zx7"
; induláskor: a képet a kártya bontja ki a 6-7. lapra, onnan másolat megy a lassú memóriába (cim_bont)
cim_ki:     di
            call fekete
            ld a, 4                 ; a helyére később a pályák saját része kerül
            call lap
            ld hl, OVL
            ld de, CIM_ITT
            ld bc, CIM_HOSSZ
            ldir
            call ures_kep           ; amíg a címkép kibomlik: fekete kép, rajta csak a LOADING, a 2-3. lapon
            call tolt_felirat
            ld hl, cim_reg1
            call regs
            call kartya_be
            ld hl, .be
            ld a, FV_ZX7
            call .fv
            call cim_lapok          ; alatta üres sorok a feliratoknak
            ld hl, 8000h + CIM_SOR * 128
            ld de, 8001h + CIM_SOR * 128
            ld bc, (240 - CIM_SOR) * 128 - 1
            ld (hl), 88h
            ldir
            ld a, 4
            call lap
            ld hl, .ki
            ld a, 0Eh
            call .fv
            call cim_lapok
            call vi_fest            ; a villámló sorok másolata is a lassú memóriába
            ld a, 4
            call lap
            ld hl, .vi
            ld a, 0Eh
            call .fv
            xor a
            call cim_resz
            call cim_lapok
            call cim_fed            ; a töltés alatt még ne látsszon át rajta a TVC képe
            call tolt_felirat
            call bejon
            ld a, (P_SAVE)
            out (2), a
            ei
            ret
.fv:        ld de, FV_PAR
            ld bc, 9
            ldir
            jp fv
.be:        db 0, 80h, 1, low CIM_ZX7, high CIM_ZX7 - 80h, 1, 0, 0, 0       ; cél, forrás
.vi:        db 0, 0, 4Ah, 0, 9Eh, 1, 0, 18h, 0
.ki:        db 0, 80h, L_EXTRA, 0, 80h, 1, 0, 78h, 0                        ; cél, forrás, hossz
; a logón néha felcsillan egy csillag: pontból kinyílik, aztán visszahúzódik. A rajza a GAME OVER sprite-jainak helyén
S_CSILL     equ 5
csill_be:   ld a, 2
            call lap
            ld hl, csill_kep
            ld de, 8000h + K_SZOV * 256
            call dzx7_standard
            ld hl, lang_kep
            ld de, 8000h + K_LANG * 256
            call dzx7_standard
            ld hl, 0
            ld (vi_ido), hl
            ld hl, LANG_X1 + 12
            ld (s_x + 2 * S_LANG), hl
            ld hl, LANG_X2 + 12
            ld (s_x + 2 * S_LANG + 2), hl
            ld hl, LANG_Y + 11
            ld (s_y + 2 * S_LANG), hl
            ld (s_y + 2 * S_LANG + 2), hl
            ld hl, s_elo + S_LANG   ; a két láng, a csillag és a PRESS FIRE a kép fölött (a ranglista a betűk mögé tette őket)
            ld b, 3 + 4
.elo:       ld (hl), 1
            inc hl
            djnz .elo
            ret
; képkockánként: a két láng lüktet, időnként villámlik, és felcsillan egy csillag
S_LANG      equ 3
K_LANG      equ 56                  ; (a LEVEL CLEAR sprite-jainak helyén)
csill_ra:   ld hl, s_faz + S_LANG
            ld b, K_LANG
            ld a, (ido)
            call .lang
            ld a, (ido)
            add a, 5 * 4
            call .lang
; a villám: a kép 60-107. sora egy fehéren izzó másolatból, aztán vissza
            ld hl, (vi_ido)
            inc hl
            ld (vi_ido), hl
            ld de, -VI_IDO
            add hl, de
            jr nc, .cs              ; (még nincs itt az ideje)
            ld a, l
            cp vi_vege - vi_t
            jr c, .vi
            ld a, (mag)             ; a következő 8-10,5 mp múlva
            and 7Fh
            ld l, a
            ld h, 0
            ld (vi_ido), hl
            jr .cs
.vi:        ld de, vi_t
            add hl, de
            ld a, (hl)
            ld de, 4A00h
            cp 0C1h                 ; kigyullad
            jr z, .masol
            ld de, L_EXTRA << 8 | 9Eh
            cp 0C0h                 ; elalszik (az ég már fekete)
            jr nz, .eg
            xor a
            out (0), a
            jr .masol
.eg:        out (60h), a
            add a, a
            out (0), a              ; és a keret (ott a páratlan bitek számítanak)
            jr .cs
.masol:     ld hl, 19Eh
            ld a, 18h
            call masol.m
.cs:        ld hl, cs_ido
            dec (hl)
            ld a, (hl)
            cp CS_HOSSZ
            jr nc, .el              ; még vár
            or a
            jr z, .uj
            cp CS_HOSSZ - 1
            call z, .hely
            ld a, (cs_ido)
            ld e, a
            ld d, 0
            ld hl, cs_fazis
            add hl, de
            ld a, (hl)
            ld (s_faz + S_CSILL), a
            ld a, 1
            jr .be
.uj:        call veletlen           ; 0,7-3,2 mp szünet
            ld a, (mag)
            and 7Fh
            add a, CS_HOSSZ + 35
            ld (hl), a
.el:        xor a
.be:        ld (s_be + S_CSILL), a
            ret
.lang:      rrca
            rrca
            and 15
            ld e, a
            ld d, 0
            push hl
            ld hl, lang_t
            add hl, de
            ld a, (hl)
            pop hl
            add a, b                ; 0: az eredeti kép látszik
            dec a
            ld (hl), a
            cp b
            sbc a, a
            inc a
            ld de, s_be - s_faz
            push hl
            add hl, de
            ld (hl), a
            pop hl
            inc hl
            inc b
            inc b
            ret
.hely:      call veletlen           ; más helyen, mint legutóbb
            ld a, (mag)
            and 15
            ld hl, cs_utolso
            cp (hl)
            jr z, .hely
            ld (hl), a
            ld e, a
            ld d, 0
            ld hl, cs_hely
            add hl, de
            add hl, de
            ld a, (hl)
            inc hl
            ld c, (hl)
            ld hl, s_x + 2 * S_CSILL
            add a, 12
            ld (hl), a
            inc hl
            ld a, d
            adc a, d
            ld (hl), a
            ld a, c
            add a, 11
            ld (s_y + 2 * S_CSILL), a
            ret
lang_t:     db 0, 1, 2, 1, 0, 1, 1, 2, 2, 1, 2, 0, 1, 2, 1, 1
vi_ido:     dw 0
VI_IDO      equ 400 + 128
; 0C1h: a fehér kép be, 0C0h: vissza, különben az ég színe
vi_t:       db 0C1h, 41h, 1, 0C0h, 0, 0, 0C1h, 41h, 41h, 1, 1, 0C0h, 0
vi_vege:
cs_ido:     db 100
cs_utolso:  db 0
cs_fazis:   db 0                    ; (visszafelé számol)
            db K_SZOV, K_SZOV, K_SZOV, K_SZOV + 1, K_SZOV + 1, K_SZOV + 1, K_SZOV + 2, K_SZOV + 2, K_SZOV + 2, K_SZOV + 2
            db K_SZOV + 3, K_SZOV + 3, K_SZOV + 3, K_SZOV + 3, K_SZOV + 3, K_SZOV + 3
            db K_SZOV + 2, K_SZOV + 2, K_SZOV + 2, K_SZOV + 1, K_SZOV + 1, K_SZOV + 1, K_SZOV, K_SZOV, K_SZOV
CS_HOSSZ    equ $ - cs_fazis
; a fényes sarkok: X, Y a képen
cs_hely:    db 128, 34,  251, 63,  65, 90,  73, 104,  109, 104,  133, 104,  164, 104,  65, 125
            db 97, 125,  126, 125,  156, 125,  205, 125,  17, 146,  238, 146,  192, 105,  200, 74
csill_kep:  incbin "build/csillan.zx7"
lang_kep:   incbin "build/lang.zx7"
; a belapozott címkép két villáma fehéren izzik: 60-107. sor, X 4-67 és 190-253
vi_fest:    ld hl, 8000h + 60 * 128
            ld c, 48
.s:         inc hl
            inc hl
            call .f
            ld de, 61
            add hl, de
            call .f
            inc hl
            dec c
            jr nz, .s
            ret
.f:         ld b, 32
.k:         push bc
            ld a, (hl)
            call .szin
            ld c, a
            ld a, (hl)
            rrca
            rrca
            rrca
            rrca
            call .szin
            rlca
            rlca
            rlca
            rlca
            or c
            ld (hl), a
            pop bc
            inc hl
            djnz .k
            ret
.szin:      and 0Fh
            push hl
            ld e, a
            ld d, 0
            ld hl, .t
            add hl, de
            ld a, (hl)
            pop hl
            ret
.t:         db 0, 1, 2, 3, 14, 5, 14, 7, 8, 11, 10, 11, 14, 13, 15, 15
; képpontonként: átlátszó -> fekete
cim_fed:    ld hl, 8000h
            ld bc, 7800h
.k:         ld a, (hl)
            ld d, a
            and 0F0h
            cp 80h
            jr nz, .a
            res 7, d
.a:         ld a, d
            and 0Fh
            cp 8
            jr nz, .b
            res 3, d
.b:         ld (hl), d
            inc hl
            dec bc
            ld a, b
            or c
            jr nz, .k
            ret
            ENDIF
            IF RESZ >= 1 && RESZ <= 5
            dw hz_zene, hullam + 1
            db FO_HP0, FO_HP1, FO_HP2
            jp fo_gorget
            jp fonok
            jp fo_arc
            jp kristalyok
            jp sajat_mozg
            jp kezdet
            dw 0, 0                 ; ov_ossz, ov_lott
            IF RESZ == 1
            jp demo_jatek
            jp demo_ir
            ELSE
            ds 6
            ENDIF
            IF RESZ < 5
            jp nyilas
            ELSE
            jp csapas.sima
            ENDIF
            include "build/palya.inc"
            assert hz_zene <= VEGE_ITT && VEGE_ITT + VEGE_H <= hz_fonok
            include "ertekel.asm"
            IF RESZ < 5
            include "nyilas.asm"
            ENDIF
            include "fonok.asm"
            IF RESZ == 2
            include "cella.asm"
            include "kristaly.asm"
            ENDIF
            IF RESZ >= 3
            include "elo.asm"
            include "szikra.asm"
            IF RESZ >= 4
            include "cella.asm"
            include "pres.asm"
            IF RESZ == 4
            include "kalapacs.asm"
            ELSE
            include "sziv.asm"
            ENDIF
kristalyok  equ presek
kezdet      equ pr_kezd
            ELSE
kristalyok  equ elo
kezdet      equ elo_kezd
            ENDIF
            ELSE
sajat_mozg: scf
            IF RESZ == 1
kristalyok: ret
kezdet      equ demo_kezd
            include "demo.asm"
            ELSE
kezdet:     ret
            ENDIF
            ENDIF
cim_load    equ OVL + 2
cim_neh     equ OVL + 4
cim_kerd    equ OVL + 6
cim_szun    equ OVL + 8
nevek       equ OVL + 22
            ENDIF
            IF RESZ >= 6
cim_load    equ OVL + 2
cim_neh     equ OVL + 4
cim_kerd    equ OVL + 6
cim_szun    equ OVL + 8
nevek       equ OVL + 22
            ENDIF
ovl_end:
EXTRA       equ OVL + CIM_HOSSZ     ; a program fájljában a címképernyő után: a ranglista programja
            IF RESZ == 0
            ds EXTRA - ovl_end
            incbin "build/ranglista.zx7"
            assert $ <= 7800h
            ds CIM_ZX7 - $
            incbin "build/title.zx7"
            assert $ <= CIM_ITT && CIM_ITT + CIM_HOSSZ <= 0C000h
            ENDIF
prog_end:
OVL_MAX     equ 7800h
puffer      equ 7800h
            assert ovl_end <= OVL_MAX
            assert OVL + 2000h <= OVL_MAX
            IF RESZ == 0
            assert ovl_end - OVL <= CIM_HOSSZ
            ELSE
            assert ovl_end - OVL <= 2000h
            ENDIF
PUFFER_E    equ 400h                ; előtte a fájl feje van
PUFFER_H    equ 400h                ; és ennyi jön egyszerre
verem       equ puffer + 512
            assert puffer + PUFFER_E + PUFFER_H <= 8000h && (puffer & 255) == 0
            assert verem < 8000h
fo_kep      equ puffer + 512        ; a főellenség összerakott térképe, 16 x 12
