; ---- szünet, a kilépés kérdése, a képváltás szóló zene alatt, a pálya végi villámcsapás, a titkos zenehallgató betöltése ----
SZ_MENT     equ fo_kep + 192            ; a sprite-regiszterek mentése (112 bájt)
            assert SZ_MENT + 112 <= BEM_GYURU
; egy képkocka vége
varj:       ld a, 1
            ld (kesz), a
.v:         ld a, (kesz)
            or a
            jr nz, .v
            ret
; A = a kártya regisztere, B = érték
ki_reg:     ld c, a
            di
            push bc
            ld a, (gfx)
            ld c, a
            pop de
            out (c), e
            inc c
            out (c), d
            ei
            ret
; mind a négy TVC szín A
egyszin:    out (60h), a
            out (61h), a
            out (62h), a
            out (63h), a
            ret
sprite_el:  ld hl, s_be
            ld b, 16
.k:         ld (hl), 0
            inc hl
            djnz .k
            ret
; a kártya képe eltűnik, a csillagos ég marad; közben szól a zene
kep_el:     call sprite_el
            xor a
            out (0), a
            call varj
            di
            ld hl, zaro
            call regs
            ei
            ret
; a 6-7. lap képe látszik
cim_kepre:  di
            ld hl, cim_reg
            call regs
            ld hl, cim_reg2
            call regs
            xor a
            ld (r_scroll), a
            ld (r_sx), a
            ld a, (irq_be)          ; (indulás előtt még nem jöhet megszakítás)
            or a
            ret z
            ei
            ret

; ---- a címképről ESC-re: QUIT GAME? NO vagy YES
kerdes:     call sprite_el
            call kd_torol
            call cim_lapok
            ld hl, (cim_kerd)
            ld de, 8000h + 198 * 128 + 28
            ld c, 72
            call kiir
            xor a
.v:         ld (valasz), a
            add a, 3
            call neh_ir.a
.k:         ld hl, ido
            inc (hl)
            ld a, (hl)
            rrca
            rrca
            rrca
            and 0Fh
            ld l, a
            ld h, 0
            call csill_pal
            call varj
            call bemenet
            ld a, (uj_gomb)
            bit 3, a
            jr nz, .nem
            bit 5, a
            jr nz, .dont
            and 17h
            jr z, .k
            ld a, EFF_FEGYVER
            call hg_effekt
            ld a, (valasz)
            xor 1
            jr .v
.dont:      ld a, (valasz)
            or a
            jp nz, eg_kilep
.nem:       call kd_torol
            call neh_ir
; vissza a címkép ciklusába; a tüzet előbb fel kell engedni
cim_megint: xor a
            ld (vege_t), a
            ld h, a
            ld l, a
            ld (tetlen), hl
            jp cim.k
kd_torol:   xor a                   ; (az egész képet: éppen villámolhatott)
            out (0), a
            out (60h), a
            call cim_resz
            jp lap_vissza

; ---- a LEVEL CLEAR, a GAME OVER és a befejezés után: fehér villanás, mennydörgés, sötét; aztán jön a következő pálya vagy a ranglista
csapas:     ld a, (allapot)         ; a pálya végén kettényílik a kép (nyilas.asm)
            cp 3
            jp z, ovl_nyilas
.sima:      di                      ; (a bemondás még szólhat)
            call bem_allj
            ei
            call hg_csend
            ld a, EFF_DORGES
            call hg_effekt
            ld a, HANGERO
            ld (cel_hang), a
            call sprite_el
            call varj
            call mod4               ; négy színnel az egész kép egyszerre vált
            ld hl, csapas_t
.k:         ld a, (hl)
            inc hl
            ld b, (hl)
            inc hl
            out (0), a
            call egyszin
            push hl
            push bc
            ld a, 0A0h
            ld b, 0
            call ki_reg
            pop bc
