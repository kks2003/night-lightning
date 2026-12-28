; ============================================================================
; Night Lightning - görgetős próba: táj, Wisp, ionfelhő, Arc (TVC + TVC256k++)
; Copyright (C) 2026 kks2003 és a közreműködők. GNU GPL 2 vagy későbbi (../COPYING).
;
; Két réteg: elöl a kártya csempés, görgő képe, mögötte a TVC saját 16 színű képe. A táj átlátszó részein
; (hasadékok, aknák) a TVC képe látszik; ha épp nincs ilyen rész a képernyőn, a háttér kicserélődik.
; A pálya külön fájl (NLLEVEL1.CAS), a kártya gyors RAM-jába töltődik. Lapok:
;   1: látszó csempék (éjszakai, villámfényes), 2: sprite-ok, 3: két térkép (villanásmentes váltás)
;   6-9: a pálya összes csempéje, 10-12: háttérképek, 13: térkép, cserelisták, felhőmaszk
; Egyszerre 256-féle csempe látszhat; a belépő sorokhoz kellőket menet közben másolja be.
; A kártya grafikus regisztereit a megszakítás írja, a kép alján.
; ============================================================================
            include "cas.inc"
P_SAVE      equ 0003h
F_EJ        equ 8                   ; csempekészletek kezdete / 2 KB
F_FENY      equ 12
F_TERKEP    equ 48                  ; 0C000h / 1 KB
TERKEP      equ 8000h
PALYA       equ 0C000h              ; a 13. lapon: 256 x 24 bájt
L_CSERE     equ PALYA + 6144        ; soronként a cserelista eltolása
L_MASZK     equ L_CSERE + 512       ; soronként 24 bit: felhő
L_PALYA     equ 13
L_CSEMPE    equ 6
L_HATTER    equ 10
HANGERO     equ 15
HALK        equ 6                   ; a zene a felhőben
; sprite-ok: 0-7 ellenség, 8-13 lövés vagy villám, 15 a Wisp
N_ELL       equ 8
N_LOV       equ 6
K_ELL       equ 6                   ; fázisok
K_ROB       equ 14
K_LOV       equ 17
K_VIL       equ 18
TOLTES_MAX  equ 96
TOLTES_KELL equ 28

start:      push ix
            push iy
            exx
            push bc
            push de
            push hl
            exx
            ld (basic_sp), sp
            ld hl, name_256k
            call find_card
            jr z, .van
            ld hl, sz_nincs
            ld bc, sz_nincs_v - sz_nincs
.ir:        push hl
            pop de                  ; DE = szöveg, BC = hossz
            rst 30h
            db 22h                  ; ED_BKOUT
            jp kilep.regi
.van:       ld (card_port), a
            add a, 4
            ld (gfx), a
            ld a, CARD_SID
            ld (card_type), a
            call tolt
            jp nz, tolt_hiba
            di
            ld sp, verem
            ld hl, 0038h
            ld de, mentve
            ld bc, 3
            ldir
            ld a, (P_SAVE)
            ld (de), a
            ld a, (0B13h)
            and 0FCh
            or 2                    ; 16 színű mód
            out (6), a
            xor a
            out (0), a
            ld a, 90h               ; videomemória és U3
            out (2), a
            ld a, L_HATTER          ; az első háttér, benne a műszerfal képe is
            call lap3
            ld hl, 0C000h
            ld de, 8000h
            ld bc, 240 * 64
            ldir
            ld hl, sz_kijelzo
            call kijelzo
            ld a, 0B0h
            out (2), a
            ld a, L_PALYA
            call lap3
            ld a, 3
            call lap
            ld hl, TERKEP
            ld de, TERKEP + 1
            ld bc, 7FFh
            ld (hl), 0
            ldir
            ld a, 1                 ; a 0. csempe átlátszó
            call lap
            ld hl, 8000h
            ld de, 0A000h
            ld b, 32
.t0:        ld (hl), 88h
            ld a, 88h
            ld (de), a
            inc hl
            inc de
            djnz .t0
            ld a, 3
            call lap
            ld b, 0                 ; egy teljes kör cseréi: minden látszó csempe a helyére kerül
            ld a, KEZDO_SOR
.elo:       push bc
            dec a
            push af
            call csere_be
.cs:        call cserel
            ld a, (csere_db)
            or a
            jr nz, .cs
            pop af
            pop bc
            djnz .elo               ; a vége: ugyanaz a sor

            xor a                   ; az első két térkép
            ld (cel_lap), a
            ld b, 30
            call sorok
            ld a, 4
            ld (cel_lap), a
            call uj_cel
            ld b, 4                 ; a váltásig csak 7 képkocka van hátra
            call sorok
            call cserel
            call hg_init
            ld hl, hz_zene
            call hg_zene
            ld hl, kezdo
            call regs
            IFDEF ROSSZ_IT          ; próba: mintha egy előző program a 167. képsorra tette volna a megszakítást
            ld hl, crtc_rossz
            call crtc
            ENDIF
            IFNDEF REGI_IT
            ld hl, crtc_it          ; a megszakítás a kép utolsó sorában jöjjön, bármit hagyott is ott más
            call crtc
            ENDIF
            ld a, 0C3h
            ld (0038h), a
            ld hl, irq
            ld (0039h), hl
            ld (irq_be), a          ; (A nem 0)
            out (7), a
            ei
            jp kor

