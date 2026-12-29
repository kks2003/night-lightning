; ---- a ranglista mozgása: a sorok berepülése, villámok, átrepülő gépek. A többi ranglistától külön utazik, az első pálya
;      fájljában (a bemondás előtti üres 8 KB-ban), mögötte a fejléc villámfényes képe. A tabla tölti be minden megjelenéskor,
;      ezért a változói mindig a kezdőértékükről indulnak.
;      A kész kép két példányban van meg: 6-7. lap a rendes, 0-1. lap a villámfényes; a kártya egy regiszterrel vált köztük.
AN_LEP      equ 5                   ; ennyi képkockánként indul a következő sor
AN_UT       equ 7                   ; és ennyi alatt ér be
AN_VEG      equ 7 * AN_LEP + AN_UT

; a kép a 0-1. lapra, a tetejére a villámfényes fejléc
an_masik:   ld a, 4
            call lap
            ld hl, an_par
            ld de, FV_PAR
            ld bc, 9
            ldir
            di
            ld a, 0Ch
            call fv
            ld hl, 0
            ld de, AN_TAR + 8
            ld a, 16h
            jp an_masol
an_par:     db 0, 0, 0, 0, 80h, 1, 0, 78h, 0    ; cél, forrás, hossz

; a sorok felváltva balról és jobbról csúsznak be a 0-1. lapról; tűzre mind a helyére kerül
an_sorok:   xor a
.f:         push af
            call kocka
            call bemenet
            ld a, (uj_gomb)
            and 28h
            jr nz, .mind
            pop af
            push af
            ld c, a                 ; C = az idő, B = a sor
            ld b, 0
.s:         ld a, c
            cp AN_UT
            jr nc, .n
            push bc
            ld e, a
            ld d, 0
            ld hl, an_x_t
            add hl, de
            cp AN_UT - 1
            ld c, (hl)
            push af
            ld a, b
            call an_sor
            pop af
            ld a, EFF_TALAL
            call z, hg_effekt
            pop bc
.n:         inc b
            ld a, c
            sub AN_LEP
            ld c, a
            jr c, .ny
            ld a, b
            cp SC_DB
            jr nz, .s
.ny:        pop af
            inc a
            cp AN_VEG
            jr nz, .f
            jp cim_lapok
.mind:      pop af
            xor a
.m:         push af
            ld c, 0
            call an_sor
            pop af
            inc a
            cp SC_DB
            jr nz, .m
            jp cim_lapok
an_x_t:     db 96, 64, 40, 22, 10, 3, 0
; A = a sor, C = még ennyi bájtra van a helyétől
an_sor:     push af
            call sor_de
            pop af
            and 1
            ld (an_ir), a
            ld a, c
            ld (an_x), a
            ld a, 255
            ld (an_lp), a
            ex de, hl
            ld b, 11
.l:         push bc
            push hl
            ld a, h
            rlca
            rlca
            and 1                   ; a kép alsó vagy felső 128 sora
            ld e, a
            ld a, (an_lp)
            cp e
            jr z, .jo
            ld a, e
            ld (an_lp), a
            push af
            call lap
            pop af
            add a, 6
            call lap3
.jo:        res 6, h
            ld d, h
            ld e, l
            set 6, d
            ld a, (an_x)
            ld c, a
            ld a, (an_ir)
            or a
            jr z, .bal
            ld a, e
            add a, c
            ld e, a
            jr .m
.bal:       ld a, l
            add a, c
            ld l, a
.m:         ld a, 128
            sub c
            ld c, a
            ld b, 0
            ldir
            pop hl
            ld c, 128
            add hl, bc
            pop bc
            djnz .l
            ret
an_ir:      db 0
an_x:       db 0
an_lp:      db 0

; egy képkocka a kész táblázattal
an_kocka:   call kocka
            ld hl, (an_fut)
            jp (hl)
an_fut:     dw an_vart
an_var:     db 1
an_ev:      db 0
an_t:       db 0
an_p:       dw 0
; két esemény között
an_vart:    ld hl, an_var
            dec (hl)
            ret nz
            ld hl, an_ev
            ld a, (hl)
            inc a
            cp AN_EV_DB
            jr c, .u
            xor a
.u:         ld b, (hl)
            ld (hl), a
            ld l, b
            ld h, 0
            add hl, hl
            ld de, an_ev_t
            add hl, de
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld (an_p), hl
            xor a
            ld (an_t), a
            ld de, vi_nagy
            sbc hl, de
            jr z, .nagy
            ld hl, (an_p)
            ld de, jel_t
            or a
            sbc hl, de
            ld hl, vi_kep
            jr c, .k
            call veletlen           ; egy átrepülés
            and 63
            add a, 104
            ld (j_cx), a
            ld hl, jelenet
