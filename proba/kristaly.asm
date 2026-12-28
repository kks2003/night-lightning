; ============================================================================
; kristaly.asm - a 2. pálya kristálygátjai: 16 x 16 képpontos tömbök a tájban
; Törhető (1): három sebzés után szétrobban, a helyén a mélység látszik. Tükör (2): visszaveri a lövést.
; Mindkettő magas: a Wisp nekiütközik. Az Arc minden törhetőt szétráz a képen, alulról felfelé.
; A helyük 16 képsoronként 3 bájt, tömbönként 2 bit, a szakaszok adatai között.
; ============================================================================
K_MASZK     equ PALYA + 0E80h
KR_EREJE    equ 3
KR_N        equ 6

kristalyok: ld a, (fo)
            or a
            ret nz
            ld a, (feny)
            cp 40
            jr nz, .n
            ld a, 15
            ld (kr_arc), a
.n:         ld a, (finom)           ; térképváltás: ekkor nem szabad írni
            or a
            ret z
            ld a, 2                 ; képkockánként ennyi törhet, a többi a következőben
            ld (kr_keret), a
            call .razas
            ld ix, lov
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
            xor a
            ld (kr_volt), a
            ld a, (ix + 1)
            sub 12
            ld b, a
            ld a, (ix + 4)          ; a Pulse két szélét nézi, a többinek a közepét
            or a
            jr nz, .egy
            ld a, b
            sub 6
            ld b, a
            push bc
            call .proba
            pop bc
            ld a, b
            add a, 12
            ld b, a
.egy:       call .proba
            ld a, (kr_volt)
            or a
            jr z, .k
            ld (ix), 0
            ld (iy), 0
.k:         ld de, L_MERET
            add ix, de
            inc iy
            pop bc
            djnz .l
; a Wisp orra és két szárnya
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
            call kr_cella
            pop bc
            jp nz, serules
            ld a, c
            add a, 10
            ld c, a
            ld a, b
            sub 6
            ld b, a
            push bc
            call kr_cella
            pop bc
            jp nz, serules
            ld a, b
            add a, 12
            ld b, a
            call kr_cella
            jp nz, serules
            ret
; egy lövés egy pontja
.proba:     call kr_cella
            ret z
            ld hl, kr_volt
            ld (hl), 1
            dec a
            jr z, .torik
            ld a, (ix + 1)
            ld b, a
            ld a, (ix + 2)
            add a, 14
            ld c, a
            jp tukor
.torik:     ld hl, kr_lista
            ld b, KR_N
            ld a, (kr_s)
            inc a
            ld e, a
            ld a, (kr_o)
            ld d, a
.ker:       ld a, (hl)
            inc hl
            cp e
            jr nz, .m
            ld a, (hl)
            cp d
            jr z, .van
.m:         inc hl
            inc hl
            djnz .ker
            ld hl, kr_kov           ; új: a legrégebbi helyére
            ld a, (hl)
            add a, 3
            cp 3 * KR_N
            jr c, .kk
            xor a
.kk:        ld (hl), a
            ld hl, kr_lista
            add a, l
            ld l, a
            jr nc, .kh
            inc h
.kh:        ld (hl), e
            inc hl
            ld (hl), d
            inc hl
            ld (hl), 0
            dec hl
.van:       inc hl
            ld a, (hl)
            add a, (ix + 3)
            cp KR_EREJE
            jr nc, .vege
            ld (hl), a
            ld a, EFF_TALAL
            jp hg_effekt
.vege:      ld de, kr_keret
            ld a, (de)
            or a
            jr z, .varj
            dec a
            ld (de), a
            dec hl
            dec hl
            ld (hl), 0
            jp kr_tor
.varj:      ld (kr_volt), a         ; a lövés továbbmegy, a következő képkockában tör
            ret
; az Arc után: soronként végig, képkockánként legfeljebb két tömb
.razas:     ld a, (kr_arc)
            or a
            ret z
            xor a
            ld (kr_keret), a
            ld b, 2
.r:         push bc
            ld a, (kr_arc)
            add a, a
            add a, a
            add a, a
            add a, a
            sub 8
            ld c, a
            ld b, 0
            call kr_cella
            ld hl, (kr_m)
            ld bc, 3 * 256
