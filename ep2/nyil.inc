; ---- a pálya végén: a villám kettévágja a képet, a két fele a műszerfallal együtt szétcsúszik, mögötte a következő pálya neve.
;      Minden a kártya háttérrétegében van, kész képekből (villam.py): a villám az ágaival, és a háttér két széle a vágás mentén,
;      rajta az izzással. Rekeszek szétcsúszás közben: 0: a név, 1: a bal fél, 2: a jobb fél, 3-4: a két szélük, 5: vége.
;      A műszerfal a NICK képén csúszik: a kép kezdőcíme lép, balról a bal fél takarja, ami jobbról átfordul
NY_BAL      equ 4                       ; a képek száma a kártyán (ny_t)
spr_el:     ld hl, s_be
            ld b, 16
.k:         ld (hl), 0
            inc hl
            djnz .k
; kiírja a sprite-okat, és megvárja a kép végét
ny_varj:    push bc
            push de
            push hl
            push ix
            push iy
            ei
            call kep_lista
            ld a, 1
            ld (kesz), a
.v:         ld a, (kesz)
            or a
            jr nz, .v
            pop iy
            pop ix
            pop hl
            pop de
            pop bc
            ret
; két képkockára minden fehér: a NICK egyetlen képsort ismétel, a kártya háttere kikapcsol
ny_villan:  ld a, 0FFh
            out (81h), a
            ld a, 42h
            ld (LP_CIM - 3), a
            ld hl, FEHER_SOR
            ld (LP_CIM), hl
            call hat_ki
            call ny_varj
            call hat_ir                 ; a kártya a következő képtől mutatja: pont amikorra a fehér eltűnik
            call ny_varj
            xor a                       ; és vissza, fekete kerettel
            out (81h), a
            ld h, a
            ld l, a
            ld (LP_CIM), hl
            ld a, 52h
            ld (LP_CIM - 3), a
            ret
; a (ny_varj) még a képváltás előtt visszatérhet: a képváltás utánig vár, hogy a parancsok egy képbe kerüljenek
ny_utan:    ld bc, 360                  ; 26 órajel: 2,3 ms
.k:         dec bc
            ld a, b
            or c
            jr nz, .k
            ret
nyilas:     ld hl, ny_t                 ; a négy kép
            ld b, 4
.d:         push bc
            ld a, 5Ch                   ; DEFINE_BITMAP
            out (0F8h), a
            ld bc, 7 * 256 + 0F9h
            otir
            pop bc
            djnz .d
            call hg_csend
            ld a, EFF_DORGES
            call hg_effekt
            ld a, HANGERO
            ld (cel_hang), a
            call spr_el
            ld a, 0FCh                  ; a 2. lapon a NICK képe
            out (0B2h), a
            ld a, 1                     ; (a csillanások is eltűnnek)
            call hat_vege
            call ny_villan
; a villám végigszalad: képkockánként 40 sorral hosszabb
            call ny_utan
            ld a, 2
            call hat_vege
            ld a, 40
.v:         push af
            call ny_vil
            call ny_varj
            call ny_utan
            pop af
            add a, 40
            cp 280 & 255
            jr nz, .v
            call ny_villan
            call ny_utan
            ld hl, 0                    ; utána az ágai villódznak
            ld (ny_d), hl
            call ny_szel
            ld a, 5
            call hat_vege
            ld b, 4
.g:         push bc
            ld a, b
            and 1
            ld a, 240
            jr nz, .g1
            xor a
.g1:        call ny_vil
            ld a, 2                     ; (a 2. rekesz ilyenkor üres)
            call ny_ures
            call ny_varj
            call ny_utan
            pop bc
            djnz .g
; szétnyílik
            xor a
            ld (ny_k), a
            ld a, 71h                   ; a név
            out (0F8h), a
            ld hl, ny_nev
            ld bc, 5 * 256 + 0F9h
            otir
            ld hl, ny_ut
.l:         ld a, (hl)
            or a
            jr z, .kesz
            push hl
            ld l, a
            ld h, 0
            add hl, hl
            ld (ny_d), hl
            call ny_fel
            call ny_szel
            call ny_varj
            call ny_hud
            call ny_utan
            pop hl
            inc hl
            jr .l
; a név helyére a tíz sprite-ja kerül: töltés közben ez látszik; az utolsó pálya után nincs név
.kesz:      ld a, (palya)
            sub PALYAK - 1
            jr z, .b
            ld a, 1
.b:         ld b, 10
            ld hl, s_be
.b1:        ld (hl), a
            inc hl
            djnz .b1
            ld a, (palya)
            rrca
            ld a, 8Ah
            jr nc, .p
            ld a, 94h
.p:         ld b, 10
            ld hl, s_faz
.f:         ld (hl), a
            inc a
            inc hl
            djnz .f
            ld hl, s_elo
            ld b, 10
.e:         ld (hl), 1
            inc hl
            djnz .e
            ld hl, s_x
            ld bc, 4 * 256 + 80 + 24
            ld e, NY_NY + 21
            call .hely
            ld bc, 6 * 256 + 56 + 24
            ld e, NY_NY + 26 + 21
            call .hely
            ld b, 24
.t:         call ny_varj
            djnz .t
            call hat_ki
            xor a
            ld (cel_hang), a            ; elhal
            ld b, 16
.h:         call ny_varj
            djnz .h
            ld a, 1
            jp kep_sotet                ; a hátteret így észrevétlenül lehet betölteni
