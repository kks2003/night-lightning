; ============================================================================
; elo.asm - a 3. pályától: mozgó csempék. A csempekészlet utolsó MOZGO helye nem cserélődik: a rajzuk 8 fázisban a gyors RAM
; 5. lapján van (fázisonként MOZGO éjszakai, aztán MOZGO nappali csempe), innen kerül képkockánként 128 bájt a látszó készletbe.
; ============================================================================
L_MOZGO     equ 5
MOZGO       equ 32

; a pálya elején: mind a két készlet az első fázissal
elo_kezd:   xor a
            ld (el_faz), a
            ld (el_db), a
            ld b, 16
.k:         push bc
            ld a, b
            cp 9
            ld c, 0
            jr c, .e
            ld c, 20h
.e:         call elo_masol
            pop bc
            djnz .k
            ret

; képkockánként
elo:        ld a, (fo)
            cp 2
            ret nc
            ld a, (r_font)
            and F_EJ ^ F_FENY
            add a, a
            add a, a
            add a, a
            ld c, a                 ; C = 0: éjszaka, 20h: nappal
; a következő 128 bájt
elo_masol:  ld a, 1
            call .lapoz
            ld a, (el_db)
            ld e, a
            rrca
            ld l, a
            and 80h
            ld b, a                 ; B = a cím alsó bájtja (0 vagy 80h)
            ld a, l
            and 3
            ld h, a                 ; 100h-s egységben: 0-3
            add a, 80h + (256 - MOZGO) / 8
            add a, c
            ld d, a
            IF RESZ >= 4            ; az 5. és a 6. négyes a két prés: saját ütemük van
            ld a, (el_db)
            cp 5
            ld a, (pr_a)
            jr z, .pr
            ld a, (el_db)
            cp 6
            ld a, (pr_b)
            jr z, .pr
            ENDIF
            ld a, (el_faz)
.pr:        add a, a
            add a, a
            add a, a
            add a, h
            bit 5, c
            jr z, .ej
            add a, 4
.ej:        or 0C0h
            ld h, a
            ld l, b
            ld a, e
            inc a
            and 7
            ld (el_db), a
            jr nz, .nf
            ld a, (el_faz)
            inc a
            and 7
            ld (el_faz), a
.nf:        ld e, b
            REPT 128
            ldi
            ENDR
            ld a, L_PALYA
            call lap3
            ld a, 3
            jp lap
.lapoz:     push bc
            call lap
            ld a, L_MOZGO
            call lap3
            pop bc
            ret
el_faz:     db 0
el_db:      db 0

            IF RESZ == 3
; ---- 6: búvárgép. A víz alatt jön (a félig átlátszó hullámok mögött: ott lövés nem éri, csak az Arc), fölbukkan, tüzel, alámerül
UJ_IDO      equ 62
UJ_KI       equ 170
sajat_mozg: ld a, (ix + 5)
            or a
            jr nz, .nk
            ld (ix + 9), 1
.nk:        cp 255
            jr z, .t
            inc (ix + 5)
.t:         cp UJ_IDO
            jr c, .kovet
            jr z, .fel
            cp UJ_KI
            jr z, .le
            jr nc, .ki
            rrca                    ; fönt: lassan sodródik
            jr c, .y0
            inc (ix + 3)
.y0:        ld a, (ix + 5)
            and 3
            call z, .oldal
            jr .kesz
.fel:       ld (ix + 9), 0
            ld (ix + 7), 5
            jr .hang
.le:        ld (ix + 9), 1
.hang:      ld a, EFF_CSOBB
            call hg_effekt
            jr .kesz
.kovet:     and 1
            call z, .oldal
            inc (ix + 3)
            jr .kesz
.ki:        ld a, (ix + 3)
            add a, 3
            ret c
            ld (ix + 3), a
.kesz:      ld a, (ix + 3)
            or a
            ret
.oldal:     ld a, (haj_x)
            cp (ix + 2)
            ret z
            jr c, .bal
            inc (ix + 2)
            ret
.bal:       dec (ix + 2)
            ret
            ENDIF
