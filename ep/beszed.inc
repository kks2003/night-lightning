; ============================================================================
; A bemondás a DAVE D/A módján: 7812,5 minta/s, 4 bit, bájtonként kettő. A 0. hangcsatorna az időzítő, kétmintánként
; más kiszolgáló fut; a mutató az árnyék-HL-ben van (a játék az árnyékregisztereket nem használja). A minták külön
; szegmensekben, a 3. lapra lapozva. A zene közben némán halad tovább.
; ============================================================================
; A = 0, 2, 4: a mondandó
bem_kerj:   ld l, a
            add a, a
            add a, l
            ld l, a
            ld h, 0
            ld de, bem_reszek           ; 12 / 2 = 6 bájt: szegmens címe, kezdet, képkockák, -
            add hl, de
            ld (bem_ker), hl
            ret

; (letiltott megszakítással) a képmegszakításból: ha kell, indul
bem_indit:  ld hl, (bem_ker)
            ld a, h
            or l
            ret z
            ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            ld a, (de)
            out (0B3h), a
            ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            ld a, (hl)
            ld (bem_k), a
            ld hl, 0
            ld (bem_ker), hl
            push de
            exx
            pop hl
            exx
.hang:      ld a, 1Fh                   ; 250000 / 32
            out (0A0h), a
            xor a
            out (0A1h), a
            out (0A8h), a
            out (0ACh), a
            ld a, 58h                   ; mindkét oldal D/A, a megszakítást a 0. csatorna adja
            out (0A7h), a
            ld hl, bem_a
            ld (39h), hl
            ret

            align 256
bem_a:      ex af, af'
            exx
            ld a, (hl)
            and 0F0h
            rrca
            rrca
            out (0A8h), a
            out (0ACh), a
            ld a, low bem_b
            ld (39h), a
            ld a, 13h
            out (0B4h), a
            exx
            ex af, af'
            ei
            ret
bem_b:      ex af, af'
            exx
            ld a, (hl)
            inc hl
            add a, a
            add a, a
            out (0A8h), a
            out (0ACh), a
            ld a, low bem_a
            ld (39h), a
            in a, (0B4h)
            and 20h                     ; a kép is kért
            ld a, 13h
            out (0B4h), a
            jr nz, .kep
            exx
            ex af, af'
            ei
            ret
.kep:       exx
            ex af, af'
            jp irq_besz
            assert high bem_a == high $
; szünet: megáll, a mutató az árnyék-HL-ben marad; folytatás: bem_indit.hang (letiltott megszakítással)
bem_megall: ld a, (3Ah)
            cp high bem_a
            ret nz
            ld (bem_all), a
            ld hl, irq
            ld (39h), hl
            ld a, 30h
            out (0B4h), a
            xor a
            out (0A7h), a
            ret
bem_all:    db 0                        ; nem 0: a szünet előtt szólt
; képkockánként
bem_fogy:   ld hl, bem_k
            dec (hl)
            ret nz
; vége (letiltott megszakítással)
bem_allj:   ld hl, 0
            ld (bem_ker), hl
            xor a
            ld (bem_k), a
            ld hl, (39h)
            ld a, h
            cp high bem_a
            ret nz                      ; most nem szól
            ld hl, irq
            ld (39h), hl
            ld a, 30h
            out (0B4h), a
            xor a
            out (0A7h), a
            out (0A8h), a
            out (0ACh), a
            ld a, HANGERO
            ld (cel_hang), a
            ret
bem_ker:    dw 0
bem_k:      db 0                        ; ennyi képkocka van hátra, 0: nem szól
