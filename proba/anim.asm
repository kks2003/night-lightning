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
            call jel_uj             ; egy átrepülés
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
            add a, 30
            ld (an_var), a
            jp sprite_el
an_ev_t:    dw vi_nagy, vi_tavol, jel_t, jel_t, vi_nagy, jel_t, vi_tavol, jel_t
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

; ---- átrepülő gépek: sorban következnek, az első véletlen, és mindegyik jöhet tükrözve is
; egy repülés: idő, a véletlen eltolás maszkja (80h: függőlegesen), aztán csapatok, a végén 0. Egy csapat: darab, ennyi képkockánként indul a következő
; ugyanazon az úton, fázis, honnan X, Y (2 képpontban a kép közepétől), sebesség X, Y (fél képpont), a hullámzás X, Y, a sebessége,
; honnan indul, gépenként mennyivel arrébb, mikor robban (0: soha, 255: ő a vadász: a következő célja alá húzódik).
; Összesen legfeljebb 15 gép
            macro CSAPAT db_, kesik, faz, x0, y0, vx, vy, hx, hy, hs, h0, hl_, rob
            db db_, kesik, faz, x0, y0, vx, vy, hx, hy, hs, h0, hl_, rob
            endm
J_MERET     equ 13
W           equ 4                   ; a Wisp, a szilánk, a gyűrű
SZ          equ 14
GY          equ 16
jel_t:      dw jel_vadasz, jel_kigyo, jel_ek, jel_futas, jel_ollo, jel_egy, jel_kor, jel_oszlop, jel_ivek
J_DB        equ ($ - jel_t) / 2
jel_vadasz: db 170, 63              ; három szilánk menekül fölfelé, a Wisp egyenként lelövi őket
            CSAPAT 1, 0, W, 0, 105, 0, -4, 0, 0, 0, 0, 0, 255
            CSAPAT 1, 0, SZ, -36, 60, 0, -4, 1, 0, 2, 0, 0, 40
            CSAPAT 1, 0, SZ, 0, 52, 0, -4, 1, 0, 2, 60, 0, 66
            CSAPAT 1, 0, SZ, 36, 60, 0, -4, 1, 0, 2, 120, 0, 92
            db 0
jel_kigyo:  db 205, 63 | 80h              ; oldalról oldalra kígyózik a gyűrűk sora, a végén a Wisp
            CSAPAT 7, 9, GY, -84, -10, 5, 0, 0, 2, 3, 0, 0, 0
            CSAPAT 1, 0, W, -128, 70, 5, -2, 0, 1, 3, 0, 0, 0
            db 0
jel_ek:     db 175, 63              ; ék felülről, a Wisp szembe megy vele
            CSAPAT 1, 0, W, 0, 85, 0, -2, 0, 0, 0, 0, 0, 255
            CSAPAT 1, 0, SZ, 0, -70, 0, 4, 0, 0, 0, 0, 0, 40
            CSAPAT 1, 0, SZ, -15, -82, 0, 4, 0, 0, 0, 0, 0, 62
            CSAPAT 1, 0, SZ, 15, -82, 0, 4, 0, 0, 0, 0, 0, 84
            CSAPAT 1, 0, SZ, -30, -94, -1, 4, 0, 0, 0, 0, 0, 0
            CSAPAT 1, 0, SZ, 30, -94, 1, 4, 0, 0, 0, 0, 0, 0
            db 0
jel_futas:  db 175, 31              ; átlósan menekül a gyűrűk elől
            CSAPAT 1, 0, W, -70, 74, 5, -5, 1, 0, 4, 0, 0, 0
            CSAPAT 6, 9, GY, -84, 90, 5, -5, 1, 0, 4, 0, 0, 0
            db 0
jel_ollo:   db 200, 15              ; két sor keresztezi egymást
            CSAPAT 5, 10, SZ, -76, -72, 4, 4, 0, 0, 0, 0, 0, 0
            CSAPAT 5, 10, GY, 76, -78, -4, 4, 0, 0, 0, 0, 0, 0
            db 0
