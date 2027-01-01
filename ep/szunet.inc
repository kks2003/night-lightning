; ---- szünet: a játék áll és néma; CONTINUE vagy MAIN MENU. Négy sprite a játék képe fölött, a rajzuk a menü fájljából van -----------
S_SZUN      equ 59
SZUN_C      equ 6Bh                     ; 6B0000h: PAUSE, CONTINUE, halványan, MAIN MENU, halványan, a nyíl; 400h-nként
szunet:     ld a, (kesz)
            or a
            jr nz, szunet
            di
            inc a
            ld (szun), a
            call bem_megall
            xor a
            ld bc, 8 * 256 + 0A8h       ; minden hangerő 0
.n:         out (c), a
            inc c
            djnz .n
            ei
            ld a, (allapot)             ; a játék kiírása ne lógjon a menü alá; a következő képkocka visszateszi
            cp 2
            ld b, 16                    ; GAME OVER, LEVEL CLEAR: minden
            jr nc, .f
            ld a, (fo)
            dec a
            jr nz, .nf
            ld b, 4                     ; WARNING: az első négy
.f:         ld a, S_ELOL
            call .e
.nf:        xor a
.v:         ld (szu_val), a
            ld b, a
            add a, a
            add a, a
            add a, 4
            ld (szu_t + 10 + 5), a
            ld a, b
            add a, a
            add a, a
            cpl
            add a, 10h + 1
            ld (szu_t + 20 + 5), a
            ld a, b
            rrca
            rrca
            rrca
            add a, 95 + KP_Y
            ld (szu_t + 30 + 3), a
            xor a
.k:         ld (szu_ido), a
            and 10h
            jr z, .ny
            ld a, 80h
.ny:        xor 80h
            ld (szu_t + 30 + 1), a
            halt
            ld hl, szu_t
            ld a, 4
.r:         ld b, (hl)
            inc hl
            ld c, 0F8h
            out (c), b
            inc c
            ld b, 9
            otir
            dec a
            jr nz, .r
            call bemenet
            ld a, (uj_gomb)
            bit 3, a
            jr nz, .tovabb
            bit 5, a
            jr nz, .dont
            and 17h
            ld a, (szu_ido)
            jr nz, .masik
            inc a
            jr .k
.masik:     ld a, (szu_val)
            xor 1
            jr .v
.dont:      ld a, (szu_val)
            or a
            jr z, .tovabb
            call .el
            call hg_init
            di
            call bem_allj
            xor a
            ld (bem_all), a
            ld (szun), a
            jp menube
.tovabb:    call .el                    ; fél másodpercig még áll a kép, hogy látszódjon, mi hol van
            ld b, 25
.var:       halt
            djnz .var
            di
            xor a
            ld (szun), a
            ld hl, bem_all
            ld a, (hl)
            ld (hl), 0
            or a
            call nz, bem_indit.hang
            ei
            ret
.el:        halt
            ld a, S_SZUN
            ld b, 4
.e:         out (0F8h), a
            ld c, a
            xor a
            out (0F9h), a
            ld a, c
            inc a
            djnz .e
            ret
; sprite, jelzők, X, Y, cím, méret
szu_t:       db S_SZUN, 90h, low (KP_X + 96), 63 + KP_Y, 0, 0, SZUN_C, 80h, 96, 21
            db S_SZUN + 1, 90h, low (KP_X + 96), 95 + KP_Y, 0, 4, SZUN_C, 80h, 96, 21
            db S_SZUN + 2, 90h, low (KP_X + 96), 127 + KP_Y, 0, 10h, SZUN_C, 80h, 96, 21
            db S_SZUN + 3, 80h, KP_X + 52, 95 + KP_Y, 0, 14h, SZUN_C, 80h, 24, 21
szu_val:     db 0
szu_ido:     db 0