; B sprite egymás mellett C-től, E magasan
.hely:      ld (hl), c
            push hl
            push bc
            ld bc, 32
            add hl, bc
            pop bc
            ld (hl), e
            pop hl
            inc hl
            inc hl
            ld a, 24
            add a, c
            ld c, a
            djnz .hely
            ret

; a villám felső A sora, az 1. rekeszben
ny_vil:     ld (ny_mag), a
            ld hl, NY_BW
            ld (ny_w), hl
            ld hl, 0
            ld bc, NY_B0
            ld de, 1 * 256 + 3
            call ny_vag
            ld a, 240
            ld (ny_mag), a
            ret
; az A. rekesz üres
ny_ures:    ld b, a
            ld a, 60h                   ; NOP
            out (0F8h), a
            ld a, b
            out (0F9h), a
            ret
; a háttér két fele, (ny_d) képpontnyira szétcsúszva
ny_fel:     ld hl, NY_X0                ; bal: a D. képponttól a széléig
            ld de, (ny_d)
            or a
            sbc hl, de
            call ny_nulla
            ld hl, (ny_d)
            ld bc, 0
            ld a, (hat_most)
            ld e, a
            ld d, 1
            call ny_vag
            ld a, (ny_d)                ; jobb: a műszerfalig, az 8 képpontonként lép
            cpl
            and 7
            ld e, a
            ld d, 0
            ld hl, 384 - NY_X1 - 7
            add hl, de
            ld (ny_w), hl
            ld hl, (ny_d)
            ld bc, NY_X1
            add hl, bc
            ld b, h
            ld c, l
            ld hl, NY_X1
            ld a, (hat_most)
            ld e, a
            ld d, 2
            jr ny_vag
; a két szélük: a 3. és a 4. rekesz
ny_szel:    ld hl, NY_X1 - NY_X0
            ld (ny_w), hl
            ld hl, (ny_d)
            ld bc, NY_X0
            add hl, bc
            ld b, h
            ld c, l
            ld hl, 0
            ld de, 4 * 256 + NY_BAL + 1
            call ny_vag
            ld hl, NY_X0
            ld de, (ny_d)
            or a
            sbc hl, de
            ld b, h
            ld c, l
            ld hl, 0
            jr nc, .k
            ld hl, NY_X1                ; balra kilóg: a kép eleje kimarad
            sbc hl, de                  ; (C = 1: eggyel kevesebb, a legszélső oszlop úgyis átlátszó)
            call ny_nulla
            ex de, hl
            ld de, NY_X0
            or a
            sbc hl, de
            ld bc, 0
.k:         ld de, 3 * 256 + NY_BAL
; CROP_BLIT, a képernyő tetejétől (ny_w) x (ny_mag) képpont: D = rekesz, E = kép, HL = honnan (X), BC = hová (X a képen belül)
ny_vag:     ld a, 77h
            out (0F8h), a
            ld a, d
            out (0F9h), a
            ld a, (ny_w + 1)
            ld d, a
            ld a, h                     ; 1, X (2 bit), Y, szélesség (2), magasság
            add a, a
            add a, a
            add a, a
            or d
            add a, a
            or 80h                      ; az átlátszó képpontok kimaradnak
            out (0F9h), a
            ld a, l
            out (0F9h), a
            xor a
            out (0F9h), a
            ld a, (ny_w)
            out (0F9h), a
            ld a, (ny_mag)
            out (0F9h), a
            ld hl, KP_X
            add hl, bc
            ld a, h
            add a, a
            add a, a
            add a, a
            add a, a
            out (0F9h), a
            ld a, l
            out (0F9h), a
            ld a, KP_Y
            out (0F9h), a
            ld a, e
            out (0F9h), a
            ret
; (ny_w) = HL, ha C = 0; különben 0: semmi sem látszik
ny_nulla:   jr nc, .k
            ld hl, 0
.k:         ld (ny_w), hl
            ret
; a műszerfal is jobbra csúszik, 8 képpontonként: a NICK képe ennyi bájttal előbbről indul. Ami jobbról kicsúszott, az a következő sor
; elején jönne elő: törli, amíg a bal fél takarja
ny_hud:     ld hl, (ny_d)
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, (ny_k)
            ld c, a
            cp 16
            ret nc
            ld a, h
            cp 16
            jr c, .a
            ld a, 16
.a:         ld (ny_k), a
            sub c
            ret z
            ld b, a                     ; ennyi új oszlop, az első a jobb széltől a C.
            ld a, (ny_k)
            and 15
            neg
            ld l, a
            ld h, 0
            jr z, .c
            dec h
.c:         push hl
            ld de, 64
.o:         push bc
            ld hl, 8000h + 63
            ld b, 0
            or a
            sbc hl, bc
            ld b, 240
            xor a
.s:         ld (hl), a
            add hl, de
            djnz .s
            pop bc
            inc c
            djnz .o
            pop hl
            ld (LP_CIM), hl
            ret
ny_d:       dw 0
ny_w:       dw 0
ny_mag:     db 240
ny_k:       db 0
ny_nev:     db 0, 80h + high (KP_X + NY_NX) * 16, low (KP_X + NY_NX), KP_Y + NY_NY, 6
            include "nyilas.inc"        ; NY_X0 .., ny_t: a képek, ny_ut: a fél távok fele, 0-val a végén
