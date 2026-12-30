; ---- a befejezés (NLENDING.LVL): menekülés az aknában, a vihar vége, a felfelé úszó szöveg --------------------
; a fájl részei 256 bájtban, lásd vegso.py: 0-11. kép: n * 80h, 12-13. kép: 700h-tól; csempék 600h, térképek 640h
VS_CSEMPE   equ 600h
VS_TERKEP   equ 640h
AK_IDO      equ 470                 ; a menekülés hossza
vegso_k:    call sprite_be
            call mod4
            ld a, 90h               ; az akna közepén, a kártya képe mögött: futó csíkok
            out (2), a
            call csik_rajz
            ld a, 0B0h
            out (2), a
            ld de, VS_CSEMPE
            ld hl, 1 * 40h
            call masol16
            ld de, VS_TERKEP
            ld hl, 3 * 40h
            call masol16
            ld hl, cim_reg2
            call regs
            ld hl, s_elo            ; a sprite-ok elöl
            ld b, 16
.el:        ld (hl), 1
            inc hl
            djnz .el
            ld a, 80h
            ld (r_scroll), a
            ld a, F_TERKEP
            ld (r_terkep), a
            ld a, F_EJ
            ld (r_font), a
            call zene_init
            ld hl, hz_szokes
            call hg_zene
            call it_be
            call varj
            ld a, 2                 ; karakteres kép
            call modra
            ld a, 190
            ld (haj_y), a
; ---- 1. a menekülés
.k:         ld hl, (ora)
            inc hl
            ld (ora), hl
            ld de, AK_IDO
            or a
            sbc hl, de
            jp nc, vihar
            ld hl, (ora)
            add hl, hl              ; a sebesség 2-ről 9 képpontra nő
            add hl, hl
            ld de, 512
            add hl, de
            ld de, (hely)
            add hl, de
            ld (hely), hl
            ld a, h
            and 7
            or 80h
            ld (r_scroll), a
            ld a, h
            rrca
            rrca
            rrca
            neg
            and 15
            add a, F_TERKEP
            ld (r_terkep), a
            call veletlen           ; remeg
            ld a, (mag)
            ld b, a
            ld a, (ora + 1)
            or a
            ld a, b
            jr nz, .er
            and 1
.er:        and 3
            or 80h
            ld (r_sx), a
            call csikok
            call tuzek
            ld hl, ido
            inc (hl)
            ld a, (hl)
            and 1
            add a, 4
            ld (s_faz + 15), a
            ld a, 1
            ld (s_be + 15), a
            ld a, (ido)
            and 63
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            ld de, szinusz
            add hl, de
            ld a, (hl)
            sra a
            add a, 140
            ld (s_x + 30), a
            ld hl, (ora)
            ld de, -(AK_IDO - 60)
            add hl, de
            jr nc, .yk
            ld a, (haj_y)           ; a végén kilő
            sub 4
            jr nc, .y0
            xor a
.y0:        ld (haj_y), a
.yk:        ld a, (haj_y)
            ld (s_y + 30), a
            call varj
            call bemenet            ; (az M miatt)
            jp .k
; a csíkok: minden oszlop egyforma szakaszokra oszlik, a színük fentről lefelé 1, 2, 3, 1, 2, 3...; a képet nem kell újrarajzolni,
; a paletta lép: egy szín világít, a fölötte lévő a csóvája, a harmadik fekete, így a csík lefelé fut. Ahol hosszabb a szakasz,
; ott ugyanaz a lépés gyorsabb: ettől van mélysége
CS_LEP      equ 12                  ; ennyi képpontnyi út után lép
csik_rajz:  ld ix, cs_hely          ; rögzített elrendezés: minden gépen ugyanaz
.o:         ld a, (ix)
            or a
            ret z
            ld l, a
            ld h, 80h
            ld c, (ix + 1)          ; C = a képpont mindkét bitje
            ld a, (ix + 2)
            ld (cs_h), a
            ld b, (ix + 3)          ; az első szakasz csonka: az oszlopok nem egyszerre lépnek
            ld de, 4
            add ix, de
            ld d, 0F0h              ; a szín: F0h, 0Fh, FFh
