; ============================================================================
; fonok.asm - a főellenség: 16 x 12 csempés gép, a táj helyén mozog. A pályák cserélhető részében van:
; 1: a WARDEN, két ágyúval; 2: az OREBREAKER, forgó fúróval, ami lecsap, és kristálypáncéllal, ami néha visszaveri a lövést
; A pálya végén üres sorok görögnek be, közben a 0-1. lapra jön a második sprite-készlet és a gép két csempekészlete.
; A helye a két térképből (cella) és a kártya finom eltolásából (0-7) áll össze.
; ============================================================================
BEM_VEGE    equ 172                 ; (a mondat vége után)

            IF RESZ != 4
; képkockánként, a táj görgetése helyett (fo >= 2)
fo_gorget:  ld a, 80h
            ld (r_scroll), a
            ld a, (fo)
            cp 3
            ret c
            cp 6
            ret nc
            ld a, (fo_x)
            ld c, a
            rrca
            rrca
            rrca
            and 1Fh
            ld e, a                 ; E = oszlop
            ld a, c
            and 7
            ld (r_sx), a            ; ennyi képponttal jobbra (a leírás balra-t mond, de a kártya programja jobbra tol)
            ld a, (fo_y)
            ld c, a
            and 7
            or 80h
            ld (r_scroll), a
            ld a, c
            rrca
            rrca
            rrca
            and 1Fh
            ld d, a                 ; D = sor + 12
            ld hl, (fo_most)
            or a
            sbc hl, de
            ld hl, fo_uj
            jr nz, .rajz
            ld a, (hl)
            or a
            ret z
.rajz:      ld (hl), 0
            ld (fo_most), de
            push de
            call .regi              ; a rejtett térképről le a régi, rá az új
            ld e, (hl)
            inc hl
            ld d, (hl)
            pop bc
            ld (hl), b
            dec hl
            ld (hl), c
            push de
            ld d, b
            ld e, c
            ld hl, fo_kep
            push bc
            call fo_ir
            pop bc
            pop de
            ld a, d
            inc a
            call nz, fo_torol
; a rejtett térkép lesz a látszó
.valt:      ld a, (cel_lap)
            rrca
            rrca
            add a, F_TERKEP
            ld (r_terkep), a
            ld a, (cel_lap)
            xor 4
            ld (cel_lap), a
            ret
.regi:      ld a, (cel_lap)         ; 0 vagy 4 -> HL = a rejtett térkép régi helye
            rrca
            ld hl, fo_regi
            add a, l
            ld l, a
            ret nc
            inc h
            ret
; DE = a régi hely, BC = az új (sor + 12, oszlop): ami a régiből kilóg, azt törli
fo_torol:   ld (fo_ujhely), bc
            ld b, 12
.s:         push bc
            push de
            ld a, d
            sub 12
            jr c, .n
            cp 30
            jr nc, .n
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, (cel_lap)
            add a, high TERKEP
            add a, h
            ld h, a
            ld a, (fo_ujhely + 1)   ; az új kép soraiban csak a szélét
            ld c, a
            ld a, d
            sub c
            cp 12
            ld b, 16
            ld a, e
            jr nc, .t
            ld a, (fo_ujhely)
            sub e                   ; ennyivel ment jobbra
            jr z, .n
            jr c, .bal
            cp 16
            jr nc, .egesz
            ld b, a
            ld a, e
            jr .t
.bal:       neg
            cp 16
            jr nc, .egesz
            ld b, a
            ld a, (fo_ujhely)
            add a, 16
            jr .t
.egesz:     ld a, e
.t:         or l
            ld l, a
            xor a
.b:         ld (hl), a
            inc l
            djnz .b
.n:         pop de
            pop bc
            inc d
            djnz .s
            ret
; D = sor + 12, E = oszlop, HL = 16 x 12 bájt -> a rejtett térképre
fo_ir:      ld b, 12
.s:         ld a, d
            sub 12
            jr c, .n
            cp 30
            jr nc, .n
            push de
            push bc
            push hl
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, l
            or e
            ld e, a
            ld a, (cel_lap)
            add a, high TERKEP
            add a, h
            ld d, a
            pop hl
            push hl
            DUP 16
            ldi
            EDUP
            pop hl
            pop bc
            pop de
