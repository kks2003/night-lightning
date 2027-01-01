; ============================================================================
; A zene és a hangeffektek a DAVE-en. A lejátszó közös magja a ../lib/hang.inc-ből jön (build/hangmag.inc), a
; hangszerek, dobok táblái a dave.py-ból (build/dave_adat.inc).
; 0. csatorna: dallam, 1.: a basszus párja, kíséret, hangeffektek, 2.: basszus, a dobok teste, zajcsatorna: dobok
; ============================================================================
            DEFINE CSAK_SID             ; a magból csak a közös rész kell, a kártyák választása nélkül
card_type:  db 2
hm_sid:     db 0, 0, 1, 1, 2, 2, 4, 4, 1, 1     ; a dob helye csak jelzés: a dv_dob szólaltatja meg

hg_sid_init:
            ld b, 16
            ld c, 0A0h
            xor a
.r:         out (c), a
            inc c
            djnz .r
            ld (dv_kor), a
            ld (dv_kor + 1), a
            ld (dv_kor + 2), a
            ld (dv_fz), a
            ret

; új dob indul: a saját képkockái
sid_dobstart:
            ld a, (hg_t + 3 * HT_SIZE + HT_NOTE)
            dec a
            add a, a
            ld l, a
            ld h, 0
            ld de, dv_dobok
            add hl, de
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld (sid_dptr), hl
            ret
sid_dptr:   dw 0                        ; 0: nem szól dob
dv_kor:     db 0, 0, 0                  ; csatornánként a hang kora

; képkockánként: a hg_out kiírása
hg_sid:     ld a, (bem_k)               ; a bemondásé a hang
            or a
            ret nz
            ld (.ix + 2), ix
            xor a
            ld (dv_fz), a
            ld hl, hg_out
            ld ix, dv_kor
            ld c, 0A0h                  ; C = a csatorna magasságának portja
.cs:        ld d, (hl)                  ; hang
            inc hl
            ld b, (hl)                  ; hangerő 0..15
            inc hl
            ld e, (hl)                  ; fajta
            inc hl
            ld a, (hl)
            inc hl
            push hl
            or a
            jr z, .regi
            ld (ix + 0), 0FFh
.regi:      inc (ix + 0)
            jr nz, .k
            dec (ix + 0)
.k:         ld a, b
            or a
            jr z, .nema
            bit 7, e
            jr nz, .zaj
            bit 6, e
            jr nz, .eff
            ld a, (cel_hang)            ; a felhőben a zene halkabb
            sub HANGERO
            jr z, .teljes
            sra a
            add a, b
            jr z, .nema
            jp m, .nema0
            ld b, a
.teljes:    call dv_hangszer
            jr .ki
.nema0:     xor a
.nema:      ld h, a
            ld l, a
            call dv_hangero
            jr .kov
; hangeffekt: tiszta hang
.eff:       ld a, d
            call hg_freq
            ld hl, dv_g_eff
            jr .er
; hangeffekt, zaj: a zajcsatorna 17 bites számlálója szól, ez a csatorna némán az órajelét adja (a hangmagasság 8-szorosa).
; (A hangcsatornák 7 bites számlálója 127 lépésenként ismétel: az nem zaj, hanem fémes zizegés.)
.zaj:       ld a, d
            call hg_freq
            srl d
            rr e
            srl d
            rr e
            srl d
            rr e
            out (c), e
            inc c
            out (c), d
            dec c
            ld hl, dv_g_zaj
            ld a, b
            add a, l
            ld l, a
            jr nc, .z1
            inc h
.z1:        ld a, (hl)
            ld (dv_fz), a
            xor a
            jr .nema
.er:        ld a, b
            add a, l
            ld l, a
            jr nc, .e1
            inc h
.e1:        ld l, (hl)
            ld h, l
; DE = magasság és torzítás, L, H = bal, jobb hangerő
.ki:        out (c), e
            inc c
            out (c), d
            dec c
            call dv_hangero
.kov:       pop hl
            inc ix
            inc c
            inc c
            ld a, c
            cp 0A6h
            jp nz, .cs
.ix:        ld ix, 0
; a dob: zaj a saját csatornáján, a teste a basszus helyén
dv_dob:     ld hl, (sid_dptr)
            ld a, h
            or l
            jr z, .csend
            ld a, (hl)                  ; a zajcsatorna módja, 0FFh: vége
            inc hl
            inc a
            jr z, .vege
            dec a
            push bc
            push de
            ld c, a
            ld d, (hl)
            inc hl
            ld e, (hl)
            inc hl
            call dv_zajki
            pop de
            pop bc
            ld a, (hl)                  ; a test hangereje, 0: a basszus szól tovább
            inc hl
            or a
            jr z, .nt
            out (0AAh), a
            out (0AEh), a
            ld a, (hl)
            out (0A4h), a
            inc hl
            ld a, (hl)
            out (0A5h), a
            dec hl
