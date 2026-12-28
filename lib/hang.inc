; ============================================================================
; hang.inc - zene és hangeffektek játékokhoz, minden TVC-hangeszközre
; Copyright (C) 2026 kks2003 és a közreműködők. GNU GPL 2 vagy későbbi (../zenemotor/COPYING).
;
; Képkockánként egyszer kell hívni (hg_tick), megszakításból is lehet. Három dallamszólam, egy
; dobszólam és egy hangeffekt fut egyszerre; a kártya kevesebb csatornáján az effekt és a dob
; rövid időre elvesz egy szólamot, a dallam alatta tovább lép.
;
;   hg_init     a card_type, card_port, sn_gc szerinti eszköz (a zenemotor/menu.inc választja ki)
;   hg_zene     HL = dal: indul az elejéről
;   hg_effekt   A = effekt (0..): szól, ha a most szólónál nem kisebb a fontossága
;   hg_csend    a zene és az effekt leáll (a következő hg_tick némít)
;   hg_tick     képkockánként (minden regisztert elronthat, IX, IY és az árnyékregiszterek kivételével)
;   (hg_tempo)  a dal tempója: lépés / képkocka * 256; játék közben is átírható
;   (hg_reteg)  b0 dallam, b1 kíséret, b2 basszus, b3 dob: 0 = az a réteg hallgat (de tovább lép)
;
; Ha a CSAK_SID meg van adva, csak a vSID kódja és adatai fordulnak a programba.
; Az adatokat (hangmagasság-táblák, dalok, effektek) a hang.py írja: build/hang_adat.inc
; ============================================================================
CARD_NONE   equ 0
CARD_SN     equ 1
CARD_SID    equ 2
CARD_SAA    equ 3
CARD_OPL    equ 4
P5_MIRROR   equ 0B12h
P6_MIRROR   equ 0B13h

; egy dallamszólam
HT_PTR      equ 0                   ; dw a következő bájt
HT_RET      equ 2                   ; dw visszatérés a mintából
HT_WAIT     equ 4                   ; hátralévő lépések
HT_NOTE     equ 5                   ; 0: szünet
HT_INS      equ 6
HT_AGE      equ 7                   ; képkockák a hang kezdete óta
HT_TRIG     equ 8                   ; 1: új hang ebben a képkockában
HT_SIZE     equ 9
; egy effektlejátszó (dob, hangeffekt)
HE_PTR      equ 0                   ; dw, 0: nem szól
HE_CNT      equ 2                   ; a mostani kocka hátralévő ideje
HE_NOTE     equ 3                   ; b7: zaj
HE_VOL      equ 4
HE_TRIG     equ 5
HE_SIZE     equ 6
; egy kimenő csatorna
HO_NOTE     equ 0
HO_VOL      equ 1
HO_KIND     equ 2                   ; 0..: hangszer, 40h: effekthang, 80h: zaj
HO_TRIG     equ 3
HO_SIZE     equ 4
HO_N        equ 5

; ---- felismerés (a menu.inc hívja) -----------------------------------------------
; HL = a kártya neve (hossz, betűk); Z = megvan, A = a hely I/O alapcíme
find_card:
            ld de, 0040h
            ld c, 10h
            ld b, 4
.slot:      push bc
            push de
            push hl
            ld b, (hl)
            inc b
.cmp:       ld a, (de)
            cp (hl)
            jr nz, .no
            inc de
            inc hl
            djnz .cmp
.no:        pop hl
            pop de
            pop bc
            ld a, c
            ret z
            ld a, e
            add a, 30h
            ld e, a
            ld a, c
            add a, 10h
            ld c, a
            djnz .slot
            or 1
            ret
            IFNDEF CSAK_SID
name_sndmx: db 5, "SndMx"
name_joysn: db 6, "JOY+SN"
            ENDIF
name_256k:  db 6, "256k++"
card_type:  db 0
card_port:  db 0
            IFNDEF CSAK_SID
sn_gc:      db 0
            ENDIF

; ---- vezérlés ---------------------------------------------------------------------
hg_init:    call hg_csend
            ld hl, hg_pk            ; semmi nem szól
            ld b, HO_N
.k:         ld (hl), 0FFh
            inc hl
            djnz .k
            ld a, 0Fh
            ld (hg_reteg), a
            IFDEF CSAK_SID          ; csak a vSID kell: a többi eszköz táblái és kiválasztása nélkül
            call hg_sid_init
            ld hl, hp_sid
            ld de, hm_sid
            ld bc, hg_sid
            ELSE
            ld hl, hp_int           ; az eszköz táblái
            ld de, hm_int
            ld bc, hg_int
            ld a, (card_type)
            or a
            jr z, .set
            dec a
            jr z, .sn
            dec a
            jr z, .sid
            dec a
            jr z, .saa
            call hg_opl_init
            ld hl, hp_opl
            ld de, hm_opl
            ld bc, hg_opl
            jr .set
