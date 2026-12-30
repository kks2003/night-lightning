; ---- a pálya végén: a villám kettévágja a képet, a két fele a műszerfallal együtt szétcsúszik, mögötte a következő pálya neve.
;      A TVC képéről másolat készül a kártya gyors RAM-jába (az első háttér helyére), onnan kerül vissza, egyre arrébb. A név
;      sprite-okból áll: ott, ahol a következő képernyőn is lesz, és az átállás alatt is látszik.
NY_LAP      equ L_HATTER
NY_FEJ      equ CIM_ITT - OVL           ; a nevek a címképernyő adatai közt várnak
NY_NEVEK    equ CIM_ITT + 22
NY_DX       equ 24                      ; a sprite-koordináták eltolása
NY_DY       equ 21
nyilas:     di
            call bem_allj
            ei
            call hg_csend
            ld a, EFF_DORGES
            call hg_effekt
            ld a, HANGERO
            ld (cel_hang), a
            call sprite_el
            call varj
            call ny_feher
            ld a, 0A0h
            ld b, 0
            call ki_reg
            ld a, NY_LAP            ; a fehér villanás alatt: a másolat
            call lap3
            ld a, 90h
            out (2), a
            ld hl, 8000h
            ld de, 0C000h
            ld bc, 240 * 64
            ldir
            ld a, 0B0h
            out (2), a
            ld a, 3                 ; a kártya térképe üres; a másodikat nem éri el a következő képernyő rajzolása
            call lap
            ld hl, TERKEP
            ld de, TERKEP + 1
            ld bc, 7FFh
            ld (hl), 0
            ldir
            ld a, F_TERKEP + 1
            ld (r_terkep), a
            ld a, 80h
            ld (r_scroll), a
            ld hl, s_x              ; X, Y
            ld b, 64
            xor a
            ld (r_sx), a
.nx:        ld (hl), a
            inc hl
            djnz .nx
            ld a, L_PALYA
            call lap3
            ld a, (palya)           ; a következő neve
            inc a
            add a, a
            add a, a
            add a, low NY_NEVEK
            ld l, a
            ld h, high NY_NEVEK
            assert low NY_NEVEK + 24 < 256
            push hl
            ld de, 0 * 256 + 48     ; D = az első sprite, E = bájt / sor
            ld bc, 80 + NY_DX + (86 + NY_DY) * 256
            call ny_szo
            pop hl
            inc hl
            inc hl
            ld de, 4 * 256 + 72
            ld bc, 56 + NY_DX + (112 + NY_DY) * 256
            call ny_szo
            call lap_vissza
            ld a, NY_LAP
            call lap3
            xor a
            out (0), a
            call egyszin
            call varj
            call varj
            call ny_kep
            ld a, 0A0h
            ld b, 2
            call ki_reg
            ld ix, ny_c             ; a villám végigszalad
            ld hl, 8000h
.v1:        ld a, 90h
            out (2), a
            ld c, 3
.v2:        ld b, 8
.v3:        push hl
            ld e, (ix)
            ld d, 0
            add hl, de
            ld (hl), 0DFh
            inc hl
            ld (hl), 0EFh
            pop hl
            ld e, 64
            add hl, de
            djnz .v3
            inc ix
            dec c
            jr nz, .v2
            ld a, 0B0h
            out (2), a
            call varj
            ld a, h
            cp high (8000h + 240 * 64)
            jr nz, .v1
            call ny_feher
            call varj
            call varj
            call ny_kep
            ld hl, ny_d
.l:         ld a, (hl)
            ld (ny_e), a
            inc hl
            ld a, (hl)
            or a
            jr z, .kesz
            ld (ny_most), a
            push hl
            call ny_lep
            ld a, (ny_most)         ; a név részei belülről kifelé, ahogy elférnek
            ld hl, ny_be
            ld de, s_be
            ld b, 10
.b:         cp (hl)
            jr c, .n
            ex de, hl
            ld (hl), 1
            ex de, hl
.n:         inc hl
            inc de
            djnz .b
            ld a, 1
            ld (kesz), a
            pop hl
            jr .l
.kesz:      ld b, 24
.t:         call varj
            djnz .t
            xor a
            ld (cel_hang), a        ; elhal
            ld b, 16
.h:         call varj
            djnz .h
            ld hl, palya            ; mint a cimre, de a kártya képe (a név) marad
            inc (hl)
            ld hl, fegyver
            ld de, atvitt
            ld bc, 3
            ldir
            di
            ld sp, verem
            call bem_allj
            call hg_csend
            call hg_tick
            call fekete
            call alaphelyzet
            ld hl, atvitt
            ld de, fegyver
            ld bc, 3
            ldir
            jp palya_be
; a TVC képe egyszínű fehér; illetve megint a kép
ny_feher:   call mod4
            ld a, 0FFh
            out (0), a
            jp egyszin
ny_kep:     xor a
            out (0), a
            ld a, (0B13h)
            and 0FCh
            or 2
            out (6), a
            ret
; (HL) = tömörített, 21 soros felirat, E = bájt / sor -> a D. sprite-tól; C = X, B = Y
ny_szo:     push bc
            push de
            ld a, 4
            call lap
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld de, NY_FEJ
            add hl, de
            ld de, 0F800h
            call dzx7_standard
            xor a
            call lap
            pop de
            pop bc
            ld hl, 0F800h
