; ---- a pálya végén: a villám kettévágja a képet, a két fele a műszerfallal együtt szétcsúszik, mögötte a következő pálya neve.
;      A NICK képéről másolat készül egy másik háttér helyére, onnan kerül vissza, egyre arrébb. A név sprite-okból áll.
spr_el:     ld hl, s_be
            ld b, 16
.k:         ld (hl), 0
            inc hl
            djnz .k
; kiírja a sprite-okat, és megvárja a kép végét
ny_varj:    push bc
            push de
            push hl
            push ix
            push iy
            ei
            call kep_lista
            ld a, 1
            ld (kesz), a
.v:         ld a, (kesz)
            or a
            jr nz, .v
            pop iy
            pop ix
            pop hl
            pop de
            pop bc
            ret
; a látszó kép végig egy bájttal: A
ny_egyszin: ld hl, 8000h
            ld de, 8001h
            ld bc, 240 * 64 - 1
            ld (hl), a
            ldir
            ret
nyilas:     call hg_csend
            ld a, EFF_DORGES
            call hg_effekt
            ld a, HANGERO
            ld (cel_hang), a
            call spr_el
            ld a, (lat_lap)         ; a 2. lapon a látszó kép, a 3.-on a másolata
            out (0B2h), a
            ld a, (lat_lap)
            cp 0FCh
            ld a, 0FDh
            jr z, .m
            dec a
.m:         out (0B3h), a
            ld hl, 8000h
            ld de, 0C000h
            ld bc, 240 * 64
            ldir
            ld a, 0FFh
            out (81h), a
            ld a, NY_FEHER
            call ny_egyszin
            call ny_varj
            call ny_varj
            call ny_vissza
            ld ix, ny_c             ; a villám végigszalad
            ld hl, 8000h
.v1:        ld c, 3
.v2:        ld b, 8
.v3:        push hl
            ld e, (ix)
            ld d, 0
            add hl, de
            ld (hl), NY_V1
            inc hl
            ld (hl), NY_V2
            pop hl
            ld e, 64
            add hl, de
            djnz .v3
            inc ix
            dec c
            jr nz, .v2
            call ny_varj
            ld a, h
            cp high (8000h + 240 * 64)
            jr nz, .v1
            ld a, 0FFh
            out (81h), a
            ld a, NY_FEHER
            call ny_egyszin
            call ny_varj
            call ny_varj
            call ny_vissza
; a név tíz sprite-ja, még kikapcsolva; az utolsó pálya után nincs név
            ld a, (palya)
            sub PALYAK - 1
            jr z, .utolso
            ld a, 1
.utolso:    ld (.egy + 1), a
            ld a, (palya)
            rrca
            ld a, 8Ah
            jr nc, .p
            ld a, 94h
.p:         ld b, 10
            ld hl, s_faz
.f:         ld (hl), a
            inc a
            inc hl
            djnz .f
            ld hl, s_elo
            ld b, 10
.e:         ld (hl), 1
            inc hl
            djnz .e
            ld hl, s_x
            ld bc, 4 * 256 + 80 + 24
            ld e, 86 + 21
            call .hely
            ld bc, 6 * 256 + 56 + 24
            ld e, 112 + 21
            call .hely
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
.egy:       ld (hl), 1
            ex de, hl
.n:         inc hl
            inc de
            djnz .b
            call ny_varj
            pop hl
            jr .l
.kesz:      ld b, 24
.t:         call ny_varj
            djnz .t
            xor a
            ld (cel_hang), a        ; elhal
            ld b, 16
.h:         call ny_varj
            djnz .h
            ld a, 1
            jp kep_sotet            ; a háttereket így észrevétlenül lehet betölteni
; B sprite egymás mellett C-től, E magasan
.hely:      ld (hl), c
            push hl
            push bc
            ld bc, 32
            add hl, bc
            pop bc
            ld (hl), e
            pop hl
            inc hl
            inc hl
            ld a, 24
            add a, c
            ld c, a
            djnz .hely
            ret
; a másolat vissza, fekete kerettel
ny_vissza:  xor a
            out (81h), a
            ld hl, 0C000h
            ld de, 8000h
            ld bc, 240 * 64
            ldir
            ret
            include "nyilas.inc"