.sn:        call hg_sn_init
            ld hl, hp_gc
            ld a, (sn_gc)
            or a
            jr nz, .gc
            ld hl, hp_sn
.gc:        ld de, hm_sn
            ld bc, hg_sn
            jr .set
.sid:       call hg_sid_init
            ld hl, hp_sid
            ld de, hm_sid
            ld bc, hg_sid
            jr .set
.saa:       call hg_saa_init
            ld hl, hp_saa
            ld de, hm_saa
            ld bc, hg_saa
            ENDIF
.set:       ld (hg_pitch), hl
            ld (hg_map), de
            ld (hg_tick.drv + 1), bc
            ret

hg_csend:   xor a
            ld (hg_on), a
            ld hl, 0
            ld (hg_fx + HE_PTR), hl
            ld (hg_dob + HE_PTR), hl
            ld (sid_dptr), hl
            ld (hg_fxpri), a
            ld (hg_t + HT_NOTE), a
            ld (hg_t + HT_SIZE + HT_NOTE), a
            ld (hg_t + 2 * HT_SIZE + HT_NOTE), a
            ret

; HL = dal: db tempó, dw a négy szólam
hg_zene:    xor a
            ld (hg_on), a           ; közben a megszakítás ne léptesse
            ld a, (hl)
            inc hl
            ld (hg_tempo), a
            ld de, hg_t
            ld b, 4
.v:         ld a, (hl)
            ld (de), a
            inc hl
            inc de
            ld a, (hl)
            ld (de), a
            inc hl
            inc de
            inc de
            inc de
            ld a, 1                 ; HT_WAIT: az első lépésben olvas
            ld (de), a
            inc de
            xor a
            push bc
            ld b, HT_SIZE - HT_NOTE
.z:         ld (de), a
            inc de
            djnz .z
            pop bc
            djnz .v
            ld a, 0FFh              ; az első képkockában lép
            ld (hg_acc), a
            ld a, 1
            ld (hg_on), a
            ret

hg_effekt:  ld l, a
            ld h, 0
            add hl, hl
            ld de, hang_effektek
            add hl, de
            ld e, (hl)
            inc hl
            ld d, (hl)
            ld hl, hg_fxpri
            ld a, (de)              ; fontosság
            cp (hl)
            ret c
            inc de
            di
            ld (hl), a
            ld hl, hg_fx
            call he_start
            ei
            ret
; HL = lejátszó, DE = adat
he_start:   ld (hl), e
            inc hl
            ld (hl), d
            inc hl
            ld (hl), 0
            ret

; ---- képkockánként --------------------------------------------------------------------
hg_tick:    ld a, (hg_on)
            or a
            jr z, .fx
            ld hl, hg_t + HT_AGE    ; a hangok öregszenek
            ld de, HT_SIZE - 1
            ld b, 3
.age:       inc (hl)
            jr nz, .a1
            dec (hl)
.a1:        inc hl
            ld (hl), 0
            add hl, de
            djnz .age
            ld hl, hg_acc
            ld a, (hg_tempo)
            add a, (hl)
            ld (hl), a
            jr nc, .fx
            ld (hg_ixs), ix
            ld ix, hg_t
            call hg_step
            ld ix, hg_t + HT_SIZE
            call hg_step
            ld ix, hg_t + 2 * HT_SIZE
            call hg_step
            ld ix, hg_t + 3 * HT_SIZE
            call hg_step
            ld a, (ix + HT_TRIG)    ; dob
            ld (ix + HT_TRIG), 0
            or a
            jr z, .nodr
            ld a, (hg_reteg)
            bit 3, a
            jr z, .nodr
            ld a, (ix + HT_NOTE)
            dec a
            add a, a
            ld l, a
            ld h, 0
            ld de, hang_dobok
            add hl, de
            ld e, (hl)
            inc hl
            ld d, (hl)
            ld hl, hg_dob
            call he_start
            call sid_dobstart
.nodr:      ld ix, (hg_ixs)
.fx:        ld hl, hg_dob
            call he_frame
            ld hl, hg_fx
            call he_frame
            jr nz, .mix
            xor a
            ld (hg_fxpri), a

; a logikai szólamok a kártya csatornáira; a később írt (fontosabb) felülírja a korábbit
.mix:       ld hl, hg_out
            ld b, HO_N * HO_SIZE
            xor a
