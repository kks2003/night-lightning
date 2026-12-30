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
an_t:       dw 0
an_l:       dw 0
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
            ld de, 0
            ld (an_t), de
            ld de, vi_nagy
            or a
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
; Az idő mindenhol 100%-os sebességnél, képkockában értendő, a J_SEB gyorsítja; an_t ennek a negyedeiben jár.
; egy repülés: ennyi idő után ér véget, amint kiürült a kép; a véletlen eltolás maszkja (80h: függőlegesen), aztán csapatok,
; a végén 0. Egy csapat: darab, ennyi képkockánként indul a következő ugyanazon az úton, fázis, honnan X, Y (2 képpontban a kép
; közepétől), sebesség X, Y (negyed képpont), a hullámzás X, Y, a sebessége, honnan indul, gépenként mennyivel arrébb,
; mikor robban (0: soha, 255: ő a vadász: a következő célja alá húzódik, és ha mind megvan, elrepül).
; Összesen legfeljebb 15 gép. A repuloteszt.py ellenőrzi: nem érnek egymáshoz, és senki nem tűnik el a kép közepén
            macro CSAPAT db_, kesik, faz, x0, y0, vx, vy, hx, hy, hs, h0, hl_, rob
            db db_, kesik, faz, x0, y0, vx, vy, hx, hy, hs, h0, hl_, rob
            endm
J_MERET     equ 13
W           equ 4                   ; a Wisp, a szilánk, a gyűrű
SZ          equ 14
GY          equ 16
jel_t:      dw jel_vadasz, jel_kigyo, jel_ek, jel_futas, jel_ollo, jel_egy, jel_kor, jel_oszlop, jel_ivek
J_DB        equ ($ - jel_t) / 2
jel_vadasz: db 120, 63              ; három szilánk menekül fölfelé, a Wisp egyenként lelövi őket
            CSAPAT 1, 0, W, 0, 122, 0, -4, 0, 0, 0, 0, 0, 255
            CSAPAT 1, 0, SZ, 0, 72, 0, -4, 0, 0, 0, 0, 0, 135
            CSAPAT 1, 0, SZ, -17, 80, 0, -4, 0, 0, 0, 0, 0, 180
            CSAPAT 1, 0, SZ, 17, 88, 0, -4, 0, 0, 0, 0, 0, 230
            db 0
jel_kigyo:  db 180, 31 | 80h        ; oldalról oldalra kígyózik a Wisp, mögötte a gyűrűk sora
            CSAPAT 1, 0, W, -84, -2, 5, 0, 0, 2, 3, 0, 0, 0
            CSAPAT 6, 20, GY, -109, -2, 5, 0, 0, 2, 3, 196, 0, 0
            db 0
jel_ek:     db 120, 63              ; ék felülről, a Wisp szembe megy vele
            CSAPAT 1, 0, W, 0, 75, 0, -2, 0, 0, 0, 0, 0, 255
            CSAPAT 1, 0, SZ, 0, -70, 0, 4, 0, 0, 0, 0, 0, 100
            CSAPAT 1, 0, SZ, -13, -82, 0, 4, 0, 0, 0, 0, 0, 138
            CSAPAT 1, 0, SZ, 13, -82, 0, 4, 0, 0, 0, 0, 0, 182
            CSAPAT 1, 0, SZ, -30, -94, -1, 4, 0, 0, 0, 0, 0, 0
            CSAPAT 1, 0, SZ, 30, -94, 1, 4, 0, 0, 0, 0, 0, 0
            db 0
jel_futas:  db 180, 15              ; átlósan menekül a gyűrűk elől
            CSAPAT 1, 0, W, -84, 80, 6, -6, 1, 0, 4, 0, 0, 0
            CSAPAT 5, 20, GY, -114, 110, 6, -6, 1, 0, 4, 176, 0, 0
            db 0
jel_ollo:   db 170, 15              ; két sor keresztezi egymást, egymás közein át
            CSAPAT 4, 40, SZ, -76, -72, 5, 5, 0, 0, 0, 0, 0, 0
            CSAPAT 4, 40, GY, 76, -85, -5, 5, 0, 0, 0, 0, 0, 0
            db 0
jel_egy:    db 60, 31               ; a Wisp egyedül, széles kanyarokkal
            CSAPAT 1, 0, W, 0, 78, 0, -8, 4, 0, 2, 0, 0, 0
            db 0