.n:         ld a, 16
            add a, l
            ld l, a
            jr nc, .nn
            inc h
.nn:        inc d
            djnz .s
            ret

; a gép összerakása a mostani állapotából
fo_ossze:   ld hl, fo_alap
            ld de, fo_kep
            ld bc, 192
            ldir
; csak a mag cseréje
.magr:      ld a, 1
            ld (fo_uj), a
            ld a, (fo_m)
            add a, a
            add a, a
            IF FO_MAGS == 3
            ld c, a                 ; 4 x 3
            add a, a
            add a, c
            ELSE
            add a, a
            add a, a
            ENDIF
            ld c, a
            ld b, 0
            ld hl, fo_mag
            add hl, bc
            ld de, fo_kep + FO_MAGH
            ld bc, FO_MAGS * 256 + 4
            jr .folt
; A = 0, 1: a kilőtt ágyú helye
.karr:      ld bc, 7 * 256 + 5
            ld hl, fo_kar
            ld de, fo_kep + FO_KARH
            or a
            jr z, .folt
            ld hl, fo_kar + 35
            ld de, fo_kep + FO_KARH + 11
            jr .folt
            IF RESZ == 2
.furok:     ld a, (fo_furo)         ; * 36
            add a, a
            add a, a
            ld c, a
            add a, a
            add a, a
            add a, a
            add a, c
            ld c, a
            ld b, 0
            ld hl, fo_furok
            add hl, bc
            ld de, fo_kep + 6 * 16 + 5
            ld bc, 6 * 256 + 6
            ENDIF
.folt:      push bc
            push de
            ld b, 0
            ldir
            pop de
            ld a, 16
            add a, e
            ld e, a
            jr nc, .f
            inc d
.f:         pop bc
            djnz .folt
            ret

            ENDIF

; képkockánként, a lövések és a gépek mozgása után
fonok:      ld a, (fo)
            or a
            ret z
            IF RESZ >= 3
            cp 3
            call nc, szikra
            ld a, (fo)
            ENDIF
            dec a
            jr z, .figy
            dec a
            jp z, .tolt
            dec a
            jp z, .jon
            dec a
            jp z, fo_harc
            dec a
            jp z, fo_robban
            jp ertekel

; 1: kifut a táj; 8 képkocka alatt megjön a második sprite-készlet, aztán WARNING
.figy:      ld hl, (ov_ossz)        ; a kísérők már nem számítanak az értékelésbe
            ld (er_ossz), hl
            ld hl, (ov_lott)
            ld (er_lott), hl
            ld a, (allapot)
            cp 2
            jp nc, .sor
            call bem_potol
            call .menet
            ld a, (bem_db)          ; elsőnek a bemondás mintája
            cp 16
            jr nc, .kesz
            call bem_tolt
            jr .sor
.kesz:      ld a, (fo_t)
            cp 8
            jr nc, .szir
            call .darab
            ld a, (fo_t)
            cp 8
            jr nz, .sor
            di
            xor a
            ld (r_spr), a
            ld hl, .lap0
            call regs
            ei
            ld a, 8
.szir:      inc a                   ; 8-tól körbe
            ld (fo_t), a
            cp 0C8h
            jr c, .fr
            sub 40h
            ld (fo_t), a
.fr:        and 10h
            ld de, s_be
            ld hl, s_x
            ld bc, 4 * 256 + 72
            rrca
            rrca
            rrca
            rrca
.w:         ld (de), a
            push af
            push hl
            ld (hl), c
            ld a, 24
            add a, c
            ld c, a
            push bc
            ld bc, 32
            add hl, bc
            ld (hl), 110
            ld hl, -16
            add hl, de
            ld (hl), 1              ; előtérben
            pop bc
            ld hl, -32
            add hl, de
            ld a, K_WARN + 4
            sub b
            ld (hl), a
            pop hl
            inc hl
            inc hl
            pop af
            inc de
            djnz .w
.sor:       ld a, (ures)
            cp 32
            ret c
            ld a, (allapot)         ; (lelőtt hajóval nem áll meg az idő, csak a GAME OVER alatt)
            cp 2
            jr nc, .mehet
            ld a, (fo_ut)
            cp BEM_VEGE
            ret c
.mehet:
            xor a                   ; mindkét térkép üres
            ld hl, s_be
            ld b, 4