.clr:       ld (hl), a
            inc hl
            djnz .clr
            ld hl, hg_t
            ld bc, 0100h            ; B = a réteg bitje, C = sorszám
.voice:     push bc
            push hl
            ld de, HT_NOTE
            add hl, de
            ld a, (hg_reteg)
            and b
            jr z, .skip
            ld d, (hl)              ; D = hang
            inc d
            dec d
            jr z, .skip
            inc hl
            ld e, (hl)              ; E = hangszer
            inc hl
            ld b, (hl)              ; kora
            inc hl
            ld a, (hl)
            ld (hg_tr), a
            push de
            call hg_env             ; A = hangerő
            pop de
            or a
            jr z, .skip
            ld b, a
            call hg_arp
            ld a, c                 ; csatorna = map[2 * sorszám]
            add a, a
            call hg_place
.skip:      pop hl
            ld de, HT_SIZE
            add hl, de
            pop bc
            sla b
            inc c
            ld a, c
            cp 3
            jr nz, .voice
            ld hl, hg_dob
            ld c, 6
            call .eff
            ld hl, hg_fx
            ld c, 8
            call .eff
            IFDEF CSAK_SID
.drv:       jp hg_sid
            ELSE
.drv:       jp hg_int
            ENDIF

.eff:       ld a, (hl)
            inc hl
            or (hl)
            ret z
            inc hl
            inc hl
            ld a, (hl)
            and 7Fh
            ld d, a
            ld a, (hl)
            ld e, 40h
            rla
            jr nc, .t
            ld e, 80h
            inc c                   ; a zajnak külön helye lehet
.t:         inc hl
            ld b, (hl)
            inc hl
            ld a, (hl)
            ld (hl), 0
            ld (hg_tr), a
            ld a, c

; A = hely a hozzárendelésben, D = hang, B = hangerő, E = fajta, (hg_tr) = új hang
hg_place:   ld hl, (hg_map)
            add a, l
            ld l, a
            jr nc, .n
            inc h
.n:         ld a, (hl)
            add a, a
            add a, a
            ld hl, hg_out
            add a, l
            ld l, a
            jr nc, .n2
            inc h
.n2:        ld (hl), d
            inc hl
            ld (hl), b
            inc hl
            ld (hl), e
            inc hl
            ld a, (hg_tr)
            ld (hl), a
            ret

; akkord egy szólamon (kártyán): a hang 2 képkockánként az arpeggio következő fokára lép
; D = hang, E = hangszer, (hg_kor) = a hang kora -> D; B, C, E marad
hg_arp:     ld a, (card_type)       ; a beépített hangon az alaphang szól
            or a
            ret z
            push bc
            ld b, 0
            ld c, e
            ld hl, hang_arp
            add hl, bc
            add hl, bc
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            or h
            jr z, .nincs
            ld c, (hl)              ; fokok száma
            inc hl
            ld a, (hg_kor)
            srl a
.m:         sub c
            jr nc, .m
            add a, c
            ld c, a
            add hl, bc
            ld a, (hl)
            add a, d
            ld d, a
.nincs:     pop bc
            ret
hg_kor:     db 0

; E = hangszer, B = a hang kora -> A = hangerő (0..15); C marad
hg_env:     ld a, b
            ld (hg_kor), a
            ld d, 0
            ld hl, hang_burkok
            add hl, de
            add hl, de
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld a, (hl)              ; hossz - 1: az utolsó érték kitart
            inc hl
            cp b
            jr nc, .in
            ld b, a
.in:        ld e, b
            add hl, de
            ld a, (hl)
            ret

; IX = szólam: egy lépés
hg_step:    dec (ix + HT_WAIT)
            ret nz
            ld l, (ix + HT_PTR)
            ld h, (ix + HT_PTR + 1)
.next:      ld a, (hl)
            inc hl
            or a
            jp p, .note
            cp 0F0h
            jr z, .call
            jr c, .ins
            cp 0F1h
            jr z, .ret
            cp 0FEh
            jr z, .end
            ld a, (hl)              ; FFh: ugrás
            inc hl
            ld h, (hl)
            ld l, a
            jr .next
.ins:       and 7Fh
            ld (ix + HT_INS), a
            jr .next
.call:      ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            ld (ix + HT_RET), l
            ld (ix + HT_RET + 1), h
            ex de, hl
            jr .next
.ret:       ld l, (ix + HT_RET)
            ld h, (ix + HT_RET + 1)
            jr .next
