; ============================================================================
; beszed.asm - WARNING! bemondása a TVC saját hangjának 16 fokozatú hangerejével; a vSID közben zenél tovább
; A hangáramkör 800 órajelenként kér megszakítást (3906 Hz). Egy bitet foglal a képmegszakítással, ezért számolni kell:
; az időzítőt minden képnél újraindítjuk, így mindig 78 minta után jön a kép, két mintától messze.
; A minta (4 bites, a felső fél az első) a verem fölötti szabad helyre töltődik, mielőtt a főellenség oda rakná a képét.
; ============================================================================
BEM_ADAT    equ puffer + 512
BEM_KB2     equ (BEM_HOSSZ + 511) / 512 ; ennyi darabban másolja
BEM_N       equ 4096 - 50
            assert low irq != low bem_irq

; a táj kifutása alatt: előbb a kártyára, aztán 512 bájtonként ide
bem_tolt:   ld hl, bem_db
            ld a, (hl)
            inc (hl)
            or a
            jr nz, .ide
            ld h, a
            ld l, a
            ld (foly_par + 1), hl
            ld hl, LASSU * 256 + FO_TAR + 80h
            ld (foly_par + 4), hl
            jp foly_kuld
.ide:       dec a
            add a, a
            push af
            xor a
            call lap
            pop af
            ld e, 0
            ld l, e
            ld b, a
            add a, 80h
            ld h, a
            ld a, b
            add a, high BEM_ADAT
            ld d, a
            ld bc, 512
            ldir
            ld a, 3
            jp lap

bem_kerj:   push af
            ld a, 1
            ld (bem_ker), a
            ld a, HALK              ; alatta halkabb a zene
            ld (cel_hang), a
            pop af
            ret

; a képmegszakítás elején: innentől a hangáramkör is kér
bem_indit:  xor a
            ld (bem_ker), a
            ld a, 55h
            ld (bem_fel), a
            ld a, 79
            ld (bem_n), a
            ld hl, BEM_ADAT
            ld (bem_p), hl
            ld hl, bem_irq
            ld (0039h), hl
            ld a, (0B13h)
            and 0C0h
            or 2                    ; a játék 16 színű képe
            ld (bem_mod), a
            ld a, low BEM_N
            out (4), a
            ld a, 20h + high BEM_N
            out (5), a
            in a, (5Bh)             ; újraindul
            out (7), a
            ei
            ret

bem_irq:    push af
            push hl
            out (7), a
            ld hl, bem_fel
            rrc (hl)
            ld hl, (bem_p)
            ld a, (hl)
            jr c, .elso
            inc hl
            ld (bem_p), hl
            add a, a
            add a, a
            jr .ki
.elso:      rrca
            rrca
.ki:        and 3Ch
            ld hl, bem_mod
            or (hl)
            out (6), a
            inc hl                  ; bem_n
            dec (hl)
            jr z, .kep
            pop hl
            pop af
            ei
            ret
.kep:       ld (hl), 79
            in a, (5Bh)
            out (7), a              ; ha épp az újraindítás előtt kért még egyet, az nem számít
            pop hl
            push bc
            push de
            push hl
            ld hl, (bem_p)
            ld de, BEM_ADAT + BEM_HOSSZ
            or a
            sbc hl, de
            jr nc, .vege
            ei                      ; a kép dolga közben is szól
            jp irq_kep
.vege:      call bem_allj
            ld a, HANGERO
            ld (cel_hang), a
            jp irq_kep

; (letiltott megszakítással)
bem_allj:   xor a
            ld (bem_ker), a
            ld a, (0039h)
            cp low irq
            ret z                   ; most nem szól
            xor a
            out (5), a
            ld a, (bem_mod)
            out (6), a
            out (7), a
            ld hl, irq
            ld (0039h), hl
            ret
bem_p:      dw BEM_ADAT
bem_fel:    db 55h
bem_mod:    db 0                    ; (ebben a sorrendben)
bem_n:      db 79
bem_ker:    db 0
