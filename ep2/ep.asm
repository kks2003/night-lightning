; ============================================================================
; Night Lightning - Enterprise 128 + 2DFX: a pályákkal
; Copyright (C) 2026 kks2003 és a közreműködők. GNU GPL 2 vagy későbbi (../COPYING).
;
; A kép rétegei, alulról: a NICK 16 színű képe (a mélység és a műszerfal), a táj (egyetlen nagy sprite, képkockánként
; egy sorral feljebbről), a felhők mögötti gépek, a felhők, a felhők előtti gépek, lövések. Minden sprite a 2dfx-en.
; A játék menete a TVC változaté (build/jatek.inc, a ../proba/proba.asm-ból).
; A nullás lapon fut a program, az 1. lapon a zene és az adatai (a betöltő adja hozzá a memóriát); a 2. lap a töltés puffere, játék
; közben a műszerfalé (videomemória).
; ============================================================================
            org 100h
KP_X        equ 188                     ; a kép bal felső sarka a 2dfx képpontjaiban
KP_Y        equ 41                      ; a kép első sora a szinkrontól 46 sor; a kártya 0. sora az 5.
LPT         equ 3C00h                   ; a 0FCh szegmensben, a háttérkép után
S_MELY      equ 1                       ; 2dfx sprite-ok, alulról fölfelé: a víz alatt, a víz, a táj, a felhő mögött, a főellenség,
S_VIZ       equ 17                      ;   a felhők, a felhő előtt
S_TAJ       equ 18
S_HATUL     equ 19
S_BOSS      equ 35
S_BOSS2     equ 36                      ; a főellenség mozgó része (a 4. pályán 35-37 a kalapácsok, 38 a gerenda)
S_FELHO     equ 39
S_ELOL      equ 43
N_FELHO     equ 4

start:      di                          ; az EXOS 2.0 és 2.1 hibája: még az SP beállítása előtt befuthat egy megszakítás
            ld sp, verem
            ld hl, 38h                  ; az EXOS megszakítása: a kilépéshez és a töltésekhez
            ld de, exos_it
            ld bc, 3
            ldir
            in a, (0B2h)
            push af
            ld a, 0FFh                  ; a rendszerszegmensben a RESET gombra hívott cím (RST_ADDR)
            out (0B2h), a
            ld hl, reset
            ld (0BFF8h), hl
            pop af
            out (0B2h), a
            ei
            call ablak
            call kartya_be
            ld hl, sz_kartya
            jr nz, hiba
            call memoria
            ld hl, sz_mem
            jr nz, hiba
            call lo_be
            di
            call kep_be                 ; innentől a játék fekete képe látszik, közepén a LOADING...
            ld a, 1
            call kep_sotet
            ei
            ld a, 110 + KP_Y
            call lo_ki
            ld hl, valt                 ; a változók kezdőértéke
            ld de, valt_m
            ld bc, valt_v - valt
            ldir
            call betolt
            call z, tolt_palya          ; a menü
            ld hl, sz_fajl
            jr nz, hiba
            di
            call spr_ki
            call jatek_it
            call hg_init
            jp ovl_kezd
hiba:       push hl
            call spr_ki
            ld a, 0FFh                  ; újra a rendszer képe: a sorparaméter-táblája (LP_POINTER) a 0FFh szegmensben van
            out (0B2h), a
            ld hl, (0BFF4h)
            ld a, h
            or 0C0h
            ld h, a
            ld b, 4
.l:         srl h
            rr l
            djnz .l
            ld a, l
            out (82h), a
            ld a, h
            or 0C0h
            out (83h), a
            ld hl, sz_cim
            call ir
            pop hl
            call ir
            jr $

; ---- LOADING... töltés közben: a saját betűinkkel, egy sprite-on. Egyszer kerül a kártyára, olyan helyre, amit semmi nem ír felül
LO_HELY     equ 6B2C00h
lo_be:      ld a, 80h
            out (0F8h), a
            ld hl, lo_fej
            ld bc, 5 * 256 + 0F9h
            otir
            ld d, LO_SOR
.s:         ld e, 77h                   ; fehér, cián, sötétcián sorok
            ld a, d
            cp LO_SOR - 3
            jr nc, .b0
            ld e, 066h
            cp LO_SOR - 9
            jr nc, .b0
            ld e, 0EEh
.b0:        ld b, 12
.b:         push bc
            ld c, (hl)
            inc hl
            ld b, 4
.p:         xor a                       ; az alsó fél bájt a bal képpont
            rlc c
            jr nc, .j
            or 0Fh
.j:         rlc c
            jr nc, .k
            or 0F0h
.k:         and e
            out (0F9h), a
            djnz .p
            pop bc
            djnz .b
            dec d
            jr nz, .s
            ret
; A = a teteje
lo_ki:      ld (lo_spr + 3), a
            ld hl, lo_spr
            ld bc, 10 * 256 + 0F9h
            ld a, (hl)
            inc hl
            dec b
            out (0F8h), a
            otir
            ret
lo_spr:     db 60, 90h, low (KP_X + 160), 0, low LO_HELY, high LO_HELY, LO_HELY >> 16, 80h, 96, LO_SOR
lo_fej:     db low LO_HELY, high LO_HELY, LO_HELY >> 16
            dw LO_SOR * 48
            include "loading.inc"       ; LO_SOR x 12 bájt, képpontonként egy bit

; ---- EXOS: szöveg, memória, fájl ----------------------------------------------------------------------------
ablak:      ld hl, ab_t
            ld b, 4
.v:         push bc
            ld c, (hl)
            inc hl
            ld d, (hl)
            inc hl
            ld b, 1
            rst 30h
            db 16
            pop bc
            djnz .v
            ld a, 2
            ld de, sz_video
            rst 30h
            db 1
            ld a, 2
            ld bc, 0101h
            ld de, 1801h
            rst 30h
            db 11
            ret
ab_t:       db 22, 0, 23, 0, 24, 40, 25, 24
; HL = hossz, szöveg
ir:         ld c, (hl)
            ld b, 0
            inc hl
            ex de, hl
            ld a, 2
            rst 30h
            db 8
            ret
sz_video:   db 6, "VIDEO:"
sz_cim:     db .v - $ - 1, "NIGHT LIGHTNING", 13, 10, 10
.v:
sz_kartya:  db .v - $ - 1, "2DFX CARD NEEDED!", 13, 10
.v:
sz_mem:     db .v - $ - 1, "128K MEMORY NEEDED!", 13, 10
.v:
sz_fajl:    db .v - $ - 1, "CANNOT LOAD THE DAT FILES", 13, 10
.v:
nev:        db 11, "NIGHTEP.DAT"
nev2:       db 16, "FILE:NIGHTEP.DAT"
pnev:       db 10, "NIGHT1.DAT"
pnev2:      db 15, "FILE:NIGHT1.DAT"

; az összes szabad szegmens; egy videoszegmens (0FCh) és két másik kell, a többi vissza -> Z: megvan
memoria:    rst 30h
            db 24
            or a
            jr nz, .vege
            ld a, c
            cp 0FCh                 ; a NICK képe és a sorparaméter-tábla
            jr nz, .nv
            ld hl, video_db
            inc (hl)
            jr memoria
.nv:        ld hl, puffer           ; az első a puffer, a másodikban a bemondás
            ld a, (hl)
            or a
            jr z, .ez
            ld hl, besz_sz
            ld a, (hl)
            or a
            jr z, .ez
            ld hl, szeg_db          ; a többi nem kell, de csak a végén lehet visszaadni: különben újra ezt kapnánk
            ld e, (hl)
            inc (hl)
            ld d, 0
            ld hl, szegmensek
            add hl, de
.ez:        ld (hl), c
            jr memoria
.vege:      cp 7Fh                  ; .SHARE: a rendszerrel közös szegmens; ez is vissza
            jr nz, .ns
            ld (hatar), de
            rst 30h
            db 25
.ns:        ld hl, szeg_db          ; így a rendszernek töltés közben is jut új szegmens, ha kell neki
            ld b, (hl)
            inc b
            ld hl, szegmensek
            jr .vk
.v:         ld c, (hl)
            inc hl
            push hl
            push bc
            rst 30h
            db 25
            pop bc
            pop hl
.vk:        djnz .v
            ld a, (besz_sz)
            or a
            jr z, .nincs
            ld a, (video_db)
            dec a
            ret
.nincs:     inc a
            ret
szegmensek: ds 100h                 ; a visszaadandók; bővített gépen akár 4 MB is lehet
szeg_db:    db 0
hatar:      dw 0                    ; ennyit hagy szabadon az EXOS a saját szegmenséből (méréshez)
video_db:   db 0
puffer:     db 0                    ; a betöltés után a GAME OVER hangja van benne
besz_sz:    db 0
hibakod:    db 0

; DE, HL = a fájl neve, és ugyanaz a FILE: eszközön -> NZ: nincs
nyit:       push hl
            call .egy
            pop de
            ret z
.egy:       push de
            call zar                ; a sikertelen nyitás is foglalva hagyhatja a csatornát
            pop de
            ld a, 1
            rst 30h
            db 1
            jr olvas.v
zar:        ld a, 1
            rst 30h
            db 3
            ret
; BC bájt a puffer szegmensébe, illetve DE-re -> NZ: hiba
olvas:      ld de, 8000h
.ide:       ld a, 1
            rst 30h
            db 6
.v:         ld (hibakod), a
            or a
            ret
; ---- NIGHTEP.DAT: a bemondás mintái
betolt:     ld de, nev
            ld hl, nev2
            call nyit
            ret nz
            ld a, (besz_sz)
            out (0B2h), a
            ld bc, BESZ_H
            call olvas
            ret nz
            ld a, (puffer)
            out (0B2h), a
            ld bc, GO_H
            ld de, 0A000h           ; (az alja a töltés puffere)
            call olvas.ide
            ret nz
            call zar
            xor a
            ret
; ---- NIGHTn.DAT: a cserélhető programrész, a NICK képe, a kibontás parancsai, aztán a kártya adatai. Ami egyszer már a
;      kártyán van, azt nem tölti fel újra, csak kibontja. Az EXOS megszakításával fut -> NZ: hiba
tolt_palya: ld a, (palya)
            add a, '1'
            ld (pnev + 6), a
            ld (pnev2 + 11), a
            ld de, pnev
            ld hl, pnev2
            call nyit
            ret nz
            ld de, OVL
            ld bc, 8000h - OVL
            call olvas.ide
            ret nz
            ld a, 0FCh
            out (0B2h), a
            ld bc, H_RESZ
            call olvas
            ret nz
            ld a, (puffer)
            out (0B2h), a
            ld bc, 128
            ld de, bont
            call olvas.ide
            ret nz
            ld a, (palya)
            ld e, a
            ld d, 0
            ld hl, fent
            add hl, de
            ld a, (hl)
            or a
            jr nz, .vege
            push hl
            call .d
            pop hl
            ret nz
            inc (hl)
.vege:      call zar
            ld hl, bont
            ld b, (hl)
            inc hl
.b:         push bc
            ld a, 83h               ; UNZX1_RAW: honnan, hová
            out (0F8h), a
            ld bc, 6 * 256 + 0F9h
            otir
            pop bc
            djnz .b
            ei
            halt                    ; amíg kicsomagol, nem rajzol (a 0. bit 1): az első rajzolásig vár, legfeljebb 2 mp-et
            halt
            ld de, 2 * 250
.v:         ld b, 200               ; 4 ezredmásodperc
.w:         in a, (0F8h)
            rrca
            jr nc, .kesz
            djnz .w
            dec de
            ld a, d
            or e
            jr nz, .v
.kesz:      ld (ido_db), de
            xor a
            ret
; 80h: UPLOAD_RAW, cím, a hossza (legfeljebb 8 KB) és az adat; a végén 0
.d:         ld bc, 6
            call olvas
            ret nz
            ld hl, 8000h
            ld a, (hl)
            or a
            ret z
            out (0F8h), a
            inc hl
            ld bc, 5 * 256 + 0F9h
            otir
            ld bc, (8004h)
            push bc
            call olvas
            pop de
            ret nz
            ld hl, 8000h
            ld c, 0F9h
            ld b, e
            ld a, e
            or a
            jr z, .o
            inc d
.o:         otir
            dec d
            jr nz, .o
            jr .d
bont:       ds 128
fent:       ds 8                    ; melyik pálya rajza van már a kártyán
exos_it:    ds 3
ido_db:     dw 0

; ---- 2dfx ------------------------------------------------------------------------------------------------------
; A = parancs, E = paraméter
par1:       out (0F8h), a
            ld a, e
            out (0F9h), a
            ret
; ébresztés -> Z: itt van
kartya_be:  ld e, 1
            ld a, 50h
            call par1
            ld b, 60
.v:         in a, (0F8h)
            bit 6, a
            jr z, .van
            halt
            djnz .v
            or 1
            ret
.van:       ld a, 8Fh               ; SYS_RESET
            out (0F8h), a
            halt
            ld b, 60
.r:         in a, (0F8h)
            bit 0, a
            jr nz, .kesz
            halt
            djnz .r
            or 1
            ret
.kesz:      ld a, 48h               ; a 8-as szín átlátszó
            out (0F8h), a
            IFDEF TESZT
            ld e, 1                 ; villogó felkiáltójel, ha a rajzolás nem fér bele egy képkockába
            ELSE
            ld e, 0
            ENDIF
            ld a, 52h
            call par1
            xor a
            ret

; a sprite-ok állandó adatai: jelzők, szélesség, magasság
spr_be:     call spr_ki                 ; az előző pályáéi eltűnnek
            ld hl, sp_allando
            ld b, 1
            ld d, S_TAJ
            call .csop
            ld b, N_FELHO
            ld d, S_FELHO
            call .csop
            push hl
            ld b, 16
            ld d, S_HATUL
            call .csop
            pop hl
            push hl
            ld b, 16
            ld d, S_MELY
            call .csop
            pop hl
            ld b, 16
            ld d, S_ELOL
            call .csop
            ld b, 1
            ld d, S_BOSS
            call .csop
            ld b, 1
            ld d, S_VIZ
.csop:      push hl
            push bc
            ld a, d
            inc d
            out (0F8h), a
            ld bc, 9 * 256 + 0F9h
            otir
            pop bc
            pop hl
            djnz .csop
            ld bc, 9
            add hl, bc
            ret
; mind a 64 eltűnik
spr_ki:     xor a
.k:         out (0F8h), a
            ld b, a
            xor a
            out (0F9h), a
            ld a, b
            inc a
            cp 64
            jr nz, .k
            ret
; L = sprite, D, E = szélesség, magasság
spr_meret:  ld a, l
            out (0F8h), a
            xor a
            ld b, 5
.n:         out (0F9h), a
            djnz .n
            ld a, 26h
            out (0F9h), a
            ld a, 80h
            out (0F9h), a
            ld a, d
            out (0F9h), a
            ld a, e
            out (0F9h), a
            ret
sp_allando: db 0, 0, 0, 0, 0, 0, 80h, 192, 240
            db 0, 0, 0, 0, 0, 24h, 80h, 80, 56
            db 0, 0, 0, 0, 0, 20h, 80h, 24, 21
            db 0, 0, 0, 0, 0, 26h, 80h, 128, 96
            db 0, 0, 0, 0, 0, 70h, 80h, 192, 240

; ---- kép: a NICK sorparaméter-táblája -----------------------------------------------------------------------
kep_be:     ld a, 0FCh
            out (0B2h), a
            ld hl, lpt
            ld de, 8000h + LPT
            ld bc, lpt_v - lpt
            ldir
            ld hl, 8000h + FEHER_SOR
            ld b, 64
.f:         ld (hl), 0FCh           ; egy fehér képsor a villanáshoz (szinek: palyak.nick)
            inc hl
            djnz .f
            xor a
            out (80h), a            ; FIXBIAS: a 8-15. szín a nyolc sötét
            out (81h), a            ; fekete keret
            ld a, (LPT >> 4) & 0FFh
            out (82h), a
            ld a, LPT >> 12 | 0C0h
            out (83h), a
            ret
; a játék megszakítása (letiltva hívandó)
jatek_it:   ld a, 0C3h
            ld (38h), a
            ld hl, irq
            ld (39h), hl
            im 1
            ld a, 30h               ; csak a képmegszakítás
            out (0B4h), a
            xor a                   ; (az EXOS a sajátjára írhatta)
            out (80h), a
            out (81h), a
            ret
; vissza az EXOS-é, hogy tölteni lehessen
exos_vissza:
            di
            call bem_allj
            call hg_init
            ld hl, exos_it
            ld de, 38h
            ld bc, 3
            ldir
            ld a, 0FFh
            out (0B3h), a
            ld a, 30h
            out (0B4h), a
            ei
            ret
; A = 0: a NICK képe látszik, 1: fekete, és a kártya háttere is kikapcsol (kétszínű mód fekete palettával; zárt margóknál a kártya képe is eltűnne)
kep_sotet:  ld b, a
            ld a, 0FCh
            out (0B2h), a
            ld hl, 4952h            ; az 1. szín és a mód
            djnz .k
            ld hl, 12h
.k:         ld a, l
            ld (LP_CIM - 3), a
            ld a, h
            ld (LP_CIM + 5), a
            inc b                   ; (világosnál -1 volt)
            ret z
            jp hat_ki
            MACRO LPB sorok, mod, bal, jobb, cim
            db 256 - sorok, mod, bal, jobb
            dw cim, 0
            db 0, 49h, 92h, 0DBh, 24h, 6Dh, 0B6h, 0FFh
            ENDM
lpt:        LPB 24, 12h, 63, 0, 0
            LPB 240, 52h, 15, 47, 0                 ; PIXEL, 16 szín, soronként 64 bájt
            LPB 1, 92h, 63, 0, 0                    ; a megszakítás ennek a végén jön: a képváltásig 25 sor, ennyi alatt
            LPB 22, 12h, 63, 0, 0                   ;  kiér az egész sprite-lista (különben a vége egy képpel később látszana)
            LPB 3, 10h, 63, 0, 0
            LPB 2, 10h, 6, 63, 0
            LPB 1, 10h, 63, 32, 0
            LPB 19, 13h, 63, 0, 0                   ; és elölről
lpt_v:
LP_CIM      equ 8000h + LPT + 16 + 4
FEHER_SOR   equ LPT + 80h
            assert lpt_v - lpt <= 80h

; a kép alján: a kész sprite-adatok a kártyának
irq:        push af
            push bc
            push hl
            ld a, 30h
            out (0B4h), a
            jr irq_kep
; ugyanez a bemondás alatt: közben a minták megszakíthatják
irq_besz:   push af
            push bc
            push hl
            ld a, 31h
            out (0B4h), a
            ei
irq_kep:
            ld a, (kesz)
            or a
            jr z, .vege
            ld hl, lista
            ld a, (lista_db)
.s:         or a
            jr z, .k
            dec a
            ld b, (hl)
            inc hl
            ld c, 0F8h
            out (c), b
            inc c
            ld b, 6
            otir
            jr .s
.k:         ld (kesz), a
.vege:      push de
            ld a, (szun)            ; szünetben néma, és nem lép tovább
            or a
            jr nz, .all
            call hg_tick
            di
            ld a, (bem_k)
            or a
            call nz, bem_fogy
            call bem_indit
.all:       pop de
            pop hl
            pop bc
            pop af
            ei
            ret

; ---- játék -------------------------------------------------------------------------------------------------------
; a pálya vége: a következő; vagy GAME OVER után elölről
csapas:     ld sp, verem
            ld a, (allapot)
            cp 3
            jr nz, .elol
            call nyilas
            ld hl, fegyver
            ld de, atvitt
            ld bc, 3
            ldir
            ld hl, palya
            inc (hl)
            ld a, (hl)
            jp tolt_indul             ; az utolsó után a befejezés: NIGHT6.DAT
.elol:      di                      ; GAME OVER: fehér villanás, mennydörgés, sötét, aztán a ranglista
            call bem_allj
            ei
            call hg_csend
            ld a, EFF_DORGES
            call hg_effekt
            ld a, HANGERO
            ld (cel_hang), a
            call spr_el
            call spr_ki
            ld a, 1
            call kep_sotet
            ld hl, csapas_t
.vi:        ld a, (hl)
            inc hl
            ld b, (hl)
            inc hl
            ld (LP_CIM + 4), a
            ld (LP_CIM + 5), a
            out (81h), a
.vv:        halt
            djnz .vv
            ld a, (hl)
            inc a
            cp 2
            jr nz, .vi
            xor a
            ld (cel_hang), a        ; elhal
            ld b, 16
.vh:        halt
            djnz .vh
.rang:      ld a, (palya)
            ld (volt_palya), a
            ld a, 1
; a menü; A = 0: címkép, 1: ranglista a játék után
menube:     di
            ld sp, verem
            ld (valasz), a
            ld a, MENU
            ld (palya), a
            call spr_ki
            ld a, 1
            call kep_sotet
; a (palya) fájlja, és indul
tolt_indul: call exos_vissza
            ld a, (palya)
            cp PALYAK
            ld a, 148 + KP_Y            ; a pálya neve alatt
            jr c, .l
            ld a, 110 + KP_Y            ; a befejezés és a menü előtt középen
.l:         call lo_ki
.t:         call tolt_palya
            jr z, .jo
            ld a, 49h               ; hiba: piros keret, és újra próbálja
            out (81h), a
            ld b, 100
.v:         halt
            djnz .v
            jr .t
.jo:        di
            call jatek_it
            call spr_ki             ; a név és a LOADING... eltűnik
            xor a
            ld (kesz), a
            ei
            halt                    ; (a kártya egy képpel később mutatja)
            halt
            di
            ld a, (palya)
            cp PALYAK
            jp nc, ovl_kezd         ; a befejezés és a menü
uj_jatek:   di
            ld sp, verem
            ld hl, valt_m
            ld de, valt
            ld bc, valt_v - valt
            ldir
            ld hl, sajat
            ld de, sajat + 1
            ld bc, sajat_v - sajat - 1
            ld (hl), 0
            ldir
            ld a, (atvitt + 2)      ; az előző pályáról: a fegyver, a hajók, a pontok
            or a
            jr z, .ujra
            ld hl, atvitt
            ld de, fegyver
            ld bc, 3
            ldir
            jr .vitt
.ujra:      ld hl, pont
            ld b, 7
.p:         ld (hl), '0'
            inc hl
            djnz .p
.vitt:      call neh_be
            ld a, 2
            ld (r_spr), a
            call er_elol
            ld hl, ovl_hp           ; a főellenség ereje a fokozat szerint
            ld de, fo_hp
            ld b, 3
.hp:        push bc
            push de
            ld c, (hl)
            inc hl
            push hl
            ld a, (n_ero)
            call skala
            pop hl
            pop de
            ld (de), a
            inc de
            pop bc
            djnz .hp
            ld hl, (ovl_hull)
            ld (hull_p), hl
            ld hl, (ovl_felho)
            ld (felho_p), hl
            ld hl, (ovl_valt)
            ld (valt_p), hl
            ld hl, KEZDO_SOR * 8 & 0FFFFh           ; a táj címe: * 96
            ld (taj_y), hl
            ld a, 0FCh
            ld (hud_lap), a
            ld hl, (ovl_zene)
            call hg_zene
            xor a
            call kep_sotet
            ld hl, 0
            ld (LP_CIM), hl
            call spr_be
            call hat_kezd
            call ovl_kezd
            call felho_be           ; ami már az induló képen is látszik
            ei

kor:        ld hl, 0
.v:         inc hl
            ld a, (kesz)
            or a
            jr nz, .v
            ld (szabad), hl
            call gorget
            call bemenet
            ld (nyers), a
            ld a, (demo)
            rlca
            call c, ovl_demo
            call teszt_kor
            ld a, (allapot)
            or a
            jr z, .j
            xor a
            ld (gombok), a
.j:         call hajo
            call felhoben
            call arc
            call lovesek
            call ovl_kris
            call roncs
            call ellenseg
            call golyok
            call ovl_fonok
            call targy
            call villam
            call vege
            ld a, (demo)
            rlca
            call c, ovl_demoir
            call kep_lista
            ld a, 1
            ld (kesz), a
            call kijelzo_frissit
            call ovl_hud
            ld a, (uj_gomb)
            bit 3, a
            call nz, szunet
            jp kor
; vissza a géphez
kilep:      di
            call bem_allj
            call hg_init                ; csend
; a RESET gomb is ide jön (RST_ADDR): vissza a BASIC-be. A nullás lapon kell lennie
reset:      di
            ld sp, 100h
            ld a, 8Fh                   ; a kártya képe eltűnik
            out (0F8h), a
            ld hl, exos_it              ; a 38h újra az EXOS-é
            ld de, 38h
            ld bc, 3
            ldir
            ld a, 0FFh
            out (0B2h), a
            ld c, 40h
            rst 30h
            db 0
            ld a, 1
            out (0B3h), a
            ld a, 6
            jp 0C00Dh
            assert $ <= 4000h

; képkockánként 1 képpont, 8-onként új sor lép be
gorget:     ld a, (fo)
            cp 2
            ret nc
            ld a, (ures)
            cp 40
            ret nc
            ld hl, (taj_y)
            dec hl
            ld (taj_y), hl
            ld hl, (sor)
            dec hl
            dec hl
            ld a, h
            or l
            ld hl, finom
            ld a, (hl)
            inc a
            and 7
            ld (hl), a
            jr nz, .n
            ld hl, (sor)
            dec hl
            ld (sor), hl
            ld hl, (megtett)
            inc hl
            ld (megtett), hl
            ld a, 1
            ld (uj_sor), a
            ld de, SOROK - TAJ_VEGE ; e fölött már nincs táj
            ld hl, (sor)
            or a
            sbc hl, de
            jr nc, .tv
            ld hl, ures
            inc (hl)
.tv:        call valt_be
.n:         ld ix, felho_t          ; a felhők a tájjal együtt
            ld b, N_FELHO
            ld de, 4
.fk:        ld l, (ix + 1)
            ld h, (ix + 2)
            ld a, h
            or l
            jr z, .fn
            inc hl
            ld (ix + 1), l
            ld (ix + 2), h
            ld a, h
            dec a
            jr nz, .fn
            ld a, l
            cp 297 - 256
            jr c, .fn
            ld (ix + 1), 0
            ld (ix + 2), 0
.fn:        add ix, de
            djnz .fk
            jr felho_be
; jön-e felhő ezzel a sorral: hely = a teteje a képen + 56, a táblában + 1 (0: szabad)
felho_be:   ld hl, (felho_p)
            ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            ld bc, (sor)
            ex de, hl
            or a
            sbc hl, bc
            ret c
            add hl, hl
            add hl, hl
            add hl, hl
            inc hl
            ld (.hely + 1), hl
            ld a, (de)              ; oszlop
            inc de
            ld (felho_p), de
            ld c, a
            ld hl, felho_t + 1
            ld b, N_FELHO
.k:         ld a, (hl)
            inc hl
            or (hl)
            dec hl
            jr z, .van
            ld de, 4
            add hl, de
            djnz .k
            ret
.van:       ld de, (.hely + 1)
            ld (hl), e
            inc hl
            ld (hl), d
            dec hl
            dec hl
            ld (hl), c
            jr felho_be             ; (ugyanabban a sorban több is lehet)
.hely:      ld hl, 0                ; (csak tároló)
valt_be:    ld hl, (valt_p)
            ld e, (hl)
            inc hl
            ld d, (hl)
            inc hl
            ld bc, (sor)
            ex de, hl
            or a
            sbc hl, bc
            ret nz
            ld a, (de)
            inc de
            ld (valt_p), de
            jp hat_be

; B = X, C = Y (sprite-koordináta) -> Z: a közepe felhőben van
felho_e:    ld a, c
            sub 11
            jr c, .nem
            push bc
            add a, 57               ; DE = sor + 57: ahogy a felho_t is számol
            ld e, a
            sbc a, a
            and 1
            ld d, a
            ld a, b
            sub 12
            rrca
            rrca
            rrca
            and 1Fh
            ld c, a
            ld hl, felho_t
            ld b, N_FELHO
.k:         push hl
            ld a, c
            sub (hl)
            cp 10
            jr nc, .n
            ld (.o + 1), a
            inc hl
            ld a, (hl)
            inc hl
            ld h, (hl)
            ld l, a
            or h
            jr z, .n                ; üres hely
            push de
            ex de, hl
            or a
            sbc hl, de
            pop de
            jr c, .n
            ld a, h
            or a
            jr nz, .n
            ld a, l
            cp 56
            jr nc, .n
            rrca
            rrca
            and 3Eh
            ld hl, felho_m
            res 0, a
            add a, l
            ld l, a
            jr nc, .h
            inc h
.h:         push de
            ld d, (hl)
            inc hl
            ld e, (hl)
.o:         ld a, 0
            inc a
.r:         sla e
            rl d
            dec a
            jr nz, .r
            pop de
            jr nc, .n
            pop hl
            pop bc
            xor a
            ret
.n:         pop hl
            ld a, 4
            add a, l
            ld l, a
            jr nc, .l
            inc h
.l:         djnz .k
            pop bc
.nem:       or 1
            ret

; ---- a képkocka sprite-jai: parancs, jelzők, X, Y, cím (3) ------------------------------------------------------
kep_lista:  xor a
            ld (lista_db), a
            ld iy, lista
            ld a, (r_font)          ; éjszaka vagy nappal
            cp F_FENY
            ld a, 0
            jr nz, .ej
            ld a, 10h
.ej:        ld (vilagos), a
            ld hl, (taj_y)          ; * 96
            ld d, h
            ld e, l
            xor a
            add hl, hl
            rla
            add hl, de
            adc a, 0                ; * 3
            ld b, 5
.sz:        add hl, hl
            rla
            djnz .sz
            ld b, a
            ld a, (vilagos)
            add a, b
            ld (iy), S_TAJ
            ld (iy + 1), 80h
            push af
            ld a, (ures)
            cp 32
            jr c, .tj
            ld (iy + 1), 0
.tj:        pop af
            ld (iy + 2), KP_X
            ld (iy + 3), KP_Y
            ld (iy + 4), l
            ld (iy + 5), h
            ld (iy + 6), a
            call kov
            call ovl_viz
            call ovl_foe
            ld ix, felho_t
            ld bc, N_FELHO * 256 + S_FELHO
.f:         push bc
            ld l, (ix + 1)
            ld h, (ix + 2)
            ld a, h
            or l
            jr nz, .fv
            ld a, (ix + 3)          ; most tűnt el?
            or a
            jr z, .fk
            ld (ix + 3), 0
            ld (iy), c
            ld (iy + 1), 0
            call kov
            jr .fk
.fv:        ld (ix + 3), 1
            dec hl                  ; felülről belógó: a kép fölött a keret takarja (Y >= 0 kell: KP_Y)
            ld de, KP_Y - 56
            add hl, de
            ld de, 2400h            ; a rajza
            bit 7, h
            jr z, .p
            ld a, l                 ; a felső -HL sora kimarad
            neg
            ld hl, 0
            push hl
            ld l, a
            ld d, h
            ld e, l
            add hl, hl
            add hl, hl
            add hl, de              ; * 40
            add hl, hl
            add hl, hl
            add hl, hl
            ex de, hl
            pop hl
            jr .pc
.p:         ld de, 0
.pc:        ld (iy), c
            ld (iy + 3), l
            ld a, h
            rlca
            rlca
            rlca
            and 8
            or 80h
            ld b, a
            push de
            ld a, (ix)              ; X = oszlop * 16
            ld l, a
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            add hl, hl
            ld de, KP_X
            add hl, de
            pop de
            ld (iy + 2), l
            ld a, h
            add a, a
            add a, a
            add a, a
            add a, a
            or b
            ld (iy + 1), a
            ld (iy + 4), e
            ld a, (vilagos)
            add a, d
            ld (iy + 5), a
            ld (iy + 6), 24h
            call kov
.fk:        pop bc
            inc c
            ld de, 4
            add ix, de
            dec b
            jp nz, .f
; a játék 16 sprite-ja: a s_elo szerint a felhő mögött vagy előtt
            ld b, 16
            ld c, 0
.s:         push bc
            ld b, 0
            ld hl, volt
            add hl, bc
            ld d, (hl)              ; D = ahol most látszik (0: sehol)
            push hl
            ld hl, s_be
            add hl, bc
            ld a, (hl)
            or a
            ld e, 0
            jr z, .hol
            ld hl, s_elo
            add hl, bc
            ld a, (hl)
            or a
            ld a, S_HATUL
            jr z, .mog
            ld a, (hl)
            cp 2
            ld a, S_MELY
            jr z, .mog
            ld a, S_ELOL
.mog:       add a, c
            ld e, a
.hol:       pop hl
            ld (hl), e
            ld a, d
            or a
            jr z, .uj
            cp e
            jr z, .uj
            ld (iy), d              ; a régi helyéről eltűnik
            ld (iy + 1), 0
            call kov
.uj:        ld a, e
            or a
            jr z, .sk
            ld (iy), a
            ld hl, s_x
            add hl, bc
            add hl, bc
            ld a, (hl)
            ld de, 32
            add hl, de
            ld d, (hl)              ; Y
            push af
            ld hl, s_faz
            add hl, bc
            ld e, (hl)
            sub 192                 ; a műszerfal elé lógna: a levágott változat
            jr nc, .lv
            xor a
.lv:        cp 13
            jr c, .lj
            ld a, 12
.lj:        ld b, a                 ; 4000h-nként egy
            rrca
            rrca
            and 0C0h
            add a, e
            ld (iy + 5), a
            ld a, b
            rrca
            rrca
            and 3
            add a, 20h
            ld b, a
            ld a, (r_spr)           ; a főellenségnél a második készlet
            or a
            ld a, b
            jr nz, .k1
            add a, 0Ch
.k1:        bit 7, e                ; az értékelés betűi
            jr z, .k2
            ld (iy + 5), e
            ld a, high (ER_TAR >> 8)
.k2:        ld (iy + 6), a
            ld (iy + 4), 0
            pop af
            ld l, a                 ; X: KP_X + (x - 24) * 2
            ld h, 0
            add hl, hl
            ld bc, KP_X - 48
            add hl, bc
            ld (iy + 2), l
            ld a, h
            add a, a
            add a, a
            add a, a
            add a, a
            or 80h
            ld b, a
            ld a, d
            add a, KP_Y - 21
            ld (iy + 3), a
            jr nc, .y8
            set 3, b
.y8:        ld (iy + 1), b
            call kov
.sk:        pop bc
            inc c
            dec b
            jp nz, .s
            ret
; a főellenség: a mag fázisa, az ágyúk és a villanás szerinti rajz, 3000h-nként (a képe alatt ugyanannyi üres sor van)
fo_kepe:    ld a, (fo)
            sub 3
            cp 3
            jr c, .van
            ld hl, fo_lat
            ld a, (hl)
            or a
            ret z
            ld (hl), 0
            ld (iy), S_BOSS
            ld (iy + 1), 0
            call kov
            ld (iy), S_BOSS2
            ld (iy + 1), 0
            jr kov
.van:       ld a, 1
            ld (fo_lat), a
            ld a, (vilagos)         ; 10h: világos
            ld c, a
            ld a, (fo_m)
            add a, a
            add a, a
            or c
            ld c, a
            ld hl, fo_hp
            ld a, (hl)
            or a
            jr z, .a0
            set 1, c
.a0:        inc hl
            ld a, (hl)
            or a
            jr z, .a1
            set 0, c
.a1:        ld a, c                 ; * 3000h
            add a, a
            add a, c
            ld c, a
            rrca
            rrca
            rrca
            rrca
            and 0Fh
            add a, 26h
            ld (iy + 6), a
            ld a, c
            rlca
            rlca
            rlca
            rlca
            and 0F0h
            ld d, a
            ld e, 0                 ; DE = a rajz címének alja
            ld a, (fo_y)
            sub 96 - KP_Y
            jr nc, .y
            neg                     ; fölül kilóg: ennyi sor kimarad
            ld h, a
            ld l, 0
            srl h
            rr l
            srl h
            rr l                    ; * 64
            add hl, de              ; (sosem visz át: a rajz 12 KB-os határon van, 4 KB-on belül marad)
            ex de, hl
            xor a
.y:         ld (iy + 3), a
            ld (iy + 4), e
            ld (iy + 5), d
            ld a, (fo_x)
            ld l, a
            ld h, 0
            add hl, hl
            ld de, KP_X
            add hl, de
            ld (iy + 2), l
            ld a, h
            add a, a
            add a, a
            add a, a
            add a, a
            or 80h
            ld (iy + 1), a
            ld (iy), S_BOSS
            call kov
            jp ovl_kep
kov:        push de
            ld de, 7
            add iy, de
            pop de
            ld hl, lista_db
            inc (hl)
            ret

; ---- irányítás -> A, (gombok): b0 jobbra, b1 balra, b2 fel, b3 ESC, b4 le, b5 tűz, b6 Arc --------------------------
bemenet:    ld d, 0
            ld hl, bill_t
.k:         ld a, (hl)
            cp 255
            jr z, .joy
            inc hl
            out (0B5h), a
            in a, (0B5h)
            cpl
            and (hl)
            inc hl
            jr z, .n
            ld a, d
            or (hl)
            ld d, a
.n:         inc hl
            jr .k
.joy:       ld bc, 5 * 256          ; külső botkormány: 0 tűz (1. bit: a második gomb), 1 fel, 2 le, 3 balra, 4 jobbra
            ld hl, joy_t
.j:         ld a, c
            out (0B5h), a
            in a, (0B6h)
            rrca
            jr c, .jn
            ld a, d
            or (hl)
            ld d, a
.jn:        inc hl
            inc c
            djnz .j
            xor a
            out (0B5h), a
            in a, (0B6h)
            bit 1, a
            jr nz, .m
            set 6, d
.m:         ld hl, gomb_v
            ld a, (hl)
            cpl
            and d
            ld (hl), d
            ld (uj_gomb), a
            ld a, d
            ld (gombok), a
            ret
; sor, bit, gomb: nyilak, WASD, SPACE, CTRL / ALT / ENTER, ESC
bill_t:     db 7, 04h, 1,  7, 20h, 2,  7, 08h, 4,  7, 02h, 10h
            db 1, 08h, 1,  1, 40h, 2,  2, 40h, 4,  1, 20h, 10h
            db 8, 40h, 20h,  1, 80h, 40h,  7, 0C0h, 40h,  3, 80h, 8,  255
joy_t:      db 20h, 4, 10h, 2, 1
gomb_v:     db 0
uj_gomb:    db 0

; ---- ami ebben a próbában nincs: egér -----------------------------------------------------------
; HL = záró zene, teljes hangerővel (a hajó a felhőben is lehetett)
zaro_zene:  ld a, HANGERO
            ld (cel_hang), a
            jp hg_zene
go_kezd:    ld a, 4
            call bem_kerj
            ld hl, hz_vege
            ret
eg_gyors:
            ret
eg_told:    ld d, 0
            ret
eg_px:      dw 0
eg_py:      dw 0
csalas:     db 0
F_EJ        equ 8
F_FENY      equ 12
F_TERKEP    equ 48
TERKEP      equ 0
            include "jatek.inc"
            include "adat.inc"
MENU        equ PALYAK + 1              ; a menü fájlja: NIGHT7.DAT
csapas_t:   db 0FFh, 4, 0, 3, 0FFh, 3, 0B6h, 2, 0, 9, 0B6h, 2, 0FFh, 2, 0, 70, 1
; a ranglista: név, pont, pálya (6: végigjátszva), fokozat; a fájlban is így
SC_DB       equ 8
SC_MERET    equ 17
sc_fej:     db "NIGHT LIGHTNING!"
sc:         db "KKS2003 ", "0500000", 5, 1
            db "BERY    ", "0350000", 5, 1
            db "DOBERDO ", "0250000", 4, 1
            db "FAF     ", "0180000", 3, 1
            db "ANYSTONE", "0120000", 3, 0
            db "GECO    ", "0080000", 2, 1
            db "PZSOLT  ", "0050000", 1, 1
            db "MIROLI  ", "0020000", 1, 0
            assert $ - sc == SC_DB * SC_MERET
utnev:      ds 8, " "               ; az utoljára beírt név
demo:       db 0                    ; a kihagyott ranglisták száma, 80h: megy a bemutató
eg_dx:      dw 0
            include "szunet.inc"

vilagos:    db 0
hud_lap:    db 0FCh                 ; ide rajzol a műszerfal
fo_lat:     db 0
palya:      db MENU
volt_palya: db 0                    ; a ranglistához: itt ért véget a játék
sc_volt:    db 0                    ; nem 0: a ranglista már be van olvasva
valasz:     db 0                    ; a menü: 0: címkép, 1: ranglista a játék után
atvitt:     ds 3                    ; fegyver, szint, hajók (0: új játék)
taj_y:      dw 0                    ; a kép teteje a tájban, képpont
felho_p:    dw 0
valt_p:     dw 0
sajat:                              ; új játéknál nullák
felho_t:    ds 4 * N_FELHO          ; oszlop, hely + 1 (2), látszott-e
volt:       ds 16
ov_ossz:    dw 0                    ; az értékeléshez: a pályán eddig ennyi gép jött,
ov_lott:    dw 0                    ; és ennyi robbant fel
sajat_v:
lista_db:   db 0
lista:      ds 7 * (5 + N_FELHO + 32 + 21)
valt_m:     ds valt_v - valt
prog_v:
            ds 100
verem:
            assert $ <= 4000h
            include "dave.inc"
            include "beszed.inc"
ER_KEP      equ 0C000h              ; a puffer szegmensének alja, a 3. lapon
er_kep      equ ER_KEP
            include "ertek.inc"
            include "nyil.inc"
            include "hatter.inc"
            include "teszt.inc"
kozos_v:

; ---- a pálya cserélhető része: a NIGHTn.DAT eleje ----------------------------------------------------------------
OVL         equ 5000h
            assert $ <= OVL
            ds OVL - $
ovl_zene:   dw hz_zene
ovl_hull:   dw hullamok
ovl_hp:     db FO_HP0, FO_HP1, FO_HP2
ovl_fonok:  jp fonok
ovl_arc:    jp fo_arc
ovl_kris:   jp kristalyok
ovl_mozg:   jp sajat_mozg
ovl_kezd:   jp kezdet
ovl_kep:    jp fo_mozgo             ; a főellenség mozgó részei
ovl_viz:    jp viz                  ; réteg a táj mögött
            IF RESZ == 4
ovl_foe:    jp ka_kepe              ; a főellenség
            ELSE
ovl_foe:    jp fo_kepe
            ENDIF
ovl_felho:  dw felhok
ovl_valt:   dw h_valt
ovl_demo:   jp demo_jatek           ; a bemutató, csak az 1. pályán
ovl_demoir: jp demo_ir
            IF RESZ < 6
ovl_hud:    jp hudfx                ; apró mozgások a műszerfalon
            ELSE
ovl_hud:    ret
            ds 2
            ENDIF
            include "palya.inc"
            IF RESZ != 4
fo_ossze:
.furok:     ret                     ; (itt a teljes rajzok készen vannak a kártyán)
            ENDIF
            IF RESZ < 6
            include "fonok.inc"
            include "hudfx.inc"
            ENDIF
            IF RESZ == 1
            include "palya1.inc"
            ELSEIF RESZ == 2
            include "palya2.inc"
            ELSEIF RESZ == 3
            include "palya3.inc"
            ELSEIF RESZ == 4
            include "palya4.inc"
            ELSEIF RESZ == 5
            include "palya5.inc"
            ELSEIF RESZ == 6
            include "palya6.inc"
            ELSEIF RESZ == 7
            include "menu.inc"
            ENDIF
            IF RESZ != 1
demo_jatek:
demo_ir:    ret
            ENDIF
ovl_v:
            assert $ <= 8000h
            ds 8000h - $
