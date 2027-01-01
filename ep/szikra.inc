; ---- a főellenség mögött mozgó csillanások a NICK képén: egy darab 4 x 2 képpont. Ami alatta volt, azt megőrzi és visszateszi
SZK_N       equ 6
SZK_H       equ 10                      ; oszlop, sor, a rajza (4), ami alatta volt (4)
szikra_kezd:
            ld hl, szk_v                ; új pálya: a helyük elölről, még nincs mit visszatenni
            ld de, szk
            ld bc, SZK_N * SZK_H
            ldir
            xor a
            ld (szk_van), a
            ret
szikra:     push ix
            ld a, (lat_lap)
            out (0B2h), a
            ld a, (szk_van)
            or a
            jr z, .elso
            ld ix, szk + (SZK_N - 1) * SZK_H    ; fordított sorrendben vissza
            ld b, SZK_N
.v:         call .cim
            push ix
            pop de
            ex de, hl
            push bc
            ld bc, 6
            add hl, bc
            ldi
            ldi
            ex de, hl
            ld bc, 62
            add hl, bc
            ex de, hl
            ldi
            ldi
            ld bc, -SZK_H
            add ix, bc
            pop bc
            djnz .v
.elso:      ld a, 1
            ld (szk_van), a
            ld ix, szk
            ld b, SZK_N
.k:         ld a, (ix + 1)
            add a, SZK_LEP
            cp 238
            jr c, .y
            push bc
            call veletlen               ; kifutott: új oszlop
            pop bc
            and 3Fh
            cp 46
            jr c, .x
            sub 32
.x:         ld (ix), a
            IF SZK_LEP < 128
            xor a
            ELSE
            ld a, 236
            ENDIF
.y:         ld (ix + 1), a
            call .cim
            call .egy
            ld de, 63
            add hl, de
            inc ix
            inc ix
            call .egy
            ld de, SZK_H - 2
            add ix, de
            djnz .k
            pop ix
            ret
; két bájt: ami ott van, eltéve, és a rajz a helyére
.egy:       ld a, (hl)
            ld (ix + 6), a
            ld a, (ix + 2)
            ld (hl), a
            inc hl
            ld a, (hl)
            ld (ix + 7), a
            ld a, (ix + 3)
            ld (hl), a
            ret
.cim:       ld h, (ix + 1)
            ld l, 0
            srl h
            rr l
            srl h
            rr l
            set 7, h
            ld a, l
            add a, (ix)
            ld l, a
            ret nc
            inc h
            ret
szk_van:    db 0
szk:        ds SZK_N * SZK_H
