; ---- a befejezés (NIGHT6.DAT): menekülés az aknában, a vihar vége, a felfelé úszó szöveg. A menete a ../proba/vegso.asm-é, a
;      képei (befejezes.py) itt nagy sprite-ok. A kártya színei a NICK palettájából jönnek, ezért az nem változhat: a csillagok és a csíkok is sprite-ok,
;      a NICK képe csak egyszínű: fekete, villanáskor fehér vagy kék
AK_IDO      equ 470                     ; a menekülés hossza
fonok:
fo_arc:
kristalyok:
sajat_mozg:
fo_mozgo:
viz:        ret
kezdet:     di
            ld sp, verem
            xor a
.ki:        out (0F8h), a               ; minden sprite ki
            ld b, a
            xor a
            out (0F9h), a
            ld a, b
            inc a
            cp 64
            jr nz, .ki
            ld hl, vs_meret
.m:         ld a, (hl)
            or a
            jr z, .mv
            push hl
            inc hl
            ld d, (hl)
            inc hl
            ld e, (hl)
            ld l, a
            call spr_meret
            pop hl
            inc hl
            inc hl
            inc hl
            jr .m
.mv:        ld b, 16
            ld l, S_ELOL
.s:         push bc
            ld de, 24 * 256 + 21
            call spr_meret
            pop bc
            inc l
            djnz .s
            ld hl, s_be
            ld b, 16
.b:         ld (hl), 0
            inc hl
            djnz .b
            ld a, HANGERO
            ld (hangero), a
            ld (cel_hang), a
            ld a, 0FCh
            ld (lat_lap), a
            call lap_ir
            xor a
            call kep_sotet
            ld hl, hz_szokes
            call hg_zene
            ld a, 190
            ld (haj_y), a
            ld hl, vs_r + 1             ; az akna két fele
            ld (hl), 80h
            ld hl, vs_r + 8
            ld (hl), 90h
            ei
; ---- 1. a menekülés
.k:         ld hl, (ora)
            inc hl
            ld (ora), hl
            ld de, AK_IDO
            or a
            sbc hl, de
            jp nc, vihar
            ld hl, (ora)
            add hl, hl                  ; a sebesség 2-ről 9 képpontra nő
            add hl, hl
            ld de, 512
            add hl, de
            ld de, (hely)
            add hl, de
            ld (hely), hl
            ld a, h
            neg
            and 7Fh                     ; a fal rajzának kezdősora: * 64
            ld h, a
            ld l, 0
            srl h
            rr l
            srl h
            rr l
            ld a, l
            ld (vs_r + 4), a
            ld (vs_r + 11), a
            ld a, h
            add a, low AKNA_C
            ld (vs_r + 5), a
            add a, AKNA_FEL
            ld (vs_r + 12), a
            ld a, high AKNA_C
            ld (vs_r + 6), a
            adc a, 0
            ld (vs_r + 13), a
            call veletlen               ; remeg
            ld a, (mag)
            ld b, a
            ld a, (ora + 1)
            or a
            ld a, b
            jr nz, .er
            and 1
.er:        and 3
            add a, a
            ld b, a
            ld a, KP_X
            sub b
            ld (vs_r + 2), a
            ld a, low (KP_X + 256)
            sub b
            ld (vs_r + 9), a
            call csikok
            call tuzek
            ld hl, ido
            inc (hl)
            ld a, (hl)
            and 1
            add a, 4
            ld (s_faz + 15), a
            ld a, 1
            ld (s_be + 15), a
            ld a, (ido)
            and 63
            add a, a
            add a, a
            ld l, a
            ld h, high szinusz
            ld a, (hl)
            sra a
            add a, 140
            ld (s_x + 30), a
            ld hl, (ora)
            ld de, -(AK_IDO - 60)
            add hl, de
            jr nc, .yk
            ld a, (haj_y)               ; a végén kilő
            sub 4
            jr nc, .y0
            xor a