; ---- a pályafájl: 16 bájt fej, aztán 2 KB-os darabok a tolt_lapok szerinti lapokra. -> NZ: hiba ------
;      Ha a fájl a kártya meghajtóján van, a kártya saját függvényei töltik, egyenesen a gyors RAM-ba:
;      felirat nélkül. Különben (más fájlkezelőnél) a rendszer kazettahívásai.
FV_NYIT     equ 81h
FV_ZAR      equ 82h
FV_OLVAS    equ 89h                 ; olvasás a gyors RAM-ba
FV_PAR      equ 8000h               ; a 4. lap: a függvények paraméterei
FV_FEJ      equ 100h                ; itt a 4. lapon: a fájl feje
tolt:       di                      ; a rendszer megszakítása átlapozná a memóriát
            ld a, 0B0h
            out (2), a
            ld a, 4
            call lap
            ld a, (gfx)
            ld c, a
            ld a, 0C1h              ; a paraméterek a 8000h-n látszó lap elején
            out (c), a
            inc c
            xor a
            out (c), a
            ld a, 1                 ; olvasásra
            ld (FV_PAR), a
            ld hl, fajlnev
            ld de, FV_PAR + 2
            ld bc, 9
            ldir
            ld a, FV_NYIT
            call fv
            jr nz, .nincs
            ld hl, 16               ; a fej
            ld de, FV_FEJ
            ld a, 1                 ; a 4. lap: 10000h
            call olvas
            jr nz, .zar
            ld hl, fej
            ld de, FV_PAR + FV_FEJ
            ld b, 16
.fej:       ld a, (de)
            cp (hl)
            jr nz, .zar
            inc hl
            inc de
            djnz .fej
            ld hl, tolt_lapok
.l:         ld a, (hl)
            or a
            jr z, .zar              ; kész (Z)
            inc hl
            ld b, (hl)              ; ennyi 2 KB
            inc hl
            push hl
            ld h, a                 ; a cél = lap * 4000h
            ld l, 0
            srl h
            rr l
            srl h
            rr l
            ld d, l
            ld e, 0
            ld a, h
            ld c, a
            ld a, b                 ; a hossz = B * 800h (legfeljebb 62 KB)
            add a, a
            add a, a
            add a, a
            ld h, a
            ld l, 0
            ld a, c
            call olvas
            pop hl
            jr z, .l
.zar:       push af
            ld a, FV_ZAR
            call fv
            pop af
.vissza:    push af
            ld a, (P_SAVE)
            out (2), a
            pop af
            ei
            ret
.nincs:     ld a, (P_SAVE)
            out (2), a
            ei
            jp tolt_os
fej:        db "NIGHT LIGHTNING1"
; HL = hossz, A:DE = cél a gyors RAM-ban -> Z: mind megjött
olvas:      ld (FV_PAR + 4), hl
            ld (FV_PAR + 7), de
            ld (FV_PAR + 9), a
            xor a
            ld (FV_PAR + 6), a
            push hl
            ld a, FV_OLVAS
            call fv
            pop de
            ret nz
            ld hl, (FV_PAR + 4)     ; ennyi jött meg
            or a
            sbc hl, de
            ret
; A = függvény -> Z: jó. A kártya másik magja futtatja: addig semmihez nem szabad nyúlni, amíg a C0h nem 255
fv:         ld b, a
            ld a, (gfx)
            ld c, a
            ld a, 0C0h
            out (c), a
            inc c
            out (c), b
            dec c
            ld e, 8                 ; időkorlát: kb. 10 s
            ld hl, 0
.v:         ld a, 0C0h              ; olvasás előtt mindig újra ki kell választani
            out (c), a
            inc c
            in a, (c)
            dec c
            inc a
            jr z, .kesz
            dec hl
            ld a, h
            or l
            jr nz, .v
            dec e
            jr nz, .v
            inc a                   ; lejárt: NZ
            ret
.kesz:      ld a, 0C2h
            out (c), a
            inc c
            in a, (c)
            or a
            ret
tolt_os:    ld de, fajlnev
            rst 30h
            db 0D3h                 ; megnyitás olvasásra
            or a
            ret nz
            ld de, puffer
            ld bc, 16
            rst 30h
            db 0D2h
            or a
            jr nz, .hiba
            ld hl, tolt_lapok
.l:         ld a, (hl)
            or a
            jr z, .kesz
            ld (t_lap), a
            inc hl
            ld b, (hl)              ; ennyi 2 KB-os darab
            inc hl
            push hl
            ld de, 0C000h
.d:         push bc
            push de
            ld de, puffer
            ld bc, PUFFER_KB * 1024
            rst 30h
            db 0D2h
            pop de
            or a
            jr nz, .hiba2
            di                      ; a rendszer a 3. lapon a saját ROM-ját látja: csak a másolás idejére U3
            ld a, 0B0h
            out (2), a
            ld a, (t_lap)
            call lap3
            ld hl, puffer
            ld bc, PUFFER_KB * 1024
            ldir
            ld a, 5
            call lap3
            ld a, (P_SAVE)
            out (2), a
            ei
            pop bc
            djnz .d
            pop hl
            jr .l