.end:       dec hl                  ; a szólam vége: örök szünet
            xor a
            ld (ix + HT_NOTE), a
            inc a
            jr .w
.note:      ld (ix + HT_NOTE), a
            ld (ix + HT_AGE), 0
            or a
            jr z, .r
            ld (ix + HT_TRIG), 1
.r:         ld a, (hl)
            inc hl
.w:         ld (ix + HT_WAIT), a
            ld (ix + HT_PTR), l
            ld (ix + HT_PTR + 1), h
            ret

; HL = effektlejátszó: egy képkocka; Z: nem szól
; adat: db hang (b7: zaj), (képkockák - 1) * 16 + hangerő; 0FEh: a fontosság innen 2; 0FFh: vége
he_frame:   ld e, (hl)
            inc hl
            ld d, (hl)
            ld a, d
            or e
            ret z
            inc hl
            ld a, (hl)
            or a
            jr z, .new
            dec (hl)
            or a
            ret
.new:       ld a, (de)
            cp 0FFh
            jr z, .end
            cp 0FEh                 ; innen a 3-as fontosságú effekt is elvághatja
            jr nz, .hang
            ld a, 2
            ld (hg_fxpri), a
            inc de
            ld a, (de)
.hang:      ld b, a
            inc de
            ld a, (de)
            inc de
            ld c, a
            rrca
            rrca
            rrca
            rrca
            and 0Fh
            ld (hl), a              ; HE_CNT
            inc hl
            ld (hl), b
            inc hl
            ld a, c
            and 0Fh
            ld (hl), a
            inc hl
            ld (hl), 1
            ld bc, HE_PTR + 1 - HE_TRIG
            add hl, bc
            ld (hl), d
            dec hl
            ld (hl), e
            or 1
            ret
.end:       xor a
            dec hl
            ld (hl), a
            dec hl
            ld (hl), a
            ret

; A = hang -> DE = a hangmagasság értéke az eszközön; HL marad
hg_freq:    push hl
            ld l, a
            ld h, 0
            add hl, hl
            ld de, (hg_pitch)
            add hl, de
            ld e, (hl)
            inc hl
            ld d, (hl)
            pop hl
            ret

hg_on:      db 0
hg_tempo:   db 0
hg_acc:     db 0
hg_reteg:   db 0Fh
hg_fxpri:   db 0
hg_tr:      db 0
hg_ixs:     dw 0
            IFDEF CSAK_SID
hg_pitch:   dw hp_sid
hg_map:     dw hm_sid
            ELSE
hg_pitch:   dw hp_int
hg_map:     dw hm_int
            ENDIF
hg_t:       ds 4 * HT_SIZE
hg_dob:     ds HE_SIZE
hg_fx:      ds HE_SIZE
hg_out:     ds HO_N * HO_SIZE
hg_pk:      ds HO_N                 ; csatornánként az előző fajta (FFh: néma)
            IFNDEF CSAK_SID
hg_rnd:     dw 0ACE1h
            ENDIF

; melyik csatornára kerül: dallam, -, kíséret, -, basszus, -, dob (hang, zaj), effekt (hang, zaj)
            IFNDEF CSAK_SID
hm_int:     db 0, 0, 1, 1, 2, 2, 3, 3, 4, 4
hm_saa:     db 0, 0, 1, 1, 2, 2, 3, 3, 4, 4
hm_opl:     db 0, 0, 1, 1, 2, 2, 3, 3, 4, 4
hm_sn:      db 0, 0, 1, 1, 2, 2, 2, 3, 1, 3
            ENDIF
hm_sid:     db 0, 0, 1, 1, 2, 2, 2, 2, 1, 1

            IFNDEF CSAK_SID
; ---- beépített hang: egy csatorna ------------------------------------------------------
; effekt > dallam; hosszabb szünetében a basszus. Dob, kíséret, akkordfutam nincs: az egy hangon
; csak képkockánkénti ugrálással férnének el, és a négyszögjelen az zúg.
HI_SZUN     equ 16                  ; ennyi néma képkocka után jöhet a basszus
hg_int:     ld hl, hg_out + 4 * HO_SIZE + HO_VOL
            ld a, (hl)
            or a
            jr nz, .got
            ld de, hg_ph
            ld hl, hg_out + HO_VOL
            ld a, (hl)
            or a
            jr z, .szun
            xor a
            ld (de), a
            dec hl                  ; a dallam egy oktávval mélyebben: magasan bántó
            ld a, (hl)
            sub 12
            jr z, .also
            jr c, .also
            ld (hl), a
.also:      inc hl
            jr .halk