.sor:       ld a, c
            and d
            ld (hl), a
            ld a, l
            add a, 64
            ld l, a
            jr nc, .n
            inc h
            ld a, h
            cp 0BCh
            jr nc, .o
.n:         djnz .sor
            ld a, (cs_h)
            ld b, a
            ld a, d
            ld d, 0Fh
            cp 0F0h
            jr z, .sor
            ld d, 0FFh
            cp 0Fh
            jr z, .sor
            ld d, 0F0h
            jr .sor
; bájt a sorban, képpont, a szakasz hossza, az elsőé
cs_hely:
            db 16, 044h, 40, 10,  18, 088h, 20, 2,  20, 011h, 56, 53,  23, 011h, 28, 12
            db 25, 011h, 16, 7,  27, 011h, 48, 6,  29, 088h, 24, 14,  32, 011h, 36, 16
            db 34, 011h, 18, 18,  36, 088h, 52, 4,  38, 011h, 32, 15,  40, 011h, 22, 19
            db 43, 088h, 44, 4,  45, 022h, 26, 2,  47, 022h, 60, 19
            db 0
cs_h:       db 0
cs_ut:      dw 0
cs_f:       db 0
csikok:     ld a, (ido)
            and 7Fh
            cp 3
            ld a, 0
            jr nc, .nf
            ld a, 51h               ; néha felvillan az egész
.nf:        out (60h), a
            ld (cs_t + 1), a        ; a sötét szakasz az ég színe
            ld (cs_t + 4), a
            ld hl, (ora)            ; ugyanaz a sebesség, mint a falaké
            add hl, hl
            add hl, hl
            ld de, (cs_ut)
            add hl, de
            ld de, 512
            add hl, de
            ld a, h
            sub CS_LEP
            jr c, .nl
            ld h, a
            ld a, (cs_f)
            dec a
            jp p, .f
            ld a, 2
.f:         ld (cs_f), a
.nl:        ld (cs_ut), hl
            ld a, (cs_f)
            ld l, a
            ld h, 0
            ld de, cs_t
            add hl, de
            ld bc, 361h
.k:         ld a, (hl)
            inc hl
            out (c), a
            inc c
            djnz .k
            ret
cs_t:       db CS_FENY, CS_SOTET, CS_CSOVA, CS_FENY, CS_SOTET
CS_FENY     equ 55h
CS_CSOVA    equ 01h
CS_SOTET    equ 0
; robbanások: tíz sprite, alulról egyre följebb
tuzek:      ld ix, vs_tuz
            ld iy, s_x
            ld de, s_faz
            ld b, 10
.k:         push bc
            push de
            ld a, (ix)
            or a
            jr nz, .el
            call veletlen
            ld a, (mag)
            and 15
            add a, 6
            ld (ix), a
            ld (ix + 1), a
            ld a, (mag)
            rlca
            rlca
            rlca
            add a, 12
            ld (iy), a
            ld hl, (ora)            ; a tűz teteje
            srl h
            rr l
            srl l
            srl l
            ld a, (mag + 1)
            and 31
            add a, 218
            sub l
            ld (iy + 32), a
            ld a, (ix)
            cp 12
            jr nz, .el
            ld a, EFF_ROBBAN
            push ix
            push iy
            call hg_effekt
            pop iy
            pop ix
.el:        dec (ix)
            ld a, (iy + 32)
            add a, 2
            jr c, .n
            ld (iy + 32), a
.n:         ld a, (ix + 1)          ; három fázis
            srl a
            srl a
            inc a
            ld b, a
            ld a, (ix)
            ld c, K_ROB + 3
.f:         dec c
            sub b
            jr nc, .f
            ld a, c
            cp K_ROB
            jr nc, .f2
            ld a, K_ROB
.f2:        pop de
            ld (de), a
            ld hl, 32               ; s_be
            add hl, de
            ld (hl), 1
            inc de
            inc ix
            inc ix
            inc iy
            inc iy
            pop bc
            dec b
            jp nz, .k
            ret
; A = a kártya képének módja
modra:      ld b, a
            ld a, 0A0h
            jp ki_reg