.k:         ld (hl), a
            inc hl
            djnz .k
            ld a, 8
            ld (fo_t), a
            ld a, 2
            ld (fo), a
            ret
.lap0:      db 9Eh, 0, 0FFh

; a riadó menete, a sziréna ütemére
.menet:     ld a, (ido)
            rrca
            ret c
            ld hl, fo_ut
            inc (hl)
            ld a, (hl)
            cp 20
            jr z, .halk
            cp BEM_VEGE
            jr z, .vege
            ld c, 0
            cp 26                   ; ATTENTION!
            jr z, .mond
            cp 75                   ; ATTENTION!
            jr z, .mond
            ld c, 2
            cp 120                  ; YOU MUST ALL CLEAR THIS AREA!
            ret nz
.mond:      ld a, c
            call bem_kerj
.halk:      ld a, HALK
            ld (cel_hang), a
            ret
.vege:      ld hl, hz_fonok         ; innen a végéig a főellenség zenéje
            jp hg_zene

; 2: a két csempekészlet az 1. lapra
.tolt:      call .darab
            ld a, (fo_t)
            IF RESZ == 3            ; a víz alatti kép a 2. lapra, a pálya sprite-jainak helyére
            cp 16
            jr nz, .n16
            ld hl, FO_TAR + 0E0h - 80h
            ld (.dj + 1), hl
.n16:       cp 20
            ELSE
            cp 16
            ENDIF
            ret nz
            ld a, 3
            ld (fo), a
            jp fo_ossze
; a következő 2 KB a 0-1. lapra
.darab:     ld hl, fo_t
            ld a, (hl)
            inc (hl)
            add a, a
            add a, a
            add a, a
            ld l, a
            ld h, 0
            ld (foly_par + 1), hl
.dj:        ld de, FO_TAR
            add hl, de
            ld a, (lassu)
            add a, h
            ld h, a
            ld (foly_par + 4), hl
            jp foly_kuld

; 3: leereszkedik
.jon:       IF RESZ == 4
            jp ka_jon
            ELSE
            IF RESZ == 2
            call fo_forog
            ENDIF
            ld hl, fo_y
            inc (hl)
            ld a, (hl)
            cp 96 + 12
            jr c, .be
            ld a, 4
            ld (fo), a
            ld a, 0FEh
            ld c, 34
            call hull_egy
            ld a, 0FCh
            ld c, 9
            call hull_egy
.be:        call fo_lovesek
            jp fo_utkoz
            ENDIF

; 4: a harc
fo_harc:    IF RESZ == 2
            call fo_forog
            ENDIF
            IF RESZ == 4
            call ka_harc
            ELSE
            call fo_mozog
            call fo_szem
            call fo_celok
            ENDIF
            call fo_lovesek
            ld a, (fo)
            cp 4
            ret nz
; a Wisp nekimegy: az orra és a két szárnya
fo_utkoz:   ld a, (allapot)
            or a
            ret nz
            ld a, (haj_x)
            ld b, a
            ld a, (haj_y)
            sub 8
            ld c, a
            call fo_cella
            jr nz, .igen
            ld a, (haj_x)
            sub 8
            ld b, a
            ld a, (haj_y)
            add a, 4
            ld c, a
            push bc
            call fo_cella
            pop bc
            jr nz, .igen
            ld a, b
            add a, 16
            ld b, a
            call fo_cella
.igen:      jp nz, serules
            ret

            IF RESZ != 4
; a hely képkockánként legfeljebb egy képpontot közelít a pályájához; ágyúk nélkül gyorsabb és mélyebbre jön
fo_mozog:   IF RESZ == 5
            ld a, (sz_ido)
            or a
            jr z, .sz
            cp SZ_ELO + 1
            ret c
            ld a, (haj_x)           ; a Wisp fölé áll
            sub 12 + 64
            jr nc, .sb
            xor a
.sb:        cp 56
            jr c, .sj
            ld a, 56
.sj:        ld hl, fo_x
            jp .lep
.sz:
            ENDIF
            IF RESZ == 3
            ld a, (fo_mer)
            or a
            jp nz, fo_alatt
            ENDIF
            IF RESZ == 2
            ld a, (fo_csap)
            or a
            jp nz, fo_zuhan
            ENDIF
            call fo_agyuk
            ld hl, fo_faz
            inc (hl)
            jr nz, .f1
            inc (hl)