.szun:      ld a, (de)              ; 0..: a szünet hossza, 0FFh: a basszus szól
            inc a
            jr z, .bas
            cp HI_SZUN
            jr nc, .var
            ld (de), a
            xor a
            jr .got
.var:       ld a, (hg_out + 2 * HO_SIZE + HO_TRIG)
            or a                    ; csak új hanggal lép be
            jr z, .got
            ld a, 0FFh
            ld (de), a
.bas:       ld hl, hg_out + 2 * HO_SIZE + HO_VOL
.halk:      ld a, (hl)              ; a zene fele hangerővel
            inc a
            srl a
.got:       ld c, a                 ; C = hangerő
.m:         ld a, c
            add a, a
            add a, a
            ld b, a
            ld a, (P6_MIRROR)
            and 0C3h
            or b
            ld (P6_MIRROR), a
            out (6), a
            ld a, c
            or a
            ld a, (P5_MIRROR)
            jr z, .off
            inc hl
            ld a, (hl)              ; fajta
            dec hl
            dec hl
            rla
            jr nc, .tone
            call hg_random          ; zaj: képkockánként véletlen magasság
            ld a, (hl)
            and 7Fh
            ld b, a
            ld a, e
            and 0Fh
            add a, b
            jr .p
.tone:      ld a, (hl)
.p:         call hg_freq
            ld a, e
            out (4), a
            ld a, (P5_MIRROR)
            and 0C0h                ; b5 = 0: nincs hangmegszakítás
            or 10h
            or d
            jr .o
.off:       and 0C0h
.o:         ld (P5_MIRROR), a
            out (5), a
            ret
hg_ph:      db 0                    ; a dallam szünetének hossza

hg_random:  push hl                 ; -> DE
            ld hl, (hg_rnd)
            srl h
            rr l
            jr nc, .n
            ld a, h
            xor 0B4h
            ld h, a
.n:         ld (hg_rnd), hl
            ex de, hl
            pop hl
            ret

; ---- SN76489 (GameCard, Multichip) ------------------------------------------------------
hg_sn_init: ld a, (sn_gc)
            or a
            jr z, .m
            ld a, (card_port)       ; GameCard: a vezérlőregiszter b3-ja kapcsolja be a chipet
            add a, 0Fh
            ld c, a
            ld a, 0Fh
            out (c), a
.m:         ld a, 0E4h
            call sn_w
            ld a, 9Fh
            call sn_w
            ld a, 0BFh
            call sn_w
            ld a, 0DFh
            call sn_w
            ld a, 0FFh
sn_w:       push bc
            ld b, a
            ld a, (card_port)
            ld c, a
            ld a, b
            out (c), a
            pop bc
            ret

hg_sn:      ld hl, hg_out
            ld c, 80h               ; 1 cc 0 xxxx
.v:         ld a, (hl)
            call hg_freq
            inc hl
            ld b, (hl)
            inc hl
            inc hl
            inc hl
            ld a, b
            or a
            jr z, .att
            ld a, e
            and 0Fh
            or c
            call sn_w
            push hl
            ex de, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld a, h
            pop hl
            call sn_w
.att:       call .vol
            ld a, c
            add a, 20h
            ld c, a
            cp 0E0h
            jr nz, .v
            ld a, (hl)              ; zaj: a hang 48 alatt mély, 72 alatt közepes
            ld b, 0E6h
            cp 48
            jr c, .n
            dec b
            cp 72
            jr c, .n
            dec b
.n:         ld a, (sn_last)         ; csak ha változott: az írás újraindítja a zajt
            cp b
            jr z, .same
            ld a, b
            ld (sn_last), a
            call sn_w
.same:      inc hl
            ld b, (hl)
.vol:       push hl
            ld a, b
            ld hl, hg_att
            add a, l
            ld l, a
            jr nc, .x
            inc h
.x:         ld a, (hl)
            pop hl
            or c
            or 10h
            jp sn_w
sn_last:    db 0
hg_att:     db 15, 12, 9, 7, 6, 5, 4, 3, 3, 2, 2, 1, 1, 1, 0, 0

; ---- SAA1099 (Multichip) ----------------------------------------------------------------------
hg_saa_init:
            ld b, 2
            ld a, 1Ch
            call saa_w
            ld b, 0
            ld a, 1Fh               ; minden regiszter 0
.z:         cp 1Ch
            call nz, saa_w
            dec a
            jp p, .z
            ld b, 1
            ld a, 1Ch
saa_w:      push bc                 ; A = regiszter, B = érték (mind marad)
            push af
            ld a, (card_port)
            add a, 3
            ld c, a
            pop af
            out (c), a
            dec c
            out (c), b
            pop bc
            ret

