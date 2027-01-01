; ---- a főellenség mögött mozgó csillanások: a kártya háttérrétegében hat kis téglalap, közepükön világosabb csík
;      rekeszek: 1: szín, 2-7, 8: szín, 9-14, 15: vége
SZK_N       equ 6
szikra_kezd:
            ld hl, szk_v                ; új pálya: a helyük elölről
            ld de, szk
            ld bc, SZK_N * 2
            ldir
            ld a, 15
            call hat_vege
            ld de, 1 * 256 + SZK_SZ1
            call .szin
            ld de, 8 * 256 + SZK_SZ2
            call .szin
            jr szikra.rajz
.szin:      ld a, 61h                   ; SET_COLOR
            out (0F8h), a
            ld a, d
            out (0F9h), a
            ld a, e
            out (0F9h), a
            ret
szikra:     ld hl, szk
            ld b, SZK_N
.k:         inc hl
            ld a, (hl)
            add a, SZK_LEP
            cp 238
            jr c, .y
            push bc
            push hl
            call veletlen               ; kifutott: új oszlop
            pop hl
            pop bc
            and 3Fh
            cp 46
            jr c, .x
            sub 32
.x:         dec hl
            ld (hl), a
            inc hl
            IF SZK_LEP < 128
            xor a
            ELSE
            ld a, 236
            ENDIF
.y:         ld (hl), a
            inc hl
            djnz .k
.rajz:      ld de, 2 * 256 + 0          ; D = az első rekesz, E = ennyivel beljebb
            ld bc, 12 * 256 + 2         ; szélesség, magasság
            call .hat
            ld de, 9 * 256 + 3
            ld bc, 6 * 256 + 1
.hat:       ld hl, szk
            ld a, SZK_N
.h:         push af
            ld a, 67h                   ; FILL_RECT: rekesz, felső bitek, X, Y, szélesség, magasság
            out (0F8h), a
            ld a, d
            out (0F9h), a
            push hl
            push bc
            push de
            ld a, (hl)                  ; X = KP_X + oszlop * 8 + E
            inc hl
            ld c, (hl)
            ld l, a
            ld h, 0
            ld d, h
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, de
            ld e, KP_X
            add hl, de
            ld a, c
            add a, KP_Y
            ld c, a
            sbc a, a                    ; Y 8. bitje
            and 8
            ld b, a
            ld a, h
            add a, a
            add a, a
            add a, a
            add a, a
            or b
            out (0F9h), a
            ld a, l
            out (0F9h), a
            ld a, c
            out (0F9h), a
            pop de
            pop bc
            pop hl
            ld a, b
            out (0F9h), a
            ld a, c
            out (0F9h), a
            inc hl
            inc hl
            inc d
            pop af
            dec a
            jr nz, .h
            ret
szk:        ds SZK_N * 2