.f1:        ld a, (ido)
            and 1
            add a, (hl)
            ld (hl), a
            ld l, (hl)
            ld h, high szinusz
            ld a, (hl)
            add a, 32
            ld hl, fo_x
            call .lep
            ld a, (ido)
            and 1
            ld hl, fo_faz2
            add a, (hl)
            ld (hl), a
            ld l, a
            ld h, high szinusz
            ld a, (hl)
            add a, 24               ; 0..48
            ld c, a
            srl a
            srl a
            ld b, a                 ; negyede, illetve háromnegyede
            call fo_agyuk
            ld a, b
            jr nz, .f2
            ld a, c
            sub b
.f2:        add a, 96 + 12
            ld hl, fo_y
.lep:       cp (hl)
            ret z
            jr c, .le
            inc (hl)
            ret
.le:        dec (hl)
            ret
            IF RESZ == 2
; a fúró forog: négy képkockánként új rajz
fo_forog:   ld a, (ido)
            and 3
            ret nz
            ld hl, fo_furo
            ld a, (hl)
            inc a
            cp 3
            jr c, .j
            xor a
.j:         ld (hl), a
            ld a, 1                 ; csak a fúró cseréje: a többi marad
            ld (fo_uj), a
            jp fo_ossze.furok

; a csapás: 40-től célba áll és remeg, aztán lezúdul, lent szilánkot szór, és visszahúzódik
fo_zuhan:   cp 3
            jr c, .ut
            dec a
            ld (fo_csap), a
            cp 2
            jr z, .indul
            ld a, (haj_x)           ; a Wisp fölé áll
            sub 12 + 64
            jr nc, .b
            xor a
.b:         cp 8
            jr nc, .b1
            ld a, 8
.b1:        cp 56
            jr c, .j
            ld a, 56
.j:         ld hl, fo_x
            call fo_mozog.lep
            ld a, (ido)
            and 2
            add a, 96 + 12
            ld hl, fo_y
            jp fo_mozog.lep
.indul:     ld a, EFF_RAKETA
            jp hg_effekt
.ut:        dec a
            jr z, .fel
            ld hl, fo_y
            ld a, (hl)
            add a, 3
            ld (hl), a
            cp 96 + 104
            ret c
            ld a, 1
            ld (fo_csap), a
            ld a, EFF_ROBBAN
            call hg_effekt
            jp fo_szor
.fel:       ld hl, fo_y
            dec (hl)
            dec (hl)
            ld a, (hl)
            cp 96 + 24
            ret nc
            xor a
            ld (fo_csap), a
            ret
fo_furo:    db 0
fo_csap:    db 0
            ENDIF
            IF RESZ == 3
; a víz alatt: a Wisp fölé úszik, közben két búvárgépet küld; aztán fölbukkan és szór
MER_IDO     equ 170
F_ALATT     equ 16
fo_alatt:   dec a
            ld (fo_mer), a
            jr z, .fel
            cp 120
            jr z, .kuld
            cp 60
            jr z, .kuld
            and 1
            call z, .lep
.lep:       ld a, (haj_x)
            sub 12 + 64
            jr nc, .b
            xor a
.b:         cp 56
            jr c, .j
            ld a, 56
.j:         ld hl, fo_x
            call fo_mozog.lep
            ld a, 96 + 40
            ld hl, fo_y
            jp fo_mozog.lep
.kuld:      ld a, (fo_x)
            add a, 76
            ld c, a
            ld a, 6 | 1 << 3
            jp hull_egy
.fel:       ld a, EFF_CSOBB
            call hg_effekt
            jp fo_szor
fo_mer:     db 0
            ENDIF
fo_agyuk:   ld a, (fo_hp)           ; Z: már egyik sincs
            ld hl, fo_hp + 1
            or (hl)
            ret

