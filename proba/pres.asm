; ============================================================================
; pres.asm - a 4. pálya: prések, amik közt át kell suhanni, és a futószalagon utazó löveg
; A két présfajta felváltva csukódik; a képük mozgó csempe (elo.asm), a helyük a cella.asm térképén: 1, 2.
; ============================================================================
PR_CSATT    equ 1                   ; a 17. (és a másiknak az 1.) ütem
; a mozgó csempék után, képkockánként
presek:     call elo
            ld a, (fo)
            or a
            ret nz
            ld a, (el_db)           ; nyolc képkockánként egy ütem
            or a
            jr nz, .n
            ld a, (pr_a)
            ld d, a
            ld a, (pr_b)
            ld e, a
            ld hl, pr_ut
            ld a, (hl)
            inc a
            and 31
            ld (hl), a
            call .hely
            ld (pr_a), a
            ld c, a
            ld a, (pr_ut)
            add a, 16
            and 31
            call .hely
            ld (pr_b), a
            ld b, a
            ld a, c                 ; csak akkor öl, ha előtte is, most is zárva van
            and d
            cp 7
            ld l, 0
            jr nz, .a0
            inc l
.a0:        ld a, b
            and e
            cp 7
            jr nz, .b0
            set 1, l
.b0:        ld a, l
            ld (pr_zart), a
            ld a, (pr_ut)           ; csattanás, ha van a képen
            and 15
            cp PR_CSATT
            call z, .hang
.n:         ld a, (pr_zart)
            or a
            ret z
            ld a, (finom)
            or a
            ret z
            ld ix, lov              ; a zárt prés megfogja a lövést
            ld iy, s_be + S_LOV
            ld b, N_LOV
.l:         push bc
            ld a, (ix)
            or a
            jr z, .k
            ld a, (ix + 2)
            sub 15
            jr c, .k
            ld c, a
            ld a, (ix + 1)
            sub 12
            ld b, a
            call .zart
            jr z, .k
            ld (ix), 0
            ld (iy), 0
.k:         ld de, L_MERET
            add ix, de
            inc iy
            pop bc
            djnz .l
            ld a, (allapot)
            or a
            ret nz
            ld a, (haj_x)
            sub 12
            ld b, a
            ld a, (haj_y)
            sub 18
            ld c, a
            push bc
            call .zart
            pop bc
            jp nz, serules
            ld a, c
            add a, 10
            ld c, a
            ld a, b
            sub 6
            ld b, a
            push bc
            call .zart
            pop bc
            jp nz, serules
            ld a, b
            add a, 12
            ld b, a
            call .zart
            jp nz, serules
            ret
.zart:      call kr_cella
            ld hl, pr_zart
            and (hl)
            ret
.hely:      ld hl, .t
            add a, l
            ld l, a
            jr nc, .h
            inc h
.h:         ld a, (hl)
            ret
.t:         db 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 2, 1, 2, 4, 7, 7, 7, 7, 7, 7, 5, 3, 1, 0, 0, 0, 0, 0, 0
.hang:      ld a, (pr_ut)           ; melyik csukódik: 17 -> 1. fajta
            and 16
            ld c, 55h
            jr nz, .h1
            ld c, 0AAh
.h1:        ld b, 0
            push bc
            ld c, 24                ; a kép tetejétől 14 tömbsor
            call kr_cella
            pop bc
            ld hl, (kr_m)
            ld b, 14 * 3
.k1:        ld a, (hl)
            and c
            ld a, EFF_PRES
            jp nz, hg_effekt
            inc hl
            djnz .k1
            ret

pr_kezd:    xor a
            ld (pr_ut), a
            ld (pr_a), a
            ld (pr_b), a
            ld (pr_zart), a
            jp elo_kezd
pr_ut:      db 0
pr_a:       db 0                    ; a két présfajta mostani képe (0 nyitva .. 7 zárva)
pr_b:       db 0
pr_zart:    db 0                    ; b0, b1: most öl
kr_m:       dw kr_ures
kr_s:       db 0
kr_o:       db 0
kr_ures:    ds 3

; 6: löveg a futószalagon: a talajjal együtt gördül, és fél képponttal jobbra viszi a szalag
sajat_mozg: ld a, (ix + 5)
            or a
            jr nz, .n
            inc (ix + 5)
            ld a, (ix + 3)
            add a, 4
            ld (ix + 3), a
.n:         ld a, (ido)
            rrca
            jr c, .y
            inc (ix + 2)
            ld a, (ix + 2)
            cp 204
            ccf
            ret c
.y:         ld a, (ix + 3)
            inc a
            or a
            ret