.b:         ld a, (hl)
            and 55h
            jr nz, .talalt
            inc hl
            ld a, c
            add a, 8
            ld c, a
            djnz .b
            pop bc
            ld hl, kr_arc
            dec (hl)
            ret
.talalt:    ld (kr_m), hl
.o:         add a, a                ; melyik a négyből: a 6., 4., 2. vagy 0. bit
            jp m, .o2
            inc c
            inc c
            add a, a
            jr .o
.o2:        ld a, c
            ld (kr_o), a
            call kr_tor
            pop bc
            djnz .r
            ret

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

; a (kr_m), (kr_s), (kr_o) tömb eltűnik: a maszkból, a pályából és a két térképről
kr_tor:     ld a, (kr_o)
            rrca
            and 3
            inc a
            ld b, a
            ld a, 0FCh
.f:         rrca
            rrca
            djnz .f
            ld hl, (kr_m)
            and (hl)
            ld (hl), a
            ld a, (kr_s)
            call sor_cim
            ld a, (kr_o)
            ld e, a
            ld d, 0
            add hl, de
            xor a
            ld (hl), a
            inc hl
            ld (hl), a
            ld de, 23
            add hl, de
            ld (hl), a
            inc hl
            ld (hl), a
            ld a, (sor)
            ld e, a
            ld a, (kr_s)
            sub e
            ld e, a                 ; E = sor a látszó térképen; a készülőn eggyel lejjebb van
            ld a, (cel_lap)
            ld d, a
            xor 4
            call .lap
            inc e
            ld a, d
            call .lap
            dec e
; robbanás, ha van szabad gép-hely
            ld hl, ell
            ld b, N_ELL
.k:         ld a, (hl)
            or a
            jr z, .van
            ld a, E_MERET
            add a, l
            ld l, a
            jr nc, .kn
            inc h
.kn:        djnz .k
            jr .pont
.van:       ld (hl), 2
            inc hl
            ld (hl), a
            inc hl
            ld a, (kr_o)
            add a, a
            add a, a
            add a, a
            add a, 20
            ld (hl), a
            inc hl
            ld a, (finom)
            ld c, a
            ld a, e
            add a, a
            add a, a
            add a, a
            add a, c
            add a, 19
            ld (hl), a
.pont:      ld b, 1
            call pontok
            ld a, EFF_KRISTALY
            jp hg_effekt
; A = a térkép (0, 4), E = sor: két sor két-két cellája; D, E marad
.lap:       ld c, a
            ld a, e
            call .egy
            ld a, e
            inc a
.egy:       cp 30
            ret nc
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, (kr_o)
            or l
            ld l, a
            ld a, c
            add a, high TERKEP
            add a, h
            ld h, a
            ld (hl), 0
            inc l
            ld (hl), 0
            ret

; visszavert lövés: B = X, C = Y (sprite-koordináta); ha van szabad lövedék
tukor:      push ix
            ld ix, golyo
            ld de, G_MERET
            ld l, N_GOL
.k:         ld a, (ix)
            or a
            jr z, .van
            add ix, de
            dec l
            jr nz, .k
            jr .hang
.van:       ld (ix), 1
            ld (ix + 2), b
            ld (ix + 4), c
            call veletlen           ; kicsit oldalra: 40h-7Fh, bármelyik irányba
            ld l, a
            and 3Fh
            or 40h
            ld h, 0
            bit 7, l
            jr z, .j
            neg
            dec h
.j:         ld (ix + 5), a
            ld (ix + 6), h
            ld (ix + 7), 40h
            ld (ix + 8), 2
.hang:      pop ix
            ld a, EFF_TUKOR
            jp hg_effekt

kr_m:       dw kr_ures
kr_s:       db 0
kr_o:       db 0
kr_volt:    db 0
kr_arc:     db 0
kr_keret:   db 0
kr_kov:     db 0
kr_lista:   ds 3 * KR_N             ; sor + 1 (0: szabad), oszlop, eddigi sebzés
kr_ures:    ds 3