.y0:        ld (haj_y), a
.yk:        ld a, (haj_y)
            ld (s_y + 30), a
            call vs_varj
            jp .k
; a mélyben futó csíkok három képe: egy szakasz világít, a fölötte lévő a csóvája, a harmadik fekete
CS_LEP      equ 12                      ; ennyi képpontnyi út után lép
csikok:     ld a, (ido)
            and 7Fh
            cp 3
            ld a, 0FCh
            jr nc, .nf
            ld a, 0FEh                  ; néha felvillan az egész
.nf:        ld (lat_lap), a
            ld hl, (ora)                ; ugyanaz a sebesség, mint a falaké
            add hl, hl
            add hl, hl
            ld de, (cs_ut)
            add hl, de
            ld de, 512
            add hl, de
            ld a, h
            sub CS_LEP
            jr c, .nl
            ld h, a
            ld a, (cs_f)
            dec a
            jp p, .f
            ld a, 2
.f:         ld (cs_f), a
.nl:        ld (cs_ut), hl
            ld a, (cs_f)
            ld hl, CSIK_C
; a háttér: A = hányadik kép, HL = az első címe / 256
hat_kep:    ld de, 78h
            or a
            jr z, .k
.n:         add hl, de
            dec a
            jr nz, .n
.k:         ld (vs_h + 5), hl
            ld e, 3Ch
            add hl, de
            ld (vs_h + 12), hl
            ret
cs_ut:      dw 0
cs_f:       db 0

; ---- 2. a Hollow Moon: távolodik, vihar, egy utolsó nagy villám, csend, fények
vihar:      xor a
            ld (vs_r + 1), a
            ld (vs_r + 8), a
            ld a, KP_X
            ld (vs_r + 2), a
            ld a, low (KP_X + 256)
            ld (vs_r + 9), a
            ld hl, s_be
            ld b, 16
.sb:        ld (hl), 0
            inc hl
            djnz .sb
            ld hl, hz_csend
            call hg_zene
            ld a, EFF_DORGES
            call hg_effekt
            call feher
            ld b, 4
.fv:        call vs_varj
            djnz .fv
            ld hl, cs_tav               ; a képek sora: kép, képkocka; a 80h bit: villanás
            call kepsor
            ld b, 100                   ; csend
            call pihen
            ld a, 40h
            call felirat
            ld b, 150
            call pihen
            ld hl, hz_vege_z            ; a zene, és sorban a fények
            call hg_zene
            xor a
            call felirat
            ld ix, vs_fenyek
            ld b, FENYEK
.f:         push bc
            ld b, 9
            call pihen
            ld l, (ix)
            ld h, (ix + 1)
            call .egy
            ld bc, 64                   ; két képsor
            add hl, bc
            call .egy
            ld bc, 3
            add ix, bc
            pop bc
            djnz .f
            ld a, 44h
            call felirat
            ld b, 250
            call pihen
            ld b, 60
            call pihen
            xor a
            call felirat
; a hold elúszik a jobb felső sarokba, közben összemegy; ahol megáll, ott marad a szöveg mögött
            xor a
            ld (vs_r + 1), a
            ld (vs_r + 8), a
            ld ix, vs_utja
            ld hl, 6C00h                ; 6C0000h-tól 3200h-nként
            ld b, UT_DB
.u:         push bc
            ld (vs_r + 14 + 5), hl
            ld a, (ix)
            ld (vs_r + 14 + 2), a
            ld a, (ix + 1)
            rlca
            rlca
            rlca
            rlca
            or 80h
            ld (vs_r + 14 + 1), a
            ld a, (ix + 2)
            ld (vs_r + 14 + 3), a
            push hl
            ld b, 1
            call pihen
            pop hl
            ld de, 3
            add ix, de
            pop bc
            ld de, 32h
            add hl, de
            djnz .u
            jp gorgo