jel_kor:    db 120, 63              ; hat gyűrű kering a Wisp körül
            CSAPAT 1, 0, W, 0, 112, 0, -5, 0, 0, 0, 0, 0, 0
            CSAPAT 6, 0, GY, 0, 112, 0, -5, 3, 3, 3, 0, 43, 0
            db 0
jel_oszlop: db 150, 15              ; a két szélen szemben
            CSAPAT 5, 26, SZ, -48, -70, 0, 5, 1, 0, 3, 0, 0, 0
            CSAPAT 5, 26, GY, 48, 75, 0, -5, 1, 0, 3, 0, 0, 0
            db 0
jel_ivek:   db 170, 31              ; az egész képet átérő hullám lefelé
            CSAPAT 7, 21, GY, 0, -72, 0, 5, 4, 0, 2, 0, 0, 0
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
J_SEB       equ 5                   ; a repülés sebessége: 4 = 100%, 5 = 125%, 6 = 150% (a repuloteszt.py ezt is ellenőrzi)
J_WLEP      equ J_SEB / 2           ; a vadászó Wisp lépése
J_LOVIDO    equ 24                  ; legfeljebb ennyi ideig repül a lövés
J_LOV       equ 15                  ; a lövés sprite-ja
jelenet:    ld ix, (an_p)
            ld hl, (an_t)
            ld de, J_SEB
            add hl, de
            ld (an_t), hl
            srl h
            rr l
            srl h
            rr l
            ld (an_l), hl
            ld a, l                 ; vége, ha már senki sincs a képen
            sub (ix)
            ld a, h
            sbc a, 0
            jr c, .m
            ld a, (j_lat)
            or a
            jp z, an_kesz
.m:         ld hl, (j_cel)
            ld (j_volt), hl
            xor a
            ld (j_lat), a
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
            ld hl, (an_t)
            ld (j_t), hl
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
            ld hl, (j_t)            ; a következő később indul
            ld a, (ix + 1)
            ld de, 0
            add a, a
            rl d
            add a, a
            rl d
            ld e, a
            or a
            sbc hl, de
            jr nc, .t
            ld hl, 0                ; (még az út elején, a képen kívül áll)
.t:         ld (j_t), hl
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
; A = a hullám fázisa -> DE = 24 képpontos hullám, 16-od képpontban, a táblaelemek közt egyenesen: így nem ugrál
.hull:      ld c, a
            call .szin
            ld b, a
            ld a, c
            inc a
            call .szin
            sub b
            ld c, a
            ld a, b
            ld l, a
            add a, a
            sbc a, a
            ld h, a
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, c
            ld e, a
            add a, a
            sbc a, a
            ld d, a
            ld a, (j_f)
            or a
            jr z, .hq
            ld b, a
.ha:        add hl, de
            djnz .ha
.hq:        sra h
            rr l
            ex de, hl
            ret
.szin:      ld e, a
            and 63
            bit 6, e
            jr z, .sk
            neg
            add a, 64
.sk:        ld hl, .negyed
            add a, l
            ld l, a
            adc a, h
            sub l
            ld h, a
            ld a, (hl)
            bit 7, e
            ret z
            neg
            ret
; negyed szinuszhullám, 96
.negyed:    db 0, 2, 5, 7, 9, 12, 14, 16, 19, 21, 23, 26, 28, 30, 32, 35, 37, 39, 41, 43, 45, 47, 49, 51, 53, 55, 57, 59, 61, 63, 64, 66, 68, 70, 71, 73, 74, 76, 77, 78, 80, 81, 82, 84, 85, 86, 87, 88, 89, 90, 90, 91, 92, 93, 93, 94, 94, 95, 95, 95, 96, 96, 96, 96, 96
; egy irány: A = honnan, C = sebesség, B = a hullám nagysága, DE = a hullám most -> HL
.irany:     push de
            ld l, a
            add a, a
            sbc a, a
            ld h, a
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl              ; 16-od képpontban
            ld a, c
            ld e, a
            add a, a
            sbc a, a
            ld d, a
            push bc
            ld bc, (j_t)
.i:         srl b
            rr c
            jr nc, .i0
            add hl, de
.i0:        ex de, hl
            add hl, hl
            ex de, hl
            ld a, b
            or c
            jr nz, .i
            pop bc
            pop de
            ld a, b
            call .sz
            ld a, 4