.kesz:      rst 30h
            db 0D4h
            ld hl, puffer           ; (a fejet az első darab már felülírta)
            xor a
            ret
.hiba2:     pop bc
            pop hl
.hiba:      push af
            rst 30h
            db 0D4h
            pop af
            ret
tolt_hiba:  ld hl, sz_hiba
            ld bc, sz_hiba_v - sz_hiba
            jp start.ir
t_lap:      db 0
fajlnev:    db 8, "NLLEVEL1"
sz_hiba:    db "Cannot load NLLEVEL1.CAS", 0Dh, 0Ah
sz_hiba_v:

; ---- főciklus: 50 képkocka/s ------------------------------------------------------------
kor:        ld hl, 0                ; HL méri a szabad időt (35 órajel körönként)
.v:         inc hl
            ld a, (kesz)
            or a
            jr nz, .v
            ld (szabad), hl
            IFDEF MERES
            call meres
            ENDIF
            call gorget
            call bemenet
            bit 3, a
            jr nz, kilep
            call hajo
            call felhoben
            call arc
            call lovesek
            call ellenseg
            call villam
            ld a, 1
            ld (kesz), a
            call kijelzo_frissit
            jr kor

kilep:      di
            call hg_csend
            call hg_tick
            ld hl, zaro
            call regs
            ld hl, mentve
            ld de, 0038h
            ld bc, 3
            ldir
            ld a, (hl)
            ld (P_SAVE), a
            out (2), a
            ld a, (0B13h)
            out (6), a
            ld sp, (basic_sp)
            out (7), a
            ei
            ld c, 1
            rst 30h
            db 04h
.regi:      exx
            pop hl
            pop de
            pop bc
            exx
            pop iy
            pop ix
            ld hl, 0
            ret

; ---- a kártya -----------------------------------------------------------------------------
; A = a 8000h-n (lap) vagy a 0C000h-n (lap3) látszó gyors RAM lap; B, C elromlik.
; A két portírást nem szakíthatja meg a zene: az is ezeket a portokat használja.
lap3:       ld b, a
            ld a, 0B1h
            jr lap.k
lap:        ld b, a
            ld a, 0B0h
.k:         push af
            ld a, (gfx)
            ld c, a
            pop af
            di
            out (c), a
            inc c
            out (c), b
            ld b, a
            ld a, (irq_be)
            or a
            ret z
            ei
            ret
; HL = CRTC regiszter, érték párok, 0FFh: vége
crtc:       ld a, (hl)
            inc hl
            cp 0FFh
            ret z
            out (70h), a
            ld a, (hl)
            inc hl
            out (71h), a
            jr crtc
crtc_it:    db 10, 3, 11, 3, 14, 0Eh, 15, 0FFh, 0FFh
            IFDEF ROSSZ_IT
crtc_rossz: db 10, 3, 11, 3, 14, 0Ah, 15, 7Fh, 0FFh
            ENDIF
; HL = regiszter, érték párok, 0FFh: vége
regs:       ld a, (gfx)
            ld c, a
.k:         ld a, (hl)
            inc hl
            cp 0FFh
            ret z
            out (c), a
            inc c
            ld a, (hl)
            inc hl
            out (c), a
            dec c
            jr .k
kezdo:      db 0A2h, 0, 0A3h, F_EJ, 0A1h, F_TERKEP, 9Eh, 2, 0A5h, 0, 0A6h, 80h, 0A7h, 0, 94h, 255, 95h, 255, 0A0h, 2, 0FFh
zaro:       db 90h, 0, 91h, 0, 0A0h, 0, 0A6h, 0, 9Eh, 0, 0A1h, 1, 0A2h, 2, 0A3h, 2, 0B0h, 4, 0B1h, 5, 0FFh

irq:        push af
            push bc
            push de
            push hl
            out (7), a
            ld a, (kesz)
            or a
            jr nz, .uj
            ld hl, (kicsuszott)
            inc hl
            ld (kicsuszott), hl
            jr .zene
.uj:        ld a, (gfx)
            ld c, a
            xor a                   ; 00h-3Fh: X, Y
            out (c), a
            inc c
            ld hl, s_x
            ld b, 64
            otir
            dec c
            ld a, 50h               ; 50h-7Fh: fázis, előtér, bekapcsolva
            out (c), a
            inc c
            ld b, 48
            otir
            dec c
            ld a, 0A1h
            out (c), a
            inc c
            ld a, (r_terkep)
            out (c), a
            dec c
            ld a, 0A3h
            out (c), a
            inc c
            ld a, (r_font)
            out (c), a
            dec c
            ld a, 0A6h
            out (c), a
            inc c
            ld a, (r_scroll)
            out (c), a
            xor a
            ld (kesz), a
.zene:      call hg_tick
            ld a, (cel_hang)        ; a hangerő lépésenként ér a céljához
            ld b, a
            ld hl, hangero
            ld a, (hl)
            cp b
            jr z, .h
            inc (hl)
            jr c, .h2
            dec (hl)
            dec (hl)
