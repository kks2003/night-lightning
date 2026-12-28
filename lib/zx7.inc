; ============================================================================
; zx7.inc - képek, pályák, zenék kicsomagolása (69 bájt); a csomagoló a zx7.py
; A ZX7 formátum és ez a „standard” kicsomagoló Einar Saukas munkája.
; HL = tömörített adat, DE = cél; AF, BC, DE, HL elromlik. Kb. 50-90 órajel kicsomagolt bájtonként.
; ============================================================================
dzx7_standard:
            ld a, 80h
.copy:      ldi                     ; egy bájt másolása
.main:      call .bit
            jr nc, .copy            ; a következő bit: bájt vagy ismétlés
            push de                 ; a hossz bitjeinek száma (Elias-gamma)
            ld bc, 0
            ld d, b
.size:      inc d
            call .bit
            jr nc, .size
.value:     call nc, .bit           ; a hossz
            rl c
            rl b
            jr c, .exit             ; a vége jel
            dec d
            jr nz, .value
            inc bc                  ; a hossz eggyel több
            ld e, (hl)              ; az eltolás jelzőbitje és 7 bitje
            inc hl
            db 0CBh, 33h            ; sll e (nem dokumentált)
            jr nc, .offend          ; ha áll a jelző: még 4 bit
            ld d, 10h               ; jelző 4 bithez
.rld:       call .bit
            rl d                    ; a következő bit a D-be
            jr nc, .rld             ; amíg a jelző ki nem ér
            inc d                   ; + 128
            srl d                   ; a negyedik bit ki a D-ből
.offend:
            rr e                    ; a negyedik bit az E-be
            ex (sp), hl             ; a forrás el, a cél elő
            push hl
            sbc hl, de              ; HL = cél - eltolás - 1
            pop de
            ldir
.exit:      pop hl                  ; megint a forrás
            jr nc, .main
.bit:       add a, a                ; a következő bit
            ret nz
            ld a, (hl)              ; újabb 8 bit
            inc hl
            rla
            ret
