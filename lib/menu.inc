; zenemotor - háromszólamú zenék Videoton TVC-re
; Copyright (C) 2026 kks2003 és a közreműködők. GNU GPL 2 vagy későbbi (COPYING).
; ============================================================================
; menu.inc - a hangeszközök megkeresése és a választómenü
; Az induláskor megtalált eszközök számozott listája; a számával választható,
; RETURN-re (vagy 10 másodperc múlva) a legjobb szól.
; Ha a Multichip kártya megvan, mindhárom chipjét (SN76489, SAA1099, OPL2)
; meglévőnek vesszük.
; Kimenet: card_type, card_port, sn_gc (chips.inc).
; ============================================================================
INTINC      equ 0B1Dh               ; 20 ms-os számláló
            IFDEF ZENEGEP
MENU_WAIT   equ 200                 ; a zenegépben rövidebb
            ELSE
MENU_WAIT   equ 500                 ; ennyi 20 ms után magától indul
            ENDIF

choose_output:
            xor a
            ld (opt_n), a
            ld (opt_best), a
            ld (sid_port), a
            rst 30h
            db 05h                  ; CLS
            ld hl, m_title
            call puts
            ; a jelöltek sorban, a leggyengébbtől a legjobbig: az utolsó a legjobb
            ld hl, cand
.scan:      ld a, (hl)
            inc a
            jr z, .listed
            push hl
            call try_cand
            pop hl
            ld de, CAND_SIZE
            add hl, de
            jr .scan
.listed:    ld hl, m_pick
            call puts
            ld a, (opt_best)
            add a, '1'
            call putc
            ld hl, m_help
            call puts
            ld hl, (INTINC)
            ld (m_pickt), hl
.key:       rst 30h
            db 93h                  ; KBD_STATUS: C = FFh, ha van leütött billentyű
            inc c
            jr z, .got
            ld hl, (INTINC)
            ld de, (m_pickt)
            or a
            sbc hl, de
            ld de, MENU_WAIT
            sbc hl, de
            jr c, .key
.best:      ld a, (opt_best)
            jr .set
.got:       rst 30h
            db 91h                  ; KBD_CHIN
            ld a, c
            cp 0Dh
            jr z, .best
            sub '1'
            jr c, .key
            ld hl, opt_n
            cp (hl)
            jr nc, .key
.set:       ld l, a                 ; opts + 3 * sorszám
            ld h, 0
            ld d, h
            ld e, l
            add hl, hl
            add hl, de
            ld de, opts
            add hl, de
            ld b, (hl)
            inc hl
            ld c, (hl)
            inc hl
            ld d, (hl)
            push bc
            push de
            add a, '1'
            push af
            ld hl, m_play
            call puts
            pop af
            call putc
            ld hl, m_stop
            call puts
            pop de
            pop bc
            ld a, b
            cp CARD_OPL
            push bc
            push de
            call z, sid_mid
            pop de
            pop bc
            ld a, b
            ld (card_type), a
            ld a, c
            ld (card_port), a
            ld a, d
            ld (sn_gc), a
            ret

; HL = jelölt (típus, gc, dw a kártya neve, dw felirat): ha megvan, a listába
try_cand:
            ld b, (hl)              ; B = típus
            inc hl
            ld c, (hl)              ; C = GameCard-jelző
            inc hl
            ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            push hl                 ; -> felirat
            push bc
            ex de, hl
            xor a
            cp b
            jr z, .have             ; beépített hang: mindig van
            call find_card
            jr z, .have
            pop bc
            pop hl
            ret
.have:      pop bc
            ld d, a                 ; D = I/O alapcím
            ld a, (opt_n)
            ld l, a
            ld h, 0
            push de
            ld d, h
            ld e, l
            add hl, hl
            add hl, de
            ld de, opts
            add hl, de
            pop de
            ld (hl), b
            inc hl
            ld (hl), d
            inc hl
            ld (hl), c
            ld (opt_best), a        ; a legjobb: az utolsó
            inc a
            ld (opt_n), a
            push bc
            push de
            add a, '0'
            push af
            ld a, ' '
            call putc
            pop af
            call putc
            ld hl, m_sep
            call puts
            pop de
            pop bc
            pop hl
            push bc
            push de
            ld e, (hl)
            inc hl
            ld d, (hl)
            ex de, hl
            call puts
            pop de
            pop bc
            ld hl, m_crlf
            jp puts

