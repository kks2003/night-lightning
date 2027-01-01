; ---- a címképről LOCK-ra: a zenehallgató (a ../proba/zenek.asm szerint). A dalok a menü fájljában vannak, a 2. háttér helyén
;      (0FDh szegmens), mind a DAL_ITT címre fordítva; amelyik szól, az a közös program mögötti szabad helyre másolódik
DAL_ITT     equ OVL - 800h
            assert kozos_v <= DAL_ITT
ZN_DB       equ 17
ZN_BAL      equ 9                       ; ennyi van a bal oszlopban
SV_DB       equ 10
radio:      call nyugi
            xor a
.s:         push af
            call zn_sor
            pop af
            inc a
            cp ZN_DB
            jr nz, .s
            ld hl, sor_puf              ; a jobb oszlop utolsó helye üres
            ld de, sor_puf + 1
            ld bc, 11 * 128 - 1
            ld (hl), 88h
            ldir
            ld a, ZN_BAL - 1
            ld e, 4
            ld hl, sor_puf
            call fel_ki
            ld hl, zn_lila
            call szinez
            ld hl, sz_savok
            ld a, ZN_BAL
            call szoveg
            ld hl, zn_kek
            call szinez
            ld hl, sz_sugo
            ld a, ZN_BAL + 1
            call szoveg
            ld hl, rad_t
            ld a, RAD_DB
            ld bc, RAD_DB * 7
            ld e, 47
            call ret_mas
            call savok
            ld hl, rad_meret
            call valt_kep.hl
.k:         call savok
            call kocka
            call bemenet
            ld a, (uj_gomb)
            ld c, a
            bit 3, c
            jr nz, .ki
            bit 5, c
            jr nz, .szol
            and 17h
            jr z, .k
            ld a, (zn_hol)
            ld b, a
            bit 2, c
            jr z, .f1
            dec a                       ; fel
            jp p, .uj
            ld a, ZN_DB - 1
            jr .uj
.f1:        bit 4, c
            jr z, .f2
            inc a                       ; le
            cp ZN_DB
            jr c, .uj
            xor a
            jr .uj
.f2:        sub ZN_BAL                  ; a másik oszlop
            jr nc, .uj
            add a, 2 * ZN_BAL
            cp ZN_DB
            jr c, .uj
            dec a
.uj:        ld (zn_hol), a
            push af
            ld a, b
            call zn_sor
            pop af
            call zn_sor
            jr .k
.szol:      ld a, (zn_szolo)
            ld b, a
            ld a, (zn_hol)
            ld (zn_szolo), a
            push af
            ld a, b
            call zn_sor
            pop af
            push af
            call zn_sor
            pop af
            call lejatsz
            jr .k
.ki:        ld a, (zn_szolo)            ; a címképre a saját zenéje kell
            or a
            ld hl, hz_intro
            call nz, hg_zene
            xor a
            ld (zn_szolo), a
            jp cim_vissza

; -> NZ: a LOCK-ot most nyomták le
lock_e:     ld a, 1
            out (0B5h), a
            in a, (0B5h)
            cpl
            and 2
            ld hl, lock_v
            ld b, (hl)
            ld (hl), a
            cp b
            ret z
            or a
            ret
lock_v:     db 0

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
            halt
            pop hl
            bit 7, h                    ; 8000h-tól: a fájlban van, különben a programban
            jp z, hg_zene
            di
            ld a, 0FDh
            out (0B2h), a
            ld de, DAL_ITT
            ld bc, OVL - DAL_ITT
            ldir
            ld a, 0FCh
            out (0B2h), a
            ei
            ld hl, DAL_ITT
            jp hg_zene

; az A. név a listában: fél sor
zn_sor:     ld (zn_mely), a
            ld hl, zn_hol
            cp (hl)
            ld b, 1
            jr z, .a
            dec b
.a:         ld hl, zn_szolo
            cp (hl)
            jr nz, .b
            set 1, b
.b:         ld a, b                     ; +1: itt áll, +2: ez szól
            add a, a
            add a, a
            ld e, a
            ld d, 0
            ld hl, zn_szin
            add hl, de
            call szinez
            ld a, (zn_mely)
            ld l, a                     ; * 17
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
            ld de, sor_puf
.k:         ld a, (hl)
            or a
            jr z, .v
            inc hl
            push hl
            push de
            call betu
            pop hl
            ld de, 4
            add hl, de
            ex de, hl
            pop hl
            jr .k
.v:         ld hl, sor_puf
            ld e, 0
            ld a, (zn_mely)
            sub ZN_BAL
            jp c, .bal
            ld e, 4
            jp fel_ki
.bal:       add a, ZN_BAL
            jp fel_ki

; a négy szólam hangereje: fölfelé gyorsan, lefelé lassan; minden magassághoz külön rajz van a kártyán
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
.van:       ld e, a                     ; * 11 / 16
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
            ld hl, zn_most
            ld b, 0
            add hl, bc
            ld a, (hl)
            cp e
            jr z, .kov
            jr nc, .le
            add a, 3
            cp e
            jr c, .be
            ld a, e
            jr .be
.le:        ld d, a
            ld a, (ido)
            rrca
            ld a, d
            jr c, .kov
            dec a
.be:        ld (hl), a
.kov:       add a, a                    ; a sprite címe: SAV_C + 4 * magasság
            add a, a
            push bc
            push af
            ld a, c                     ; * 7
            add a, a
            add a, a
            add a, a
            sub c
            ld c, a
            ld hl, rad_sav + 5
            add hl, bc
            pop af
            add a, low SAV_C
            ld (hl), a
            inc hl
            ld a, high SAV_C
            adc a, 0
            ld (hl), a
            pop bc
            ld de, HT_SIZE
            add ix, de
            inc c
            ld a, c
            cp 4
            jr nz, .k
            ret
zn_hol:     db 0
zn_szolo:   db 0                        ; a címkép zenéje szól
zn_mely:    db 0
zn_most:    ds 4
sz_savok:   db "  LEAD    HARM    BASS    DRUM  ", 0
sz_sugo:    db "   FIRE: PLAY      ESC: BACK    ", 0
rad_meret:  db 1, 128, 240, 2, 128, 240, 19, 128, 44, 20, 128, 44
BE_I        = 21
            DUP 2 * (ZN_BAL + 2)
            db BE_I, 128, 11
BE_I        = BE_I + 1
            EDUP
            db 43, 40, 40, 44, 40, 40, 45, 40, 40, 46, 40, 40, 0
RAD_DB      equ 8 + 2 * (ZN_BAL + 2)
rad_sav     equ vs_h + (RAD_DB - 4) * 7
