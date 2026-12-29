; ---- a LEVEL CLEAR alatt: DESTROYED n%, felpörög, aztán a szöveges értékelés betűnként; a pályák saját részében
;      A betűk a sprite-lapra (0.) rajzolódnak, a már nem használt fázisokra; soronként 5 sprite, 15 betű.
ER_Y        equ 132
ER_Y2       equ 156
ertekel:    ld a, (allapot)
            cp 3
            ret nz
            ld hl, er_kesz          ; amíg nincs kész, a tűz nem ugrik tovább
            ld a, (hl)
            or a
            jp nz, .rak
            ld a, 30
            ld (vege_t), a
            ld hl, er_t
            ld a, (hl)
            inc (hl)
            jr nz, .t
            dec (hl)
.t:         cp 39
            ret c
            jp z, .oszt
            cp 50
            jr nc, .ir
            sub 40                  ; képkockánként egy fázis törlése
            call er_faz
            ld h, a
            ld l, 0
            ld d, h
            ld e, 1
            xor a
            call lap
            ld bc, 255
            ld (hl), 88h
            ldir
            jp er_lap
.ir:        push af
            call .rak
            pop af
            sub 50
            cp 14
            jr nc, .szam
            ld c, a                 ; DESTROYED és a százalékjel
            ld hl, er_cim
            jp er_ir
.szam:      ld a, (er_n)            ; 0-tól a végeredményig
            ld hl, er_cel
            cp (hl)
            jr z, .kesz
            call .szamol
            ld hl, er_n
            inc (hl)
            ret
.kesz:      ld hl, er_b
            inc (hl)
            jr z, .elso
            bit 7, (hl)
            jr nz, .szamol          ; szünet; a végeredmény is kiíródik
            ld c, (hl)              ; az értékelés következő betűje
            dec c
            ld hl, (er_sz)
            ld b, 0
            add hl, bc
            ld a, (hl)
            inc a
            jr nz, .betu
            inc a
            ld (er_kesz), a
            ret
.betu:      dec a
            ld b, a
            ld a, (er_be)
            add a, c
            ld c, a
            ld a, b
            jp er_betu
.elso:      ld hl, er_t2            ; melyik szöveg: az első, amelyiknek a határát eléri
.ker:       ld a, (er_cel)
            cp (hl)
            inc hl
            jr nc, .ez
            ld bc, 5
            add hl, bc
            ld a, 255
            ld b, a
            cpir
            jr .ker
.ez:        cp 100
            jr nz, .nj
            push hl
            call er_jutalom
            pop hl
.nj:        ld de, er_be            ; első hely, X, három szín
            ld bc, 5
            ldir
            ld (er_sz), hl
            ret
; 100 * lelőtt / összes, legfeljebb 100
.oszt:      ld de, (er_lott)
            ld hl, 0
            ld b, 100
.o1:        add hl, de
            djnz .o1
            ld de, (er_ossz)
            ld bc, 6400h
.o2:        or a
            sbc hl, de
            jr c, .o3
            inc c
            djnz .o2
.o3:        ld a, c
            ld (er_cel), a
            ret
; a szám a 10-13. helyre
.szamol:    ld bc, 0B0Bh            ; a 11. jel a szóköz
            ld a, (er_n)
            cp 100
            jr c, .tiz
            ld bc, 100h
            sub 100
            jr .egy
.tiz:       cp 10
            jr c, .egy
            ld c, 0
.t1:        inc c
            sub 10
            cp 10
            jr nc, .t1
.egy:       or a                    ; a tízesek csak akkor, ha változnak
            jr nz, .e1
            push af
            push bc
            ld a, b
            ld c, 10
            call er_betu
            pop bc
            ld a, c
            ld c, 11
            call er_betu
            pop af
.e1:        ld c, 12
            jp er_betu
; a tíz sprite a helyére
.rak:       ld b, 9
.r:         ld a, b
            ld c, ER_Y
            ld d, 64
            cp 5
            jr c, .r1
            ld c, ER_Y2
            sub 5
            ld hl, er_x
            ld d, (hl)
