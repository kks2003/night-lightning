; ---- a 2. pálya saját része: a kristálygátak és a fúró ----------------------------------------------------------
            include "kristaly.inc"
sajat_mozg: scf
viz:        ret

; B, C = képpont a képen -> A, Z: 0 semmi, 1 törhető, 2 tükör; (kr_m), (kr_s), (kr_o) a tömb helye; DE, HL elromlik
kr_cella:   ld hl, finom
            ld a, c
            sub (hl)
            jr c, .nem
            rrca
            rrca
            rrca
            and 1Fh
            ld e, a
            ld d, 0
            ld hl, (sor)
            add hl, de
            res 0, l
            ld (kr_s), hl
            ld d, h                 ; * 3 / 2
            ld e, l
            srl d
            rr e
            add hl, de
            ld de, kr_terkep
            add hl, de
            ld a, b
            cp 192
            jr nc, .nem
            rrca
            rrca
            rrca
            and 1Eh
            ld (kr_o), a
            rrca
            ld e, a                 ; a tömb oszlopa
            rrca
            rrca
            and 3
            add a, l
            ld l, a
            jr nc, .l
            inc h
.l:         ld (kr_m), hl
            ld a, e
            and 3
            ld e, a
            inc e
            ld a, (hl)
.r:         rlca
            rlca
            dec e
            jr nz, .r
            and 3
            ret
.nem:       ld hl, kr_ures
            ld (kr_m), hl
            xor a
            ret

; a (kr_s), (kr_o) tömb helye átlátszó a táj két képén: 16 sorban 8-8 bájt, a (kr_s) * 768 + (kr_o) * 4 címtől
kr_torol:   xor a
            call .kep
            ld a, 10h
.kep:       ld d, a
            ld hl, (kr_s)           ; * 3 * 256
            ld b, h
            ld c, l
            add hl, hl
            add hl, bc
            ld a, d
            add a, h
            ld d, a                 ; D, E, L = cím
            ld e, l
            ld a, (kr_o)
            add a, a
            add a, a
            ld l, a
            ld b, 16
.s:         di                      ; a képkocka végén a lista is ide ír
            ld a, 80h
            out (0F8h), a
            ld a, l
            out (0F9h), a
            ld a, e
            out (0F9h), a
            ld a, d
            out (0F9h), a
            ld a, 8
            out (0F9h), a
            xor a
            out (0F9h), a
            ld a, 88h
            DUP 8
            out (0F9h), a
            EDUP
            ei
            ld a, l
            add a, 96
            ld l, a
            jr nc, .n
            inc e
            jr nz, .n
            inc d
.n:         djnz .s
            ret

; a fúró a három rajza közül a mostanival, a gép fölött
kezdet:     ld l, S_BOSS2
            ld de, 48 * 256 + 48
            jp spr_meret
FURO_X      equ 40
FURO_Y      equ 48
fo_mozgo:   ld a, (fo_furo)         ; 2FA000h + 900h * (fény * 3 + fázis)
            ld c, a
            ld a, (vilagos)
            or a
            ld a, c
            jr z, .s
            add a, 3
.s:         ld c, a
            add a, a
            add a, a
            add a, a
            add a, c
            add a, 0A0h
            ld d, a
            ld e, 0
            ld a, 2Fh
            ld (iy + 6), a
            ld a, (fo_y)
            sub 96 - KP_Y - FURO_Y
            jr nc, .y
            neg                     ; fölül kilóg: ennyi sor kimarad, * 24
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            ld b, h
            ld c, l
            add hl, hl
            add hl, bc
            add hl, de
            ex de, hl
            xor a
.y:         ld (iy + 3), a
            ld (iy + 4), e
            ld (iy + 5), d
            ld a, (fo_x)
            add a, FURO_X
            ld l, a
            ld h, 0
            add hl, hl
            ld de, KP_X
            add hl, de
            ld (iy + 2), l
            ld a, h
            add a, a
            add a, a
            add a, a
            add a, a
            or 80h
            ld (iy + 1), a
            ld (iy), S_BOSS2
            jp kov