.h2:        ld a, (gfx)
            ld c, a
            ld a, 0F8h              ; a vSID 24. regisztere
            out (c), a
            inc c
            ld a, (hl)
            out (c), a
.h:
            pop hl
            pop de
            pop bc
            pop af
            ei
            ret

; ---- görgetés: képkockánként 1 képpont; a következő térkép 8 képkocka alatt készül el -------
gorget:     ld a, (finom)
            inc a
            and 7
            ld (finom), a
            jr nz, .n
            ld a, 80h
            ld (r_scroll), a
            call hatter             ; (a már futó háttércsere nem állhat meg)
            ld hl, sor              ; kész a másik térkép: váltás
            dec (hl)
            ld a, (cel_lap)
            rrca
            rrca
            add a, F_TERKEP
            ld (r_terkep), a
            ld a, (cel_lap)
            xor 4
            ld (cel_lap), a
            jp uj_cel               ; a régi térkép és csempéi még egy képkockáig látszanak: ekkor nem szabad írni
.n:         ld a, (finom)
            or 80h
            ld (r_scroll), a
            call cserel
            call hatter
            ld b, 5                 ; 7 x 5 sor >= 30
; B sor másolása a készülő térképbe
sorok:      push bc
            ld a, (cel_db)
            or a
            jr z, .kesz
            dec a
            ld (cel_db), a
            ld a, (forras)          ; a pálya sora
            call sor_cim
            ld de, (cel)
            ld bc, 24
            ldir
            ld hl, 8
            add hl, de
            ld (cel), hl
            ld hl, forras
            inc (hl)
.kesz:      pop bc
            djnz sorok
            ret
uj_cel:     ld a, (cel_lap)
            add a, high TERKEP
            ld h, a
            ld l, 0
            ld (cel), hl
            ld a, 30
            ld (cel_db), a
            ld a, (sor)
            dec a
            ld (forras), a
; A = belépő sor: a cserelistája és a háttérváltása
csere_be:   ld l, a
            ld h, 0
            add hl, hl
            ld de, L_CSERE
            add hl, de
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            ld a, (hl)              ; háttér: 0FFh marad
            inc hl
            cp 0FFh
            jr z, .n
            ld (hatter_lap), a
            ld a, 240
            ld (hatter_db), a
            push hl
            ld hl, 0C000h
            ld (hatter_cim), hl
            pop hl
.n:         ld a, (hl)
            inc hl
            ld (csere_db), a
            ld (csere_cim), hl
            ret
; A = pályasor -> HL = a címe
sor_cim:    ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            ld d, h
            ld e, l
            add hl, hl
            add hl, de
            ld de, PALYA
            add hl, de
            ret

; legfeljebb 3 csempe cseréje: 32 bájt az éjszakai, 32 a villámfényes készletbe
cserel:     ld a, (csere_db)
            or a
            ret z
            ld a, 1
            call lap
            ld b, 3
.k:         push bc
            ld hl, (csere_cim)
            ld a, (hl)              ; hely
            inc hl
            ld c, (hl)              ; csempe
            inc hl
            ld b, (hl)
            inc hl
            ld (csere_cim), hl
            ld l, a                 ; cél: 8000h + hely * 32
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            set 7, h
            push hl
            ld l, 0                 ; forrás: lap + csempe / 256, 0C000h + (csempe & 255) * 64
            ld h, c
            srl h
            rr l
            srl h
            rr l
            ld a, h
            or 0C0h
            ld h, a
            ld a, b
            add a, L_CSEMPE
            call lap3
            pop de
            push de
            call .m32
            pop de
            set 5, d                ; 0A000h
            call .m32
            ld a, L_PALYA
            call lap3
            pop bc
            ld hl, csere_db
            dec (hl)
            jr z, .v
            djnz .k
.v:         ld a, 3
            jp lap
.m32:       REPT 32
            ldi
            ENDR
            ret

; háttércsere: képkockánként 8 képsor a TVC képernyőjére, amíg a táj sehol sem átlátszó
hatter:     ld a, (hatter_db)
            or a
            ret z
            sub 8
            ld (hatter_db), a
            ld a, 90h
            out (2), a
            ld a, (hatter_lap)
            call lap3
            ld hl, (hatter_cim)
            ld a, 8
.s:         ld d, h
            ld e, l
            res 6, d                ; 0C000h -> 8000h
            REPT 48
            ldi
            ENDR
            ld bc, 16
            add hl, bc
            dec a
            jp nz, .s
            ld (hatter_cim), hl
            ld a, L_PALYA
            call lap3
            ld a, 0B0h
            out (2), a
            ret

; ---- irányítás -> A, (gombok): b0 jobbra, b1 balra, b2 fel, b3 ESC, b4 le, b5 tűz, b6 Arc ----
bemenet:    ld a, (0B11h)
            and 0F0h
            ld b, a
            ld d, 0
            or 8
            call .sor
            ld a, b
            or 9
            call .sor
            ld a, b
            or 7
            out (3), a
            in a, (58h)
            bit 3, a
            jr nz, .e
            set 3, d
.e:         bit 5, a
            jr nz, .m
            set 5, d
.m:         bit 7, a
            jr nz, .t
            set 6, d