; egy bájt a kártyára: HL = a cím alja (060000h-tól), (ix + 2) = az adat
.egy:       di                          ; a képkocka végén a lista is ide ír
            ld a, 80h
            out (0F8h), a
            ld a, l
            out (0F9h), a
            ld a, h
            out (0F9h), a
            ld a, 6
            out (0F9h), a
            ld a, 1
            out (0F9h), a
            xor a
            out (0F9h), a
            ld a, (ix + 2)
            out (0F9h), a
            ei
            ret
; 0: nincs, 40h, 44h: az egyik vagy a másik felirat
felirat:    ld hl, vs_r + 35 + 1
            or a
            jr z, .ki
            ld (vs_r + 35 + 5), a
            add a, 8
            ld (vs_r + 42 + 5), a
            ld (hl), 88h                ; (az Y 256 fölött van)
            ld hl, vs_r + 42 + 1
            ld (hl), 98h                ; (a jobb fél X-e is)
            ret
.ki:        ld (hl), a
            ld (vs_r + 42 + 1), a
            ret
cs_tav:     db 0 | 80h, 5, 1, 5, 2, 5, 3, 5, 4, 5
            db 5, 9, 6, 9, 7, 9, 6, 9, 5, 9, 6, 9, 7, 9, 6, 9, 5, 9, 6, 9, 7, 9, 6, 9, 5, 9, 6, 9, 7, 9
            db 8 | 80h, 5, 7, 4, 9 | 80h, 6, 7, 12, 9 | 80h, 4, 8 | 80h, 12, 10, 36, 11, 36, 12, 36, 13, 2, 0FFh
; HL = képek sora
kepsor:     ld a, (hl)
            cp 0FFh
            ret z
            inc hl
            ld b, (hl)
            inc hl
            push hl
            push bc
            push af
            and 7Fh                     ; * 7800h
            ld hl, 0
            ld de, 78h
            jr z, .k0
            ld b, a
.sz:        add hl, de
            djnz .sz
.k0:        xor a
            ld (vs_r + 4), a
            ld (vs_r + 11), a
            ld (vs_r + 5), hl
            ld e, 3Ch
            add hl, de
            ld (vs_r + 12), hl
            ld a, 80h
            ld (vs_r + 1), a
            ld a, 90h
            ld (vs_r + 8), a
            pop af
            pop bc
            rlca
            jr nc, .n
            push bc
            ld a, 1
            ld (villan), a
            ld a, EFF_DORGES
            call hg_effekt
            pop bc
.n:         call pihen
            pop hl
            jr kepsor
; B képkocka, közben megy a Wisp és pislognak a csillagok
pihen:      push bc
            push ix
            ld hl, ido
            inc (hl)
            ld a, (hl)
            rrca
            jr nc, .w
            ld hl, (vs_hol)             ; a Wisp útja
            ld a, (hl)
            or a
            jr nz, .wm
            ld (s_be + 15), a
            jr .w
.wm:        ld (s_x + 30), a
            inc hl
            ld a, (hl)
            ld (s_y + 30), a
            inc hl
            ld a, (hl)
            ld (s_faz + 15), a
            inc hl
            ld (vs_hol), hl
            ld a, 1
            ld (s_be + 15), a
.w:         ld hl, villan
            ld a, (hl)
            or a
            jr z, .cs
            inc (hl)
            cp 4
            jr c, .fh
            ld (hl), 0
.cs:        call csill_pal
            jr .v
.fh:        call feher
.v:         call vs_varj
            pop ix
            pop bc
            djnz pihen
            ret
; a három csillagcsoport fénye
csill_pal:  ld a, 0FCh
            ld (lat_lap), a
            ld a, (ido)
            rrca
            rrca
            rrca
            and 0Fh
            ld hl, CSILL_C
            jp hat_kep
feher:      ld a, 0FDh
            ld (lat_lap), a
            ret
