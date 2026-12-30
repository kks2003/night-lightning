; ---- a ranglista: saját programrész, az OVL helyén fut; a 480000h-n vár a lassú memóriában -------------------
; A = 1: játék után, ha a pont elég, be lehet írni a nevet; 0: a címképről
SC_Y        equ 66
SC_KOZ      equ 18
tabla:      cp 2                    ; 2: induláskor az egér, 3: kilépéskor a mentés
            jp z, eg_indul
            jp nc, eg_ki
            push af
            call mod4
            pop af
            push af
            or a
            call nz, csill_be       ; a címképről jövet már ott vannak
            ld a, 0B0h
            out (2), a
            ld a, 6
            call lap
            ld a, 7
            call lap3
            ld hl, 8000h
            ld de, 8001h
            ld bc, 77FFh
            ld (hl), 88h
            ldir
            ld hl, 104h             ; a fejléc vége is az első pálya fájljában van
            ld de, AN_TAR + 1Eh
            ld a, 2
            call an_masol
            ld a, 4
            call lap
            ld hl, OVL_ITT
            ld de, tabla_v
            ld bc, 200h
            ldir
            ld a, 6
            call lap
            ld hl, tb_fej
            ld de, 8000h
            call dzx7_standard
            ld a, 255
            ld (uj), a
            pop af
            ld (jatek_v), a
            or a
            call nz, helyez
            ld hl, szin_fej
            call szinez
            ld hl, sz_oszlop
            ld de, 8000h + 47 * 128
            call szoveg
            ld hl, 104h             ; a mozgás programja
            ld de, AN_TAR
            ld a, 8
            call an_masol
            ld a, 4
            call lap
            ld hl, OVL_ITT
            ld de, AN_ITT
            ld bc, 800h
            ldir
            ld a, (jatek_v)
            or a
            ld hl, 2 * 40h          ; játék után a sprite-ok is
            ld de, H_SPRITE
            ld a, 40h
            call nz, an_masol
            call cim_lapok
            ld a, (uj)
            inc a
            jr nz, .regi
            ld a, (jatek_v)         ; a sorok egy másik lapra készülnek, onnan repülnek be
            or a
            ld hl, sz_fire
            call nz, uzenet
            call an_masik
            xor a
            call lap
            ld a, 1
            call lap3
            call sc_sorok
            call cim_lapok
            jr .kep
.regi:      call sc_sorok
.kep:       call cim_kepre
            ld hl, 0
            ld (tetlen), hl
            ld a, (jatek_v)
            or a
            jr z, .v                ; a címképről: szól tovább a címzene
            call zene_init
            ld hl, hz_tabla
            call hg_zene
            call it_be
            call billentyuk         ; ami most le van nyomva, az nem számít
            ld a, (uj)
            inc a
            jr z, .v
            call beiras
            ld hl, sz_fire
            call uzenet
            call an_masik
            call cim_lapok
            jr .k
.v:         call an_sorok
.k:         call an_kocka
            call bemenet
            ld a, (uj_gomb)
            and 28h                 ; tűz vagy ESC
            jr nz, .ki
            ld a, (jatek_v)         ; játék után gombra vár
            or a
            jr nz, .k
            ld hl, (tetlen)
            inc hl
            ld (tetlen), hl
            ld a, h
            cp 3                    ; a címképről: 15 mp után magától vissza, de a repülők még kiérnek
            jr c, .k
            ld hl, (an_fut)
            ld de, an_vart
            or a
            sbc hl, de
            jr nz, .k
.ki:        xor a                   ; ha épp villámlott
            out (0), a
            ld a, (jatek_v)
            or a
            jp nz, ujcim
            call kep_el             ; a zene szól tovább
            jp cim_vissza
jatek_v:    db 0
sc_sorok:    xor a
.s:         push af
            call sor_ki
            pop af
            inc a
            cp SC_DB
            jr nz, .s
            ret
; az első pálya fájljából: HL = cél, DE = honnan, A = hossz (256 bájtban)
an_masol:   push af
            ld a, (lassu)
            ld b, a
            ld a, LASSU
            ld (lassu), a
            pop af
            push bc
            call masol
            pop af
            ld (lassu), a
            ret
AN_TAR      equ FO_TAR + 0E0h
AN_ITT      equ OVL + 1800h
csill_be:   ld hl, 0
            call csill_pal
            ld a, 90h
            out (2), a
            jp csillagos
; egy képkocka: vár a kép aljáig, a csillagok pislognak
kocka:      ld a, 1
            ld (kesz), a
.v:         ld a, (kesz)
            or a
            jr nz, .v
            ld hl, ido
            inc (hl)
            ld a, (hl)
            rrca
            rrca
            rrca
            and 0Fh
            ld l, a
            ld h, 0
            jp csill_pal
; HL = négy színsáv
szinez:     push de
            ld de, szin
            ld bc, 4
            ldir
            pop de
            ret
uzenet:     push hl
            ld hl, szin_lila
            call szinez
            pop hl
            ld de, 8000h + 218 * 128
            jp szoveg