.v:         call varj
            djnz .v
            pop hl
            ld a, (hl)
            cp 0FEh
            jr nz, .k
            xor a
            ld (cel_hang), a        ; elhal
            ld b, 16
.h:         call varj
            djnz .h
            jp cimre
csapas_t:   db 0FFh, 4, 0, 3, 0FFh, 3, 51h, 2, 0, 9, 51h, 2, 0FFh, 2, 0, 70, 0FEh

; ---- szünet: a játék áll és néma; CONTINUE vagy MAIN MENU. A feliratok a 3. lap felső felén kapnak helyet (32-52. fázis)
SZ_FAZ      equ 32
szunet:     ld a, (kesz)
            or a
            jr nz, szunet
            ld hl, s_x
            ld de, SZ_MENT
            ld bc, 112
            ldir
            di                      ; a bemondás is megáll, a mostani kép első mintájánál
            ld hl, bem_ker
            ld a, (hl)
            ld (hl), 0
            or a
            jr nz, .bem
            ld a, (0039h)
            sub low irq
            jr z, .bem
            xor a
            out (5), a
            ld a, 2
            out (6), a
            out (7), a
            ld hl, irq
            ld (0039h), hl
            ld hl, (bem_p)
.vissza:    dec hl
            bit 2, h                ; a gyűrű eleje elé ért
            jr nz, .benn
            ld h, high BEM_GYURU + 1
.benn:      bit 6, (hl)             ; ez jelzi a kép helyét
            jr z, .vissza
            inc hl
            res 1, h
            dec l                   ; (a bem_indit az alsó bájtot lépteti)
            ld (bem_p), hl
            ld a, 1
.bem:       ld (bem_all), a
            ei
            ld a, 1
            ld (szun), a
            ld a, 3
            call lap3
            ld a, 4                 ; a tömörített képek a címképernyő adatai közt várnak
            call lap
            ld hl, (cim_szun - OVL + CIM_ITT)
            ld de, CIM_ITT - OVL
            add hl, de
            ld de, 0E000h
            call dzx7_standard
            ld hl, 0EC00h           ; a nyíl
            ld de, 0F500h
            ld bc, 256
            ldir
            ld hl, 0E400h           ; a két választás halványan is
            ld de, 0EC00h
            ld bc, 800h
.hal:       push bc
            ld a, (hl)
            inc hl
            ld c, a
            rrca
            rrca
            rrca
            rrca
            call .szin
            add a, a
            add a, a
            add a, a
            add a, a
            ld b, a
            ld a, c
            call .szin
            or b
            ld (de), a
            inc de
            pop bc
            dec bc
            ld a, b
            or c
            jr nz, .hal
            ld a, (r_spr)           ; a Wisp mostani képe is ide kell
            call lap
            ld a, (s_faz + 15)
            and 3Fh
            or 80h
            ld h, a
            ld l, 0
            ld de, 0F400h
            ld bc, 256
            ldir
            call lap_vissza
            ld hl, s_x
            ld de, s_y
            ld bc, 3 * 256 + 84
.sor:       push bc
            ld b, 4
            ld a, 72
.osz:       ld (hl), a
            inc hl
            inc hl
            ex de, hl
            ld (hl), c
            inc hl
            inc hl
            ex de, hl
            add a, 24
            djnz .osz
            pop bc
            ld a, c
            add a, 32
            ld c, a
            djnz .sor
            ld hl, s_elo
            ld de, s_be
            ld b, 13
            ld a, 1
.be:        ld (hl), a
            ld (de), a
            inc hl
            inc de
            djnz .be
            ex de, hl
            ld (hl), b
            inc hl
            ld (hl), b
            ld a, 50
            ld (s_x + 2 * 12), a
            ld a, SZ_FAZ + 21
            ld (s_faz + 12), a
            dec a
            ld (s_faz + 15), a
            xor a