; ---- 2. a Hollow Moon: távolodik, vihar, egy utolsó nagy villám, csend, fények
vihar:      xor a
            call modra
            ld a, 55h
            call egyszin
            ld hl, s_be
            ld b, 16
.sb:        ld (hl), 0
            inc hl
            djnz .sb
            ld hl, hz_csend
            call hg_zene
            ld a, EFF_DORGES
            call hg_effekt
            ld a, 90h               ; az akna csíkjai helyett csillagok
            out (2), a
            ld hl, 8000h
            ld de, 8001h
            ld bc, 3FFFh
            ld (hl), l
            ldir
            call csillagos
            xor a
            ld (r_sx), a
            ld (r_scroll), a
            ld hl, cs_tav           ; a képek sora: kép, képkocka; a 80h bit: villanás
            call kepsor
            ld b, 100               ; csend
            call pihen
            call ut_be
            ld hl, sz_vihar
            call felirat
            ld b, 150
            call pihen
            ld hl, hz_vege_z        ; a zene, és sorban a fények
            call hg_zene
            ld hl, sz_ures
            call felirat
            ld ix, vs_fenyek
            ld b, FENYEK
.f:         push bc
            ld b, 9
            call pihen
            ld l, (ix)
            ld h, (ix + 1)
            ld a, (ix + 2)
            ld (hl), a
            ld bc, 128              ; két képsor
            add hl, bc
            ld (hl), a
            ld bc, 3
            add ix, bc
            pop bc
            djnz .f
            ld hl, sz_feny
            call felirat
            ld b, 250
            call pihen
            ld b, 60
            call pihen
; a hold elúszik a jobb felső sarokba, közben összemegy: UT_KEPEK kép, a két képlapon felváltva; ahol megáll, ott a sprite-ok veszik át
            ld ix, vs_utkep
            ld de, UT_ITT
.u:         ld l, (ix)              ; a sávja: honnan, mennyi (két sorban mérve)
            ld h, 0
            ld a, (melyikep)
            xor 3
            ld (melyikep), a
            jr z, .ub
            ld h, 1
            set 7, l                ; a 6. lap: 180h
.ub:        ld a, (ix + 1)
            push de
            push ix
            call masol.m
            call kep.lap
            ld b, 3
            call pihen
            pop ix
            pop de
            ld l, (ix + 1)
            ld h, 0
            add hl, de
            ex de, hl
            inc ix
            inc ix
            ld a, (ix + 1)
            or a
            jr nz, .u
            jp gorgo
; a kicsinyedő hold képei: a fájl üres helyeiről a gyors RAM 4. lapjára, kibontva az 5.-re, onnan sorban a lassú memóriába
UT_ITT      equ 4B00h               ; 4B0000h: a zenék és a címkép villáma után
            assert UT_HOSSZ <= 500h
ut_be:      ld ix, vs_utdarab
.k:         ld e, (ix)
            ld d, (ix + 1)          ; hol van a fájlban, milyen hosszú, kibontva mennyi
            ld a, (ix + 2)
            or a
            ret z
            ld hl, 104h
            call masol
            ld hl, .be
            ld a, FV_ZX7
            call .fv
            ld a, (ix + 3)
            ld (.ki + 7), a
            ld hl, .ki
            ld a, 0Eh
            call .fv
            ld hl, (.ki + 1)
            ld e, (ix + 3)
            ld d, 0
            add hl, de
            ld (.ki + 1), hl
            ld de, 4
            add ix, de
            jr .k
.fv:        push af
            ld a, 4
            call lap
            ld de, FV_PAR
            ld bc, 9
            ldir
            di
            pop af
            call fv
            ld a, 3
            jp lap                  ; (ez engedélyezi újra)
.be:        db 0, 40h, 1, 0, 4, 1, 0, 0, 0
.ki:        db 0, low UT_ITT, high UT_ITT, 0, 40h, 1, 0, 0, 0
cs_tav:     db 0 | 80h, 5, 1, 5, 2, 5, 3, 5, 4, 5
            db 5, 9, 6, 9, 7, 9, 6, 9, 5, 9, 6, 9, 7, 9, 6, 9, 5, 9, 6, 9, 7, 9, 6, 9, 5, 9, 6, 9, 7, 9
            db 8 | 80h, 5, 7, 4, 9 | 80h, 6, 7, 12, 9 | 80h, 4, 8 | 80h, 12, 10, 36, 11, 36, 12, 36, 13, 2, 0FFh