; ---- 3. a szöveg: fokozatonként egy magas sprite, két képkockánként egy képponttal lejjebbről
gorgo:      ld a, (nehezseg)            ; * 7
            ld c, a
            add a, a
            add a, a
            add a, a
            sub c
            ld e, a
            ld d, 0
            ld hl, vs_tab
            add hl, de
            ld a, (hl)
            ld (gr_lap), a
            inc hl
            ld de, gr_vh
            ld bc, 6
            ldir
            call pont_ir
            xor a
            ld (s_be + 15), a
            ld hl, 0
            ld (gr_s), hl
            ld a, 80h
            ld (vs_r + 21 + 1), a
            ld a, 90h
            ld (vs_r + 28 + 1), a
.k:         ld hl, (gr_s)               ; * 64
            ld a, h
            ld h, l
            ld l, 0
            srl a
            rr h
            rr l
            srl a
            rr h
            rr l
            ld b, a
            ld a, l
            ld (vs_r + 21 + 4), a
            ld (vs_r + 28 + 4), a
            ld a, h
            ld (vs_r + 21 + 5), a
            ld (vs_r + 28 + 5), a
            ld a, (gr_lap)
            add a, b
            ld (vs_r + 21 + 6), a
            add a, 2
            ld (vs_r + 28 + 6), a
            call hajo_v
            call pisla
            ld hl, (gr_s)
            ld a, (ido)
            rrca
            jr c, .k
            ld de, (gr_veg)
            or a
            sbc hl, de
            jr z, .vege
            add hl, de
            inc hl
            ld (gr_s), hl
            ld de, (gr_vh)
            or a
            sbc hl, de
            jr nz, .k
            ld a, 1
            ld (vh_megy), a
            jr .k
.vege:      ld hl, s_x                  ; megáll; villogó PRESS FIRE
            ld de, s_y
            ld bc, 4 * 256 + 104
            ld a, K_SZOV + 4
            ld ix, s_faz
.pf:        ld (hl), c
            inc hl
            inc hl
            ex de, hl
            ld (hl), 222
            inc hl
            inc hl
            ex de, hl
            ld (ix), a
            inc ix
            inc a
            push af
            ld a, c
            add a, 24
            ld c, a
            pop af
            djnz .pf
.v:         ld a, (ido)
            rlca
            rlca
            rlca
            and 1
            ld b, a
            ld a, (vh_megy)             ; csak ha a Wisp már elment
            or a
            ld a, b
            jr z, .pe
            xor a
.pe:        ld hl, s_be
            ld b, 4
.pb:        ld (hl), a
            inc hl
            djnz .pb
            call hajo_v
            call pisla
            ld a, (uj_gomb)
            and 20h
            jr z, .v
; vissza az elejére
vs_vege:    ld sp, verem
            ld hl, hz_csend
            call hg_zene
            ld hl, s_be
            ld b, 16
.b:         ld (hl), 0
            inc hl
            djnz .b
            ld hl, vs_h + 1
            ld b, 9
            ld de, 7
.r:         ld (hl), 0
            add hl, de
            djnz .r
            ld a, 0FCh
            ld (lat_lap), a
            call vs_var
            call vs_var
            di
            ld a, 1
            call kep_sotet
            xor a
            ld (palya), a
            ld (atvitt + 2), a
            jp csapas.toltes
pisla:      ld hl, ido
            inc (hl)
            call csill_pal
; ez a képkocka kész; megvárja. ESC: az egésznek vége
vs_varj:    call vs_var
            push bc
            push ix
            call bemenet
            pop ix
            pop bc
            ld a, (uj_gomb)
            bit 3, a
            ret z
            jp vs_vege
vs_var:     push bc
            push ix
            ld hl, vs_h
            ld de, lista
            ld bc, 63
            ldir
            ld iy, lista + 63
            ld a, 9
            ld (lista_db), a
            ld bc, 0