.k:         ld (an_fut), hl
            ret
.nagy:      call vi_ut
            ld hl, vi_kep
            ld (an_fut), hl
            ld a, EFF_DORGES
            jp hg_effekt
an_kesz:    ld hl, an_vart
            ld (an_fut), hl
            call veletlen
            and 63
            add a, 45
            ld (an_var), a
            jp sprite_el
an_ev_t:    dw vi_nagy, vi_tavol, jel_vadasz, vi_nagy, vi_tavol, jel_futas, vi_nagy, jel_egy
AN_EV_DB    equ ($ - an_ev_t) / 2

; a villám: képkockánként melyik kép látszik (0: a villámfényes, vele a lecsapó villám), és az ég színe
vi_nagy:    db 0, 55h, 0, 55h, 3, 0, 3, 0, 0, 51h, 0, 55h, 0, 51h, 3, 0, 3, 0, 3, 0, 0, 11h, 0, 01h, 3, 0, 3, 0, 255
vi_tavol:   db 3, 01h, 3, 11h, 3, 01h, 3, 0, 3, 0, 3, 0, 3, 01h, 3, 11h, 3, 01h, 3, 01h, 3, 0, 3, 0, 255
            assert vi_nagy < vi_tavol && vi_tavol < jel_t
vi_kep:     ld hl, (an_p)
            ld b, (hl)
            inc b
            jr z, an_kesz
            dec b
            inc hl
            ld c, (hl)
            inc hl
            ld (an_p), hl
            push bc
            ld hl, (vi_elozo)       ; a sprite-ok a következő képpel jelennek meg, ezért a kép és az ég is egyet vár
            ld (vi_elozo), bc
            ld a, l
            out (60h), a
            add a, a                ; a keret bitjei eggyel feljebb vannak
            out (0), a
            ld b, h
            ld a, 0A4h
            call ki_reg
            pop bc
            ld a, b
            or a
            ld a, 1
            jr z, .b
            xor a
.b:         ld hl, s_be
            ld b, VI_DB
.k:         ld (hl), a
            inc hl
            djnz .k
            ld hl, s_faz            ; a két rajza váltakozik
            ld b, VI_DB
.f:         ld a, (hl)
            sub K_VIL
            xor 1
            add a, K_VIL
            ld (hl), a
            inc hl
            djnz .f
            ret
vi_elozo:   dw 300h
; véletlen út fentről lefelé, a feliratok mögött
VI_DB       equ 10
vi_ut:      call veletlen
            and 7Fh
            add a, 60
            ld c, a                 ; C = itt tart
            ld b, 0
.k:         call veletlen
            and 3
            jr z, .le
            cp 3
            jr z, .le
            dec a
            jr z, .jobb
            ld a, c                 ; balra le
            cp 65
            jr c, .j
.b:         ld e, a
            sub 24
            ld c, a
            ld d, K_VIL + 4
            jr .ki
.jobb:      ld a, c
            cp 176
            jr nc, .b
.j:         add a, 24               ; jobbra le
            ld e, a
            ld c, a
            ld d, K_VIL + 2
            jr .ki
.le:        ld a, c
            add a, 12
            ld e, a
            ld d, K_VIL
.ki:        ld a, b                 ; E = X, D = fázis, B = hányadik
            add a, a
            add a, b
            ld l, a
            add a, a
            add a, l
            add a, l
            add a, l
            add a, l
            add a, l                ; * 21
            add a, 61
            ld ix, s_x
            push de
            push bc
            ld c, b
            ld b, 0
            ld hl, s_faz
            add hl, bc
            ld (hl), d
            ld hl, s_elo
            add hl, bc
            ld (hl), 0
            add ix, bc
            add ix, bc
            ld (ix), e
            ld (ix + 1), 0
            ld (ix + 32), a
            ld (ix + 33), 0
            pop bc
            pop de
            inc b
            ld a, b
            cp VI_DB
            jr nz, .k
            ret

; átrepülő gépek alulról fölfelé: sebesség, idő, a kígyózás eltolása, darab; gépenként: fázis, X, Y, mikor robban fel
; (az első mindig a Wisp)
jel_t:
jel_vadasz: db 2, 170, 0, 4
            db 4, 0, 45, 0,  14, -26, -50, 36,  14, 0, -66, 58,  14, 26, -50, 80
jel_futas:  db 3, 134, 20, 6
            db 4, 0, -40, 0,  16, 0, 0, 0,  16, 0, 26, 0,  16, 0, 52, 0,  16, 0, 78, 0,  16, 0, 104, 0
