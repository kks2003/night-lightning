; ---- WISP RADIO: a titkos zenehallgató (a címképről LOCK). Saját programrész az OVL helyén; a fájlja (NLMUSICS.LVL):
;      0-7 KB ez a program, utána 2 KB-onként a dalok, mind a DAL_ITT címre fordítva
DAL_ITT     equ OVL + 1800h
ZN_DB       equ 17
ZN_BAL      equ 9                   ; ennyi van a bal oszlopban
ZN_Y        equ 48
SV_Y        equ 207                 ; a hangerőoszlopok alja
SV_DB       equ 10
radio:      call cim_lapok
            ld hl, 8000h
            ld de, 8001h
            ld bc, 77FFh
            ld (hl), 88h
            ldir
            ld hl, zn_fej
            ld de, 8000h
            call dzx7_standard
            xor a
.s:         push af
            call sor_ki
            pop af
            inc a
            cp ZN_DB
            jr nz, .s
            ld hl, szin_lila
            call szinez
            ld hl, sz_savok
            ld de, 8000h + 210 * 128
            call szoveg
            ld hl, szin_kek
            call szinez
            ld hl, sz_sugo
            ld de, 8000h + 226 * 128
            call szoveg
            ld c, 3                 ; az üres oszlopok
.o:         ld a, SV_DB - 1
.sz:        push af
            ld b, 11h
            call szelet
            pop af
            sub 1
            jr nc, .sz
            dec c
            jp p, .o
            call cim_kepre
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
            call savok
            call bemenet
            ld a, (uj_gomb)
            ld c, a
            bit 3, c
            jr nz, .ki
            bit 5, c
            jr nz, .szol
            ld a, c
            and 17h
            jr z, .k
            ld a, (hol)
            ld b, a
            bit 2, c
            jr z, .f1
            dec a                   ; fel
            jp p, .uj
            ld a, ZN_DB - 1
            jr .uj
.f1:        bit 4, c
            jr z, .f2
            inc a                   ; le
            cp ZN_DB
            jr c, .uj
            xor a
            jr .uj
.f2:        sub ZN_BAL              ; a másik oszlop
            jr nc, .uj
            add a, 2 * ZN_BAL
            cp ZN_DB
            jr c, .uj
            dec a
.uj:        ld (hol), a
            push af
            ld a, b
            call sor_ki
            pop af
            call sor_ki
            jr .k
.szol:      ld a, (szolo)
            ld b, a
            ld a, (hol)
            ld (szolo), a
            push af
            ld a, b
            cp ZN_DB
            call c, sor_ki
            pop af
            push af
            call sor_ki
            pop af
            call lejatsz
            jr .k
.ki:        ld a, (szolo)           ; a címképre a saját zenéje kell
            or a
            jr z, .ko
            ld hl, hz_intro
            call hg_zene
.ko:        call kep_el
            jp cim_vissza

; A. dal
lejatsz:    add a, a
            ld e, a
            ld d, 0
            ld hl, zn_dalok
            add hl, de
            ld e, (hl)
            inc hl
            ld d, (hl)
            push de
            call hg_csend
            call varj
            pop hl
            ld a, h
            or a
            jr nz, .itt
            ld a, l                 ; hányadik a fájlban
            add a, a
            add a, a
            add a, a
            add a, 20h
            ld e, a
            ld d, 0
            ld a, (lassu)
            push af
            ld a, L_ZENEK
            ld (lassu), a
            ld hl, 104h
            ld a, 8
            call masol
            pop af
            ld (lassu), a
            ld a, 4
            call lap
            ld hl, OVL_ITT
            ld de, DAL_ITT
            ld bc, 800h
            ldir
            call cim_lapok
            ld hl, DAL_ITT
.itt:       ld a, 0Fh               ; ha az M kikapcsolta, itt akkor is szól
            ld (zene_szol), a
            ld (hg_reteg), a
            jp hg_zene

; az A. név a listában
sor_ki:     ld (melyik), a
            ld hl, hol
            cp (hl)
            ld b, 1
            jr z, .a
            dec b
.a:         ld hl, szolo
            cp (hl)
            jr nz, .b
            set 1, b