jel_egy:    db 120, 31              ; a Wisp egyedül, széles kanyarokkal
            CSAPAT 1, 0, W, 0, 78, 0, -6, 5, 0, 3, 0, 0, 0
            db 0
jel_kor:    db 205, 63              ; hat gyűrű kering a Wisp körül
            CSAPAT 1, 0, W, 0, 110, 0, -4, 0, 0, 0, 0, 0, 0
            CSAPAT 6, 0, GY, 0, 110, 0, -4, 3, 3, 3, 0, 43, 0
            db 0
jel_oszlop: db 210, 15              ; a két szélen szemben
            CSAPAT 5, 14, SZ, -48, -70, 0, 4, 1, 0, 3, 0, 0, 0
            CSAPAT 5, 14, GY, 48, 75, 0, -4, 1, 0, 3, 0, 0, 0
            db 0
jel_ivek:   db 200, 15              ; az egész képet átérő hullám lefelé, a Wisp a széléről vadászik
            CSAPAT 1, 0, W, 60, 80, 0, -1, 0, 0, 0, 0, 0, 255
            CSAPAT 8, 8, GY, 0, -74, 0, 3, 5, 0, 3, 0, 0, 0
            CSAPAT 1, 0, SZ, 30, -84, 0, 3, 1, 0, 3, 0, 0, 80
            db 0
; a következő repülés
jel_uj:     ld hl, j_melyik
            ld a, (hl)
            inc a
            jr nz, .k
            call veletlen           ; az első
            and 7
            ld hl, j_melyik
.k:         cp J_DB
            jr c, .j
            xor a
.j:         ld (hl), a
            add a, a
            ld e, a
            ld d, 0
            ld hl, jel_t
            add hl, de
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld (an_p), hl
            inc hl
            push hl
            call veletlen
            ld b, a
            pop hl
            and 1
            ld (j_tukor), a
            ld a, b
            rrca
            and 7Fh
            and (hl)
            ld c, a
            ld a, (hl)
            ld h, a
            and 7Fh
            rrca
            and 3Fh
            ld b, a
            ld a, c
            sub b
            add a, a                ; -maszk..maszk
            ld c, 0
            bit 7, h
            jr z, .x
            ld c, a
            xor a
.x:         ld (j_el), a
            ld a, c
            ld (j_ely), a
            ld hl, 0
            ld (j_cel), hl
            ret
J_LOV       equ 15                  ; a lövés sprite-ja
jelenet:    ld ix, (an_p)
            ld hl, an_t
            inc (hl)
            ld a, (hl)
            cp (ix)
            jp nc, an_kesz
            xor a
            ld (s_be + J_LOV), a
            ld (j_n), a
            ld h, a
            ld l, a
            ld (j_cel), hl
            inc ix
            inc ix
.cs:        ld b, (ix)              ; csapatonként
            inc b
            dec b
            ret z
            ld a, (an_t)
            ld (j_t), a
            ld a, (ix + 10)
            ld (j_h), a
.g:         push bc
            call .gep
            pop bc
            ld hl, j_n
            inc (hl)
            ld a, (j_h)             ; a hullámzás eltolása
            add a, (ix + 11)
            ld (j_h), a
            ld a, (j_t)             ; a következő később indul
            sub (ix + 1)
            jr nc, .t
            xor a                   ; (még az út elején, a képen kívül áll)
.t:         ld (j_t), a
            djnz .g
            ld de, J_MERET
            add ix, de
            jr .cs
; E előjeles, A előjel nélküli -> HL += E * A
.szor:      push af
            ld a, e
            add a, a
            sbc a, a
            ld d, a
            pop af
.sz:        srl a
            jr nc, .s0
            add hl, de
.s0:        ex de, hl
            add hl, hl
            ex de, hl
            or a
            jr nz, .sz
            ret
; egy irány: A = honnan, C = sebesség, B = a hullám nagysága, E = a hullám most -> HL
.irany:     push de
            ld l, a
            add a, a
            sbc a, a
            ld h, a
            add hl, hl
            add hl, hl              ; fél képpontban
            ld e, c
            ld a, (j_t)
            call .szor
            sra h
            rr l
            pop de
            ld a, b
            jr .szor
