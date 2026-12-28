; tvc-midi-player - MIDI-lejátszó és konverter Videoton TVC-re
; Copyright (C) 2026 kks2003 és a közreműködők
;
; Ez a program szabad szoftver: terjeszthető és módosítható a Free Software
; Foundation által kiadott GNU General Public License 2. vagy (választás
; szerint) bármely későbbi változata szerint. A programot a hasznosság
; reményében adjuk közre, de MINDENFÉLE GARANCIA NÉLKÜL. Részletek: COPYING.
;
; ============================================================================
; cas.inc - közös .cas / BASIC fejléc a lejátszókhoz (sjasmplus)
; A beemelő fájlban kell: start (a gépi kód belépési pontja), prog_end
; (a program vége), és a build/title.bin (32 bájtos cím).
; ============================================================================
BASIC_TEXT  equ 19EFh

; ---- .cas fejléc ------------------------------------------------------------
            org BASIC_TEXT - 16 - 128
CAS_TOTAL   equ 16 + (prog_end - basic)
CAS_BLOCKS  equ (CAS_TOTAL + 127) / 128
cas_hdr:
            db 11h, 00h             ; nem pufferelt fájl, nem védett
            dw CAS_BLOCKS
            dw CAS_TOTAL - (CAS_BLOCKS - 1) * 128
            ds 128 - 6, 0
prg_hdr:
            db 00h, 01h             ; programfájl
            dw prog_end - basic     ; hossz (a gépi kóddal és a dallal együtt)
            db 0FFh                 ; autorun
            ds 10, 0
            db 00h                  ; változatszám

; ---- BASIC sorok ----------------------------------------------------------
basic:
            assert basic == BASIC_TEXT
            IFNDEF CIM_NELKUL       ; ezzel nem ír ki semmit: a program maga rajzol
line1:      db line2 - line1
            dw 1
            db 0DDh, ' "'           ; PRINT "
            incbin "build/title.bin", 0, 32
            db '"', 0FFh
            ENDIF
line2:      db line2_end - line2
            dw 2
            db 'X', 9Ah, "USR", 96h ; X=USR(
            db '0' + (start / 1000) % 10
            db '0' + (start / 100) % 10
            db '0' + (start / 10) % 10
            db '0' + start % 10
            db 95h, 0FFh            ; )
line2_end:
            IFDEF ZENEGEP           ; zenegep/: a program után betöltendő fájl; a gépi kód írja át
line3:      db line_end - line3
            dw 3
load_tok:   db 0E8h, 22h            ; LOAD "
name:       db "ZENEGEP", 22h, 0FFh
            ENDIF
line_end:   db 00h                  ; a BASIC program vége
            ; A BASIC a záró 00 után kezdi a szimbólumtáblát (az X változó
            ; bejegyzése 12 bájt), ezért a gépi kód előtt üres sáv kell.
            IFDEF ZENEGEP
            ds 64 - 8 - (line_end - line3), 0       ; a többi cím ne változzon
stopped:    db 0                    ; 1: billentyűvel állították meg
next_name:  include "build/zenegep.inc"         ; a következő dal fájlneve (7 bájt)
            ELSE
            ds 64, 0
            ENDIF