jel_egy:    db 3, 100, 0, 1
            db 4, 0, 0, 0
J_LOV       equ 8                   ; a lövés sprite-ja
jelenet:    ld ix, (an_p)
            ld hl, an_t
            inc (hl)
            ld a, (hl)
            cp (ix + 1)
            jp nc, an_kesz
            ld e, a                 ; Y = 290 - idő * sebesség
            ld d, 0
            ld b, (ix)
            ld hl, 290
.y:         or a
            sbc hl, de
            djnz .y
            ld (j_y), hl
            ld a, (ix + 2)
            ld (j_el), a
            xor a
            ld (s_be + J_LOV), a
            ld (j_n), a
            ld (j_cel), a
            ld b, (ix + 3)
            ld de, 4
            add ix, de
.g:         push bc
            call .gep
            pop bc
            ld de, 4
            add ix, de
            ld hl, j_n
            inc (hl)
            djnz .g
            ld hl, j_wx             ; a Wisp a következő célja alá húzódik
            ld a, (j_cel)
            sub (hl)
            ret z
            jp m, .ba
            inc (hl)
            inc (hl)
            ret
.ba:        dec (hl)
            dec (hl)
            ret
.gep:       ld a, (j_n)
            ld b, a
            ld a, (j_el)
            ld c, a
            ld a, (an_t)
            add a, a
            inc b
.e:         dec b
            jr z, .e1
            sub c
            jr .e
.e1:        ld l, a
            ld h, high szinusz
            ld a, (j_n)
            or a
            ld a, (ix + 1)
            jr nz, .nw
            ld a, (j_wx)
.nw:        ld c, a
            ld a, (j_cx)
            add a, c
            add a, (hl)
            ld c, a                 ; C = X
            ld a, (ix + 2)
            ld e, a
            add a, a
            sbc a, a
            ld d, a
            ld hl, (j_y)
            add hl, de              ; HL = Y
            ld a, (an_t)
            rrca
            rrca
            and 1
            add a, (ix)
            ld b, a                 ; B = fázis
            ld a, (ix + 3)
            or a
            jr z, .ki
            ld e, a
            ld a, (an_t)
            sub e
            jr nc, .rob
            neg                     ; A = ennyi van hátra
            ld e, a
            ld a, (j_cel)
            or a
            jr nz, .nc
            ld a, (ix + 1)          ; (a 0-s célnak 1 felel meg: ne a következő legyen)
            or a
            jr nz, .c
            inc a
            inc a
.c:         ld (j_cel), a
.nc:        ld a, e
            cp 13
            jr nc, .ki
            push hl
            push bc
            add a, a                ; a lövés 8 képponttal van lejjebb minden hátralévő képkockánként
            add a, a
            add a, a
            ld d, 0
            ld e, a
            add hl, de
            ld a, J_LOV
            ld b, K_PULSE + 2
            call .sprite
            pop bc
            pop hl
            ld a, (an_t)
            add a, 12
            cp (ix + 3)
            ld a, EFF_LOVES
            call z, .hang
            jr .ki
.rob:       ld e, a
            jr nz, .r0
            ld a, EFF_ROBBAN
            call .hang
.r0:        ld a, e
            ld b, K_ROB
.r:         sub 5
            jr c, .ki
            inc b
            jr .r
.ki:        ld a, b
            cp K_ROB + 3
            ld a, (j_n)
            jr nc, .el
; A = sprite, C = X, HL = Y, B = fázis; csak ha a képen van
.sprite:    push af
            ld a, h
            or a
            jr nz, .nincs
            pop af
            push af
            push de
            push hl
            ld e, a
            ld d, 0
            ld hl, s_faz
            add hl, de
            ld (hl), b
            ld hl, s_elo            ; a betűk mögött
            add hl, de
            ld (hl), d
            ld hl, s_be
            add hl, de
            ld (hl), 1
            ld hl, s_x
            add hl, de
            add hl, de
            ld (hl), c
            inc hl
            ld (hl), 0
            ld de, 31
            add hl, de
            pop de
            ld (hl), e
            inc hl
            ld (hl), 0
            ex de, hl
            pop de
            pop af
            ret
.nincs:     pop af
.el:        push de
            push hl
            ld e, a
            ld d, 0
            ld hl, s_be
            add hl, de
            ld (hl), d
            pop hl
            pop de
            ret
.hang:      push hl
            push de
            push bc
            push ix
            call hg_effekt
            pop ix
            pop bc
            pop de
            pop hl
            ret
j_y:        dw 0
j_cx:       db 0
j_wx:       db 0
j_cel:      db 0
j_el:       db 0
j_n:        db 0
