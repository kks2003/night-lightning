; ============================================================================
; kalapacs.asm - a 4. pálya főellensége, a HAMMERWORKS: a kép tetején áll egy gerenda, rajta három kalapács, cellánként mozognak.
; Egy kalapács: felhúzza magát, lezúdul, szikrát szór, aztán lassan emelkedik; az ütéstől izzik, és csak kihűlésig sebezhető.
; ============================================================================
KA_MERET    equ 5                   ; +0 fázis, +1 idő, +2 kinyúlás (sor, -5: a gerendában), +3 a fej képe, +4 az izzás ideje
KA_AL       equ 0
KA_FESZIT   equ 1
KA_ZUHAN    equ 2
KA_LENT     equ 3
KA_EMEL     equ 4
KA_HALOTT   equ 5
KA_MAX      equ 19
KA_IZZAS    equ 150

fo_gorget:  ld a, 80h
            ld (r_scroll), a
            xor a
            ld (r_sx), a
            ret

fo_ossze:   ld hl, ka
            ld b, 3
.k:         ld (hl), KA_AL
            inc hl
            inc hl
            ld (hl), -5
            inc hl
            ld (hl), 0
            inc hl
            ld (hl), 0
            inc hl
            djnz .k
            xor a
            ld (ka_be), a
            ld a, 2                 ; (a mag itt mindig "nyitva")
            ld (fo_st), a
            ld a, 32
            ld (fo_x), a
            ld a, 96
            ld (fo_y), a
            ld a, 60
            ld (ka_ido), a
            ret

; 3: soronként előtolódik a gerenda, aztán a kalapácsok
ka_jon:     call fo_lovesek
            ld a, (ido)
            and 7
            jp nz, fo_utkoz
            ld hl, ka_be
            inc (hl)
            ld a, (hl)
            cp 6
            jr nc, .fejek
            ld b, a                 ; a gerenda alsó B sora
            ld c, a
            ld a, 5
            sub c
            ld l, a                 ; * 24
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            ld d, h
            ld e, l
            add hl, hl
            add hl, de
            ld de, ka_gerenda
            add hl, de
            ld c, 0
.s:         push bc
            push hl
            ld a, c
            ld e, 0
            call ka_cim
            ex de, hl
            pop hl
            ld bc, 24
            ldir
            pop bc
            inc c
            djnz .s
            ld a, EFF_PANCEL
            jp hg_effekt
.fejek:     ld ix, ka
            ld b, 3
.f:         inc (ix + 2)
            push bc
            call ka_rajz
            pop bc
            ld de, KA_MERET
            add ix, de
            djnz .f
            ld a, (ka + 2)
            dec a
            ret nz
            ld a, 4
            ld (fo), a
            ld a, 0FEh
            ld c, 40
            call hull_egy
            ld a, 0FCh
            ld c, 9
            jp hull_egy

; 4: a harc
ka_harc:    call ka_dont
            ld ix, ka
            ld b, 3
.k:         push bc
            call ka_egy
            pop bc
            ld de, KA_MERET
            add ix, de
            djnz .k
            call ka_kerek
            jp fo_celok

; mikor melyik: a Wisp fölötti, ha ép és pihen, különben a következő; kevesebb kalapács gyakrabban üt
ka_dont:    ld a, (allapot)
            or a
            ret nz
            ld a, (ido)             ; néha szilánk jön valamelyik szélről
            or a
            jr nz, .n
            ld c, 24
            ld a, (haj_x)
            cp 108
            jr nc, .b
            ld c, 192
.b:         ld a, 3
            call hull_egy
.n:         ld hl, ka_ido
            dec (hl)
            ret nz
            ld a, (haj_x)
            sub 12
            ld c, 0
            cp 68
            jr c, .v
            inc c
            cp 132
            jr c, .v
            inc c
.v:         ld b, 3
.ker:       ld a, c
            call ka_cime
            ld a, (hl)
            or a
            jr z, .megvan
            inc c
            ld a, c
            cp 3
            jr c, .j
            ld c, 0
.j:         djnz .ker
            ld a, 10
            ld (ka_ido), a
            ret
.megvan:    ld (hl), KA_FESZIT
            inc hl
            ld (hl), 38
            call ka_elok            ; három: 100, kettő: 80, egy: 60 képkocka NORMAL-on
            add a, a
            add a, a
            ld c, a
            add a, a
            add a, a
            add a, c
            add a, 40
            ld c, a
            ld a, (n_zar)
            call skala
            ld (ka_ido), a
            ld a, (ka_sor)          ; minden harmadik után rögtön jön egy másik is
            inc a
            cp 3
            jr c, .s
            xor a
.s:         ld (ka_sor), a
            ret nz
            ld a, 16
            ld (ka_ido), a
            ret

; hány ép kalapács van -> A
ka_elok:    ld hl, fo_hp
            ld bc, 300h
.k:         ld a, (hl)
            or a
            jr z, .n
            inc c
.n:         inc hl
            djnz .k
            ld a, c
            ret
