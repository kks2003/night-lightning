; ---- a befejezés és a menü képkockája: rétegek (vs_h, ennyi: rt_db), fölöttük vagy köztük a játék 16 sprite-ja (spr_alap-tól) --------
; a vs_meret szerinti rétegek és a 16 sprite mérete
ret_be:     ld hl, vs_meret
.m:         ld a, (hl)
            or a
            jr z, .mv
            push hl
            inc hl
            ld d, (hl)
            inc hl
            ld e, (hl)
            ld l, a
            call spr_meret
            pop hl
            inc hl
            inc hl
            inc hl
            jr .m
.mv:        ld b, 16
            ld a, (spr_alap)
            ld l, a
.s:         push bc
            ld de, 24 * 256 + 21
            call spr_meret
            pop bc
            inc l
            djnz .s
            ret
; a képkocka kiírása, megvárja
vs_var:     push bc
            push ix
            call vs_epit
            ld a, 1
            ld (kesz), a
.v:         ld a, (kesz)
            or a
            jr nz, .v
            IF RESZ == 6
            call lap_ir
            ENDIF
            pop ix
            pop bc
            ret
vs_epit:    ld hl, vs_h
            ld de, lista
            ld a, (rt_db)
            ld (lista_db), a
.r:         ld bc, 7
            ldir
            dec a
            jr nz, .r
            push de
            pop iy
            ld bc, 0
.s:         ld a, (spr_alap)
            add a, c
            ld (iy), a
            ld hl, s_be
            add hl, bc
            ld a, (hl)
            or a
            jr z, .ki
            ld hl, s_faz
            add hl, bc
            ld a, (hl)
            ld (iy + 4), b
            ld (iy + 5), a
            ld (iy + 6), 20h
            ld hl, s_x
            add hl, bc
            add hl, bc
            ld e, (hl)
            inc hl
            ld d, (hl)
            push hl
            ex de, hl
            add hl, hl
            ld de, KP_X - 48
            add hl, de
            ld (iy + 2), l
            ld a, h
            rlca
            rlca
            rlca
            rlca
            or 80h
            pop hl
            ld de, 31
            add hl, de
            ld e, a
            ld a, (hl)
            add a, KP_Y - 21
            ld (iy + 3), a
            jr nc, .y8
            set 3, e
.y8:        ld a, e
.ki:        ld (iy + 1), a
            call kov
            inc c
            ld a, c
            cp 16
            jr nz, .s
            ret