.s:         push bc
            push de
            push hl
            ld a, c                 ; a sprite helye
            ld l, d
            ld h, 0
            ld c, b
            ld b, h
            push de
            push bc
            ld c, l
            add hl, hl
            ld de, s_x
            add hl, de
            ld (hl), a
            ld de, s_y - s_x
            add hl, de
            pop de
            ld (hl), e
            ld hl, s_elo
            add hl, bc
            ld (hl), 1
            ld de, s_faz - s_elo
            add hl, de
            ld a, c
            call er_faz
            ld (hl), a
            res 7, (hl)
            pop de
            pop hl
            push hl
            ld b, a                 ; és a képe
            ld c, 0
            ld a, e
            sub 12
            ld (.koz + 1), a
            ld a, 21
.r:         push bc
            ld d, b
            ld e, c
            ld bc, 12
            ldir
.koz:       ld c, 0
            add hl, bc
            pop bc
            push hl
            ld hl, 12
            add hl, bc
            ld b, h
            ld c, l
            pop hl
            dec a
            jr nz, .r
            pop hl
            pop de
            pop bc
            ld a, c
            add a, 24
            ld c, a
            inc d
            push de
            ld de, 12
            add hl, de
            pop de
            ld a, l                 ; (a felirat hossza egy soron belül van)
            cp e
            jr nz, .s
            ret
; egy lépés: (ny_e) bájtnyi nyílásról (ny_most) bájtnyira, felülről lefelé
ny_lep:     ld a, 90h
            out (2), a
            ld hl, 8000h
            ld (ny_sor), hl
            ld ix, ny_c
            ld a, 30
.blokk:     push af
            ld a, (ny_most)
            ld (ny_d1 + 1), a
            ld d, a
            ld a, (ny_e)
            ld e, a
            ld a, (ix)
            inc a                   ; a vágás a villám két bájtja között
            inc ix
            ld c, a
            ld (ny_c1 + 1), a
; a bal fél: C - D bájt, utána a széle és a feketék
            ld hl, ny_csik + 9
            sub d
            jr c, .b0
            jr z, .b0
            ld b, a
            ld a, d
            sub e
            inc a
            jr .b1
.b0:        ld b, 0
            inc hl
            ld a, c
            sub e
            inc a
            jp p, .b1
            xor a
.b1:        ld (ny_k2 + 1), hl
            ld hl, ny_h2 + 1
            call ny_cim
            ld a, b
            ld hl, ny_h1 + 1
            call ny_cim
; a jobb fél: a C + D. bájttól; előtte a feketék és a széle
            ld a, c
            add a, d
            cp 64
            jr nc, .j0
            ld b, a
            ld a, 64
            sub b
            ld hl, ny_h4 + 1
            call ny_cim
            ld a, d
            sub e
            inc a
            ld l, a
            ld a, b
            sub l
            ld (ny_c2 + 1), a
            ld a, l
            ld hl, ny_csik + 9      ; a széle az utolsó
            ld b, 0
            push bc
            ld c, a
            or a
            sbc hl, bc
            pop bc
            jr .j1
.j0:        xor a
            ld hl, ny_h4 + 1
            call ny_cim
            ld a, c
            add a, e
            dec a
            cp 64
            jr c, .j2
            ld a, 64
.j2:        ld (ny_c2 + 1), a
            ld b, a
            ld a, 64
            sub b
            ld hl, ny_csik + 10     ; csak feketék
.j1:        ld (ny_k3 + 1), hl
            ld hl, ny_h3 + 1
            call ny_cim
            ld a, 8
.sor:       ex af, af'
            ld hl, (ny_sor)
            ld d, h
            ld e, l
            set 6, h                ; 8000h -> 0C000h
ny_d1:      ld bc, 0
            add hl, bc
ny_h1:      call 0
ny_k2:      ld hl, 0
ny_h2:      call 0
            ld hl, (ny_sor)
ny_c2:      ld bc, 0
            add hl, bc
            ex de, hl
ny_k3:      ld hl, 0
ny_h3:      call 0
            ld hl, (ny_sor)
            set 6, h
ny_c1:      ld bc, 0
            add hl, bc
ny_h4:      call 0
            ld hl, (ny_sor)
            ld bc, 64
            add hl, bc
            ld (ny_sor), hl
            ex af, af'
            dec a
            jr nz, ny_lep.sor
            pop af
            dec a
            jp nz, ny_lep.blokk
            ld a, 0B0h
            out (2), a
            ret
; (HL) = az A bájtot másoló belépési pont; DE, BC marad
ny_cim:     push de
            push hl
            add a, a
            ld e, a
            ld d, 0
            ld hl, ny_ldi_v
            or a
            sbc hl, de
            ex de, hl
            pop hl
            ld (hl), e
            inc hl
            ld (hl), d
            pop de
            ret
            REPT 64
            ldi
            ENDR
ny_ldi_v:   ret
ny_csik:    ds 8, 0
            db 0DFh, 0EFh           ; bíbor-fehér, fehér-bíbor: a két fél széle
            ds 9, 0
ny_sor:     dw 0
ny_e:       db 0
ny_most:    db 0
ny_d:       db 1, 2, 4, 7, 11, 16, 22, 29, 37, 0        ; ennyi bájtnyira van szét a két fél
ny_be:      db 16, 11, 11, 16, 22, 16, 11, 11, 16, 22    ; ekkor jelenik meg a LEVEL n és a név egy-egy része
; 8 soronként a villám helye (bájt)
ny_c:       db 34, 33, 32, 33, 34, 33, 32, 31, 30, 31, 32, 31, 32, 31, 30, 31, 32, 31, 30, 29, 28, 29, 30, 29, 30, 31, 32, 31, 30, 31
            assert $ - ny_c == 30
