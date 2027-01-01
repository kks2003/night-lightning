; ---- a 3. pálya saját része: a tenger, a búvárgép, a csillanások ---------------------------------------------------
VIZ_LAP     equ 70h                     ; 700000h: fázisonként 8000h, 8 éjjel, aztán 8 nappal; 780000h-tól a Leviatán a víz alatt
VIZ_TETO    equ (SOROK - VIZ_VEGE) * 8  ; a táj képének sora, ahol a mozgó víz véget ér: fölötte a táj rajzában van
            include "elo.inc"           ; sajat_mozg: a búvárgép
            include "szikra.inc"

kristalyok: ld hl, viz_ido              ; képkockánként
            inc (hl)
            ret
kezdet      equ szikra_kezd

; a víz a tájjal együtt gördül, 32 soronként ismétlődik
viz:        ld (iy), S_VIZ
            ld (iy + 1), 0
            ld hl, (taj_y)
            ld de, VIZ_TETO
            or a
            sbc hl, de
            ld c, 0                     ; C = hány sorral kezdődik lejjebb
            jr nc, .tele
            ld a, l
            neg
            ld c, a
            inc h
            jp nz, kov                  ; már nem látszik
            cp 240
            jp nc, kov
            ld l, 0
.tele:      ld a, c
            add a, KP_Y
            ld (iy + 3), a
            ld a, 80h
            jr nc, .y8
            ld a, 88h
.y8:        ld (iy + 1), a
            ld (iy + 2), KP_X
            ld a, l
            and 1Fh
            ld l, a                     ; * 96
            ld h, 0
            ld d, h
            ld e, l
            add hl, hl
            add hl, de
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld (iy + 4), l
            ld a, (viz_ido)             ; 8 képkockánként a következő fázis
            rrca
            rrca
            rrca
            and 7
            rrca
            ld c, a
            and 80h
            or h
            ld (iy + 5), a
            ld a, c
            and 3
            ld c, a
            ld a, (vilagos)
            rrca
            rrca
            or c
            or VIZ_LAP
            ld (iy + 6), a
            jp kov
viz_ido:    db 0

; a Leviatán a víz alatt: másik rajz, az ágyúk szerint
fo_mozgo:   ld a, (fo_mer)
            or a
            ret z
            xor a
            ld hl, (fo_hp)
            inc l
            dec l
            jr z, .b
            ld a, 60h
.b:         inc h
            dec h
            jr z, .j
            add a, 30h
.j:         ld (iy - 2), a
            ld (iy - 3), 0
            ld (iy - 1), VIZ_LAP + 8
            ret
