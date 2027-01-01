; ---- a háttér: a kártya háttérrétegének (background 2DPT) 0. rekesze, minden sprite mögött. 384 x 240 képpont, pályánként három kép.
;      A parancsok a megszakításon kívül mennek: csak akkor hívható, amikor a (kesz) 0, vagy tiltott megszakítással
HAT_C       equ 0D80h                   ; az első kép címe / 256 (palyak.py: HATTER), egyenként 0B400h bájt
hat_kezd:   ld hl, hat_t                ; a pálya elején
            ld b, 3
.k:         push bc
            ld a, 5Ch                   ; DEFINE_BITMAP
            out (0F8h), a
            ld bc, 7 * 256 + 0F9h
            otir
            pop bc
            djnz .k
            ld a, 53h                   ; CLEAR_RENDER_OVERRUN: innentől a játék számít, a töltés nem
            out (0F8h), a
            ld a, 1                     ; utána még semmi
            call hat_vege
            xor a
; A = 0-2: ez a háttér látszik; 3: egyik sem (ahol a táj úgyis mindent eltakar)
hat_be:     ld (hat_most), a
hat_ir:     ld a, (hat_most)
            cp 3
            jr nc, hat_ki
            push af
            ld a, 71h                   ; BLIT: rekesz, felső bitek, X, Y, kép
            out (0F8h), a
            xor a
            out (0F9h), a
            out (0F9h), a
            ld a, KP_X
            out (0F9h), a
            ld a, KP_Y
            out (0F9h), a
            pop af
            out (0F9h), a
            ret
; a réteg üres
hat_ki:     xor a
; az A. rekesznél vége
hat_vege:   push af
            ld a, 7Fh
            out (0F8h), a
            pop af
            out (0F9h), a
            ret
hat_most:   db 3
hat_t:      db 0, 0, low HAT_C, high HAT_C, 2, 80h, 240
            db 1, 0, low (HAT_C + 0B4h), high (HAT_C + 0B4h), 2, 80h, 240
            db 2, 0, low (HAT_C + 168h), high (HAT_C + 168h), 2, 80h, 240
