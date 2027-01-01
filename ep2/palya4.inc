; ---- a 4. pálya saját része: a folyó fém, a futószalagok, a prések, és a kalapácsok ----------------------------------
            include "cella.inc"
            include "pres.inc"          ; sajat_mozg: a löveg a futószalagon
            include "kalapacs.inc"
            include "szikra.inc"
kristalyok  equ presek
kezdet      equ pr_kezd
fo_mozgo:   ret                         ; (a főellenség egésze: ka_kepe)

elo_kezd:   xor a
            ld (el_db), a
            ld (el_faz), a
            ld (sz_faz), a
            ld l, a                     ; a 0-17. sprite itt egy-egy 192 x 16-os sáv
.s:         ld de, 192 * 256 + 16
            call spr_meret
            inc l
            ld a, l
            cp S_TAJ
            jr nz, .s
            ld l, S_BOSS                ; a kalapácsok és a gerenda
            ld de, 48 * 256 + 200
.k:         call spr_meret
            inc l
            ld a, l
            cp S_BOSS + 3
            jr nz, .k
            ld de, 192 * 256 + 40
            call spr_meret
            jp szikra_kezd
; képkockánként: nyolc képkocka egy ütem
elo:        ld hl, sz_faz
            inc (hl)
            ld hl, el_db
            ld a, (hl)
            inc a
            and 7
            ld (hl), a
            ret nz
            ld hl, el_faz
            ld a, (hl)
            inc a
            and 7
            ld (hl), a
            ret
el_db:      db 0
el_faz:     db 0
sz_faz:     db 0

; a táj mögött 16 soronként egy sáv; a fajtája a sav_t-ben, az első rajza a sav_c-ben, hozzá a fázis
viz:        ld a, (el_faz)
            call .hat
            ld (sv_fem), a
            ld a, (sz_faz)              ; a szalag két képkockánként egy képpont, mint a rajta utazó löveg
            rrca
            and 15
            ld c, a
            ld a, (vilagos)
            add a, c
            ld l, a
            ld h, 0
            call .hl6
            ld (sv_szal), hl
            ld a, (pr_a)                ; a két prés közül egyszerre csak az egyik mozog
            or a
            ld c, 0
            jr nz, .pr
            ld a, (pr_b)
            or a
            jr z, .p0
            ld c, 6
.pr:        cp 7
            jr c, .p7
            dec a
.p7:        add a, c
.p0:        ld c, a
            ld a, (vilagos)
            or a
            ld a, c
            jr z, .pe
            add a, 13
.pe:        call .hat
            ld (sv_pres), a
            ld a, (el_faz)
            ld c, a
            ld a, (vilagos)
            rrca
            or c
            ld l, a
            ld h, 0
            call .hl6
            ld de, LAMPA_C
            add hl, de
            ld (sv_lamp), hl
            xor a
            ld (sv_ldb), a
            ld hl, (taj_y)
            ld a, l
            and 15
            ld c, a
            ld a, KP_Y
            sub c
            ld c, a                     ; C = a sáv Y-ja
            ld b, 4
.n:         srl h
            rr l
            djnz .n
            ld a, l                     ; egy sáv végig ugyanaz a sprite: a táj sorából
            and 15
            add a, S_MELY
            ld b, a
            ld de, sav_t                ; (a legfelső sávok üresek)
            ld a, (ures)
            cp 32
            jr nc, .ur
            add hl, de
            ex de, hl
.ur:        ld a, 16
            ld (sv_db), a
.k:         ld a, (de)
            inc de
            push de
            ld e, a
            ld a, c                     ; a 15. alatt az Y már 256 fölött lehet
            cp KP_Y - 15
            ld d, 80h
            jr nc, .y8
            ld d, 88h
.y8:        ld a, e
            cp SV_SZALAG + 1
            jr c, .nl
            cp SV_LAMPA
            call c, .lampa
.nl:        ld (iy), b
            ld a, e
            or a
            jr nz, .van
            ld (iy + 1), a
            jr .kesz
.van:       ld (iy + 1), d
            ld (iy + 2), KP_X
            ld (iy + 3), c
            push bc
            push de
            ld d, 0
            ld hl, sav_c
            add hl, de
            add hl, de
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld a, e
            pop de
            cp SV_SZALAG
            jr z, .szal
            jr c, .fem
            ld a, (sv_pres)
            jr .ad
.fem:       ld a, (sv_fem)
.ad:        ld c, a
            ld b, 0
            jr .ad2
.szal:      ld bc, (sv_szal)
.ad2:       add hl, bc
            pop bc
            ld (iy + 4), 0
            ld (iy + 5), l
            ld (iy + 6), h
.kesz:      call kov
            pop de
            ld a, c
            add a, 16
            ld c, a
            inc b
            ld a, b
            cp S_MELY + 16
            jr nz, .kk
            ld b, S_MELY
.kk:        ld hl, sv_db
            dec (hl)
            jr nz, .k
            ld a, (sv_ldb)              ; a két lámpasor közül amelyik most nem kell
            rrca
            jr c, .l1
            push af
            ld (iy), 0
            ld (iy + 1), 0
            call kov
            pop af
.l1:        rrca
            ret c
            ld (iy), S_VIZ
            ld (iy + 1), 0
            jp kov
