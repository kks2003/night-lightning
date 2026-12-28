; ---- a címkép megjelenése: villámcsapás, aztán a kép középről nyílik szét, közben a sorai remegnek ----
;      A kép a helyén van (6-7. lap), csak a kártya regiszterei változnak képsoronként: a mód (0A0h) és az
;      X eltolás (0A5h). A villám a TVC palettája: ahol a kártya nem rajzol, ott az látszik. DI kell.
BE_VEG      equ 116                 ; a legnagyobb félmagasság: a kép utolsó sora előtt végezni kell
BE_LEP      equ 3                   ; ennyi sorral nyílik képkockánként, fölfelé és lefelé is
bejon:      call mod4
            xor a
            ld (bejott), a
            ld hl, crtc_it
            call crtc
            ld hl, be_reg
            call regs
            ld hl, be_hang          ; mennydörgés
            ld d, be_hang_v - be_hang >> 1
.h:         ld a, (hl)
            inc hl
            ld b, (hl)
            inc hl
            call sid_w
            dec d
            jr nz, .h
            ld hl, be_villam
            ld d, be_villam_v - be_villam
.v:         call kepvar
            ld a, (hl)
            inc hl
            out (60h), a
            out (0), a
            dec d
            jr nz, .v
            ld de, 7 * 256 + 1      ; D = a remegés maszkja, E = a félmagasság
.k:         call kepvar
            ld b, 75                ; a kép tetejéig
            call be_sor
            ld a, BE_VEG + 1
            sub e
            ld b, a
            call be_sor
            call be_el
            ld a, (gfx)
            ld c, a
            ld a, 0A0h
            out (c), a
            inc c
            ld a, 3
            out (c), a
            dec c
            ld a, r                 ; véletlen sorok: a tömörített kép bájtjai
            ld l, a
            ld h, high cimkep + 1
            ld b, e
            sla b                   ; 2 * E sor, soronként 200 órajel
.m:         ld a, 0A5h              ; (írás után a kártya a következő regiszterre lép)
            out (c), a
            inc c
            ld a, (hl)
            inc l
            and d
            out (c), a
            dec c
            ld a, 7
.w:         dec a
            jr nz, .w
            cp (hl)
            jr .n
.n:         djnz .m
            ld a, e
            cp BE_VEG
            jr nc, .teljes
            ld hl, be_reg
            call regs
            call be_el
            ld a, e
            add a, BE_LEP
            cp BE_VEG - 5           ; az alsó szél még férjen a kép vége elé
            jr c, .l
            ld a, BE_VEG
.l:         ld e, a
            jr .k
.teljes:    ld hl, be_ut            ; már egészben látszik: a remegés elhal
            dec (hl)
            jr nz, .k
            ld (hl), 6
            srl d
            jr nz, .k
            ret
; a nyílás széle: két világos sor
be_el:      ld a, e
            cp BE_VEG               ; (egészben már nincs széle)
            sbc a, a
            and 55h
            out (60h), a
            ld b, 2
            call be_sor
            xor a
            out (60h), a
            ret
; B képsornyi várakozás
be_sor:     ld a, 10
.w:         dec a
            jr nz, .w
            cp (hl)
            cp (hl)
            cp (hl)
            nop
            djnz be_sor
            ret
; a kép utolsó soráig
kepvar:     out (7), a
.v:         in a, (59h)
            and 10h
            jr nz, .v
            ret
; a TVC képe 4 színű módban (a 0B13h marad)
mod4:       ld a, (0B13h)
            and 0FCh
            or 1
            out (6), a
            ret
be_reg:     db 0A0h, 0, 0A4h, 3, 0A5h, 0, 0FFh
be_villam:  db 0FFh, 0FFh, 0, 0, 0, 0FFh, 0, 51h, 0, 0, 0, 0
be_villam_v:
be_hang:    db 18, 0, 4, 0, 11, 0, 24, 15, 1, 5, 5, 0Bh, 6, 0, 8, 38h, 12, 9, 13, 0, 4, 81h, 11, 81h
be_hang_v:
be_ut:      db 6
bejott:     db 0                    ; nem 0: a játékból jövünk, a címképnek be kell jönnie