; a mag: zárva, nyílik, nyitva (ilyenkor sebezhető és lő), záródik
fo_szem:    IF RESZ == 5
            call sz_szem
            ret nz
            ENDIF
            IF RESZ == 3
            ld a, (fo_mer)
            or a
            ret nz
            ld a, (fo_st)           ; csukott maggal, félúton: alámerül
            ld hl, fo_c
            or a
            jr nz, .nc
            ld a, (hl)
            cp 60
            jr nz, .nc
            ld a, (allapot)
            or a
            jr nz, .nc
            dec (hl)
            ld a, MER_IDO
            ld (fo_mer), a
            ld a, EFF_CSOBB
            jp hg_effekt
            ENDIF
            IF RESZ == 2
            ld a, (fo_csap)
            or a
            ret nz
            ld a, (fo_st)           ; csukott maggal, félúton: lecsap
            ld hl, fo_c
            or a
            jr nz, .nc
            ld a, (hl)
            cp 60
            jr nz, .nc
            ld a, (allapot)
            or a
            jr nz, .nc
            dec (hl)
            ld a, 42
            ld (fo_csap), a
            ENDIF
.nc:        ld hl, fo_c
            dec (hl)
            jr nz, .kep
            ld hl, fo_st
            ld a, (hl)
            inc a
            and 3
            ld (hl), a
            ld hl, .ido
            jr nz, .i
            push af
            call fo_agyuk
            ld hl, .ido
            jr nz, .i0
            ld hl, .ido + 4
.i0:        pop af
.i:         add a, l
            ld l, a
            jr nc, .i1
            inc h
.i1:        ld c, (hl)
            ld a, (fo_st)           ; a csukott és a nyitott idő a fokozattól függ
            or a
            ld a, (n_zar)
            jr z, .sk
            ld a, (fo_st)
            cp 2
            ld a, 16
            jr nz, .sk
            ld a, (n_nyit)
.sk:        call skala
            ld (fo_c), a
.kep:       ld a, (fo_st)
            or a
            jr z, .m
            cp 2
            ld a, 1
            jr nz, .m
            ld a, (ido)
            rrca
            rrca
            rrca
            and 1
            add a, 2
.m:         ld hl, fo_m
            cp (hl)
            ld (hl), a
            call nz, fo_ossze.magr
            ld a, (fo_st)
            cp 2
            jr nz, .raj
            ld a, (fo_c)
            cp 116
            jr z, .lo
            cp 74
            jr z, .lo
            cp 32
            ret nz
.lo:        ld a, (allapot)
            or a
            ret nz
            jr fo_szor
; csukva szilánkokat hív a két szélre
.raj:       ld a, (fo_c)
            cp 40
            ret nz
            call fo_agyuk
            jr z, .ket
            ld a, (ido)             ; ágyúkkal: csak egyet, hol itt, hol ott
            and 1
            jr z, .bal
            jr .jobb
.ket:       call .bal
            jr .jobb
.bal:       ld a, 3                 ; a Wisp felé kanyarodók
            ld c, 24
            jp hull_egy
.jobb:      IF RESZ == 2
            ld a, 5 | 1 << 3        ; fúrógép
            ELSE
            ld a, 3
            ENDIF
            ld c, 192
            jp hull_egy
            IF RESZ == 5            ; itt minden nyitásért meg kell küzdeni: tovább marad nyitva
.ido:       db 160, 10, 190, 10, 70
            ELSE
.ido:       db 160, 10, 130, 10, 70
            ENDIF

; három lövedék a magból, legyezőben; felváltva két minta
fo_szor:    ld ix, golyo + N_GOL * G_MERET
            ld hl, .t
            ld a, (fo_c)
            bit 2, a
            jr z, .k0
            ld hl, .t2
.k0:        ld b, 3
.k:         ld a, (ix)
            or a
            jr nz, .fogl
            ld (ix), 1
            ld a, (fo_x)
            add a, 76
            ld (ix + 2), a
            ld a, (fo_y)
            add a, FO_SZY + 6 & 0FFh
            ld (ix + 4), a
            ld a, (hl)
            ld (ix + 5), a
            rla
            sbc a, a
            ld (ix + 6), a
            inc hl
            ld a, (hl)
            ld (ix + 7), a
            ld (ix + 8), 1
            inc hl
            jr .n
.fogl:      inc hl
            inc hl
.n:         ld de, G_MERET
            add ix, de
            djnz .k
            ld a, EFF_SCATTER
            jp hg_effekt
.t:         db -120, 80h, 0, 0C0h, 120, 80h ; dX / 256, dY - 256
.t2:        db -60, 0B0h, 60, 0B0h, 0, 40h