; a prés két szélén a forgó lámpák, külön sprite: C = Y, D = jelzők
.lampa:     ld hl, sv_ldb
            bit 0, b                    ; páros és páratlan sávnál más sprite
            jr z, .l2
            set 1, (hl)
            ld a, S_VIZ
            jr .l0
.l2:        set 0, (hl)
            xor a
.l0:        ld (iy), a
            ld (iy + 1), d
            ld (iy + 2), KP_X
            ld (iy + 3), c
            ld hl, (sv_lamp)
            ld (iy + 4), 0
            ld (iy + 5), l
            ld (iy + 6), h
            jp kov
.hat:       ld c, a                     ; * 6
            add a, a
            add a, c
            add a, a
            ret
.hl6:       ld d, h
            ld e, l
            add hl, hl
            add hl, de
            add hl, hl
            ret
sv_fem:     db 0
sv_pres:    db 0
sv_szal:    dw 0
sv_lamp:    dw 0
sv_ldb:     db 0                        ; b0, b1: a két lámpasor látszik
sv_db:      db 0

; a főellenség: a gerenda 8 képkockánként 8 sort jön lejjebb, a kalapácsok a mozgásuk közben képpontonként állnak
ka_kepe:    ld a, (fo)
            sub 3
            cp 3
            jr c, .van
            ld hl, fo_lat
            ld a, (hl)
            or a
            ret z
            ld (hl), 0
            ld b, S_BOSS
.ki:        ld (iy), b
            ld (iy + 1), 0
            call kov
            inc b
            ld a, b
            cp S_BOSS + 4
            jr nz, .ki
            ret
.van:       ld a, 1
            ld (fo_lat), a
            ld ix, ka
            ld b, 0
.k:         ld a, b                     ; X = KP_X + 16 + sorszám * 128
            add a, S_BOSS
            ld (iy), a
            ld h, b
            ld l, 0
            srl h
            rr l
            ld de, KP_X + 16
            add hl, de
            ld (iy + 2), l
            ld a, h
            rlca
            rlca
            rlca
            rlca
            or 80h
            ld (iy + 1), a
            ld (iy + 3), KP_Y + 40
            call .hol                   ; A = a fej helye a gerenda alatt, képpont (-40 .. 152)
            ld e, a
            ld a, 160                   ; a rajz első sora: * 24
            sub e
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            ld d, h
            ld e, l
            add hl, hl
            add hl, de
            push bc
            ld b, (ix + 3)              ; * 400 * 24
            inc b
            ld de, KALAPACS_H
            jr .a1
.a:         add hl, de
.a1:        djnz .a
            pop bc
            ld (iy + 4), l
            ld (iy + 5), h
            ld a, (vilagos)
            rlca
            rlca
            rlca
            rlca
            add a, 26h
            ld (iy + 6), a
            call kov
            ld de, KA_MERET
            add ix, de
            inc b
            ld a, b
            cp 3
            jr nz, .k
; a gerenda
            ld a, (ka_be)
            cp 6
            ld a, KP_Y
            jr nc, .g
            ld a, (ido)
            and 7
            ld c, a
            ld a, (ka_be)
            or a
            jr z, .g0
            add a, a
            add a, a
            add a, a
            sub 7
            add a, c
.g0:        add a, KP_Y - 40
.g:         ld (iy), S_BOSS + 3
            ld (iy + 1), 80h
            ld (iy + 2), KP_X
            ld (iy + 3), a
            ld hl, ka_ker + 2           ; a három lendkerék állása: * 0F00h
            ld a, (hl)
            add a, a
            add a, (hl)
            dec hl
            add a, (hl)
            ld c, a
            add a, a
            add a, c
            dec hl
            add a, (hl)
            ld l, a
            ld h, 0
            ld d, h
            ld e, l
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            or a
            sbc hl, de
            ld (iy + 4), 0
            ld (iy + 5), l
            ld a, (vilagos)
            rlca
            rlca
            rlca
            rlca
            add a, a
            add a, 28h
            add a, h
            ld (iy + 6), a
            jp kov
.hol:       ld a, (fo)
            cp 3
            jr nz, .harc
            ld a, (ka_be)
            cp 6
            ld a, -40
            ret c
            call .nyolc
            ld c, a
            ld a, (ido)
            and 7
            add a, c
            ret
.harc:      ld a, (ix)
            cp KA_EMEL
            jr z, .emel
            cp KA_FESZIT
            jr nz, .nyolc
            ld a, (ix + 2)              ; remegés: kisebb, mint a menetében
            inc a
            jr z, .nyolc
            dec a
            add a, a
            add a, a
            add a, 2
            ret
.emel:      ld a, (ix + 1)
            ld c, a
            add a, a
            add a, c
            ld c, a
            call .nyolc
            sub c
            ret
.nyolc:     ld a, (ix + 2)
            add a, a
            add a, a
            add a, a
            ret

; a lendkerekek: négy képkockánként új állás; amelyik kalapács halott, azé áll
ka_kerek:   ld a, (ido)
            and 3
            ret nz
            ld ix, ka
            ld hl, ka_ker
            ld b, 3
            ld de, KA_MERET
.k:         ld a, (ix)
            cp KA_HALOTT
            jr z, .n
            ld a, (hl)
            inc a
            cp 3
            jr c, .j
            xor a
.j:         ld (hl), a
.n:         inc hl
            add ix, de
            djnz .k
            ret
ka_ker:     ds 3
KALAPACS_H  equ 400 * 24