; A = sorszám -> HL = a kalapács adata
ka_cime:    ld l, a
            add a, a
            add a, a
            add a, l
            ld hl, ka
            add a, l
            ld l, a
            ret nc
            inc h
            ret

; IX = kalapács, B = 3 - sorszám
ka_egy:     ld a, (ix + 4)          ; hűl
            or a
            jr z, .hideg
            dec (ix + 4)
.hideg:     ld e, a
            ld a, (ix)
            cp KA_HALOTT
            jr z, .halott
            ld a, e
            ld c, 0
            or a
            jr z, .kep
            inc c
            cp 50
            jr c, .kep
            inc c
.kep:       ld a, c
            cp (ix + 3)
            ld (ix + 3), a
            push af
            call .mozog
            pop de                  ; E: a jelzők; Z: a kép nem változott
            jp c, ka_rajz           ; C: elmozdult
            bit 6, e
            ret nz
            jp ka_rajz
.mozog:     ld a, (ix)
            or a
            ret z
            dec a
            jr z, .feszit
            dec a
            jr z, .zuhan
            dec a
            jr z, .lent
            ld a, (ix + 1)          ; emelkedik
            inc a
            ld (ix + 1), a
            cp 3
            ccf
            ret nc
            ld (ix + 1), 0
            dec (ix + 2)
            ld a, (ix + 2)
            dec a
            scf
            ret nz
            ld (ix), KA_AL
            ret
.halott:    ld (ix + 3), 3
            ld a, (ix + 2)
            or a
            jr z, .csepeg
            dec (ix + 2)
            jp ka_rajz
.csepeg:    dec (ix + 1)            ; a csonkból olvadt fém csöpög
            ret nz
            ld (ix + 1), 170
            call ka_kozep
            ld c, 60
            ld de, 0
            ld hl, 220h
            jp ka_golyo
.feszit:    dec (ix + 1)
            jr z, .indul
            ld a, (ix + 1)          ; remeg, a végén egészen fölhúzza
            and 3
            ret nz
            ld a, (ix + 1)
            cp 14
            ld a, -1
            jr c, .fel
            ld a, (ix + 1)
            rrca
            rrca
            and 1
.fel:       ld (ix + 2), a
            scf
            ret
.indul:     ld (ix), KA_ZUHAN
            push bc
            ld a, EFF_RAKETA
            call hg_effekt
            pop bc
            xor a
            ret
.lent:      dec (ix + 1)
            ret nz                  ; (a dec nem bántja a C-t: itt 0)
            ld (ix), KA_EMEL
            ret
.zuhan:     inc (ix + 2)
            ld a, (ix + 2)
            cp KA_MAX
            ret c
            ld (ix), KA_LENT
            ld (ix + 1), 14
            ld (ix + 4), KA_IZZAS
            push bc
            ld a, EFF_PRES
            call hg_effekt
            pop bc
            push bc
            call ka_kozep           ; két szikra ferdén fölfelé
            ld c, 218
            ld de, -1C0h
            ld hl, -90h
            call ka_golyo
            ld de, 1C0h
            ld hl, -90h
            call ka_golyo
            pop bc
            scf
            ret
; B = 3 - sorszám -> B = a kalapács közepe (sprite X)
ka_kozep:   ld a, 3
            sub b
            rrca
            rrca
            add a, 8 + 24 + 12
            ld b, a
            ret

; B, C = hely, DE, HL = sebesség (8.8): lövedék, ha van hely; B, C marad
ka_golyo:   push ix
            push hl
            ld ix, golyo + N_GOL * G_MERET
            ld a, N_GOL2
.k:         inc (ix)
            dec (ix)
            jr z, .van
            push de
            ld de, G_MERET
            add ix, de
            pop de
            dec a
            jr nz, .k
            pop hl
            pop ix
            ret
.van:       pop hl
            ld (ix), 1
            ld (ix + 2), b
            ld (ix + 4), c
            ld (ix + 5), e
            ld (ix + 6), d
            ld (ix + 7), l
            ld (ix + 8), h
            pop ix
            ret

; A = sor, E = oszlop -> HL a látszó térképen; B, C, E marad
ka_cim:     ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, l
            or e
            ld l, a
            ld a, (cel_lap)
            xor 4
            add a, high TERKEP
            add a, h
            ld h, a
            ret

; IX = kalapács, B = 3 - sorszám: egy szárdarab, a fej öt sora, alatta egy üres sor
ka_rajz:    ld a, 3
            sub b
            add a, a
            add a, a
            add a, a
            inc a
            ld e, a                 ; E = oszlop
            ld a, (ix + 3)          ; * 30
            add a, a
            ld c, a
            add a, a
            add a, a
            add a, a
            add a, a
            sub c
            ld c, a
            ld b, 0
            ld hl, ka_fej
            add hl, bc
            ld a, (ix + 2)
            add a, 4                ; a szár sora
            ld b, 7