hg_saa:     ld hl, hg_out
            ld bc, 0                ; B = hangok, C = zajok engedélye (b0..b4)
            exx
            push bc
            push de
            push hl
            ld c, 0                 ; C' = csatorna
            ld hl, saa_oct
            ld (hl), 0
            inc hl
            ld (hl), 0
            inc hl
            ld (hl), 0
.v:         exx
            ld a, (hl)
            call hg_freq            ; D = oktáv, E = N
            inc hl
            ld a, (hl)              ; hangerő
            inc hl
            srl b
            srl c
            or a
            jr z, .sil
            bit 7, (hl)
            jr z, .t
            set 7, c
            jr .sil
.t:         set 7, b
.sil:       inc hl
            inc hl
            push de
            exx
            pop de
            ld b, a                 ; amplitúdó mindkét oldalra
            add a, a
            add a, a
            add a, a
            add a, a
            or b
            ld b, a
            ld a, c
            call saa_w
            ld b, e
            add a, 8
            call saa_w
            ld a, c                 ; oktáv: két csatorna egy regiszterben
            srl a
            ld hl, saa_oct
            jr nc, .lo
            ld b, 4
.sh:        sla d
            djnz .sh
.lo:        add a, l
            ld l, a
            jr nc, .h
            inc h
.h:         ld a, (hl)
            or d
            ld (hl), a
            inc c
            ld a, c
            cp HO_N
            jr nz, .v
            ld hl, saa_oct
            ld a, 10h
.o:         ld b, (hl)
            call saa_w
            inc hl
            inc a
            cp 13h
            jr nz, .o
            pop hl
            pop de
            pop bc
            exx
            ld h, c                 ; a bitek a b3..b7 helyről b0..b4-re
            srl b
            srl b
            srl b
            ld a, 14h
            call saa_w
            ld b, h
            srl b
            srl b
            srl b
            inc a
            jp saa_w
saa_oct:    ds 3

            ENDIF
; ---- vSID (TVC256k++) ------------------------------------------------------------------------
; hangszer (hang_sid): vezérlőbájt, AD, SR, impulzusszélesség felső bájt, változása
hg_sid_init:
            ld a, (card_port)       ; nincs automatikus regiszterléptetés
            ld (hs_w.p + 1), a
            add a, 2
            ld c, a
            xor a
            out (c), a
            ld b, 0
.z:         call hs_w
            inc a
            cp 24
            jr nz, .z
            ld b, 0Fh
hs_w:      push bc                 ; A = regiszter, B = érték (mind marad)
.p:         ld c, 0
            add a, 0E0h
            out (c), a
            sub 0E0h
            inc c
            out (c), b
            pop bc
            ret

sid_w:      push bc                 ; ugyanaz a card_port szerint (a menu.inc-nek)
            push af
            ld a, (card_port)
            ld (hs_w.p + 1), a
            pop af
            pop bc
            jr hs_w

hg_sid:     ld hl, hg_out
            ld de, hg_pk
            ld c, 0                 ; C = a szólam első regisztere
.v:         push hl
            push de
            ld a, c
            cp 14                   ; a dob a harmadik szólamon szól
            jr nz, .nd
            call sid_dobkocka
            jr c, .kesz
            pop de
            pop hl
            push hl
            push de
.nd:        call .one
.kesz:      pop de
            inc de
            pop hl
            ld a, HO_SIZE
            add a, l
            ld l, a
            jr nc, .h
            inc h
.h:         ld a, c
            add a, 7
            ld c, a
            cp 21
            jr nz, .v
            ld hl, sid_age
            inc (hl)
            ret
.one:       ld a, (hl)
            ld (.note + 1), a
            inc hl
            ld a, (hl)
            ld (.vol + 1), a
            inc hl
            ld b, (hl)              ; fajta
            inc hl
            or a
            jr nz, .on
            ld a, (de)              ; néma: kapu ki (egyszer)
            inc a
            ret z
            ld a, 0FFh
            ld (de), a
            ld a, c
            add a, 4
            push af
            ld hl, sid_ctl          ; az előző hullámforma lecseng
            call .st
            res 0, (hl)
            ld b, (hl)
            pop af
            jp hs_w
.st:        ld a, c                 ; HL + szólam (C / 7)
.s1:        sub 7
            ret c
            inc hl
            jr .s1
.on:        ld a, (de)
            cp b
            jr nz, .new
            ld a, (hl)
            or a
            jr nz, .new
            ld a, b                 ; effekt: a hangerő a kitartási szint
            cp 40h
            jr nc, .sus
            ld hl, sid_szoft
            call .st
            ld a, (hl)
            or a
            jr z, .freq
            jr .sus
