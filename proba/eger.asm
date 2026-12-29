; ---- USB-egér a kártyán: bármikor bedugható. Bal gomb: tűz, jobb: Arc, középső: szünet -----------------------------
EG_KUSZ     equ 40                  ; ennyi elmozdulás egy lépés a menükben
EG_SOR      equ 32                  ; ennyi elmozdulás várhat a hajóra (fél képpontok)
EG_MAX      equ 2                   ; és legfeljebb ennyi képpontot lép egy képkocka alatt: ugyanannyit, mint a billentyűkkel
; A = a kártya regisztere -> A = az értéke; indulás előtt tiltva hagyja a megszakítást
kreg:       push bc
            ld b, a
            ld a, (gfx)
            ld c, a
            di
            out (c), b
            inc c
            in b, (c)
            ld a, (irq_be)
            or a
            ld a, b
            pop bc
            ret z
            ei
            ret
; D: a gombok bitjeihez hozzáveszi az egér gombjait; (eg_dx, eg_dy): elmozdulás, (eg_lep): lépés a menükben
eger_be:    xor a
            ld h, a
            ld l, a
            ld (eg_dx), hl
            ld (eg_lep), a
            ld a, 0D0h
            call kreg
            dec a
            ret nz
            ld a, 0D1h
            call kreg
            rra
            jr nc, .b
            set 5, d
.b:         rra
            jr nc, .k
            set 3, d
.k:         rra
            jr nc, .j
            set 6, d
.j:         ld a, 0D2h
            call kreg
            ld (eg_dx), a
            ld bc, 0201h            ; balra, jobbra
            ld hl, eg_mx
            call .gyujt
            ld a, 0D3h
            call kreg
            ld (eg_dy), a
            ld bc, 0410h            ; fel, le
            ld hl, eg_my
.gyujt:     call eg_hozza
            ld (hl), a
            bit 7, a
            jr nz, .neg
            cp EG_KUSZ
            ret c
            jr .lep
.neg:       ld c, b
            cp 256 - EG_KUSZ
            ret nc
.lep:       ld a, c
            ld (eg_lep), a
            ld hl, 0
            ld (eg_mx), hl
            ret
; A + (HL), előjelesen, a szélén megállva
eg_hozza:   add a, (hl)
            ret po
            ld a, 7Fh
            adc a, 0
            ret
; A = a Wisp helye, HL = eg_px vagy eg_py, B = legkisebb, C = legnagyobb + 1 -> A = új helye, D = ennyit lépett
eg_told:    push af
            inc hl
            inc hl
            ld a, (hl)
            dec hl
            dec hl
            call eg_hozza
            ld d, EG_SOR
            call .kozott
            ld (hl), a
            sra a
            ld d, EG_MAX
            call .kozott
            ld d, a
            add a, a
            neg
            add a, (hl)
            ld (hl), a
            pop af
            add a, d
            cp b
            jr nc, .n
            ld (hl), 0
            ld a, b
.n:         cp c
            ret c
            ld (hl), 0
            ld a, c
            dec a
            ret
.kozott:    bit 7, a                ; -D és D közé
            jr nz, .m
            cp d
            ret c
            ld a, d
            ret
.m:         neg
            cp d
            jr c, .m1
            ld a, d
.m1:        neg
            ret
eg_px:      db 0                    ; ennyi vár még
eg_py:      db 0
eg_dx:      db 0
eg_dy:      db 0
eg_mx:      db 0
eg_my:      db 0
eg_lep:     db 0
mentetlen:  db 0                    ; nem 0: a ranglista új eredménye nincs kiírva
mentett:    db 0                    ; kilépéskor sikerült
; induláskor, ha pendrive van a kártyában: USE MOUSE?
eger_ker:   ld a, 0D0h
            call kreg
            cp 2
            jr nz, .v
            call kartya_be
            ld a, 2
            call tabla_be
            ld a, (megvan)
            or a
            jr nz, .v
            call ovl_cim
            call cim_lapok
            ld hl, 8000h + 198 * 128
            ld de, 8001h + 198 * 128
            ld bc, 42 * 128 - 1
            ld (hl), l
            ldir
            call tolt_felirat
.v:         ld a, (P_SAVE)
            out (2), a
            ei
            ret
; a címképről kilépés; ha van nem mentett eredmény, előbb visszakéri a pendrive-ot
eg_kilep:   ld a, (mentetlen)
            or a
            jp z, kilep
            ld a, 3
            jp tabla_be