.t:         ld a, d
            ld (gombok), a
            ret
.sor:       out (3), a
            in a, (58h)
            bit 5, a
            jr nz, .s1
            set 0, d
.s1:        bit 6, a
            jr nz, .s2
            set 1, d
.s2:        bit 1, a
            jr nz, .s3
            set 2, d
.s3:        bit 2, a
            jr nz, .s4
            set 4, d
.s4:        bit 4, a
            jr nz, .s5
            set 6, d
.s5:        bit 3, a
            ret nz
            set 5, d
            ret

; ---- a Wisp --------------------------------------------------------------------------------
hajo:       ld a, (gombok)
            ld c, a
            ld e, 2                 ; dőlés: 0 balra, 2 egyenes, 4 jobbra
            ld a, (haj_x)
            bit 1, c
            jr z, .j
            ld e, 0
            sub 2
            cp 24
            jr nc, .j
            ld a, 24
.j:         bit 0, c
            jr z, .x
            ld e, 4
            add a, 2
            cp 193
            jr c, .x
            ld a, 192
.x:         ld (haj_x), a
            ld (s_x + 30), a
            ld a, (haj_y)
            bit 2, c
            jr z, .l
            sub 2
            cp 48
            jr nc, .l
            ld a, 48
.l:         bit 4, c
            jr z, .y
            add a, 2
            cp 231
            jr c, .y
            ld a, 230
.y:         ld (haj_y), a
            ld (s_y + 30), a
            ld a, (ido)
            inc a
            ld (ido), a
            rrca
            and 1
            add a, e
            ld (s_faz + 15), a
            ld a, 1
            ld (s_be + 15), a
            ret

; B = X, C = Y (sprite-koordináta) -> Z: a sprite közepe felhőben van; A, B, DE, HL elromlik
felho_e:    ld a, (finom)
            ld e, a
            ld a, c                 ; a kép sora: Y - 21 + 10
            sub 11
            jr c, .nem
            sub e
            jr c, .nem
            rrca
            rrca
            rrca
            and 1Fh
            ld hl, sor
            add a, (hl)
            ld e, a
            ld d, 0
            ld hl, L_MASZK
            add hl, de
            add hl, de
            add hl, de
            ld a, b                 ; X - 24 + 12
            sub 12
            rlca
            rlca
            and 3
            ld e, a
            add hl, de              ; 64 képpontonként egy bájt
            ld a, b
            sub 12
            rrca
            rrca
            rrca
            and 7
            ld b, a
            inc b
            ld a, (hl)
.b:         rlca
            djnz .b
            ccf
            sbc a, a                ; felhő: 0
            ret
.nem:       or 1
            ret

; a felhőben a Wisp a felhő mögé kerül, töltődik, és csak a basszus meg a dob szól
felhoben:   ld a, (haj_x)
            ld b, a
            ld a, (haj_y)
            ld c, a
            call felho_e
            ld a, 0
            jr z, .be
            inc a
.be:        ld (s_elo + 15), a
            ld hl, bent
            cp (hl)
            ld (hl), a
            jr z, .maradt
            or a
            ld bc, 0F00h + HANGERO
            jr nz, .r
            ld a, EFF_FELHO
            call hg_effekt
            ld bc, 0700h + HALK     ; minden szól, csak halkan, és dob nélkül
.r:         ld a, c
            ld (cel_hang), a
            ld a, b
            ld (hg_reteg), a
.maradt:    ld a, (bent)
            or a
            ret nz
            ld hl, toltes
            ld a, (hl)
            cp TOLTES_MAX
            ret nc
            inc (hl)
            ret

; ---- Arc: láncvillám legfeljebb három gépre, közben világos van -------------------------------
arc:        ld hl, feny
            ld a, (hl)
            or a
            jr z, .sotet
            dec (hl)
            ld b, F_FENY
            cp 34                   ; villanás, egy rövid sötét, aztán világos
            jr c, .f
            cp 37
            jr nc, .f
.sotet:     ld b, F_EJ
.f:         ld a, b
            ld (r_font), a
            ld a, (gombok)
            and 40h
            ld hl, arc_volt
            cp (hl)
            ld (hl), a
            ret z
            or a
            ret z
            ld a, (toltes)
            cp TOLTES_KELL
            ret c
            xor a
            ld (toltes), a
            ld a, 40
            ld (feny), a
            ld a, EFF_ARC
            call hg_effekt
            xor a                   ; célpontok: háromszor a legközelebbi élő gép, az előzőtől mérve
            ld (lanc_n), a
            ld iy, lanc
            ld a, (haj_x)
            ld d, a
            ld a, (haj_y)
            ld e, a
.szem:      ld ix, ell
            ld b, N_ELL
            ld c, 255               ; C = a legkisebb távolság, HL = a gépe
.c:         ld a, (ix)
            cp 1
            jr nz, .k
            ld a, (ix + 3)
            cp 30                   ; még nem látszik
            jr c, .k
            sub e
            jr nc, .y
            neg
.y:         ld (tav), a
            ld a, (ix + 2)
            sub d
            jr nc, .x
            neg
.x:         push hl
            ld hl, tav
            add a, (hl)
            pop hl
            jr c, .k                ; 255-nél messzebb
            cp c
            jr nc, .k
            ld c, a
            push ix
            pop hl
