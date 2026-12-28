; ============================================================================
; szikra.asm - a 3. pályától: a főellenség mögött mozgó csillanások (hullám, parázs, kisülés) a TVC saját képén.
; Egy darab 4 x 2 képpont; a helyét a háttérkép másolatából törli.
; ============================================================================
            IF RESZ == 4
SZK_N       equ 6
SZK_LEP     equ -2                  ; parázs: fölfelé
            ELSE
SZK_N       equ 6
SZK_LEP     equ 3
            ENDIF
szikra:     ld a, 90h
            out (2), a
            ld a, (hatter_lap)
            or a
            jr nz, .l
            ld a, L_HATTER          ; még nem volt háttércsere
.l:         call lap3
            ld ix, szk
            ld b, SZK_N
.k:         push bc
            ld a, (ix + 1)          ; a régi helyén a háttér
            call .cim
            ex de, hl
            ld h, d
            ld l, e
            set 6, h                ; 0C000h-n a másolat
            ldi
            ldi
            ld bc, 62
            add hl, bc
            ex de, hl
            add hl, bc
            ex de, hl
            ldi
            ldi
            ld a, (ix + 1)
            add a, SZK_LEP
            cp 238
            jr c, .y
            call veletlen           ; kifutott: új oszlop
            and 3Fh
            cp 46
            jr c, .x
            sub 32
.x:         ld (ix), a
            IF SZK_LEP > 0
            xor a
            ELSE
            ld a, 236
            ENDIF
.y:         ld (ix + 1), a
            call .cim
            ld a, (ix + 2)
            ld (hl), a
            inc hl
            ld a, (ix + 3)
            ld (hl), a
            ld de, 63
            add hl, de
            ld a, (ix + 4)
            ld (hl), a
            inc hl
            ld a, (ix + 5)
            ld (hl), a
            ld de, 6
            add ix, de
            pop bc
            djnz .k
            ld a, L_PALYA
            call lap3
            ld a, 0B0h
            out (2), a
            ret
; A = sor, (ix) = oszlop -> HL
.cim:       ld h, a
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
SK          MACRO a, b              ; két képpont egy bájtja
            db ((a) >> 3 & 1) << 7 | ((a) >> 1 & 1) << 5 | ((a) >> 2 & 1) << 3 | ((a) & 1) << 1 | ((b) >> 3 & 1) << 6 | ((b) >> 1 & 1) << 4 | ((b) >> 2 & 1) << 2 | ((b) & 1)
            ENDM
szk:
            IF RESZ == 4
CSILL       MACRO x, y
            db x, y
            SK 0, 14
            SK 12, 0
            SK 0, 4
            SK 4, 0
            ENDM
            ELSEIF RESZ == 5
CSILL       MACRO x, y
            db x, y
            SK 0, 13
            SK 0, 0
            SK 0, 15
            SK 0, 0
            ENDM
            ELSE
CSILL       MACRO x, y
            db x, y
            SK 9, 11
            SK 11, 9
            SK 0, 3
            SK 3, 3
            ENDM
            ENDIF
            CSILL 3, 20
            CSILL 40, 62
            CSILL 21, 100
            CSILL 9, 142
            CSILL 33, 180
            CSILL 44, 218