sz_vihar:   db "       THE STORM IS OVER.       ", 0
sz_ures:    db "                                ", 0
sz_feny:    db " THE MOON IS NO LONGER SILENT.  ", 0
; HL = képek sora
kepsor:     ld a, (hl)
            cp 0FFh
            ret z
            inc hl
            ld b, (hl)
            inc hl
            push hl
            push bc
            push af
            and 7Fh
            call kep
            pop af
            pop bc
            rlca
            jr nc, .n
            push bc
            ld a, 1
            ld (villan), a
            ld a, EFF_DORGES
            call hg_effekt
            pop bc
.n:         call pihen
            pop hl
            jr kepsor
; B képkocka, közben megy a Wisp és pislognak a csillagok
pihen:      push bc
            push ix
            ld hl, ido
            inc (hl)
            ld a, (hl)
            rrca
            jr nc, .w
            ld hl, (vs_hol)         ; a Wisp útja
            ld a, (hl)
            or a
            jr nz, .wm
            ld (s_be + 15), a
            jr .w
.wm:        ld (s_x + 30), a
            inc hl
            ld a, (hl)
            ld (s_y + 30), a
            inc hl
            ld a, (hl)
            ld (s_faz + 15), a
            inc hl
            ld (vs_hol), hl
            ld a, 1
            ld (s_be + 15), a
.w:         call varj
            call bemenet            ; (az M miatt)
            ld hl, villan
            ld a, (hl)
            or a
            jr z, .cs
            inc (hl)
            cp 4
            jr c, .fh
            ld (hl), 0
            jr .cs
.fh:        ld a, 55h
            call egyszin
            jr .v
.cs:        ld a, (ido)
            rrca
            rrca
            rrca
            and 0Fh
            ld l, a
            ld h, 0
            call csill_pal
.v:         pop ix
            pop bc
            djnz pihen
            ret
; az A. kép a nem látszó helyre, aztán az látszik
kep:        cp 12
            jr c, .a
            add a, 2
.a:         ld d, a                 ; * 80h
            ld e, 0
            srl d
            rr e
            ld a, (melyikep)
            xor 3                   ; 0: a 0-1., 3: a 6-7. lap
            ld (melyikep), a
            ld hl, 0
            jr z, .b
            ld hl, 6 * 40h
.b:         ld a, 78h
            call masol
.lap:       call varj
            ld a, (melyikep)
            ld b, a
            ld a, 0A4h
            call ki_reg
            ld a, 3
            jp modra
; HL = szöveg a látszó kép aljára
felirat:    ld a, (melyikep)
            add a, a                ; a 0. vagy a 6. lap
            push af
            call lap
            pop af
            inc a
            call lap3
            ld de, 8000h + 222 * 128
            jp szoveg
; ---- 3. a szöveg: 8 x 16-os betűk csempékből, felfelé, két képkockánként egy képpont
gorgo:      ld de, VS_CSEMPE        ; a kis hold képe közben a 6-7. lapon áll
            ld hl, 1 * 40h
            call masol16
            ld a, 3
            call lap
            ld hl, TERKEP
            ld de, TERKEP + 1
            ld bc, 7FFh
            ld (hl), 0
            ldir
            call varj
            xor a
            ld (s_be + 15), a
            ld a, F_FENY            ; a készlet a csempék lapjának második fele
            ld (r_font), a
            ld a, F_TERKEP
            ld (r_terkep), a
            ld a, 87h
            ld (r_scroll), a
            ld hl, hold_s           ; a távoli hold, a betűk mögött
            ld de, s_x + 8
            ld bc, 8
            ldir
            ld de, s_y + 8
            ld c, 8
            ldir
            ld de, s_faz + 4
            ld c, 4
            ldir
            ld de, s_elo + 4
            ld c, 4
            ldir
            ld de, s_be + 4
            ld c, 4
            ldir
            ld hl, pont             ; a pontszám, a bevezető nullák nélkül
            ld de, vs_pont
            ld bc, 7
            ldir
            ld hl, vs_pont