.nt:        inc hl
            inc hl
            ld (sid_dptr), hl
            ret
.vege:      ld h, a
            ld l, a
            ld (sid_dptr), hl
.csend:     push bc
            push de
            ld d, a
            ld e, a
            ld c, a
            call dv_zajki
            pop de
            pop bc
            ret
; C = mód, D, E = a dob bal, jobb ereje: vagy ez szól, vagy az effekt zaja, amelyik hangosabb
dv_zajki:   ld a, (dv_fz)
            cp d
            jr c, .d
            jr z, .d
            ld d, a
            ld e, a
            ld c, 2                     ; 17 bites, az 1. csatorna órajelére
.d:         ld a, c
            out (0A6h), a
            ld a, d
            out (0ABh), a
            ld a, e
            out (0AFh), a
            ret
dv_fz:      db 0                        ; az effekt zajának ereje ebben a képkockában

; L, H = hangerő; C = a magasság portja: A0, A2, A4 -> a hangerőé A8, A9, AA és ACh, ADh, AEh; C marad
dv_hangero: push bc
            ld a, c
            sub 0A0h
            rrca
            add a, 0A8h
            ld c, a
            out (c), l
            add a, 4
            ld c, a
            out (c), h
            pop bc
            ret

; D = hang, E = hangszer, B = hangerő, (IX) = kora -> DE = magasság és torzítás, L, H = hangerők; C marad
dv_hangszer:
            push bc
            ld a, e
            add a, a
            add a, a
            add a, a
            ld l, a
            ld h, 0
            ld a, d
            ld de, dv_ins
            add hl, de
            ex de, hl                   ; DE = a hangszer: 0 bal, 1 jobb erő, 2 a megütés hossza, 3 a megütés módja, 4 mód,
            ld (.hang + 1), a           ;   5 vibrató, 6 elhangolás
            push bc
            ld a, (de)
            call .ero
            ld c, a
            inc de
            ld a, (de)
            call .ero
            ld h, a
            ld l, c
            ld (.er + 1), hl
            pop bc
            inc de
            ld a, (de)
            inc de
            ld c, (ix + 0)
            cp c
            ld a, (de)
            jr z, .m1
            jr nc, .m
.m1:        inc de
            ld a, (de)
            dec de
.m:         inc de
            inc de
            ld (.mod + 1), a
            cp 10h                      ; 4 bites torzítás: a saját magasságai vannak
            push de
            ld hl, hp_sid
            jr nz, .sq
            ld hl, dv_poly
.sq:
.hang:      ld a, 0
            ld e, a
            ld d, 0
            add hl, de
            add hl, de
            ld e, (hl)
            inc hl
            ld d, (hl)
            pop hl
            ld a, (hl)                  ; vibrató: ennyi képkocka után
            inc hl
            or a
            jr z, .nv
            cp c
            jr nc, .nv
            push hl
            ld a, c
            and 7
            ld hl, dv_vib
            add a, l
            ld l, a
            jr nc, .v1
            inc h
.v1:        ld a, d                     ; mélyebb hangnál nagyobb osztó, nagyobb kitérés
            inc a
            ld b, a
            ld c, (hl)
            xor a
.v2:        add a, c
            djnz .v2
            call .hozza
            pop hl
.nv:        ld a, (hl)
            call .hozza
.mod:       ld a, 0
            or d
            ld d, a
.er:        ld hl, 0
            pop bc
            ret
.hozza:     ld l, a
            rlca
            sbc a, a
            ld h, a
            add hl, de
            ex de, hl
            ret
; A = erősség (0..63), B = burkoló -> A
.ero:       push hl
            push de
            ld d, a
            ld e, 0
            ld hl, dv_gorbe
            ld a, b
            add a, l
            ld l, a
            jr nc, .g
            inc h
.g:         ld e, (hl)                  ; 0..255
            ld hl, 128                  ; D * E / 256, kerekítve
            ld a, d
            ld d, 0
.sz:        srl a
            jr nc, .s0
            add hl, de
.s0:        sla e
            rl d
            or a
            jr nz, .sz
            ld a, h
            pop de
            pop hl
            ret

            include "hangmag.inc"
            include "dave_adat.inc"
