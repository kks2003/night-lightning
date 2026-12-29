; ---- a ranglista programjában (annak a betűivel): induláskor USE MOUSE?, minden betöltése, a pendrive és az egér cseréje;
;      kilépéskor a nem mentett ranglistához vissza a pendrive
; HL = szöveg, DE = hová: a kártya képére; induláskor fekete, különben átlátszó háttérrel
eg_szoveg:  ld bc, szin_lila
eg_szines:  push hl                 ; BC = a színei
            push de
            ld h, b
            ld l, c
            call szinez
            call cim_lapok
            pop de
            pop hl
            call szoveg
            ld a, (irq_be)
            or a
            ret nz
; a feliratok helye: 198-239. sor
eg_hatter:  ld hl, 8000h + 198 * 128
            ld bc, 42 * 128
.k:         ld a, (hl)              ; képpontonként: átlátszó -> fekete
            and 0F0h
            cp 80h
            jr nz, .a
            xor a
.a:         ld d, a
            ld a, (hl)
            and 0Fh
            cp 8
            jr nz, .b
            xor a
.b:         or d
            ld (hl), a
            inc hl
            dec bc
            ld a, b
            or c
            jr nz, .k
            ret
eg_torol:   call cim_lapok
            ld hl, 8000h + 198 * 128
            ld de, 8001h + 198 * 128
            ld bc, 42 * 128 - 1
            ld (hl), 88h
            ldir
            ld a, (irq_be)
            or a
            ret nz
            jr eg_hatter
; HL = két szöveg egymás után, középen
eg_ketto:   push hl
            call eg_torol
            pop hl
            ld de, 8000h + 202 * 128
            call .egy
            ld de, 8000h + 220 * 128
.egy:       push hl
            call eg_szoveg
            pop hl
            xor a
.v:         cp (hl)
            inc hl
            jr nz, .v
            ret
; egy képkocka, induláskor is -> A = az új gombok
eg_var:     ld a, (irq_be)
            or a
            jr z, .m
            call varj
            jr .b
.m:         ld bc, 2400
.v:         dec bc
            ld a, b
            or c
            jr nz, .v
.b:         call bemenet
            ld a, (uj_gomb)
            ret
; induláskor; IGEN után minden bent van: (megvan) nem 0
eg_indul:   call eg_torol
            call eg_var             ; ami most le van nyomva, az nem számít
            ld hl, sz_eg_kerd
            ld de, 8000h + 202 * 128 + 44
            ld bc, szin_sor
            call eg_szines
            xor a
.v:         ld (eg_igen), a         ; csak a válasz változik, törlés nélkül: a szóközei takarják a másikat
            ld hl, sz_eg_nem
            ld de, 8000h + 220 * 128 + 48
            ld bc, szin_sor + 12
            or a
            jr z, .n
            ld hl, sz_eg_igen
            ld de, 8000h + 220 * 128 + 46
            ld bc, szin_sor
.n:         call eg_szines
.k:         call eg_var
            ld c, a
            bit 3, c
            ret nz
            bit 5, c
            jr nz, .dont
            and 17h
            jr z, .k
            ld a, (eg_igen)
            xor 1
            jr .v
.dont:      ld a, (eg_igen)
            or a
            ret z
            call eg_torol
            ld hl, sz_eg_tolt
            ld de, 8000h + 206 * 128
            call eg_szoveg
            ld hl, eg_fajlok
.f:         ld de, fajlnev + 3
            ld bc, 6
            ldir
            ld a, (hl)
            inc hl
            ld (lassu), a
            push hl
            ld hl, fajlnev + 1
            ld de, sz_hiba + 12
            ld c, 8
            ldir
            call tolt
            jp nz, tolt_hiba
            di
            ld a, 0B0h
            out (2), a
            call cim_lapok
            ld hl, (eg_csik)        ; a sáv egy darabja
            ld de, 128 - 11
            ld c, 6