.s:         ld a, S_ELOL
            add a, c
            ld (iy), a
            ld hl, s_be
            add hl, bc
            ld a, (hl)
            or a
            jr z, .ki
            ld hl, s_faz
            add hl, bc
            ld a, (hl)
            ld (iy + 4), b
            ld (iy + 5), a
            ld (iy + 6), 20h
            ld hl, s_x
            add hl, bc
            add hl, bc
            ld a, (hl)
            ld de, 32
            add hl, de
            ld d, (hl)
            ld l, a
            ld h, b
            add hl, hl
            push de
            ld de, KP_X - 48
            add hl, de
            pop de
            ld (iy + 2), l
            ld a, h
            rlca
            rlca
            rlca
            rlca
            or 80h
            ld e, a
            ld a, d
            add a, KP_Y - 21
            ld (iy + 3), a
            jr nc, .y8
            set 3, e
.y8:        ld a, e
.ki:        ld (iy + 1), a
            call kov
            inc c
            ld a, c
            cp 16
            jr nz, .s
            ld a, 1
            ld (kesz), a
.v:         ld a, (kesz)
            or a
            jr nz, .v
            call lap_ir
            pop ix
            pop bc
            ret
; a pontszám a szöveg rajzába, a bevezető nullák nélkül
pont_ir:    ld hl, pont
            ld c, 0                     ; hányadik jegy
.n:         ld a, (hl)
            cp '0'
            jr nz, .k
            inc hl
            inc c
            ld a, c
            cp 6
            jr nz, .n
.k:         push hl
            ld a, (hl)
            sub '0'
            ld l, a                     ; * 64
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld de, vs_szam
            add hl, de
            ld a, c                     ; a 12. oszloptól; a 16.-tól a jobb fél
            add a, 12
            bit 4, a
            ld b, 0
            jr z, .b
            ld b, 2
.b:         and 0Fh
            add a, a
            add a, a
            ld e, a                     ; B, D, E = cím
            ld a, (gr_pont)
            ld d, a
            ld a, (gr_pont + 1)
            add a, b
            ld b, a
            ld a, (gr_lap)
            add a, b
            ld b, a
            push bc
            ld c, 16
.s:         di
            ld a, 80h
            out (0F8h), a
            ld a, e
            out (0F9h), a
            ld a, d
            out (0F9h), a
            ld a, b
            out (0F9h), a
            ld a, 4
            out (0F9h), a
            xor a
            out (0F9h), a
            push bc
            ld bc, 4F9h
            otir
            pop bc
            ei
            ld a, e
            add a, 64
            ld e, a
            jr nc, .ns
            inc d
.ns:        dec c
            jr nz, .s
            pop bc
            pop hl
            inc hl
            inc c
            ld a, c
            cp 7
            jr nz, .k
            ret
vs_meret:   db 1, 128, 240, 2, 128, 240, 3, 128, 240, 4, 128, 240, 5, 160, 160, 6, 128, 240, 7, 128, 240, 8, 128, 16, 9, 128, 16, 0
; a rétegek: parancs, jelzők, X, Y, cím
vs_h:       db 1, 80h, KP_X, KP_Y, 0, 0, 0                          ; a háttér két fele: csíkok, csillagok
            db 2, 90h, low (KP_X + 256), KP_Y, 0, 0, 0
vs_r:       db 3, 0, KP_X, KP_Y, 0, 0, 0                            ; az akna, a teljes képek
            db 4, 0, low (KP_X + 256), KP_Y, 0, 0, 0
            db 5, 0, 0, 0, 0, 0, 0                                  ; az úszó hold
            db 6, 0, KP_X, KP_Y, 0, 0, 0                            ; a szöveg
            db 7, 0, low (KP_X + 256), KP_Y, 0, 0, 0
            db 8, 0, KP_X, low (KP_Y + 222), 0, 0, 20h              ; a felirat
            db 9, 0, low (KP_X + 256), low (KP_Y + 222), 0, 0, 20h
gr_lap:     db 0
gr_vh:      dw 0                        ; (ez a három együtt töltődik)
gr_veg:     dw 0
gr_pont:    dw 0
gr_s:       dw 0
ora:        dw 0
hely:       dw 0
vs_tuz:     ds 20
villan:     db 0
vs_hol:     dw vs_ut
            include "vegso.inc"         ; tuzek, hajo_v