.k:         push de
            ld de, E_MERET
            add ix, de
            pop de
            djnz .c
            inc c
            jr z, .v                ; nincs több
            push hl
            pop ix
            ld d, (ix + 2)
            ld e, (ix + 3)
            ld (iy), d
            ld (iy + 1), e
            inc iy
            inc iy
            call talalat
            ld hl, lanc_n
            inc (hl)
            ld a, (hl)
            cp 3
            jr nz, .szem
.v:         ld a, 12
            ld (villam_t), a
            ret

; a lánc rajza: szakaszonként két villám-sprite a lövések helyén
villam:     ld hl, villam_t
            ld a, (hl)
            or a
            ret z
            dec (hl)
            ld a, (lanc_n)
            or a
            ret z
            ld c, a
            ld a, (haj_x)
            ld d, a
            ld a, (haj_y)
            ld e, a                 ; D, E: a szakasz eleje
            ld hl, lanc
            ld ix, s_be + N_ELL     ; +0: be, -16: előtér, -32: fázis
            ld iy, s_x + 2 * N_ELL  ; +0: X, +32: Y
.sz:        push bc
            ld b, (hl)
            inc hl
            ld c, (hl)
            inc hl
            push hl
            ld h, 0                 ; irány: H = |dx|, L = |dy|, előjelek
            ld a, b
            sub d
            jr nc, .dx
            neg
            inc h
.dx:        ld l, a
            ld a, c
            sub e
            jr nc, .dy
            neg
            inc h
.dy:        push de
            ld e, a                 ; |dy|
            ld d, l                 ; |dx|
            ld a, d
            add a, a
            jr c, .nf
            cp e
            ld a, K_VIL             ; függőleges
            jr c, .irany
.nf:        ld a, e
            add a, a
            jr c, .fd
            cp d
            ld a, K_VIL + 6         ; vízszintes
            jr c, .irany
.fd:        ld a, K_VIL + 2
            bit 0, h
            jr z, .irany
            ld a, K_VIL + 4
.irany:     ld l, a
            ld a, (ido)
            rrca
            and 1
            add a, l
            pop de
            ld h, a                 ; H = fázis
            call felezo             ; a szakasz harmadánál és kétharmadánál
            pop hl
            ld d, b                 ; a következő innen indul
            ld e, c
            pop bc
            dec c
            jr nz, .sz
            ret
; D, E -> B, C között a közép és a két negyed: két sprite
felezo:     push bc
            push de
            ld a, d
            call .kozep_b
            ld l, a                 ; L = közép X
            ld a, e
            push bc
            ld b, c
            call .kozep_b
            pop bc
            ld c, a                 ; C = közép Y
            ld b, l                 ; B, C = közép
            ld a, d
            call .kozep_b
            ld (iy), a
            ld a, e
            push bc
            ld b, c
            call .kozep_b
            pop bc
            ld (iy + 32), a
            call .be
            pop de
            ld l, b                 ; most a közép és a vége
            ld a, c
            pop bc
            push bc
            push de
            ld e, a
            ld a, l
            call .kozep_b
            ld (iy), a
            ld a, e
            ld b, c
            call .kozep_b
            ld (iy + 32), a
            call .be
            pop de
            pop bc
            ret
.kozep_b:   add a, b
            rra
            ret
.be:        ld (ix), 1
            ld (ix - 16), 1
            ld (ix - 32), h
            inc ix
            inc iy
            inc iy
            ret

; ---- lövések: élő, X, Y ------------------------------------------------------------------------
lovesek:    ld hl, lov_ido
            ld a, (hl)
            or a
            jr z, .kesz
            dec (hl)
            jr .mozog
.kesz:      ld a, (gombok)
            and 20h
            jr z, .mozog
            ld hl, lov
            ld b, N_LOV
.ker:       ld a, (hl)
            or a
            jr z, .indul
            inc hl
            inc hl
            inc hl
            djnz .ker
            jr .mozog
.indul:     ld (hl), 1
            inc hl
            ld a, (haj_x)
            ld (hl), a
            inc hl
            ld a, (haj_y)
            sub 10
            ld (hl), a
            ld a, 7
            ld (lov_ido), a
            ld a, EFF_LOVES
            call hg_effekt
.mozog:     ld hl, lov
            ld ix, s_be + N_ELL
            ld iy, s_x + 2 * N_ELL
            ld b, N_LOV
.m:         ld a, (hl)
            ld (ix), a
            inc hl
            ld c, (hl)
            ld (iy), c
            inc hl
            or a
            jr z, .kov
            ld a, (hl)
            sub 7
            ld (hl), a
            ld (iy + 32), a
            ld (ix - 32), K_LOV
            ld (ix - 16), 1
            cp 20
            jr nc, .kov
            dec hl
            dec hl
            ld (hl), 0
            ld (ix), 0
            inc hl
            inc hl
.kov:       inc hl
            inc ix
            inc iy
            inc iy
            djnz .m
            ret