.b:         ld a, b                 ; +1: itt áll, +2: ez szól
            add a, a
            add a, a
            ld e, a
            ld d, 0
            ld hl, zn_szin
            add hl, de
            call szinez
            ld a, (melyik)
            ld l, a                 ; * 17
            ld h, 0
            ld d, h
            ld e, l
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, de
            ld de, zn_nevek
            add hl, de
            ld a, (melyik)
            ld de, 8000h + ZN_Y * 128
            sub ZN_BAL
            jr nc, .j
            add a, ZN_BAL
            jr .y
.j:         ld e, 64
.y:         or a
            jr z, .kesz
            ld b, a
            ex de, hl
            push de
            ld de, 13 * 128
.l:         add hl, de
            djnz .l
            pop de
            ex de, hl
.kesz:      jp szoveg
szinez:     push de
            ld de, szin
            ld bc, 4
            ldir
            pop de
            ret

; a négy szólam hangereje: fölfelé gyorsan, lefelé lassan
savok:      ld ix, hg_t
            ld c, 0
.k:         push bc
            ld a, c
            cp 3
            jr z, .dob
            ld a, (ix + HT_NOTE)
            or a
            jr z, .van
            ld e, (ix + HT_INS)
            ld b, (ix + HT_AGE)
            call hg_env
            jr .van
.dob:       ld a, (sid_dptr + 1)
            or a
            jr z, .van
            ld a, 15
.van:       ld e, a                 ; * 11 / 16
            add a, a
            add a, a
            add a, e
            add a, a
            add a, e
            rrca
            rrca
            rrca
            rrca
            and 0Fh
            pop bc
            ld e, a
            ld hl, sv_most
            ld b, 0
            add hl, bc
            ld a, (hl)
            cp e
            jr z, .kov
            jr nc, .le
            ld d, 3
.fel:       ld a, (hl)
            inc (hl)
            push de
            push hl
            ld b, 0AAh
            cp 5
            jr c, .sz
            ld b, 0EEh
            cp 8
            jr c, .sz
            ld b, 0CCh
.sz:        call szelet
            pop hl
            pop de
            ld a, (hl)
            cp e
            jr z, .kov
            dec d
            jr nz, .fel
            jr .kov
.le:        ld a, (ido)
            and 1
            jr nz, .kov
            dec (hl)
            ld a, (hl)
            ld b, 11h
            call szelet
.kov:       ld de, HT_SIZE
            add ix, de
            inc c
            ld a, c
            cp 4
            jr nz, .k
            ret
; C = oszlop, A = szelet alulról, B = szín: 40 x 3 képpont; C marad
szelet:     push bc
            add a, a                ; Y = SV_Y - 4 - 4 * A
            add a, a
            cpl
            add a, SV_Y - 3
            ld h, a
            ld l, 0
            srl h
            rr l
            set 7, h
            ld a, c
            rrca
            rrca
            rrca
            add a, 6
            add a, l
            ld l, a
            ld a, b
            ld de, 108
            ld c, 3
.s:         ld b, 20
.b:         ld (hl), a
            inc hl
            djnz .b
            add hl, de
            dec c
            jr nz, .s
            pop bc
            ret
hol:        db 0
szolo:      db 0                    ; a címkép zenéje szól
melyik:     db 0
sv_most:    ds 4
zn_szin:    db 0BBh, 0BBh, 33h, 33h, 0FFh, 0FFh, 0FFh, 77h      ; a többi; ahol állunk; ami szól; mindkettő
            db 0EEh, 0EEh, 66h, 66h, 0FFh, 0EEh, 0EEh, 0CCh
szin_kek:   db 0BBh, 99h, 99h, 11h
szin_lila:  db 0FFh, 0DDh, 0DDh, 55h
sz_savok:   db "  LEAD    HARM    BASS    DRUM  ", 0
sz_sugo:    db "   FIRE: PLAY      ESC: BACK    ", 0
zn_nevek:   include "build/zenek.inc"
            include "betu.asm"
zn_fej:     incbin "build/radio.zx7"
            assert $ <= DAL_ITT