.new:       ld a, b
            ld (de), a
            push bc                 ; kapu ki
            ld a, c
            add a, 4
            ld b, 0
            call hs_w
            pop bc
            ld a, b
            cp 40h
            jr nc, .effect
            ld e, a                 ; hangszer: 5 bájt
            ld d, 0
            ld hl, hang_sid
            add hl, de
            add hl, de
            add hl, de
            add hl, de
            add hl, de
            ld d, (hl)              ; D = vezérlőbájt
            inc hl
            ld a, c
            add a, 5
            ld b, (hl)
            call hs_w
            inc hl
            inc a
            ld b, (hl)
            call hs_w
            inc hl
            ld a, c
            add a, 3
            ld b, (hl)
            call hs_w
            inc hl                  ; 1: a kitartási szintet képkockánként a burkoló adja
            ld b, (hl)
            ld hl, sid_szoft
            call .st
            ld (hl), b
            djnz .gate
            jr .gate0
.effect:    ld a, c
            add a, 5
            ld b, 0
            call hs_w
            ld a, c
            add a, 3
            ld b, 8
            call hs_w
            ld a, (de)
            ld d, 21h               ; effekthang: fűrész; zaj: 81h
            rla
            jr nc, .gate0
            ld d, 81h
.gate0:     call .setsus
.gate:      ld b, d
            ld hl, sid_ctl
            call .st
            ld (hl), b
            ld a, c
            add a, 4
            call hs_w
            jr .freq
.sus:       call .setsus
.freq:      ld a, (sid_age)         ; lassan mozgó impulzusszélesség
            add a, a
            add a, a
            add a, a
            ld b, a
            ld a, c
            add a, 2
            call hs_w
.note:      ld a, 0
            call hg_freq
            ld a, c
            ld b, e
            call hs_w
            inc a
            ld b, d
            jp hs_w
.setsus:    push de
.vol:       ld a, 0
            add a, a
            add a, a
            add a, a
            add a, a
            ld b, a
            ld a, c
            add a, 6
            call hs_w
            pop de
            ret
; Dob SID-en: képkockánként (hang_dobok_sid) vezérlőbájt, frekvencia felső bájtja, SR; 0FFh: vége
sid_dobstart:
            ld a, (card_type)       ; IX = a dobszólam
            cp CARD_SID
            ret nz
            ld a, (ix + HT_NOTE)
            dec a
            add a, a
            ld l, a
            ld h, 0
            ld de, hang_dobok_sid
            add hl, de
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            or h
            ret z                   ; ennek a dobnak nincs SID-változata
            ld (sid_dptr), hl
            ld a, 1
            ld (sid_dnew), a
            ld a, 0FEh              ; utána a basszus újra megszólal
            ld (hg_pk + 2), a
            ret
; CY = 1: a dob szólt ebben a képkockában
sid_dobkocka:
            ld hl, (sid_dptr)
            ld a, h
            or l
            ret z
            ld a, (hl)
            inc a
            jr nz, .szol
            ld h, a
            ld l, a
            ld (sid_dptr), hl
            ret
.szol:      push bc
            ld a, (sid_dnew)
            or a
            jr z, .n
            xor a
            ld (sid_dnew), a
            ld b, a
            ld a, 18                ; kapu ki, AD = 0, fél impulzusszélesség
            call hs_w
            ld a, 19
            call hs_w
            ld b, 8
            ld a, 17
            call hs_w
.n:         ld d, (hl)
            inc hl
            ld e, (hl)
            inc hl
            ld b, (hl)
            inc hl
            ld (sid_dptr), hl
            ld a, 20
            call hs_w
            ld b, e
            ld a, 14
            call hs_w
            ld a, 15
            call hs_w
            ld b, d
            ld a, 18
            call hs_w
            pop bc
            scf
            ret
sid_dptr:   dw 0
sid_dnew:   db 0
sid_ctl:    ds 3
sid_szoft:  ds 3
sid_age:    db 0

            IFNDEF CSAK_SID
; ---- YM3812 / OPL2 (Multichip) ------------------------------------------------------------------
; csatornánként egy FM-hang; hangszer (hang_opl): 20, 40, 60, 80, E0, 23, 63, 83, E3, C0 regiszterek
hg_opl_init:
            ld hl, hg_opl_ins       ; a kártyában nincs még hangszer
            ld b, HO_N
.i:         ld (hl), 0FFh
            inc hl
            djnz .i
            xor a
            ld b, a