.r1:        ld e, a                 ; X = D + 24 * A
            add a, a
            add a, e
            add a, a
            add a, a
            add a, a
            add a, d
            ld d, a
            ld a, b                 ; 0-5. és 10-13. sprite
            cp 6
            jr c, .r2
            add a, 4
.r2:        ld l, a
            ld h, 0
            push hl
            add hl, hl
            push de
            ld de, s_x
            add hl, de
            pop de
            ld (hl), d
            ld de, 32
            add hl, de
            ld (hl), c
            pop hl
            ld de, s_faz
            add hl, de
            ld a, b
            call er_faz
            and 3Fh
            ld (hl), a
            ld de, 16
            add hl, de
            ld (hl), 1
            add hl, de
            ld (hl), 1
            dec b
            jp p, .r
            ret
; A = hányadik -> A = a fázisa + 80h
er_faz:     cp 8
            jr c, .k
            add a, 3
.k:         add a, 80h + K_ELL
            ret
; HL = szöveg, C = hányadik betű, és ugyanaz a helye is
er_ir:      ld b, 0
            add hl, bc
            ld a, (hl)
; A = jel, C = hely (0-14 felül, 15-29 alul)
er_betu:    ld l, a
            ld h, 0
            ld d, h
            ld e, l
            add hl, hl              ; * 11
            add hl, hl
            add hl, de
            add hl, hl
            add hl, de
            ld de, er_betuk
            add hl, de
            push hl
            push bc
            xor a
            call lap
            pop bc
            ld a, c
            ld b, -1
.h:         inc b
            sub 3
            jr nc, .h
            add a, 3
            add a, a
            add a, a
            add a, 4 * 12           ; a 4. sortól
            ld e, a
            ld a, b
            call er_faz
            ld d, a
            pop hl
            ld bc, 12 * 256         ; B = sor, C = a felette lévő sor
.s:         push bc
            ld a, b
            dec a
            jr z, .alja
            ld a, (hl)
            inc hl
.alja:      ld (er_sor), a          ; a jel alatti sorban csak az árnyék
            push hl
            ld hl, er_szin
            ld a, b
            cp 9
            jr nc, .sz
            inc hl
            cp 5
            jr nc, .sz
            inc hl
.sz:        ld h, (hl)              ; H = szín, L = a jel, C = az árnyéka
            ld a, (er_sor)
            ld l, a
            srl c
            ld b, 4
            ld a, h
            and 0Fh
            ld ixl, a
            ld a, h
            and 0F0h
            ld h, a
.p:         ld a, 88h
            sla c                   ; előbb az árnyék, rá a jel
            jr nc, .p1
            and 0Fh
.p1:        sla c
            jr nc, .p2
            and 0F0h
.p2:        sla l
            jr nc, .p3
            and 0Fh
            or h
.p3:        sla l
            jr nc, .p4
            and 0F0h
            or ixl
.p4:        ld (de), a
            inc de
            djnz .p
            ld hl, 8
            add hl, de
            ex de, hl
            pop hl
            pop bc
            ld a, (er_sor)
            ld c, a
            djnz .s
er_lap:     ld a, 3
            jp lap
; a fokozat szerinti jutalom kiírása és jóváírása a 100%-ért: 10000, 15000, 20000
er_jutalom: ld a, (n_pont)
            ld hl, er_100 + 10
            or a
            jr z, .p
            inc hl
            ld (hl), 5
            dec a
            jr z, .p
            ld (hl), a              ; 2, 0 (A = 1)
            dec (hl)
            dec hl
            ld (hl), 2
.p:         ld b, 100
            jp pontok
er_t:       db 0
er_n:       db 0                    ; ahol a pörgés tart
er_cel:     db 0                    ; százalék
er_b:       db -20                  ; ennyi képkocka szünet a szám után
er_kesz:    db 0
er_sor:     db 0
er_ossz:    dw 0
er_lott:    dw 0
er_sz:      dw 0
er_be:      db 0                    ; az értékelés első betűjének helye
er_x:       db 60
er_szin:    db 0FFh, 0BBh, 33h
            include "build/ertekel.inc"