; A = hányadik -> IX = a sora a listában
sc_cim:     ld l, a
            ld h, 0
            ld d, h
            ld e, l
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, de
            ld de, sc
            add hl, de
            ret
; A = hányadik -> DE = a sora a képen
sor_de:     add a, a                ; Y = SC_Y + 18 * A
            ld e, a
            add a, a
            add a, a
            add a, a
            add a, e
            add a, SC_Y
            ld d, a
            ld e, 0
            srl d
            rr e
            set 7, d
            ret
; az A. sor kiírása
sor_ki:     ld (melyik), a
            call sc_cim
            ld de, sorv + 4         ; név, pont
            ld bc, 8
            ldir
            ld de, sorv + 14
            ld bc, 7
            ldir
            ld d, h
            ld e, l
            ld hl, sorv + 13        ; a bevezető nullák nem kellenek
.n:         inc hl
            ld a, (hl)
            cp '0'
            jr nz, .n0
            ld (hl), ' '
            jr .n
.n0:        ld a, (de)
            inc de
            add a, '0'
            ld hl, sorv + 24
            ld bc, '  '
            cp '6'
            jr nz, .p
            ld a, 'N'
            ld bc, 'DE'
.p:         ld (hl), a
            dec hl
            ld (hl), c
            inc hl
            inc hl
            ld (hl), b
            ld a, (de)
            add a, a
            add a, a
            ld hl, fokok
            ld e, a
            ld d, 0
            add hl, de
            ld de, sorv + 27
            ld bc, 4
            ldir
            ld a, (melyik)
            add a, '1'
            ld (sorv + 1), a
            sub '1'
            ld c, a
            ld hl, uj
            cp (hl)
            ld hl, szin_uj
            jr z, .sz
            ld hl, szin_sor
            add a, a
            add a, a
            ld e, a
            ld d, 0
            add hl, de
            ld a, c
.sz:        call szinez
            ld a, (melyik)
            call sor_de
            ld hl, sorv
            jp szoveg
; a pont helye a listán: (uj), 255 ha nem fér fel; a többi lejjebb csúszik
helyez:     ld c, 0
.k:         ld a, c
            call sc_cim
            ld de, 8
            add hl, de
            ld de, pont
            ld b, 7
.h:         ld a, (de)
            cp (hl)
            jr c, .kov
            jr nz, .itt
            inc hl
            inc de
            djnz .h
.kov:       inc c
            ld a, c
            cp SC_DB
            jr nz, .k
            ret
.itt:       ld a, c
            ld (uj), a
            push bc
            ld a, SC_DB - 1
            sub c
            jr z, .n
            ld b, a                 ; ennyi sor megy lejjebb, hátulról
            ld hl, 0
            ld de, SC_MERET
.m:         add hl, de
            djnz .m
            ld b, h
            ld c, l
            ld hl, sc + (SC_DB - 1) * SC_MERET - 1
            ld de, sc + SC_DB * SC_MERET - 1
            lddr
.n:         pop bc
            ld a, c
            call sc_cim
            ld b, 8
.u:         ld (hl), ' '
            inc hl
            djnz .u
            ex de, hl
            ld hl, pont
            ld bc, 7
            ldir
            ld a, (palya)
            inc a
            ld (de), a
            inc de
            ld a, (nehezseg)
            ld (de), a
            ret
; a név beírása: betűkkel, vagy botkormánnyal: fel, le a betű, jobbra, balra a helye; RETURN vagy tűz a vége
beiras:     ld hl, sz_nev
            call uzenet
            ld a, (uj)
            call sc_cim
            ex de, hl
            ld hl, utnev
            ld bc, 8
            ldir
.k:         call nev_ki
            call kocka
            call billentyuk
            or a
            jr z, .bot
            cp 13
            jp z, .kesz
            ld c, a
            cp 8
            jr z, .torol
            ld hl, irt              ; az első betű az előző név helyére jön
            ld a, (hl)
            or a
            jr nz, .i
            ld a, c
            cp ' '
            jr z, .k
            ld (hl), 1
            push bc
            call nev_hl
            ld b, 8
.u:         ld (hl), ' '
            inc hl
            djnz .u
            pop bc
            xor a
            ld (kurz), a
.i:         call betu_hl
            ld (hl), c
            ld hl, kurz
            ld a, (hl)
            cp 7
            jr nc, .k
            inc (hl)
            jr .k
.torol:     ld a, 1
            ld (irt), a
            call betu_hl
            ld a, (hl)
            ld (hl), ' '
            cp ' '
            jr nz, .k
            ld hl, kurz
            ld a, (hl)
            or a
            jr z, .k
            dec (hl)
            call betu_hl
            ld (hl), ' '
            jr .k
.bot:       ld a, (0B11h)
            and 0F0h
            ld b, a
            ld d, 0
            or 8
            call bemenet.sor
            ld a, b
            or 9
            call bemenet.sor
            call eger_be
            ld hl, botl
            ld a, (eg_lep)
            or a
            jr z, .bill
            ld d, a
            jr .uj
