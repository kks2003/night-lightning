; ---- a pálya végén: a villám kettévágja a képet, a két fele a műszerfallal együtt szétcsúszik, mögötte a következő pálya neve.
;      A hátteret a kártya vágja szét: 40 darab 6 soros csík, mindegyik két CROP_BLIT, a vágás széle két-két FILL_RECT. A parancsok
;      előbb egy listába kerülnek (a puffer szegmens alján), és a képváltás után mennek ki egyben. A műszerfal a NICK képén csúszik.
;      A név sprite-okból áll
NY_PUF      equ 0C000h
NY_DB       equ 40
NY_BIBOR    equ 58h                     ; SET_COLOR: tinta * 16 + papír
NY_FEHER    equ 78h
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
; két képkockára minden fehér: a NICK egyetlen képsort ismétel, a kártya háttere kikapcsol
ny_villan:  ld a, 0FFh
            out (81h), a
            ld a, 42h
            ld (LP_CIM - 3), a
            ld hl, FEHER_SOR
            ld (LP_CIM), hl
            call hat_ki
            call ny_varj
            call hat_ir                 ; a kártya a következő képtől mutatja: pont amikorra a fehér eltűnik
            call ny_varj
            xor a                       ; és vissza, fekete kerettel
            out (81h), a
            ld h, a
            ld l, a
            ld (LP_CIM), hl
            ld a, 52h
            ld (LP_CIM - 3), a
            ret
nyilas:     call hg_csend
            ld a, EFF_DORGES
            call hg_effekt
            ld a, HANGERO
            ld (cel_hang), a
            call spr_el
            ld a, 0FCh                  ; a 2. lapon a NICK képe, a 3.-on a lista
            out (0B2h), a
            ld a, (puffer)
            out (0B3h), a
            ld a, 1                     ; (a csillanások is eltűnnek)
            call hat_vege
            call ny_villan
; a villám végigszalad: csíkonként négy rekesz az 1.-től
            xor a
            ld (ny_most), a
            ld (ny_i), a
            call ny_d8_be
.v1:        ld ix, NY_PUF
            ld b, 4
.v2:        push bc
            call ny_hely
            ld a, (ny_i)
            add a, a
            add a, a
            inc a
            push af
            ld c, NY_BIBOR
            call ny_szin
            ld hl, (ny_el)
            ld de, -6
            add hl, de
            pop af
            inc a
            push af
            ld c, 12
            call ny_rect
            pop af
            inc a
            push af
            ld c, NY_FEHER
            call ny_szin
            ld de, 3
            add hl, de
            pop af
            inc a
            push af
            ld c, 6
            call ny_rect
            ld hl, ny_i
            inc (hl)
            pop af
            pop bc
            djnz .v2
            inc a
            call ny_veg
            call ny_varj
            call ny_ki
            ld a, (ny_i)
            cp NY_DB
            jr nz, .v1
            call ny_varj
            call ny_villan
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
            xor a
            ld (ny_e), a
            ld hl, ny_d
.l:         ld a, (hl)
            or a
            jr z, .kesz
            ld (ny_most), a
            push hl
            call ny_epit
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
            call ny_ki
            call ny_hud
            ld a, (ny_most)
            ld (ny_e), a
            pop hl
            inc hl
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
            jp kep_sotet            ; a hátteret így észrevétlenül lehet betölteni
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

; a lista kiírása: parancs, hossz, adat; 0: vége
ny_ki:      ld hl, NY_PUF
.k:         ld a, (hl)
            or a
            ret z
            out (0F8h), a
            inc hl
            ld b, (hl)
            inc hl
            ld c, 0F9h
            otir
            jr .k
ny_d8_be:   ld a, (ny_most)
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            ld (ny_d8), hl
            ret
; az (ny_i). csík: a vágás helye (ny_el), a sora a képben (ny_sy) és a kártyán (ny_yl, ny_yh: a felső bitje a helyén)
ny_hely:    ld a, (ny_i)
            ld e, a
            ld d, 0
            ld c, a
            add a, a
            add a, c
            add a, a
            ld (ny_sy), a
            add a, KP_Y
            ld (ny_yl), a
            sbc a, a
            and 8
            ld (ny_yh), a
            ld hl, ny_x
            add hl, de
            ld e, (hl)
            ld hl, NY_X0
            add hl, de
            ld (ny_el), hl
            ret
; az egész kép szétvágva, (ny_most) * 8 képpontnyira. Rekeszek: 0-39: bal fél, 40-79: jobb fél, 80: bíbor, 81-160, 161: fehér, 162-241
ny_epit:    call ny_d8_be
            ld ix, NY_PUF
            xor a
.k:         ld (ny_i), a
            call ny_hely
            ld de, (ny_d8)              ; bal: a kép eleje kilóg, tehát a D. képponttól, a szélén kezdve
            or a
            sbc hl, de
            jr nc, .w
            ld hl, 0