; ---- ellenségek ------------------------------------------------------------------------------------
; +0: 0 nincs, 1 él, 2.. robban; +1 fajta (0 szilánk, 2 gyűrű); +2 X, +3 Y; +4 X közepe; +5 szög
E_MERET     equ 6
ellenseg:   ld hl, ell_ido
            dec (hl)
            jr nz, .mozog
            ld (hl), 26
            ld ix, ell
            ld de, E_MERET
            ld b, N_ELL
.ker:       ld a, (ix)
            or a
            jr z, .indul
            add ix, de
            djnz .ker
            jr .mozog
.indul:     call veletlen
            ld (ix + 5), a
            and 2
            ld (ix + 1), a
            call veletlen
            and 7Fh
            add a, 44               ; 44..171: a kilengéssel is a játéktéren marad
            ld (ix + 4), a
            ld (ix + 2), a
            ld (ix + 3), 8
            ld (ix), 1
.mozog:     ld ix, ell
            ld iy, s_x
            ld hl, s_be
            ld b, N_ELL
.m:         push bc
            push hl
            ld a, (ix)
            or a
            jp z, .rejt
            cp 1
            jr nz, .robban
            ld a, (ix + 1)          ; a szilánk gyorsabb, a gyűrű jobban leng
            or a
            ld a, 2
            jr z, .se
            dec a
.se:        add a, (ix + 3)
            cp 252
            jr c, .y
            ld (ix), 0
            jr .rejt
.y:         ld (ix + 3), a
            ld a, (ix + 5)
            add a, 3
            ld (ix + 5), a
            rrca
            rrca
            rrca
            and 1Fh
            ld e, a
            ld d, 0
            ld hl, szinusz
            add hl, de
            ld a, (hl)
            add a, (ix + 4)
            ld (ix + 2), a
            call utkozes
            ld a, (ido)
            rrca
            rrca
            rrca
            and 1
            add a, (ix + 1)
            add a, K_ELL
            ld c, a
            ld a, (feny)
            or a
            jr z, .f
            ld a, 4                 ; villámfényben a világos rajz
.f:         add a, c
            jr .rajz
.robban:    inc a
            ld (ix), a
            cp 17
            jr c, .r
            ld (ix), 0
            jr .rejt
.r:         sub 2
            ld e, a                 ; 1..14 -> 0..2
            ld a, K_ROB - 1
.ro:        inc a
            ld d, a
            ld a, e
            sub 5
            ld e, a
            ld a, d
            jr nc, .ro
.rajz:      pop hl
            push hl
            ld (hl), 1
            ld de, -32
            add hl, de
            ld (hl), a              ; fázis
            ld e, 16
            ld d, 0
            add hl, de
            push hl
            ld b, (ix + 2)
            ld c, (ix + 3)
            ld (iy), b
            ld (iy + 32), c
            call felho_e
            pop hl
            ld a, 0
            jr z, .elo
            inc a
.elo:       ld (hl), a
            jr .kov
.rejt:      ld (hl), 0
.kov:       ld de, E_MERET
            add ix, de
            inc iy
            inc iy
            pop hl
            inc hl
            pop bc
            dec b
            jp nz, .m
            ret

; IX = élő ellenség: eltalálta-e lövés
utkozes:    ld hl, lov
            ld b, N_LOV
            ld d, (ix + 2)
            ld e, (ix + 3)
.l:         ld a, (hl)
            or a
            jr z, .kov
            inc hl
            ld a, (hl)
            inc hl
            sub d
            add a, 18
            cp 37
            jr nc, .kov2
            ld a, (hl)
            sub e
            add a, 10
            cp 24
            jr nc, .kov2
            dec hl
            dec hl
            ld (hl), 0
            jr talalat
.kov:       inc hl
            inc hl
.kov2:      inc hl
            djnz .l
            ret
; IX = ellenség: felrobban, + 100 pont
talalat:    ld (ix), 2
            push hl
            ld a, EFF_ROBBAN
            call hg_effekt
            ld hl, pont + 3
.p:         inc (hl)
            ld a, (hl)
            cp '9' + 1
            jr c, .k
            ld (hl), '0'
            dec hl
            jr .p
.k:         ld a, 1
            ld (pont_uj), a
            pop hl
            ret

veletlen:   push hl
            ld hl, (mag)
            ld a, h
            rra
            ld a, l
            rra
            xor h
            ld h, a
            ld a, l
            rra
            ld a, h
            rra
            xor l
            ld l, a
            xor h
            ld h, a
            ld (mag), hl
            pop hl
            ret

; ---- kijelző a TVC saját képén ------------------------------------------------------------------------
kijelzo:
.k:         ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            ld a, d
            or a
            ret z
            ld a, (hl)
            inc hl
            ld (betu_szin), a
            call szoveg
            jr .k
; HL = szöveg (0: vége), DE = videocím -> HL a vége után
szoveg:     ld a, (hl)
            inc hl
            or a
            ret z
            push hl
            push de
            call betu
            pop de
            pop hl
            inc de
            inc de
            jr szoveg
; A = betű, DE = cím: 3 x 5 képpont, dupla magasan
betu:       sub 32
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld bc, betuk
            add hl, bc              ; 16 bájt betűnként: 5 x (bal, jobb)
            ex de, hl
            ld b, 5