; a célpontok az ellenségek első három helyén: a rakéta, az Arc és az ágyúk tüze innen dolgozik
fo_celok:   ld ix, ell
            IF RESZ == 3
            ld a, (fo_mer)          ; a víz alatt nem célpont
            or a
            jr z, .fent
            ld b, 3
            ld de, E_MERET
.al:        ld a, (ix)
            dec a
            jr nz, .al1
            ld (ix), a
.al1:       add ix, de
            djnz .al
            ret
.fent:
            ENDIF
            ld hl, fo_hp
            ld a, (fo_y)
            add a, FO_AY
            ld c, a
            ld a, (fo_x)
            add a, FO_AX0
            ld b, a
            xor a
            call .egy
            ld a, (fo_x)
            add a, FO_AX1
            ld b, a
            ld a, 1
            call .egy
            ld a, (fo_y)
            add a, FO_SZY
            ld c, a
            ld a, (fo_x)
            add a, 76
            ld b, a
            ld a, (fo_st)
            cp 2
            jr z, .nyit
            bit 3, (ix + 1)         ; csukva nem célpont
            ret z
            ld (ix), 0
            ret
.nyit:      ld a, 2
.egy:       ld e, a
            ld a, (hl)
            or a
            jr z, .n
            ld (ix), 1
            ld (ix + 1), 8
            ld (ix + 2), b
            ld (ix + 3), c
            ld (ix + 8), e
.n:         inc hl
            ld de, E_MERET
            add ix, de
            ret

; B = X, C = Y (sprite-koordináta) -> A, Z: 0 üres, 1 páncél, 2-3 ágyú, 4 mag; D, E, HL elromlik
fo_cella:   IF RESZ == 3
            ld a, (fo_mer)
            or a
            jr nz, .nem
            ENDIF
            ld a, c
            sub 11
            jr c, .nem
            ld hl, fo_y             ; a kép sora - (fo_y - 96)
            sub (hl)
            jr nc, .nem             ; alatta
            add a, 96
            jr nc, .nem             ; fölötte
            and 78h
            add a, a
            ld e, a
            ld a, b
            sub 12
            ld hl, fo_x
            sub (hl)
            jr c, .nem
            cp 128
            jr nc, .nem
            rrca
            rrca
            rrca
            and 0Fh
            or e
            ld e, a
            ld d, 0
            ld hl, fo_hit
            add hl, de
            ld a, (hl)
            cp 2
            jr c, .kesz
            cp 4
            jr nc, .kesz
            ld e, a                 ; a kilőtt ágyú helye üres
            ld hl, fo_hp - 2
            add hl, de
            ld a, (hl)
            or a
            ret z
            ld a, e
.kesz:      or a
            ret
.nem:       xor a
            ret

            ENDIF

; a lövések és a gép
fo_lovesek: ld ix, lov
            ld iy, s_be + S_LOV
            ld b, N_LOV
.k:         push bc
            ld a, (ix)
            or a
            jr z, .n
            ld b, (ix + 1)
            ld a, (ix + 2)
            sub 6
            ld c, a
            call fo_cella
            jr z, .n
            ld (ix), 0
            ld (iy), 0
            ld c, (ix + 3)
            sub 2
            jr c, .pancel
            ld b, a
            ld a, (fo)
            cp 4
            jr nz, .pancel
            ld a, b
            cp 2
            jr nz, .talal0
            ld a, (fo_st)
            cp 2
            jr nz, .pancel
            jr .talal
.talal0:    IF RESZ == 2
            call veletlen           ; a kristály minden negyedik lövést visszaver
            and 3
            jr nz, .talal
            push bc
            ld b, (ix + 1)
            ld a, (ix + 2)
            add a, 14
            ld c, a
            call tukor
            pop bc
            jr .n
            ENDIF
.talal:     ld a, b
            call fo_serul
            jr .n
.pancel:    ld a, EFF_PANCEL
            call hg_effekt
.n:         ld de, L_MERET
            add ix, de
            inc iy
            pop bc
            djnz .k
; a villanás: a másik csempekészlet
            ld hl, fo_vill
            ld a, (hl)
            or a
            ld b, F_EJ
            jr z, .f
            dec (hl)
            cp 5
            jr c, .f
            ld b, F_FENY
