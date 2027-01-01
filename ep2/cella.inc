; ---- a 2. és a 4. pályán: a tájban lévő 16 x 16-os tömbök térképe (2 bit tömbönként, 16 képsoronként 3 bájt) -----------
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
