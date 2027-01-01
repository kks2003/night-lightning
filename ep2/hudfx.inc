; ---- apró mozgások a műszerfalon (a NICK képén). Csak akkor rajzol, ha az előző képkockából bőven maradt idő, és nem fut esemény-animáció
;      (hud_anim). Páros képkockában a logó: kettős villanás, aztán fény fut végig a feliraton. Páratlanban a teli ARC csíkjában
;      futó fény, a végén felvillan a kis villám; minden negyedikben a hajók lángja
HF_FOLYT    equ 75                      ; a logó ismétlődése, 2 képkockánként egy lépés: 3 mp
HF_SZOV_S   equ 198                     ; a NIGHT LIGHTNING sorai: 4 x 7
hudfx:      ld a, (csik_volt)           ; már nincs tele: a kis villám a rendes színére, a fény elölről
            cp 12
            jr z, .tele
            ld hl, hf_arc
            ld a, (hl)
            or a
            jr z, .tele
            ld (hl), 0
            call .ikon
.tele:      ld a, (ha_van)
            or a
            ret nz
            ld a, (szabad + 1)          ; legalább 18000 órajel
            cp 2
            ret c
            ld hl, hf_n
            inc (hl)
            ld a, (hl)
            rrca
            jr nc, hf_logo
            rrca
            call c, hf_lang
; a teli csík
            ld a, (csik_volt)
            cp 12
            ret nz
            call kijelzo_frissit.video
            ld hl, hf_arc
            ld a, (hl)
            inc (hl)
            cp 11
            jr z, .vil
            jr c, .fut
            cp 14
            jp z, .ikon
            cp 20
            ret c
            ld (hl), 0
            ret
.fut:       call .elozo
            inc de
            ld b, 10
            ld hl, 64
            ex de, hl
.f:         ld (hl), SZ_15
            add hl, de
            djnz .f
            ret
.vil:       call .elozo
            ld hl, hf_ikon
            ld de, 8000h + 72 * 64 + 61
            ld bc, 10 * 256 + 3
            jp hf_feher
; az (A - 1). oszlop vissza a rendes színére (0-nál nincs ilyen) -> DE: a teteje
.elozo:     ld e, a
            ld d, 0
            ld hl, 8000h + 72 * 64 + 48
            add hl, de
            ex de, hl
            or a
            ret z
            push de
            ld hl, h_csik
            ld b, 10
.e:         ld a, (hl)
            inc hl
            inc hl
            ld (de), a
            ld a, e
            add a, 64
            ld e, a
            jr nc, .en
            inc d
.en:        djnz .e
            pop de
            ret
.ikon:      call kijelzo_frissit.video
            ld hl, hf_ikon
            ld de, 8000h + 72 * 64 + 61
            ld bc, 10 * 256 + 3
            jp hf_rajz
; a logó
hf_logo:    call kijelzo_frissit.video
            ld hl, hf_t
            ld a, (hl)
            inc (hl)
            cp 5
            jr nc, .feny
            cp 3
            ret z
            ld hl, hf_vill
            rrca
            jr nc, .v
            ld hl, hf_rend
.v:         cp 2                        ; (rrca után 2: a 4. lépés, a villanás vége)
            jr nz, .v2
            ld hl, hf_rend
.v2:        ld de, 8000h + 168 * 64 + 50
            ld bc, 28 * 256 + 12
            jp hf_rajz
.feny:      cp HF_FOLYT
            jr c, .f2
            ld (hl), 0
            ret
.f2:        sub 5                       ; a négy sáv balról jobbra dől: lejjebb egy bájttal hátrébb van
            cp 20
            ret nc
            ld c, a
            ld hl, hf_szov
            ld de, 8000h + HF_SZOV_S * 64 + 48
            ld b, 4
.s:         push bc
            push hl
            push de
            ld a, c
            cp 16
            jr nc, .s1
            push hl
            push de
            ld b, 0
            add hl, bc
            ex de, hl
            add hl, bc
            ex de, hl
            call .fel
            pop de
            pop hl
.s1:        ld a, c                     ; az előző oszlop vissza
            dec a
            cp 16
            jr nc, .s2
            push bc
            ld c, a
            ld b, 0
            add hl, bc
            ex de, hl
            add hl, bc
            ex de, hl
            call .le
            pop bc
.s2:        pop hl
            ld de, 7 * 64
            add hl, de
            ex de, hl
            pop hl
            ld bc, 7 * 16
            add hl, bc
            pop bc
            dec c
            djnz .s
            ret
.fel:       push bc
            ld b, 7
.fk:        ld a, (hl)
            push bc
            call hf_bajt
            pop bc
            call .kov
            djnz .fk
            pop bc
            ret
.le:        ld b, 7
.lk:        ld a, (hl)
            call .kov
            djnz .lk
            ret
.kov:       ld (de), a
            ld a, l
            add a, 16
            ld l, a
            jr nc, .k1
            inc h
.k1:        ld a, e
            add a, 64
            ld e, a
            ret nc
            inc d
            ret
; a nem fekete képpontok fehérek: A -> A
hf_bajt:    ld c, a
            ld b, 0
            and 0AAh
            jr z, .j
            ld b, SZ_15 & 0AAh
.j:         ld a, c
            and 55h
            ld a, b
            ret z
            or SZ_15 & 55h
            ret
; HL: B sor, C bájt a (DE)-re; fehéren
hf_feher:   push bc
            push de
.b:         ld a, (hl)
            push bc
            call hf_bajt
            pop bc
            ld (de), a
            inc hl
            inc e
            dec c
            jr nz, .b
            pop de
            call hf_sor
            pop bc
            djnz hf_feher
            ret
hf_rajz:    push bc
            push de
            ld b, 0
            ldir
            pop de
            call hf_sor
            pop bc
            djnz hf_rajz
            ret
hf_sor:     ld a, e
            add a, 64
            ld e, a
            ret nc
            inc d
            ret
; a meglévő hajók két-két lángja: sárga és piros, vagy fehér és sárga
hf_lang:    call kijelzo_frissit.video
            ld a, (hajok)
            or a
            ret z
            cp HAJOK + 1
            ret nc
            ld b, a
            ld de, SZ_14 * 256 + SZ_12
            ld a, (hf_n)
            bit 2, a
            jr z, .k
            ld de, SZ_15 * 256 + SZ_14
.k:         ld hl, 8000h + 154 * 64 + 49
.h:         ld a, d
            and 55h
            ld (hl), a
            ld a, d
            and 0AAh
            inc l
            inc l
            inc l
            ld (hl), a
            ld a, l
            add a, 64
            ld l, a
            ld a, e
            and 0AAh
            ld (hl), a
            dec l
            dec l
            dec l
            ld a, e
            and 55h
            ld (hl), a
            ld a, l
            sub 64 - 5
            ld l, a
            djnz .h
            ret
            assert high (8000h + 154 * 64 + 49) == high (8000h + 155 * 64 + 63)
hf_n:       db 0
hf_t:       db 10
hf_arc:     db 0
            include "hudkep.inc"        ; hf_vill, hf_rend: a logó 12 x 28, hf_szov: a felirat 16 x 28, hf_ikon: 3 x 10