.v:         ld (valasz), a
            ld hl, s_faz            ; négyesével: PAUSE, CONTINUE, MAIN MENU
            ld c, SZ_FAZ
            call .negy
            ld c, SZ_FAZ + 4
            or a
            jr z, .c
            ld c, SZ_FAZ + 12
.c:         call .negy
            ld c, SZ_FAZ + 16
            or a
            jr z, .m
            ld c, SZ_FAZ + 8
.m:         call .negy
            or a                    ; villogó nyíl a kijelölt sor előtt
            ld a, 116
            jr z, .ny
            ld a, 148
.ny:        ld (s_y + 2 * 12), a
            xor a
.k:         ld (valaszt_t), a
            cpl
            rlca
            rlca
            rlca
            and 1
            ld (s_be + 12), a
            call varj
            ld a, 9Eh               ; (a kép alján vagyunk)
            ld b, 3
            call ki_reg
            call bemenet
            ld a, (uj_gomb)
            bit 3, a
            jr nz, .tovabb
            bit 5, a
            jr nz, .dont
            and 17h
            ld a, (valaszt_t)
            jr nz, .masik
            inc a
            jr .k
.masik:
            ld a, (valasz)
            xor 1
            jr .v
.dont:      ld a, (valasz)
            or a
            jp nz, ujcim
.tovabb:    ld hl, SZ_MENT          ; fél másodpercig még áll a kép, hogy látszódjon, mi hol van
            ld de, s_x
            ld bc, 112
            ldir
            call varj
            ld a, (r_spr)
            ld b, a
            ld a, 9Eh
            call ki_reg
            ld b, 25
.var:       call varj
            djnz .var
            ld a, (cel_hang)
            dec a
            ld (hangero), a
            ld hl, bem_all
            ld a, (hl)
            ld (hl), 0
            ld (bem_ker), a
            xor a
            ld (szun), a
            ret
.negy:      ld b, 4
.n:         ld (hl), c
            inc hl
            inc c
            djnz .n
            ret
.szin:      and 0Fh                 ; a sárgából szürke
            cp 14
            jr c, .s1
            ld a, 7
.s1:        cp 6
            ret nz
            ld a, 3
            ret
valasz:     db 0
valaszt_t:  db 0
bem_all:    db 0                    ; a szünet előtt szólt a bemondás

; ---- a címképről LOCK-ra: a zenehallgató; elsőre a fájlját is be kell tölteni
lock_e:     ld a, (0B11h)           ; -> NZ: most nyomták le; C marad
            and 0F0h
            or 6
            out (3), a
            in a, (58h)
            cpl
            and 20h
            ld hl, lock_v
            ld b, (hl)
            ld (hl), a
            cp b
            ret z
            or a
            ret
lock_v:     db 0
zenek:      ld a, 1
            ld (zene_el), a
            call kep_el
            ld a, (megvan)
            bit 6, a
            jr nz, .van
            ld a, 1                 ; töltés közben csend
            ld (szun), a
            call varj
            di
            xor a
            ld (irq_be), a
            call egyszin            ; töltés közben sötét
            ld hl, fajl_z
            ld de, fajlnev + 3
            ld bc, 5
            ldir
            ld a, 'S'
            ld (de), a
            ld a, (lassu)
            ld (kell), a
            ld a, L_ZENEK
            ld (lassu), a
            ld sp, (basic_sp)
            call os_be
            call tolt
            di
            ld sp, verem
            push af
            ld a, (kell)
            ld (lassu), a
            call fekete             ; az operációs rendszer írhatott a képre
            ld a, 90h
            out (2), a
            call csillagos
            call mod4
            ld a, (cel_hang)
            dec a
            ld (hangero), a
            xor a
            ld (szun), a
            call it_be
            call lap_vissza
            pop af
            jr z, .jo
            ld a, EFF_SERUL         ; nincs meg a fájl
            call hg_effekt
            jp cim_vissza
.jo:        ld hl, megvan
            set 6, (hl)
.van:       ld a, L_ZENEK
            jp lassu_ovl