; OPL2 mellett egy tétlen TVC256k++: a vSID kimenete ilyenkor a jeltartomány alján áll,
; és az Ep128web keverője levágja az OPL2 negatív félhullámait (halk, torz hang).
; Ezért a vSID két szólama állandó szintet ad (0-s kitöltésű impulzus, 0 Hz), ami a
; kimenetet középre teszi; hallani nem lehet. A dal végén a sid_rest elengedi.
sid_mid:    ld hl, name_256k
            call find_card
            ret nz
            ld (sid_port), a
            ld hl, sid_dc
            jr sid_list
sid_rest:   ld a, (sid_port)
            or a
            ret z
            ld hl, sid_zero
sid_list:   ld a, (sid_port)
            ld (card_port), a
            add a, 2                ; nincs automatikus regiszterléptetés
            ld c, a
            xor a
            out (c), a
.l:         ld a, (hl)
            inc a
            ret z
            dec a
            inc hl
            ld b, (hl)
            inc hl
            call sid_w
            jr .l
sid_dc:     db 0, 0, 1, 0, 2, 0, 3, 0, 5, 50h, 6, 0F0h, 4, 41h
            db 7, 0, 8, 0, 9, 0, 10, 0, 12, 50h, 13, 90h, 11, 41h, 24, 0Fh, 0FFh
sid_zero:   db 6, 0FBh, 13, 9Bh, 4, 40h, 11, 40h, 0FFh    ; lassú elengedés: nem koppan
sid_port:   db 0

; HL = 0-val záruló szöveg
puts:       ld a, (hl)
            or a
            ret z
            push hl
            call putc
            pop hl
            inc hl
            jr puts
; A = karakter
putc:       ld c, a
            rst 30h
            db 21h                  ; ED_CHOUT
            ret

; ---- jelöltek ------------------------------------------------------------------
CAND_SIZE   equ 6
cand:       db CARD_NONE, 0
            dw 0, m_int
            db CARD_SN, 1
            dw name_joysn, m_gc
            db CARD_SN, 0
            dw name_sndmx, m_sn
            db CARD_SAA, 0
            dw name_sndmx, m_saa
            db CARD_OPL, 0
            dw name_sndmx, m_opl
            db CARD_SID, 0
            dw name_256k, m_sid
            db 0FFh

; ---- szövegek (a TVC kódjaival: Á 80h ... Ű 88h, á 90h é 91h í 92h ó 93h ö 94h ő 95h
; ú 96h ü 97h ű 98h); egy sor legfeljebb 32 karakter
m_title:    include "build/menu_title.inc"  ; cím, alcím (engine.py)
            db 0Dh, 0Ah
            db "Min sz", 93h, "ljon?", 0Dh, 0Ah, 0Dh, 0Ah, 0
            IF FEAT_GITAR           ; kártya nélkül csak a hangmintás szólamok
m_int:
            include "build/menu_int.inc"
            ELSE
m_int:      db "Be", 91h, "p", 92h, "tett hang", 0
            ENDIF
m_gc:       db "GameCard, SN76489", 0
m_sn:       db "Multichip, SN76489", 0
m_saa:      db "Multichip, SAA1099", 0
m_opl:      db "Multichip, OPL2", 0
m_sid:      db "TVC256k++, vSID", 0
m_sep:      db "  ", 0
m_pick:     db 0Dh, 0Ah, "V", 90h, "lassz a sz", 90h, "m", 90h, "val!", 0Dh, 0Ah
            IFDEF ZENEGEP
            db "RETURN (vagy 4 mp m", 96h, "lva): ", 0
            ELSE
            db "RETURN (vagy 10 mp m", 96h, "lva): ", 0
            ENDIF
m_help:     db 0Dh, 0Ah, 0
m_play:     db 0Dh, 0Ah, "Sz", 93h, "l: ", 0
m_stop:     db 0Dh, 0Ah, "Le", 90h, "ll", 92h, "t", 90h, "s: ESC vagy sz", 93h, "k", 94h, "z"
m_crlf:     db 0Dh, 0Ah, 0

opt_n:      db 0                    ; a listában lévő eszközök száma
opt_best:   db 0                    ; a magától induló sorszáma (0-tól)
m_pickt:    dw 0
opts:       ds 6 * 3                ; típus, I/O alapcím, GameCard-jelző
