; ---- az 5. pálya saját része: a plazma, a villámkapuk, az őrszemek és a villámoszlop ------------------------------------
            include "cella.inc"
            include "pres.inc"
            include "sziv.inc"
            include "szikra.inc"
kristalyok  equ presek
kezdet      equ pr_kezd

elo_kezd:   xor a
            ld (el_db), a
            ld (el_faz), a
            ld l, S_MELY                ; az 1-16. sprite itt egy-egy 192 x 16-os sáv
.s:         ld de, 192 * 256 + 16
            call spr_meret
            inc l
            ld a, l
            cp S_MELY + 16
            jr nz, .s
            ld l, S_BOSS2               ; a villámoszlop
            ld de, 32 * 256 + 240
            call spr_meret
            jp szikra_kezd
elo:        ld hl, el_db                ; képkockánként: nyolc képkocka egy ütem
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

; a táj mögött 16 soronként egy sáv; a fajtája a sav_t-ben, az első rajza a sav_c-ben, hozzá a fázis
viz:        ld hl, s_elo                ; az éppen eltűnt őrszem sehol sem látszik (a táj mögötti sprite-ok itt a sávoké)
            ld de, s_be
            ld b, 16
.or:        ld a, (hl)
            cp 2
            jr nz, .on
            xor a
            ld (de), a
.on:        inc hl
            inc de
            djnz .or
            ld a, (vilagos)
            rrca
            ld c, a                     ; C = 8: nappal
            ld a, (el_faz)
            or c
            call .hat
            ld (sv_faz), a
            ld a, (pr_a)                ; a két kapu közül egyszerre csak az egyik szikrázik
            or a
            jr nz, .pr
            ld a, (pr_b)
            or a
            jr z, .pr
            add a, 7
.pr:        bit 3, c
            jr z, .pe
            add a, 15
.pe:        call .hat
            ld (sv_kapu), a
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
            ld (iy), b
            ld (iy + 1), 0
            or a
            jr z, .kesz
            ld e, a
            ld a, c                     ; a 15. alatt az Y már 256 fölött lehet
            cp KP_Y - 15
            ld a, 80h
            jr nc, .y8
            ld a, 88h
.y8:        ld (iy + 1), a
            ld (iy + 2), KP_X
            ld (iy + 3), c
            ld a, e
            cp SV_KAPU
            ld a, (sv_faz)
            jr c, .faz
            ld a, (sv_kapu)
.faz:       ld d, 0
            ld hl, sav_c
            add hl, de
            add hl, de
            add a, (hl)
            ld (iy + 4), d
            ld (iy + 5), a
            inc hl
            ld a, (hl)
            adc a, d
            ld (iy + 6), a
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
            ret
.hat:       ld e, a                     ; * 6
            add a, a
            add a, e
            add a, a
            ret
sv_faz:     db 0
sv_kapu:    db 0
sv_db:      db 0

; a villámoszlop a gömb alatt végig; a rajz fölső 240 sora üres, annyival kezdődik feljebb, ahol a gömb alja van
fo_mozgo:   ld (iy), S_BOSS2
            ld (iy + 1), 0
            ld a, (sz_rajz)
            or a
            jp z, kov
            dec a
            add a, a
            ld c, a
            ld a, (fo_y)
            cp 240
            jp nc, kov
            ld e, a
            ld a, 240 + 8               ; (a gömb a rajza aljánál 8 sorral feljebb véget ér)
            sub e                       ; * 16
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, (fo_x)
            add a, 48                   ; a gömb közepe alatt
            ld e, l
            ld d, h
            ld l, a
            ld h, 0
            add hl, hl
            ld (iy + 4), e
            ld a, c
            rlca
            rlca
            rlca
            rlca
            add a, VILLAM_KOZ           ; 2000h-nként egy
            add a, d
            ld (iy + 5), a
            ld (iy + 6), VILLAM_LAP
            ld de, KP_X
            add hl, de
            ld (iy + 2), l
            ld a, h
            rlca
            rlca
            rlca
            rlca
            or 80h
            ld (iy + 1), a
            ld (iy + 3), KP_Y
            jp kov
