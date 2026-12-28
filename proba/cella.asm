; cella.asm - a 2. és a 4. pályán: a tájban lévő 16 x 16-os tömbök térképe (2 bit tömbönként, 16 képsoronként 3 bájt)
K_MASZK     equ PALYA + 0E80h

; B, C = képpont a képen -> A, Z: 0 semmi, 1 törhető, 2 tükör; (kr_m), (kr_s), (kr_o) a tömb helye; DE, HL elromlik
kr_cella:   ld hl, finom
            ld a, c
            sub (hl)
            jr c, .nem
            rrca
            rrca
            rrca
            and 1Fh
            ld hl, sor
            add a, (hl)
            and 0FEh
            ld (kr_s), a
            ld d, a
            and 7Eh
            ld l, a
            srl a
            add a, l
            add a, low K_MASZK
            ld l, a
            ld a, high K_MASZK
            adc a, 0
            ld h, a
            bit 7, d
            jr z, .f
            set 5, h
.f:         ld a, b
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
            add a, l                ; (egy bejegyzés nem lép át lapot: 0E80h + 3 * 64)
            ld l, a
            ld (kr_m), hl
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