.n:         ld a, (hl)
            cp '0'
            jr nz, .nv
            ld (hl), ' '
            inc hl
            jr .n
.nv:        ld a, (nehezseg)        ; a szövegek sora fokozatonként
            add a, a
            ld e, a
            ld d, 0
            ld hl, vs_sorok
            add hl, de
            ld e, (hl)
            inc hl
            ld d, (hl)
            ex de, hl
            ld (vs_lista), hl
            call vs_kov
            call varj
            ld a, 2
            call modra
.k:         call pisla
            call hajo_v
            ld a, (ido)
            rrca
            jr c, .kk
            ld hl, r_scroll
            dec (hl)
            bit 7, (hl)
            jr nz, .kk
            ld (hl), 87h
            call ujsor
            jr c, .vege
.kk:        call varj
            jr .k
.vege:      ld a, 80h               ; megáll; villogó PRESS FIRE, tűzre a ranglista jön
            ld (r_scroll), a
            ld hl, s_x
            ld de, s_y
            ld bc, 4 * 256 + 104
            ld a, K_SZOV + 4
            ld ix, s_faz
.pf:        ld (hl), c
            inc hl
            inc hl
            ex de, hl
            ld (hl), 222
            inc hl
            inc hl
            ex de, hl
            ld (ix), a
            ld (ix + 16), 1
            inc ix
            inc a
            push af
            ld a, c
            add a, 24
            ld c, a
            pop af
            djnz .pf
.v:         ld a, (ido)
            rlca
            rlca
            rlca
            and 1
            ld b, a
            ld a, (vh_megy)         ; csak ha a Wisp már elment
            or a
            ld a, b
            jr z, .pe
            xor a
.pe:        ld hl, s_be
            ld b, 4
.pb:        ld (hl), a
            inc hl
            djnz .pb
            call varj
            call pisla
            call hajo_v
            ld a, (uj_gomb)
            and 20h
            jr z, .v
            jp csapas
pisla:      ld hl, ido
            inc (hl)
            ld a, (hl)
            rrca
            rrca
            rrca
            and 0Fh
            ld l, a
            ld h, 0
            call csill_pal
            call bemenet
            ld a, (uj_gomb)
            bit 3, a                ; ESC: tovább a ranglistára
            jp nz, csapas
            ret
; a Wisp a THE END előtt (hajout.py): vh_t visszafelé számol: 64-ig a szöveggel együtt emelkedik, 0-ig leng, -64-ig
; középre áll, aztán gyorsulva kirepül
hajo_v:     ld a, (vh_megy)
            or a
            ret z                   ; még nem jött, vagy már elment
            ld hl, (vh_t)
            dec hl
            ld (vh_t), hl
            bit 7, h
            jr nz, .kozep
            push hl
            ld de, -64
            add hl, de
            jr c, .em
            ld hl, 0
.em:        srl h                   ; két képkockánként egy képpont
            rr l
            ld de, VH_Y
            add hl, de
            ld a, h                 ; a kép alatt még nem látszik
            or a
            ld a, l
            jr z, .y
            xor a
.y:         ld (vh_y + 1), a
            pop hl
            ld a, l
            and 63
            bit 6, l
            ld c, -1                ; balra
            jr z, .b
            xor 63
            ld c, 1
.b:         call .tab
            jr .ki
.kozep:     ld a, l
            neg
            dec a                   ; 0-tól
            cp 64
            jr nc, .fel
            ld c, 1
            call .tab
            add a, VH_KI            ; 0..2 * VH_KI, előjel nélkül
            srl a
            sub VH_KI
            jr .ki
.fel:       ld hl, (vh_v)           ; egyre gyorsabban
            ld de, 40
            add hl, de
            ld (vh_v), hl
            ex de, hl
            ld hl, (vh_y)
            or a
            sbc hl, de
            ld (vh_y), hl
            ld bc, 0
            ld a, 0
            jr nc, .ki
            ld (vh_megy), a
            ld (s_be + 15), a
            ret