.s:         push bc
            ld a, (betu_szin)
            ld c, a
            ld a, (de)
            and c
            ld b, a
            inc de
            ld a, (de)
            and c
            ld c, a
            inc de
            call .ir
            call .ir
            pop bc
            djnz .s
            ret
.ir:        ld (hl), b
            inc hl
            ld (hl), c
            push de
            ld de, 63
            add hl, de
            pop de
            ret

; képkockánként legfeljebb egy dolog: a pontszám vagy a töltéscsík
kijelzo_frissit:
            ld a, (pont_uj)
            or a
            jr z, .toltes
            xor a
            ld (pont_uj), a
            call .video
            ld a, 0FFh
            ld (betu_szin), a
            ld hl, pont
            ld de, 8000h + 30 * 64 + 50
            call szoveg
            jr .vissza
.toltes:    ld a, (toltes)
            rrca
            rrca
            rrca
            and 1Fh
            ld hl, csik_volt
            cp (hl)
            ret z
            ld (hl), a
            ld c, a
            call .video
            ld hl, 8000h + 74 * 64 + 50
            ld b, 10
.s:         push bc
            push hl
            ld b, 12
.o:         ld a, c
            or a
            ld a, 03h               ; üres: sötétkék
            jr z, .u
            dec c
            ld a, 0CFh              ; világos lila
.u:         ld (hl), a
            inc hl
            djnz .o
            pop hl
            ld de, 64
            add hl, de
            pop bc
            djnz .s
.vissza:    ld a, 0B0h
            out (2), a
            ret
.video:     ld a, 50h
            out (2), a
            ret

            IFDEF MERES
; 128 képkocka után: a legkisebb szabad idő, az összeg és a darab
meres:      ld a, (m_var)
            or a
            jr z, .m
            dec a
            ld (m_var), a
            ld de, 0
            ld (kicsuszott), de
            ret
.m:         ld de, (m_min)
            ld hl, (szabad)
            or a
            sbc hl, de
            jr nc, .o
            ld hl, (szabad)
            ld (m_min), hl
.o:         ld hl, (szabad)
            ld de, (m_ossz)
            add hl, de
            ld (m_ossz), hl
            jr nc, .d
            ld hl, m_ossz + 2
            inc (hl)
.d:         ld hl, (m_db)
            inc hl
            ld (m_db), hl
            ret
m_var:      db 128
m_adat:
m_min:      dw 0FFFFh
m_ossz:     dw 0, 0
m_db:       dw 0
            ENDIF
kicsuszott: dw 0

; ---- adatok ----------------------------------------------------------------------------------------------
szinusz:    db 0, 4, 8, 11, 14, 17, 18, 20, 20, 20, 18, 17, 14, 11, 8, 4
            db 0, -4, -8, -11, -14, -17, -18, -20, -20, -20, -18, -17, -14, -11, -8, -4
sz_nincs:   db "TVC256k++ card needed!", 0Dh, 0Ah
sz_nincs_v:
sz_kijelzo: dw 8000h + 15 * 64 + 50
            db 0CFh, "SCORE", 0
            dw 8000h + 30 * 64 + 50
            db 0FFh
pont:       db "000000", 0
            dw 8000h + 58 * 64 + 50
            db 0CFh, "ARC", 0
            dw 8000h + 198 * 64 + 51
            db 0F3h, "NIGHT", 0
            dw 8000h + 209 * 64 + 51
            db 0F3h, "LIGHT", 0
            dw 8000h + 220 * 64 + 51
            db 0F3h, "NING", 0
            db 0, 0
betu_szin:  db 0
gfx:        db 0
irq_be:     db 0
hangero:    db HANGERO
cel_hang:   db HANGERO
csere_db:   db 0
csere_cim:  dw 0
hatter_lap: db 0
hatter_db:  db 0
hatter_cim: dw 0
finom:      db 0
sor:        db KEZDO_SOR
cel_lap:    db 0
cel:        dw TERKEP
cel_db:     db 30
forras:     db KEZDO_SOR
gombok:     db 0
haj_x:         db 108
haj_y:         db 200
ido:        db 0
bent:       db 1
toltes:     db 0
csik_volt:  db 0FFh
pont_uj:    db 0
feny:       db 0
arc_volt:   db 0
lanc_n:     db 0
tav:        db 0
lanc:       ds 6
villam_t:   db 0
lov_ido:    db 0
lov:        ds 3 * N_LOV
ell_ido:    db 40
ell:        ds E_MERET * N_ELL
mag:        dw 2387
szabad:     dw 0
kesz:       db 0
r_terkep:   db F_TERKEP
r_font:     db F_EJ
r_scroll:   db 80h
s_x:        ds 32                   ; a sprite-regiszterek másolata, ebben a sorrendben
s_y:        ds 32
s_faz:      ds 16
s_elo:      ds 16, 1
s_be:       ds 16
mentve:     ds 4
basic_sp:   dw 0
            include "build/betuk.inc"
            include "hang.inc"
FEAT_GITAR  equ 0
prog_end:
puffer      equ (prog_end + 255) & 0FF00h
PUFFER_KB   equ 2
verem       equ puffer + 512
            assert puffer + PUFFER_KB * 1024 < 8000h
            assert verem < 8000h