.z:         push af
            call opl_w
            pop af
            inc a
            cp 0F6h
            jr nz, .z
            ld a, 1
            ld b, 20h
opl_w:      push bc                 ; A = regiszter, B = érték (mind marad)
            push af
            ld a, (card_port)
            add a, 4
            ld c, a
            pop af
            out (c), a
            push af
            pop af
            inc c
            out (c), b
            ld b, 6
.d:         djnz .d
            pop bc
            ret

hg_opl_regi: ds 2 * HO_N
hg_opl_ins: ds HO_N, 0FFh
hg_opl:     ld hl, hg_out
            ld de, hg_pk
            ld c, 0                 ; C = csatorna
.v:         push hl
            push de
            call .one
            pop de
            inc de
            pop hl
            ld a, HO_SIZE
            add a, l
            ld l, a
            jr nc, .h
            inc h
.h:         inc c
            ld a, c
            cp HO_N
            jr nz, .v
            ret
.one:       ld a, (hl)
            ld (.note + 1), a
            inc hl
            ld a, (hl)
            ld (.vol + 1), a
            inc hl
            ld b, (hl)
            inc hl
            or a
            jr nz, .on
            ld a, (de)
            inc a
            ret z
            ld a, 0FFh
            ld (de), a
            ld a, c
            add a, 0B0h
            ld b, 0
            jr opl_w
.on:        ld a, (de)
            cp b
            jr nz, .ins
            ld a, (hl)
            or a
            jr z, .tart
            ld a, b                 ; effekt: folyamatos hang, nem indul újra
            cp 40h
            jr c, .off
.tart:      call .regi              ; szól tovább: csak a változást írja (egy írás ~250 T)
            ld a, (.vol + 1)
            cp (hl)
            jr nz, .level
            inc hl
            ld a, (.note + 1)
            cp (hl)
            ret z
.ins:       ld a, b
            ld (de), a
            ld a, c                 ; ez a hangszer van már a csatornában? akkor csak új hang
            add a, hg_opl_ins & 255
            ld l, a
            ld a, hg_opl_ins >> 8
            adc a, 0
            ld h, a
            ld a, b
            cp (hl)
            jr z, .off
            ld (hl), a
            ld hl, hang_opl_zaj
            cp 80h
            jr z, .ld
            ld hl, hang_opl_eff
            cp 40h
            jr z, .ld
            ld l, a                 ; hangszer: 10 bájt
            ld h, 0
            add hl, hl
            ld d, h
            ld e, l
            add hl, hl
            add hl, hl
            add hl, de
            ld de, hang_opl
            add hl, de
.ld:        call .op
            ld e, a                 ; E = az operátor eltolása
            push de
            ld d, 9
            push hl
            ld hl, .regs
            ld (hg_ixs2), hl
            pop hl
.r:         push hl
            ld hl, (hg_ixs2)
            ld a, (hl)
            inc hl
            ld (hg_ixs2), hl
            pop hl
            add a, e
            ld b, (hl)
            inc hl
            call opl_w
            dec d
            jr nz, .r
            pop de
            ld a, c
            add a, 0C0h
            ld b, (hl)
            call opl_w
.off:       ld a, c
            add a, 0B0h
            ld b, 0
            call opl_w
.level:     call .regi
.vol:       ld a, 0
            ld (hl), a
            inc hl
            ld a, (.note + 1)
            ld (hl), a
            ld a, (.vol + 1)
            ld hl, .tl
            add a, l
            ld l, a
            jr nc, .l1
            inc h
.l1:        ld b, (hl)
            call .op
            add a, 43h
            call opl_w
.note:      ld a, 0
            call hg_freq
            ld a, c
            add a, 0A0h
            ld b, e
            call opl_w
            ld a, c
            add a, 0B0h
            ld b, d                 ; a tábla felső bájtja: kulcs, blokk, Fnum teteje
            jp opl_w
.regi:      ld a, c                 ; HL = a csatorna legutóbb kiírt hangereje, hangja
            add a, a
            add a, hg_opl_regi & 255
            ld l, a
            ld a, hg_opl_regi >> 8
            adc a, 0
            ld h, a
            ret
.op:        ld a, c                 ; csatorna -> operátor: 0, 1, 2, 8, 9
            cp 3
            ret c
            add a, 5
            ret
.regs:      db 20h, 40h, 60h, 80h, 0E0h, 23h, 63h, 83h, 0E3h
.tl:        db 63, 24, 18, 15, 13, 11, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0
hg_ixs2:    dw 0

            ENDIF
            include "build/hang_adat.inc"