.s:         cp 5                    ; a gerenda mögött nem látszik (a negatív is)
            jr c, .n
            cp 30
            jr nc, .n
            push af
            push bc
            push hl
            ld c, a
            ld a, b
            ld hl, ka_szar
            cp 7
            jr z, .r
            ld hl, ka_ures
            dec a
            jr z, .r
            pop hl
            push hl
.r:         push de
            push hl
            ld a, c
            call ka_cim
            ex de, hl
            pop hl
            REPT 6
            ldi
            ENDR
            pop de
            pop hl
            pop bc
            pop af
.n:         inc a
            push af
            ld a, b
            cp 7
            jr z, .m                ; a szár után a fej első sora jön
            push bc
            ld bc, 6
            add hl, bc
            pop bc
.m:         pop af
            djnz .s
            ret
ka_ures:    ds 6

; a lendkerekek: képkockánként egy, négy képkockánként új rajz; amelyik kalapács halott, azé áll
ka_kerek:   ld a, (ido)
            and 3
            cp 3
            ret z
            ld e, a
            call ka_cime
            ld a, (hl)
            cp KA_HALOTT
            ret z
            ld a, (ido)
            rrca
            rrca
            and 3
            cp 3
            jr c, .k
            xor a
.k:         add a, a
            add a, a
            add a, a
            add a, a
            ld c, a
            ld b, 0
            ld hl, ka_kerekek
            add hl, bc
            push hl
            ld a, e
            add a, a
            add a, a
            add a, a
            add a, 2
            ld e, a
            xor a
            call ka_cim
            ex de, hl
            pop hl
            ld b, 4
.s:         push bc
            REPT 4
            ldi
            ENDR
            ld a, 28
            add a, e
            ld e, a
            jr nc, .n
            inc d
.n:         pop bc
            djnz .s
            ret

; a célpontok (rakéta, Arc): az izzó fejek
fo_celok:   ld ix, ell
            ld iy, ka
            ld hl, fo_hp
            ld bc, 0
.k:         ld a, (hl)
            or a
            jr z, .n
            ld a, (iy + 4)
            or a
            jr nz, .van
            bit 3, (ix + 1)
            jr z, .n
            ld (ix), 0
            jr .n
.van:       ld (ix), 1
            ld (ix + 1), 8
            ld a, c
            rrca
            rrca
            add a, 44
            ld (ix + 2), a
            ld a, (iy + 2)
            add a, 5
            add a, a
            add a, a
            add a, a
            add a, 24 + 11
            ld (ix + 3), a
            ld (ix + 8), c
.n:         inc hl
            ld de, E_MERET
            add ix, de
            ld de, KA_MERET
            add iy, de
            inc c
            ld a, c
            cp 3
            jr c, .k
            ret

; B = X, C = Y (sprite-koordináta) -> A, Z: 0 üres, 1 páncél, 2-4: izzó kalapács; D, E, HL elromlik
fo_cella:   ld a, c
            sub 11
            jr c, .nem
            rrca
            rrca
            rrca
            and 1Fh
            ld d, a                 ; D = sor
            cp 5
            jr c, .gerenda
            ld a, b
            sub 12
            jr c, .nem
            rrca
            rrca
            rrca
            and 1Fh
            dec a                   ; a kalapácsok 8 cellánként
            ld e, a
            and 7
            cp 6
            jr nc, .nem
            ld h, a                 ; H = oszlop a kalapácson belül
            ld a, e
            rrca
            rrca
            rrca
            and 1Fh
            cp 3
            jr nc, .nem
            ld e, a
            push hl
            call ka_cime
            ld a, (hl)
            cp KA_HALOTT
            jr z, .nemh
            inc hl
            inc hl
            ld a, d
            sub 5
            sub (hl)
            jr c, .szar
            cp 5
            jr nc, .nemh
            inc hl
            inc hl
            ld a, (hl)
            pop hl
            or a
            jr z, .gerenda
            ld a, e
            add a, 2
            ret
.szar:      pop hl
            ld a, h
            dec a
            cp 4
            jr nc, .nem
.gerenda:   ld a, 1
            or a
            ret
.nemh:      pop hl
.nem:       xor a
            ret

; a kalapács szétesett (a fo_serul hívja): E = sorszám
ka_vege:    ld a, e
            call ka_cime
            ld (hl), KA_HALOTT
            inc hl
            ld (hl), 60
            inc hl
            inc hl
            inc hl
            ld (hl), 0
            ld hl, targy_f          ; Core esik belőle
            ld a, (hl)
            or a
            ret nz
            ld (hl), 1
            ld a, e
            rrca
            rrca
            add a, 44
            ld (targy_x), a
            ld a, 90
            ld (targy_y), a
            ret
; a végén minden sor üres
ka_torol:   xor a
            ld e, a
            call ka_cim
            ld d, h
            ld e, l
            inc e
            ld (hl), 0
            ld bc, 30 * 32 - 1
            ldir
            ret

ka:         ds 3 * KA_MERET
ka_be:      db 0
ka_ido:     db 60
ka_sor:     db 0