.ki:        add a, 140              ; a kép közepe
            ld (s_x + 30), a
            ld a, b                 ; a dőlés: B = mértéke, C = iránya
            dec c
            jr z, .j
            neg
.j:         add a, 2
            add a, a
            ld c, a
            ld a, (ido)             ; a láng
            rrca
            and 1
            add a, c
            ld (s_faz + 15), a
            ld a, (vh_y + 1)
            ld (s_y + 30), a
            or a
            jr z, .be
            ld a, 1
.be:        ld (s_be + 15), a
            ret
; A = 0-63 -> A = eltérés középtől, B = dőlés: a széleken 0, középen 2
.tab:       ld e, a
            ld d, 0
            ld hl, vh_x
            add hl, de
            cp 32
            jr c, .f
            xor 63
.f:         ld b, d
            cp 10
            jr c, .v
            inc b
            cp 23
            jr c, .v
            inc b
.v:         ld a, (hl)
            ret
vh_megy:    db 0
vh_t:       dw VH_IDO + 64
vh_y:       dw 0
vh_v:       dw 0
vs_kov:     ld hl, (vs_lista)
            ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            ld (vs_lista), hl
            ld (vs_mut), de
            ret
; a másik térkép: egy sorral feljebb, alul a szöveg következő fél sora. -> CY: elfogyott a szöveg
ujsor:      ld a, (vs_fel)
            xor 1
            ld (vs_fel), a
            jr z, .also
.uj:        ld hl, (vs_mut)
            ld a, (hl)
            inc a
            jr nz, .van
            call vs_kov
            ld a, d
            or e
            jr nz, .uj
            scf
            ret
.van:       dec a
            ld de, vh_sor
            or a
            sbc hl, de
            add hl, de
            jr nz, .nh
            ld hl, vh_megy
            inc (hl)
            ld hl, vh_sor
.nh:        push hl
            ld hl, vs_puf
            ld b, 32
.t:         ld (hl), 0
            inc hl
            djnz .t
            pop hl
            ld c, a                 ; a 7. bit: arany
            and 7Fh
            ld e, a
            ld d, 0
            push hl
            ld hl, vs_puf
            add hl, de
            ex de, hl
            pop hl
            inc hl
.b:         ld a, (hl)
            inc hl
            or a
            jr z, .bv
            sub 32
            jr z, .sz
            add a, a
            bit 7, c
            jr z, .sz
            or 80h
.sz:        ld (de), a
            inc de
            jr .b
.bv:        ld (vs_mut), hl
            jr .masol
.also:      ld hl, vs_puf
            ld b, 32
.i:         inc (hl)
            inc hl
            djnz .i
.masol:     ld a, (r_terkep)
            xor 1
            ld c, a
            rrca                    ; a páros a 8000h-n, a páratlan a 8400h-n
            ld hl, TERKEP + 32
            ld de, TERKEP + 400h
            jr c, .m
            ld hl, TERKEP + 400h + 32
            ld de, TERKEP
.m:         push bc
            ld bc, 29 * 32
            ldir
            ld hl, vs_puf
            ld bc, 32
            ldir
            pop bc
            ld a, c
            ld (r_terkep), a
            or a
            ret
vs_sorok:   dw .konnyu, .kozepes, .nehez
.konnyu:    dw vs_konnyu, vs_stab, 0
.kozepes:   dw vs_tort, vs_stab, 0
.nehez:     dw vs_tort, vs_nehez, vs_stab, 0
hold_s:     dw 212, 236, 212, 236, 44, 44, 65, 65
            db 13, 14, 15, 16, 0, 0, 0, 0, 1, 1, 1, 1
ora:        dw 0
hely:       dw 0
vs_tuz:     ds 20
villan:     db 0
melyikep:   db 3
vs_hol:     dw vs_ut
vs_lista:   dw 0
vs_mut:     dw 0
vs_fel:     db 0
vs_puf:     ds 32
            include "betu.asm"
            include "build/vegso.inc"
            include "build/vegso_zene.inc"