.gep:       ld a, (j_t)             ; a hullám
            ld b, (ix + 9)
            ld c, a
            ld a, (j_h)
            inc b
.h:         dec b
            jr z, .h1
            add a, c
            jr .h
.h1:        ld l, a
            ld h, high szinusz
            ld e, (hl)
            add a, 64
            ld l, a
            ld a, (hl)
            push af
            ld a, (ix + 3)
            ld c, (ix + 5)
            ld b, (ix + 7)
            call .irany
            ld a, (j_el)
            ld e, a
            ld a, 1
            call .szor
            ld de, 140
            add hl, de
            ld a, (j_tukor)
            or a
            jr z, .nt
            ex de, hl
            ld hl, 280
            or a
            sbc hl, de
.nt:        ld (j_x), hl
            pop af
            ld e, a
            ld a, (ix + 4)
            ld c, (ix + 6)
            ld b, (ix + 8)
            call .irany
            ld a, (j_ely)
            ld e, a
            ld a, 1
            call .szor
            ld de, 120
            add hl, de              ; HL = Y
            ld a, (an_t)
            rrca
            rrca
            and 1
            add a, (ix + 2)
            ld b, a                 ; B = fázis
            ld a, (ix + 2)
            cp W
            jp z, .wisp
            ld a, (ix + 12)
            or a
            jr z, .ki
            ld e, a
            ld a, (an_t)
            sub e
            jp nc, .rob
            neg                     ; A = ennyi van hátra
            push hl                 ; az első élő célpont
            ld hl, (j_cel)
            ld e, a
            ld a, h
            or l
            jr nz, .nc
            ld hl, (j_x)
            ld (j_cel), hl
            ld (j_vad), hl
.nc:        pop hl
            ld a, e
            cp 13
            jp nc, .ki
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
            cp (ix + 12)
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
            jp nc, .el
; A = sprite, (j_x) = X, HL = Y, B = fázis; csak ha a képen van
.sprite:    push af
            ld a, h
            or a
            jp nz, .nincs
            push hl
            ld hl, (j_x)
            ld de, -280
            add hl, de
            pop hl
            jp c, .nincs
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
            ld de, (j_x)
            ld (hl), e
            inc hl
            ld (hl), d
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
; a Wisp: ha vadászik, a célja alá húzódik; oldalra repülve dől
.wisp:      push hl
            ld a, (an_t)
            dec a
            jr nz, .w1
            ld hl, (j_x)            ; innen indul
            ld (j_wx), hl
            ld (j_vad), hl
.w1:        ld de, (j_wx)
            ld hl, (j_x)
            ld a, (ix + 12)
            inc a
            jr nz, .w3
            ld hl, (j_vad)          ; legfeljebb 3 képpontot lép
            or a
            sbc hl, de
            ld a, l
            jp m, .wb
            cp 3
            jr c, .w2
            ld a, 3
            jr .w2
.wb:        cp -3
            jr nc, .w2
            ld a, -3
.w2:        ld l, a
            add a, a
            sbc a, a
            ld h, a
            add hl, de
            ld (j_x), hl
.w3:        ld (j_wx), hl
            or a
            sbc hl, de              ; L = a lépése
            ld a, l
            ld c, 0
            add a, a
            jr z, .wk
            jr c, .wj
            ld c, 2
            cp 6
            jr c, .wk
            ld c, 4
            jr .wk
.wj:        ld c, -2
            cp -5
            jr nc, .wk
            ld c, -4
.wk:        ld a, b
            add a, c
            ld b, a
            pop hl
            jp .ki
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
j_x:        dw 0
j_wx:       dw 0
j_vad:      dw 0
j_cel:      dw 0
j_melyik:   db 255
j_tukor:    db 0
j_el:       db 0
j_ely:      db 0
j_n:        db 0
j_t:        db 0
j_h:        db 0