.w:         ld a, (ny_i)
            ld bc, 0
            call ny_blit
            ld hl, 384                  ; jobb: a vágástól a végéig
            ld de, (ny_el)
            or a
            sbc hl, de
            push hl
            ld hl, (ny_el)
            ld bc, (ny_d8)
            add hl, bc
            ld b, h
            ld c, l
            pop hl
            ld a, (ny_i)
            add a, NY_DB
            call ny_blit
            ld hl, (ny_el)              ; a szélük: kívül bíbor, a vágásnál fehér
            ld de, (ny_d8)
            or a
            sbc hl, de
            ld de, -6
            add hl, de
            ld c, 6
            ld a, (ny_i)
            add a, 81
            call ny_rect
            ld de, 3
            add hl, de
            ld c, e
            ld a, (ny_i)
            add a, 162
            call ny_rect
            ld hl, (ny_el)
            ld de, (ny_d8)
            add hl, de
            ld c, 6
            ld a, (ny_i)
            add a, 81 + NY_DB
            call ny_rect
            ld c, 3
            ld a, (ny_i)
            add a, 162 + NY_DB
            call ny_rect
            ld a, (ny_i)
            inc a
            cp NY_DB
            jp nz, .k
            ld a, 80
            ld c, NY_BIBOR
            call ny_szin
            ld a, 161
            ld c, NY_FEHER
            call ny_szin
            ld a, 242
; a listába: az A. rekesznél vége, és a listának is
ny_veg:     ld (ix), 7Fh
            ld (ix + 1), 1
            ld (ix + 2), a
            ld (ix + 3), 0
            ret
; A = rekesz, C = a szín
ny_szin:    ld (ix), 61h
            ld (ix + 1), 2
            ld (ix + 2), a
            ld (ix + 3), c
            ld bc, 4
            add ix, bc
            ret
; A = rekesz, HL = X a képen belül (negatívnál semmi), C = szélesség; HL marad
ny_rect:    push hl
            ld (ix), 67h
            ld (ix + 1), 6
            ld (ix + 2), a
            bit 7, h
            jr z, .k
            ld c, 0
            ld h, c
            ld l, c
.k:         ld (ix + 6), c
            call ny_xh
            ld (ix + 3), a
            ld (ix + 4), l
            ld a, (ny_yl)
            ld (ix + 5), a
            ld (ix + 7), 6
            ld bc, 8
            add ix, bc
            pop hl
            ret
; HL = X a képen belül -> HL a kártyán, A = a felső bitek bájtja az Y-éval együtt
ny_xh:      ld bc, KP_X
            add hl, bc
            ld a, h
            add a, a
            add a, a
            add a, a
            add a, a
            ld b, a
            ld a, (ny_yh)
            or b
            ret
; A = rekesz, DE = honnan (X), HL = szélesség, BC = hová (X a képen belül)
ny_blit:    ld (ix), 77h                ; CROP_BLIT
            ld (ix + 1), 10
            ld (ix + 2), a
            ld a, d
            add a, a
            add a, a
            add a, a
            or h
            add a, a
            ld (ix + 3), a
            ld (ix + 4), e
            ld a, (ny_sy)
            ld (ix + 5), a
            ld (ix + 6), l
            ld (ix + 7), 6
            ld h, b
            ld l, c
            call ny_xh
            ld (ix + 8), a
            ld (ix + 9), l
            ld a, (ny_yl)
            ld (ix + 10), a
            ld a, (hat_most)
            ld (ix + 11), a
            ld bc, 12
            add ix, bc
            ret
; a műszerfal (ny_e)-ről (ny_most) bájtnyira jobbra; 16-nál már kint van
ny_hud:     ld a, (ny_e)
            cp 16
            ret nc
            ld c, a
            ld a, (ny_most)
            cp 16
            jr c, .a
            ld a, 16
.a:         ld b, a
            sub c
            ret z
            ld (.s1 + 1), a
            ld (.s2 + 1), a
            ld a, 16
            sub b
            ld (.n1 + 1), a
            ld hl, 8000h + 63
            ld a, 240
.sor:       push af
            push hl
            ld d, h
            ld e, l
.s1:        ld bc, 0
            or a
            sbc hl, bc
.n1:        ld bc, 0
            ld a, c
            or a
            jr z, .u
            lddr
.u:         ex de, hl
.s2:        ld b, 0
.z:         ld (hl), 0
            dec hl
            djnz .z
            pop hl
            ld bc, 64
            add hl, bc
            pop af
            dec a
            jr nz, .sor
            ret
ny_i:       db 0
ny_el:      dw 0
ny_d8:      dw 0
ny_sy:      db 0
ny_yl:      db 0
ny_yh:      db 0
ny_e:       db 0
ny_most:    db 0
ny_d:       db 1, 2, 3, 4, 5, 7, 9, 11, 13, 16, 19, 22, 26, 30, 34, 38, 0  ; ennyi * 8 képpontnyira van szét a két fél
ny_be:      db 16, 11, 11, 16, 22, 16, 11, 11, 16, 22    ; ekkor jelenik meg a LEVEL n és a név egy-egy része
            include "nyilas.inc"        ; NY_X0, ny_x: csíkonként a vágás helye