.cs:        ld b, 11
.cs1:       ld (hl), 0DDh
            inc hl
            djnz .cs1
            add hl, de
            dec c
            jr nz, .cs
            ld hl, eg_csik
            ld a, (hl)
            add a, 12
            ld (hl), a
            pop hl
            ld a, (hl)
            or a
            jr nz, .f
            ld hl, eg_fajlok        ; ahogy a játék hagyná: az első pálya
            ld de, fajlnev + 3
            ld bc, 6
            ldir
            ld a, LASSU
            ld (lassu), a
            ld a, 7Fh
            ld (megvan), a
            ld hl, sz_eg_csere
            ld d, 1
; HL = szövegek; megvárja, hogy D (1: egér, 2: pendrive) legyen az USB-n -> Z: ott van, NZ: ESC
kerj:       push de
            call eg_ketto
            pop de
.v:         push de
            call eg_var
            pop de
            and 8
            ret nz
            ld a, 0D0h
            call kreg
            cp d
            jr nz, .v
            ret
; kilépés
eg_ki:      ld a, 0C5h              ; ha nem az USB a meghajtó, az egér nem volt útban
            call kreg
            or a
            jp nz, kilep
            ld hl, sz_eg_vissza
            ld d, 2
            call kerj
            jp nz, kilep
            ld hl, sz_eg_ment
            call eg_ketto
            ld b, 50                ; amíg a kártya felismeri
.v:         push bc
            call varj
            pop bc
            djnz .v
            call hg_csend
            call hg_tick
            ld b, 3
.p:         push bc
            call pont_ir
            ei
            pop bc
            jr z, .jo
            push bc
            ld b, 50
.w:         push bc
            call varj
            pop bc
            djnz .w
            pop bc
            djnz .p
            ld hl, sz_eg_hiba       ; még egyszer, vagy ESC
            call eg_ketto
.h:         call eg_var
            bit 3, a
            jp nz, kilep
            and 20h
            jr z, .h
            jr eg_ki
.jo:        ld a, 1
            ld (mentett), a
            jp kilep
eg_igen:    db 0
eg_csik:    dw 8000h + 226 * 128 + 22
eg_fajlok:  db "LEVEL1", LASSU, "LEVEL2", LASSU - 8, "LEVEL3", LASSU - 16, "LEVEL4", LASSU - 24, "LEVEL5", LASSU - 32
            db "ENDING", LASSU - 40, "MUSICS", L_ZENEK, 0
sz_eg_kerd: db "USE MOUSE?", 0
sz_eg_nem:  db " < NO > ", 0
sz_eg_igen: db " < YES > ", 0
sz_eg_tolt: db "        LOADING ALL FILES", 0
sz_eg_csere: db " REMOVE PENDRIVE, INSERT MOUSE", 0
            db "       ESC: WITHOUT MOUSE", 0
sz_eg_vissza: db " INSERT PENDRIVE TO SAVE SCORES", 0
            db "    ESC: EXIT WITHOUT SAVING", 0
sz_eg_ment: db "            SAVING...", 0
            db 0
sz_eg_hiba: db "       CANNOT SAVE SCORES", 0
            db "   FIRE: TRY AGAIN   ESC: EXIT", 0
; a ranglista a pendrive-ra -> Z: sikerült; különben kilépéskor kéri vissza a pendrive-ot
pont_ir:    call kartya_be
            ld a, 1
            ld (mentetlen), a
            ld a, 0D0h              ; egérrel az USB-n nincs hová
            call kreg
            dec a
            jr nz, .van
            ld a, 0C5h
            call kreg
            or a
            jr nz, .van
            inc a
            ret
.van:       ld hl, pontfajl
            ld a, 0Ah               ; írásra, a régi törlésével
            call fajl_nyit
            ret nz
            ld hl, sc_fej
            ld de, FV_PAR + FV_FEJ
            ld bc, 16 + SC_DB * SC_MERET
            ldir
            ld hl, 16 + SC_DB * SC_MERET
            ld de, FV_FEJ
            ld a, 1
            ld (olvas.f + 1), a
            ld a, FV_IR
            call olvas.k
            push af
            ld a, FV_ZAR
            call fv
            pop af
            ret nz
            xor a
            ld (mentetlen), a
            ret