.i1:        sra h
            rr l
            dec a
            jr nz, .i1
            ret
.gep:       ld a, (j_t)             ; a hullám
            ld e, a
            ld a, (j_t + 1)
            ld d, a
            ld hl, 0
            ld b, (ix + 9)
            inc b
            jr .h1
.h:         add hl, de
.h1:        djnz .h
            ld a, l
            and 7
            ld (j_f), a             ; két táblaelem közt nyolcadokban
            ld a, 3
.h2:        srl h
            rr l
            dec a
            jr nz, .h2
            ld a, (j_h)
            add a, l
            push af
            add a, 64
            call .hull
            pop af
            push de
            call .hull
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
            pop de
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
            ld a, (ido)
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
            ld a, (an_l + 1)
            or a
            ld a, 255               ; (rég volt)
            jp nz, .rob
            ld a, (an_l)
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
            cp J_LOVIDO
            jp nc, .ki
            push hl
            push bc
            ld d, a                 ; a lövés 5 képponttal van lejjebb minden hátralévő képkockánként
            add a, a
            add a, a
            add a, d
            ld d, 0
            ld e, a
            add hl, de
            ex de, hl               ; csak a Wisp fölött látszik
            ld hl, (j_wy)
            ld bc, -10
            add hl, bc
            or a
            sbc hl, de
            jr c, .nl
            ex de, hl
            ld a, (j_lovv)          ; most indult
            or a
            ld a, EFF_LOVES
            call z, .hang
            ld a, 1
            ld (j_lovv), a
            ld a, J_LOV
            ld b, K_PULSE + 2
            call .sprite
.nl:        pop bc
            pop hl
            jr .ki
.rob:       ld e, a
            jr nz, .r0
            ld a, EFF_ROBBAN
            call .hang
.r0:        xor a
            ld (j_lovv), a
            ld a, e
            ld b, K_ROB
.r:         sub 7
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
            ld a, 1
            ld (j_lat), a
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
; a Wisp: ha vadászik, a célja alá húzódik, a végén elrepül; oldalra repülve dől
.wisp:      ld a, (an_t)
            sub J_SEB
            ld e, a
            ld a, (an_t + 1)
            or e
            jr nz, .w1
            ld (j_wy), hl           ; innen indul
            ld de, (j_x)
            ld (j_wx), de
            ld (j_wr), de
            ld (j_vad), de
            ld (j_dol), a
.w1:        ld a, (ix + 12)
            inc a
            jr nz, .w3
            ld de, (j_volt)
            ld a, d
            or e
            jr nz, .wv
            ld a, (an_t)            ; (az első képkockán még nincs célja)
            sub J_SEB
            ld e, a
            ld a, (an_t + 1)
            or e
            jr z, .wv
            ld hl, (j_wy)           ; mind megvan
            ld de, -J_WLEP
            add hl, de
.wv:        push hl
            ld hl, (j_vad)          ; legfeljebb J_WLEP képpontot lép
            ld de, (j_wx)
            or a
            sbc hl, de
            ld a, l                 ; (-J_WLEP..J_WLEP között marad)
            jp m, .wn
            cp J_WLEP
            jr c, .w2
            ld hl, J_WLEP
            jr .w2
.wn:        cp -J_WLEP
            jr nc, .w2
            ld hl, -J_WLEP
.w2:        add hl, de
            ld (j_x), hl
            pop hl
.w3:        ld (j_wy), hl
            push hl
            ld hl, (j_x)
            ld (j_wx), hl
            ld a, (ido)
            and 7
            jr nz, .wd
            ld de, (j_wr)           ; a dőlése az utolsó 8 képkocka útjából
            ld (j_wr), hl
            or a
            sbc hl, de
            ld a, l
            add a, 128
            ld c, -4
            cp 128 - 13
            jr c, .we
            ld c, -2
            cp 128 - 4
            jr c, .we
            ld c, 0
            cp 128 + 5
            jr c, .we
            ld c, 2
            cp 128 + 14
            jr c, .we
            ld c, 4
.we:        ld a, c
            ld (j_dol), a
.wd:        ld a, (j_dol)
            add a, b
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
j_t:        dw 0
j_wy:       dw 0
j_wr:       dw 0
j_volt:     dw 0
j_lat:      db 0
j_lovv:     db 0
j_dol:      db 0
j_h:        db 0
j_f:        db 0
