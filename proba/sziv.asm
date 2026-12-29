; ============================================================================
; sziv.asm - az 5. pálya: teleportáló őrszemek, és a végső főellenség, a HEART OF THE STORM
; A gömb körül három őrszem kering. Amíg él egy is, zárva van; közben a Wisp fölé áll, és villámoszlopot lő lefelé.
; ============================================================================
SZ_IDO      equ 140                 ; a villámoszlop teljes ideje: célzás, előjel (90-től), kisülés (50-től)
SZ_ELO      equ 90
SZ_LO       equ 50

; 6: őrszem: ereszkedik, eltűnik, és a Wisp közelében bukkan föl; 7: a gömb körül kering
sajat_mozg: ld a, (ix + 8)
            cp 7
            jr z, .kering
            inc (ix + 5)
            ld a, (ix + 3)
            cp 150
            jr nc, .ki
            ld a, (ix + 5)
            cp 44
            jr c, .le
            jr z, .el
            cp 60
            jr z, .ugrik
            cp 70
            jr c, .all
            ld (ix + 5), 0          ; újra látszik
            ld (ix + 9), 0
            ld (ix + 7), 5
            jr .all
.ki:        ld a, (ix + 3)
            add a, 3
            ret c
            jr .y
.el:        ld (ix + 9), 1
            ld a, EFF_TUKOR
            call hg_effekt
            jr .all
.ugrik:     call veletlen
            and 7Fh
            ld c, a
            ld a, (haj_x)
            add a, c
            jr c, .jsz
            sub 64
            jr nc, .b
            xor a
.b:         cp 26
            jr nc, .b1
            ld a, 26
.b1:        cp 190
            jr c, .x
.jsz:       ld a, 190
.x:         ld (ix + 2), a
.all:       ld a, (ix + 3)
            or a
            ret
.le:        ld a, (ix + 3)
            inc a
.y:         or a
            ret
.kering:    ld a, (sz_gyors)
            add a, (ix + 5)
            ld (ix + 5), a
            ld l, a
            ld h, high szinusz
            ld b, (hl)
            ld a, b
            add a, a
            add a, b                ; +-72
            ld c, a
            ld a, (fo_x)
            add a, 76
            add a, c
            ld (ix + 2), a
            ld a, l
            add a, 64
            ld l, a
            ld a, (hl)              ; +-60
            ld c, a
            sra c
            add a, a
            add a, c
            ld c, a
            ld a, (fo_y)
            sub 96 - 48 - 11
            add a, c
            or a
            ret

; a fo_szem elején: NZ, ha a gömb most mást csinál
sz_szem:    ld a, (sz_ido)
            or a
            jr nz, .villam
            ld a, (fo_st)
            ld hl, sz_volt
            ld c, (hl)
            ld (hl), a
            or a
            jr nz, .rendes          ; nyílik, nyitva, csukódik: a megszokott módon
            ld a, c
            or a
            call nz, .orok
            ld hl, ell + 3 * E_MERET ; él-e még őrszem
            ld de, E_MERET
            ld bc, 300h
.k:         ld a, (hl)
            dec a
            jr nz, .n
            inc c
.n:         add hl, de
            djnz .k
            ld a, 1
            inc c
            dec c
            jr z, .c
            ld hl, sz_koz           ; ideje villámot lőni?
            dec (hl)
            jr nz, .c0
            ld (hl), 200
            ld a, (allapot)
            or a
            jr nz, .c0
            ld a, SZ_IDO
            ld (sz_ido), a
.c0:        ld a, 3
.c:         ld (fo_c), a
.rendes:
            xor a
            ret
.villam:    dec a
            ld (sz_ido), a
            cp SZ_ELO - 2
            jr nc, .kesz
            ld hl, sz_villam
            cp SZ_LO
            jr nc, .elo
            or a
            jr z, .torol
            cp SZ_LO - 1
            jr nz, .nd
            push af
            ld a, EFF_DORGES
            call hg_effekt
            pop af
.nd:        ld de, 8
            add hl, de
            rrca
            rrca
            jr c, .r
            add hl, de
.r:         call .rajz
            ld a, (allapot)
            or a
            jr nz, .kesz
            ld a, (fo_x)
            add a, 76 + 17
            ld hl, haj_x
            sub (hl)
            cp 35
            call c, serules
.kesz:      or 1
            ret
.elo:       and 4                   ; az előjel villog
            jr z, .rajz1
.torol:     ld hl, sz_ures
.rajz1:     call .rajz
            jr .kesz
; HL = 2 x 4 csempe: a gömb alatt végig, a látszó térképre
.rajz:      ld a, (fo_y)
            rrca
            rrca
            rrca
            and 1Fh
            cp 30
            ret nc
            ld c, a                 ; C = sor
            ld a, (fo_x)
            rrca
            rrca
            rrca
            and 1Fh
            add a, 6
            ld e, a
            push hl
            ld l, c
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
            ex de, hl
            pop hl
            ld a, 30
            sub c
            ld b, a
.s:         push bc
            bit 0, b
            push hl
            jr z, .p
            ld bc, 4
            add hl, bc
.p:         REPT 4
            ldi
            ENDR
            pop hl
            ld a, 28
            add a, e
            ld e, a
            jr nc, .sn
            inc d
.sn:        pop bc
            djnz .s
            ret
; három új őrszem, minden körben gyorsabbak
.orok:      ld hl, sz_gyors
            ld a, (hl)
            cp 3
            jr nc, .g
            inc (hl)
.g:         ld c, 10                ; az őrszemek ereje a fokozattól függ
            ld a, (n_ero)
            call skala
            ld (.ero + 3), a
            ld b, 3
            xor a
.o:         push bc
            push af
            ld c, 108
            ld a, 7                 ; (a 0. fajta: az 1. rajza itt a mag lövedéke)
            call hull_egy
            pop af
            ld (ix + 5), a
.ero:       ld (ix + 6), 10
            ld (ix + 3), 20
            add a, 85
            pop bc
            djnz .o
            ld a, EFF_FEGYVER
            jp hg_effekt

sz_gyors:   db 0
sz_volt:    db 1
sz_ido:     db 0
sz_koz:     db 170
sz_ures:    ds 8