.bill:      ld hl, botv
            ld a, (hl)
            ld (hl), d
            cp d
            ld hl, botl
            jr nz, .uj
            dec (hl)
            jp nz, .k
            ld (hl), 5              ; tartva ismétel
            ld a, d
            and 14h
            ld d, a
            jr .b
.uj:        ld (hl), 18
.b:         ld a, d
            and 77h
            jp z, .k
            bit 5, d
            jr nz, .kesz
            ld a, 1
            ld (irt), a
            ld hl, kurz
            bit 0, d
            jr z, .b1
            ld a, (hl)
            cp 7
            jp nc, .k
            inc (hl)
            jp .k
.b1:        bit 1, d
            jr z, .b2
            ld a, (hl)
            or a
            jp z, .k
            dec (hl)
            jp .k
.b2:        ld c, d
            push bc
            call betu_hl
            pop bc
            ld a, (hl)
            ex de, hl
            ld hl, jelsor
.ker:       inc hl
            cp (hl)
            jr nz, .ker
            inc hl
            bit 2, c                ; fel: a következő, le: az előző
            jr nz, .tesz
            dec hl
            dec hl
.tesz:      ld a, (hl)
            ld (de), a
            jp .k
.kesz:      call nev_hl             ; üres név: WISP
            ld b, 8
.ur:        ld a, (hl)
            cp ' '
            jr nz, .van
            inc hl
            djnz .ur
            call nev_hl
            ex de, hl
            ld hl, sz_wisp
            ld bc, 4
            ldir
.van:       call nev_hl
            ld de, utnev
            ld bc, 8
            ldir
            xor a
            ld (vege_t), a
            ld a, (uj)
            call sor_ki
; a lista a pendrive-ra; ha nem lehet, a memóriában akkor is megmarad
ment:       ld a, (hangero)         ; amíg ír, a zene áll: ne zúgjon
            push af
            call hg_csend
            call hg_tick
            call pont_ir
            ld a, 6
            call lap
            pop af
            call zene_init
            ld hl, hz_tabla
            call hg_zene
            ei
            ret
nev_hl:     ld a, (uj)
            jp sc_cim
betu_hl:    call nev_hl
            ld a, (kurz)
            ld e, a
            ld d, 0
            add hl, de
            ret
; a név a helyére, a kurzor villog
nev_ki:     call nev_hl
            push hl
            ld hl, szin_uj
            call szinez
            ld a, (uj)
            call sor_de
            ld hl, 16
            add hl, de
            ex de, hl
            pop hl
            ld bc, 8 * 256
.k:         push bc
            push de
            push hl
            ld a, (kurz)
            cp c
            ld a, (hl)
            jr nz, .n
            ld b, a
            ld a, (ido)
            and 10h
            ld a, b
            jr z, .n
            ld a, '_'
.n:         call betu
            pop hl
            pop de
            pop bc
            inc hl
            inc c
            ld a, e
            add a, 4
            ld e, a
            djnz .k
            ret
; -> A = az újonnan lenyomott billentyű jele, 0 ha nincs
billentyuk: ld a, (0B11h)
            and 0F0h
            ld d, a
            ld hl, bill_v
            ld ix, bill_t
            ld bc, 8 * 256          ; C = a jel
.s:         ld a, d
            inc d
            out (3), a
            in a, (58h)
            cpl
            ld e, (hl)
            ld (hl), a
            inc hl
            push hl
            push de
            ld d, a                 ; most igen, az előbb nem
            ld a, e
            cpl
            and d
            ld d, 8
.b:         add a, a
            jr nc, .n
            ld c, (ix)
.n:         inc ix
            dec d
            jr nz, .b
            pop de
            pop hl
            djnz .s
            ld a, c
            ret
bill_t:     db "41I60235", "7OO-U98", 0, "RQ", 0, "Z", 0, "WET", "UPU", 0, "OOI", 0
            db "FA", 0, "H", 0, "SDG", "JEU", 13, "ALK", 8, "VY", 0, "N", 0, "XCB", "M- ", 0, 0, ".,", 0
            assert $ - bill_t == 64
bill_v:     ds 8
kurz:       db 0
irt:        db 0
botv:       db 0
botl:       db 0
uj:         db 0
melyik:     db 0
jelsor:     db "- ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.- "
sz_oszlop:  db "    NAME        SCORE  LV  MODE ", 0
sz_fire:    db "           PRESS FIRE           ", 0
sz_nev:     db "ENTER YOUR NAME, THEN PRESS FIRE", 0
sz_wisp:    db "WISP"
sorv:       ds 32, ' '
            db 0
fokok:      db "EASYNORMHARD"
szin_fej:   db 0FFh, 0EEh, 0CCh, 44h
szin_lila:  db 0FFh, 0DDh, 0DDh, 55h
szin_uj:    db 0FFh, 0AAh, 0AAh, 22h
szin_sor:   db 0FFh, 0EEh, 0EEh, 66h
            DUP SC_DB - 1
            db 0FFh, 0FFh, 77h, 33h
            EDUP
            include "betu.asm"
            include "build/tabla_zene.inc"
