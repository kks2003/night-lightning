; ---- a tesztváltozat gombjai (-DTESZT). A közös program végén vannak, és a két belépés a kiadásban is megvan, ezért a
;      NIGHTn.DAT fájlok a két változatban bájtra egyformák: csak a .COM más
            IFNDEF TESZT
teszt_cim:  ret
            ds 2
teszt_kor:  ret
            ds 2
            ELSE
teszt_cim:  jp tz_cim
teszt_kor:  jp tz_kor

; a címképen: 1-5 a pálya, 6 a befejezés
tz_cim:     ld hl, tz_sz
            ld b, 6
.k:         ld a, 3
            out (0B5h), a
            in a, (0B5h)
            cpl
            and (hl)
            jr nz, .van
            inc hl
            djnz .k
            ret
.van:       ld a, 6
            sub b
            ld (palya), a
            di
            call spr_ki
            ld a, 1
            call kep_sotet
            xor a
            ld (LP_CIM), a
            out (81h), a
            ld (demo), a
            ld (atvitt + 2), a
            ld hl, pont
            ld b, 7
.p:         ld (hl), '0'
            inc hl
            djnz .p
            jp tolt_indul
tz_sz:      db 2, 40h, 20h, 8, 10h, 4

; játék közben, képkockánként
tz_kor:     ld a, (demo)
            rlca
            ret c
            ld a, (csalas)              ; sérthetetlen: sötétzöld a keret
            or a
            jr z, .s
            ld a, 10h                   ; halvány
            out (81h), a
.s:         ld hl, tz_t
            ld de, tz_v
.k:         ld a, (hl)
            cp 255
            ret z
            inc hl
            out (0B5h), a
            in a, (0B5h)
            cpl
            and (hl)
            inc hl
            ld c, (hl)
            inc hl
            ld b, (hl)
            inc hl
            ex de, hl
            cp (hl)                     ; most nyomták-e le
            ld (hl), a
            inc hl
            ex de, hl
            jr z, .k
            or a
            jr z, .k
            ld a, (allapot)
            or a
            ret nz
            push bc
            ret
tz_t:       db 9, 1
            dw tz_serth
            db 0, 4
            dw tz_fonok
            db 0, 1
            dw tz_kov
            db 1, 4
            dw tz_vege
            db 6, 4
            dw tz_pont
            db 2, 1
            dw tz_fegyv
            db 255
tz_v:       ds 6
; I: sérthetetlen ki-be
tz_serth:   ld a, (csalas)
            xor 1
            ld (csalas), a
            xor a
            out (81h), a
            ret
; N: a pálya kész, jön a következő
tz_kov:     ld a, 6                     ; a főellenség, ha kint van, eltűnik
            ld (fo), a
            ld a, 3
            ld (allapot), a
            ld hl, hz_gyoz
            jp zaro_zene
; G: GAME OVER
tz_vege:    xor a
            ld (csalas), a
            ld (vedett), a
            out (81h), a
            inc a
            ld (hajok), a
            jp serules
; K: pont
tz_pont:    ld b, 100
            jp pontok
; U: a fegyver egy szinttel erősebb, a negyediken az Arc telik meg
tz_fegyv    equ core_fel
; B: a táj végére ugrik, jön a főellenség
tz_fonok:   ld a, (vege_jon)
            or a
            ret nz
            inc a
            ld (vege_jon), a
            ld hl, ell                  ; a gépek eltűnnek
            ld de, E_MERET
            ld b, N_ELL
.e:         ld (hl), 0
            add hl, de
            djnz .e
            ld hl, (sor)
            ld de, SOROK - TAJ_VEGE + 2
            or a
            sbc hl, de
            ret z
            ret c
            ld (sor), de
            add hl, hl                  ; a táj címe is ennyi sorral odébb
            add hl, hl
            add hl, hl
            ex de, hl
            ld hl, (taj_y)
            or a
            sbc hl, de
            ld (taj_y), hl
            ld hl, (felho_p)            ; a kihagyott felhők
.f:         ld e, (hl)
            inc hl
            ld d, (hl)
            push hl
            ld hl, (sor)
            or a
            sbc hl, de
            pop hl
            dec hl
            jr nc, .fv
            inc hl
            inc hl
            inc hl
            jr .f
.fv:        ld (felho_p), hl
.h:         ld hl, (valt_p)             ; a kihagyott háttérváltások
            ld e, (hl)
            inc hl
            ld d, (hl)
            ld a, d
            inc a
            ret z
            ld hl, (sor)
            or a
            sbc hl, de
            ret nc
            ld hl, (sor)
            push hl
            ld (sor), de
            call valt_be
            pop hl
            ld (sor), hl
            jr .h
            ENDIF