.f:         ld a, b
            IF RESZ == 3
            ld hl, fo_mer
            inc (hl)
            dec (hl)
            jr z, .fent
            ld a, F_ALATT
.fent:
            ENDIF
            ld (r_font), a
            ret

; az Arc egy részt talál (a talalat hívta): IX = a célpont
fo_arc:     push hl
            push de
            push bc
            ld a, (ix + 8)
            ld c, 10
            call fo_serul
            pop bc
            pop de
            pop hl
            ret
; A = rész (0-2), C = sebzés
fo_serul:   ld e, a
            ld d, 0
            ld hl, fo_hp
            add hl, de
            ld a, (hl)
            or a
            ret z
            sub c
            jr z, .vege
            jr c, .vege
            ld (hl), a
            ld hl, fo_vill
            ld a, (hl)
            or a
            jr nz, .hang
            ld (hl), 7
.hang:      ld a, EFF_TALAL
            jp hg_effekt
.vege:      ld (hl), 0
            ld a, e
            push af
            call ell_cim
            ld (hl), 2              ; a célpont helyén robbanás
            inc hl
            ld (hl), 0
            ld a, EFF_HAJO
            call hg_effekt
            ld a, 7
            ld (fo_vill), a
            ld b, 20
            call pontok
            pop af
            IF RESZ == 4
            ld e, a
            call ka_vege
            call ka_elok
            or a
            ret nz
            ELSE
            push af
            cp 2
            call nz, fo_ossze.karr
            ld a, 1
            ld (fo_uj), a
            pop af
            ld e, a
            cp 2
            jr z, .mag
            ld hl, targy_f          ; a kilőtt ágyúból Core esik
            ld a, (hl)
            or a
            jr nz, .nt
            ld (hl), 1
            ld hl, fo_x
            ld a, e                 ; E: a rész
            or a
            ld a, FO_AX0
            jr z, .tx
            ld a, FO_AX1
.tx:        add a, (hl)
            ld (targy_x), a
            ld a, (fo_y)
            sub 10
            ld (targy_y), a
.nt:        call fo_agyuk
            ret nz
            xor a                   ; ágyúk nélkül: hamarosan kinyílik
            ld (fo_st), a
            ld a, 50
            ld (fo_c), a
            ret
            ENDIF
.mag:       ld a, 5
            ld (fo), a
            ld a, 200
            ld (fo_t), a
            xor a
            ld hl, ell + 3 * E_MERET ; a kísérők is felrobbannak
            ld de, E_MERET
            ld b, 3
.e:         ld a, (hl)
            dec a
            jr nz, .ne
            ld (hl), 2
.ne:        add hl, de
            djnz .e
            call golyo_torol
            ld hl, hz_csend
            jp hg_zene

; 5: szétrobban
fo_robban:  call fo_lovesek
            ld hl, fo_t
            dec (hl)
            ld a, (hl)
            jr z, .vege
            ld c, a
            cp 50                   ; a végén vakítóan villog
            jr nc, .f
            and 4
            jr z, .f
            ld a, F_FENY
            ld (r_font), a
.f:         ld a, c
            and 3
            ret nz
            ld a, c
            rrca
            rrca
            and 3Fh
.m:         sub N_ELL
            jr nc, .m
            add a, N_ELL
            call ell_cim
            push hl
            pop ix
            call veletlen
            and 7Fh
            ld hl, fo_x
            add a, (hl)
            add a, 12
            ld (ix + 2), a
            call veletlen
            and 3Fh
            ld hl, fo_y
            add a, (hl)
            sub 96 - 27
            ld (ix + 3), a
            ld (ix + 1), 0
            ld (ix), 2
            ld a, EFF_ROBBAN
            jp hg_effekt
.vege:      ld a, 6
            ld (fo), a
            IF RESZ == 4
            call ka_torol
            ELSE
            call fo_gorget.regi     ; a gép eltűnik
            ld e, (hl)
            inc hl
            ld d, (hl)
            ld bc, 8000h            ; (nincs új helye)
            call fo_torol
            call fo_gorget.valt
            ENDIF
            ld a, F_EJ
            ld (r_font), a
            ld a, EFF_HAJO
            jp hg_effekt
