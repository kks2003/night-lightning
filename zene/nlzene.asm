; ============================================================================
; Night Lightning, zenei vázlat. Szóköz nyomva: ionfelhő (csak basszus és dob), elengedve: Arc. ESC: kilépés
; Copyright (C) 2026 kks2003 és a közreműködők. GNU GPL 2 vagy későbbi (../COPYING).
; ============================================================================
            include "cas.inc"
P_SAVE      equ 0003h

start:      push ix
            push iy
            exx
            push bc
            push de
            push hl
            exx
            xor a
            ld (m_stop), a          ; itt a szóköz nem leállít
            call choose_output      ; menu.inc: card_type, card_port
            di
            ld hl, 0038h            ; képkockánként egy megszakítás a BASIC-é helyett
            ld de, mentve
            ld bc, 3
            ldir
            ld a, 0C3h
            ld (0038h), a
            ld hl, irq
            ld (0039h), hl
            call hg_init
            ld hl, hz_zene
            call hg_zene
            ei
fo:         halt
            ld a, (0B11h)
            and 0F0h
            or 7                    ; 7. sor: szóköz b5, ESC b3
            out (3), a
            in a, (58h)
            bit 3, a
            jr z, vege
            and 20h
            ld hl, elozo
            cp (hl)
            ld (hl), a
            jr z, fo
            or a
            jr nz, .arc
            ld a, 1100b             ; felhőben csak a basszus és a dob szól
            ld (hg_reteg), a
            ld a, EFF_FELHO
            jr .eff
.arc:       ld a, 0Fh               ; kisütés: visszatér az egész zenekar
            ld (hg_reteg), a
            ld a, EFF_ARC
.eff:       call hg_effekt
            jr fo
vege:       di
            call hg_csend
            call hg_tick
            call sid_rest
            ld hl, mentve
            ld de, 0038h
            ld bc, 3
            ldir
            ei
            exx
            pop hl
            pop de
            pop bc
            exx
            pop iy
            pop ix
            ld hl, 0
            ret

irq:        push af
            push bc
            push de
            push hl
            out (7), a              ; nyugtázás
            call hg_tick
            pop hl
            pop de
            pop bc
            pop af
            ei
            ret
mentve:     ds 3
elozo:      db 20h

            include "hang.inc"
FEAT_GITAR  equ 0
            include "menu.inc"
prog_end:
