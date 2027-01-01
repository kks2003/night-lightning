; ---- a menü (NIGHT7.DAT): címkép a nehézséggel, a kilépés kérdése, ranglista a név beírásával. A menete a ../proba/proba.asm,
;      tabla.asm, anim.asm szerint (build/menu_tvc.inc), a képei (cimlap.py) nagy sprite-ok. Alattuk a NICK képe végig egyetlen,
;      ismételt képsor: az égbolt színe (eg)
fonok:
fo_arc:
kristalyok:
sajat_mozg:
fo_mozgo:
viz:        ret
TETLEN      equ 400h                    ; 20 mp gombnyomás nélkül: a címképről a ranglistára
SC_Y        equ 66
kezdet:     di
            ld sp, verem
            call spr_ki
            ld hl, s_x
            ld de, s_x + 1
            ld bc, 63
            ld (hl), 0
            ldir
            ld hl, s_be
            ld b, 16
.b:         ld (hl), 0
            inc hl
            djnz .b
            ld a, HANGERO
            ld (hangero), a
            ld (cel_hang), a
            xor a
            ld (szun), a
            ld (kesz), a
            ld a, 0FCh
            ld (lat_lap), a
            ld a, (sc_volt)
            or a
            call z, pont_be             ; az első alkalommal a ranglista a fájljából
            xor a
            call kep_sotet
            ld a, 42h                   ; PIXEL, 16 szín, minden képsor ugyanaz
            ld (LP_CIM - 3), a
            call eg_ki
            ei
            ld a, (valasz)
            or a
            ld a, 1
            jp nz, tabla

; ---- a címkép
cim_uj:     ld hl, hz_intro
            call hg_zene
            call cim_be
            call bejon
            jr cim
cim_vissza: call cim_be                 ; a ranglistáról: a zene szól tovább
cim:        call cim_sprite
            call valt_kep
cim_megint: ld hl, 0
            ld (tetlen), hl
.k:         ld a, (ido)
            and 20h
            jr z, .v
            ld a, 1
.v:         ld hl, s_be + S_SZOV
            ld b, 4
.b:         ld (hl), a
            inc hl
            djnz .b
            call csill_ra
            call kocka
            ld hl, (tetlen)             ; egy idő után a ranglista
            inc hl
            ld (tetlen), hl
            ld a, h
            cp high TETLEN
            jr nc, cim_tabla
            call bemenet
            ld hl, uj_gomb
            bit 3, (hl)
            jp nz, kerdes
            call teszt_cim
            call lock_e
            jp nz, radio
            ld hl, uj_gomb
            ld a, (hl)
            bit 5, a
            jp nz, indit
            and 3
            jr z, .k
            ld hl, nehezseg
            rrca                        ; balra könnyebb, jobbra nehezebb
            ld a, (hl)
            jr c, .jobb
            dec a
            dec a
.jobb:      inc a
            cp 3                        ; (a 0 előtti a 255)
            jr nc, cim_megint
            ld (hl), a
            call fok_be
            ld a, EFF_FEGYVER
            call hg_effekt
            jr cim_megint
cim_tabla:  ld hl, demo                 ; minden negyedik alkalommal bemutató
            inc (hl)
            bit 2, (hl)
            jr nz, .demo
            call nyugi
            xor a
            jp tabla
.demo:      ld (hl), 80h
            jr indit.d
; indul a játék: a pálya neve, a zene elhal, aztán tölt
indit:      xor a
            ld (demo), a
.d:         call nyugi
            call vs_var
            halt
            call spr_ki
            ld hl, in_t
            ld d, 2
            call kiad
            ld a, EFF_FEGYVER
            call hg_effekt
            xor a
            ld (cel_hang), a
            ld b, 50
.v:         halt
            djnz .v
            di
            ld a, 1
            call kep_sotet
            xor a
            ld (LP_CIM), a
            ld (palya), a
            ld (atvitt + 2), a
            jp tolt_indul
in_t:       db 1, 90h, low (KP_X + 160), 86 + KP_Y, 0, 18h, SZUN_C, 80h, 96, 21
            db 2, 90h, low (KP_X + 112), 112 + KP_Y, 0, 1Ch, SZUN_C, 80h, 144, 21
; HL = D darab teljes sprite-leírás
kiad:       ld b, (hl)
            inc hl
            ld c, 0F8h
            out (c), b
            inc c
            ld b, 9
            otir
            dec d
            jr nz, kiad
            ret
; a villanás közben elhagyott kép rendbe
nyugi:      xor a
            ld (eg), a
            ld (cim_izzo), a
            ld (cim_izzo + 7), a
sprite_el:  ld hl, s_be
            ld b, 16
.k:         ld (hl), 0
            inc hl
            djnz .k
            ret
; a címkép rétegei
cim_be:     ld hl, cim_t
            ld a, CIM_DB
            ld bc, CIM_DB * 7
            ld e, 47
            call ret_mas
            ld hl, 0
            ld (vi_ido), hl
; a fokozat felirata; A = hányadik (3, 4: a kilépés kérdésének két válasza)
fok_be:     ld a, (nehezseg)
.a:         ld b, a
            add a, a
            add a, b
            add a, FOK_C
            ld (cim_fok + 5), a
            ret
; HL = a rétegek, A = darab, BC = bájt, E = a 16 sprite közül az első
ret_mas:    ld (rt_db), a
            ld a, e
            ld (spr_alap), a
            ld de, vs_h
            ldir
            ret
; a PRESS FIRE, a két láng és a csillag helye
cim_sprite: ld hl, s_x + 2 * S_SZOV
            ld de, s_y + 2 * S_SZOV
            ld bc, 4 * 256 + 104
.x:         ld (hl), c
            inc hl
            ld (hl), 0
            inc hl
            ld a, 226
            ld (de), a
            inc de
            inc de
            ld a, c
            add a, 24
            ld c, a
            djnz .x
            ld hl, s_faz + S_SZOV
            ld a, K_SZOV + 4
            ld b, 4
.f:         ld (hl), a
            inc hl
            inc a
            djnz .f
            ld hl, LANG_X1 + 12
            ld (s_x + 2 * S_LANG), hl
            ld hl, LANG_X2 + 12
            ld (s_x + 2 * S_LANG + 2), hl
            ld hl, LANG_Y + 11
            ld (s_y + 2 * S_LANG), hl
            ld (s_y + 2 * S_LANG + 2), hl
            ret
; a másik képre vált, egyetlen képváltás alatt; HL = a rétegek méretei
valt_kep:   ld hl, vs_meret
.hl:        push hl
            call csillag
            call vs_epit
            halt
            call spr_ki
            pop hl
            call ret_be.m
            ld hl, lista
            ld a, (lista_db)
.s:         ld b, (hl)
            inc hl
            ld c, 0F8h
            out (c), b
            inc c
            ld b, 6
            otir
            dec a
            jr nz, .s
            ret
; egy képkocka: a csillagok pislognak
kocka:      ld hl, ido
            inc (hl)
            call csillag
            call vs_var
; az égbolt és a keret színe
eg_ki:      ld a, (eg)
            ld l, a
            ld h, 0
            ld de, keret_t
            add hl, de
            ld a, (hl)
            out (81h), a
            ld a, (eg)                  ; az (eg). képsor címe
            rrca
            rrca
            ld l, a
            and 0C0h
            ld (LP_CIM), a
            ld a, l
            and 3
            ld (LP_CIM + 1), a
            ret
eg:         db 0
csillag:    ld a, (ido)
            rrca
            rrca
            rrca
            and 0Fh
            ld hl, CSILL_C
            ld de, 78h
            jr z, .k
.n:         add hl, de
            dec a
            jr nz, .n
.k:         ld (vs_h + 5), hl
            ld e, 3Ch
            add hl, de
            ld (vs_h + 12), hl
            ret

; ---- a címkép megjelenése: villámcsapás, aztán középről nyílik szét, közben a 8 soros csíkjai remegnek
BE_KOZ      equ 112
BE_LEP      equ 3
BE_DB       equ 27                      ; csík
bejon:      ld a, EFF_DORGES
            call hg_effekt
            call vs_epit                ; (itt még csak a csillagok látszanak)
            ld hl, be_villam
            ld b, be_villam_v - be_villam
.v:         push bc
            push hl
            halt
            ld a, (hl)
            ld (eg), a
            call eg_ki
            pop hl
            pop bc
            inc hl
            djnz .v
            ld de, 7 * 256 + 2          ; D = a remegés maszkja, E = a félmagasság
            ld a, 6
            ld (be_ut), a
.k:         push de
            call be_epit
            halt
            ld hl, be_puf
            ld d, 2 + 2 * BE_DB + 4
            call kiad
            pop de
            ld a, e
            cp BE_KOZ
            jr nc, .teljes
            add a, BE_LEP
            cp BE_KOZ
            jr c, .l
            ld a, BE_KOZ
.l:         ld e, a
            jr .k
.teljes:    ld hl, be_ut                ; már egészben látszik: a remegés elhal
            dec (hl)
            jr nz, .k
            ld (hl), 6
            srl d
            jr nz, .k
            ret
; a csíkok leírásai: D = a remegés maszkja, E = a félmagasság
be_epit:    ld a, d
            ld (.m + 1), a
            ld a, BE_KOZ
            sub e
            ld (be_f), a                ; a látszó rész teteje és alja
            ld a, BE_KOZ
            add a, e
            ld (be_a), a
            ld hl, ido
            inc (hl)
            call csillag
            ld hl, (vs_h + 5)
            ld (be_puf + 5), hl
            ld hl, (vs_h + 12)
            ld (be_puf + 15), hl
            ld hl, (be_rnd)
            ld a, r
            ld l, a
            ld (be_rnd), hl
            ld ix, be_puf + 20
            ld b, 0                     ; B = a csík teteje
.s:         ld a, (be_f)                ; H, L = ami látszik belőle
            cp b
            jr nc, .t
            ld a, b
.t:         ld h, a
            ld a, b
            add a, 8
            ld l, a
            ld a, (be_a)
            cp l
            jr nc, .b
            ld l, a
.b:         ld a, l
            sub h
            jr z, .ki
            jr c, .ki
            ld (ix + 9), a
            ld (ix + 19), a
            ld (ix + 1), 80h
            ld (ix + 11), 90h
            push hl
            ld hl, (be_rnd)
            inc l
            ld (be_rnd), hl
            ld a, (hl)
            pop hl
.m:         and 7
            add a, a
            add a, KP_X
            ld (ix + 2), a
            ld (ix + 12), a
            ld a, h
            add a, KP_Y
            ld (ix + 3), a
            ld (ix + 13), a
            xor a                       ; cím: sor * 64
            srl h
            rra
            srl h
            rra
            ld (ix + 4), a
            ld (ix + 14), a
            ld (ix + 5), h
            ld a, h
            add a, 3Ch
            ld (ix + 15), a
            jr .kov
.ki:        xor a
            ld (ix + 1), a
            ld (ix + 11), a
.kov:       ld de, 20
            add ix, de
            ld a, b
            add a, 8
            ld b, a
            cp BE_DB * 8
            jr nz, .s
            ld a, (be_a)                ; a nyílás két széle világít; IX = a négy fehér csík
            cp 212
            ld bc, 8090h
            jr c, .sz
            ld b, 0
            ld c, b
.sz:        ld (ix + 1), b
            ld (ix + 11), c
            ld (ix + 21), b
            ld (ix + 31), c
            add a, KP_Y
            ld (ix + 23), a
            ld (ix + 33), a
            ld a, (be_f)
            add a, KP_Y - 2
            ld (ix + 3), a
            ld (ix + 13), a
            ret
be_f:       db 0
be_a:       db 0
be_villam:  db 15, 15, 0, 0, 0, 15, 0, 11, 0, 0, 0, 0
be_villam_v:
be_ut:      db 6
be_rnd:     dw OVL + 300h
be_puf:     db 1, 80h, KP_X, KP_Y, 0, 0, high (CSILL_C), 80h, 128, 240
            db 2, 90h, low (KP_X + 256), KP_Y, 0, 0, high (CSILL_C), 80h, 128, 240
BE_I        = 0
            DUP BE_DB
            db 3 + BE_I, 0, 0, 0, 0, 0, 0, 80h, 128, 8
            db 4 + BE_I, 0, 0, 0, 0, 0, 0, 80h, 128, 8
BE_I        = BE_I + 2
            EDUP
            db 57, 0, KP_X, 0, 0, FEHER_C, 0, 80h, 128, 2
            db 58, 0, low (KP_X + 256), 0, 0, FEHER_C, 0, 80h, 128, 2
            db 59, 0, KP_X, 0, 0, FEHER_C, 0, 80h, 128, 2
            db 60, 0, low (KP_X + 256), 0, 0, FEHER_C, 0, 80h, 128, 2

; ---- a címképről ESC-re: QUIT GAME? NO vagy YES
kerdes:     call nyugi
            ld a, 88h
            ld (cim_kerd + 1), a
            xor a
.v:         ld (szu_val), a
            add a, 3
            call fok_be.a
.k:         call kocka
            call bemenet
            ld a, (uj_gomb)
            bit 3, a
            jr nz, .nem
            bit 5, a
            jr nz, .dont
            and 17h
            jr z, .k
            ld a, EFF_FEGYVER
            call hg_effekt
            ld a, (szu_val)
            xor 1
            jr .v
.dont:      ld a, (szu_val)
            or a
            jp nz, kilep
.nem:       xor a
            ld (cim_kerd + 1), a
            call fok_be
            jp cim_megint

; ---- a ranglista; A = 1: játék után, ha a pont elég, be lehet írni a nevet; 0: a címképről
tabla:      ld (jatek_v), a
            push af
            ld a, 255
            ld (uj), a
            pop af
            or a
            call nz, helyez
            ld hl, szin_fej
            call szinez
            ld hl, sz_oszlop
            xor a
            call szoveg
            call sc_sorok
            ld hl, tab_t
            ld a, TAB_DB
            ld bc, TAB_DB * 7
            ld e, 3
            call ret_mas
            ld b, 1
            call fej_be
            ld hl, 0
            ld (tetlen), hl
            ld a, (jatek_v)
            or a
            jr z, .v                    ; a címképről: szól tovább a címzene
            ld hl, hz_tabla
            call hg_zene
            ld hl, sz_fire
            call uzenet
            ld a, 88h
            ld (tab_uz + 1), a
            add a, 10h
            ld (tab_uz + 8), a
            call billentyuk             ; ami most le van nyomva, az nem számít
            call bot_be
            ld a, (uj)
            inc a
            jr z, .v
            xor a                       ; minden sor a helyén
.h:         push af
            ld c, 0
            call an_sor
            pop af
            inc a
            cp SC_DB
            jr nz, .h
            ld hl, sz_nev
            call uzenet
            call valt_kep
            call beiras
            call bemenet                ; a most lenyomott gomb még nem lapoz
            ld hl, sz_fire
            call uzenet
            jr .k
.v:         call valt_kep
            call an_sorok
.k:         call an_kocka
            call bemenet
            ld a, (uj_gomb)
            and 28h                     ; tűz vagy ESC
            jr nz, .ki
            ld a, (jatek_v)             ; játék után gombra vár
            or a
            jr nz, .k
            ld hl, (tetlen)
            inc hl
            ld (tetlen), hl
            ld a, h
            cp 3                        ; a címképről: 15 mp után magától vissza, de a repülők még kiérnek
            jr c, .k
            ld hl, (an_fut)
            ld de, an_vart
            or a
            sbc hl, de
            jr nz, .k
.ki:        call nyugi
            call an_elol
            ld a, (jatek_v)
            or a
            jp z, cim_vissza
            call hg_csend
            jp cim_uj
jatek_v:    db 0
; a mozgás változói a kezdőértékükre: a menü bent marad, a ranglista többször is jöhet
an_elol:    ld hl, an_vart
            ld (an_fut), hl
            ld a, 1
            ld (an_var), a
            ret
sc_sorok:   xor a
.s:         push af
            call sor_ki
            pop af
            inc a
            cp SC_DB
            jr nz, .s
            ret
; B = 0: a fejléc villámfényben; B marad
fej_be:     ld hl, FEJ_C
            ld a, b
            or a
            jr nz, .s
            ld hl, FEJ_C + 16h
.s:         ld (vs_h + 14 + 5), hl
            ld de, 0Bh
            add hl, de
            ld (vs_h + 21 + 5), hl
            ret
uzenet:     push hl
            ld hl, szin_lila
            call szinez
            pop hl
            ld a, SC_DB + 1
; HL = szöveg (32 betű), A = hányadik sor, (szin) = négy színsáv: kirajzolja, és a kártyára teszi
szoveg:     push af
            ld de, sor_puf
.k:         ld a, (hl)
            or a
            jr z, .v
            inc hl
            push hl
            push de
            call betu
            pop de
            ld hl, 4
            add hl, de
            ex de, hl
            pop hl
            jr .k
.v:         pop af
            push af
            ld hl, sor_puf + 64
            ld e, 4
            call fel_ki
            pop af
; A = hányadik sor: a bal fele
bal_ki:     ld hl, sor_puf
            ld e, 0
; HL = honnan, E = a cím eltolása: 11 x 64 bájt
fel_ki:     push hl
            ld l, a                     ; a cím / 256 = SOR_C + A * 8 + E
            ld h, 0
            add hl, hl
            add hl, hl
            add hl, hl
            ld d, 0
            add hl, de
            ld de, SOR_C
            add hl, de
            ex de, hl
            pop hl
            ld b, 11
            xor a
.s:         push bc
            ld c, a
            di                          ; a képkocka végén a lista is ide ír
            ld a, 80h
            out (0F8h), a
            ld a, c
            out (0F9h), a
            ld a, e
            out (0F9h), a
            ld a, d
            out (0F9h), a
            ld a, 64
            out (0F9h), a
            xor a
            out (0F9h), a
            ld a, c
            ld bc, 64 * 256 + 0F9h
            otir
            ei
            ld bc, 64
            add hl, bc
            add a, c
            jr nc, .n
            inc e
.n:         pop bc
            djnz .s
            ret
; a név a sorába, a kurzor villog
nev_ki:     call nev_hl
            push hl
            ld hl, szin_uj
            call szinez
            pop hl
            ld de, sor_puf + 16
            ld bc, 8 * 256
.k:         push bc
            push de
            push hl
            ld a, (kurz)
            cp c
            ld a, (hl)
            jr nz, .n
            ld b, a
            ld a, (ido)
            and 10h
            ld a, b
            jr z, .n
            ld a, '_'
.n:         call betu
            pop hl
            pop de
            pop bc
            inc hl
            inc c
            ld a, e
            add a, 4
            ld e, a
            jr nc, .e
            inc d
.e:         djnz .k
            ld a, (uj)
            inc a
            jr bal_ki

; a sorok felváltva balról és jobbról csúsznak be; tűzre mind a helyére kerül
AN_LEP      equ 5                       ; ennyi képkockánként indul a következő sor
AN_UT       equ 7                       ; és ennyi alatt ér be
AN_VEG      equ 7 * AN_LEP + AN_UT
an_sorok:   xor a
.f:         push af
            call kocka
            call bemenet
            ld a, (uj_gomb)
            and 28h
            jr nz, .mind
            pop af
            push af
            ld c, a                     ; C = az idő, B = a sor
            ld b, 0
.s:         ld a, c
            cp AN_UT
            jr nc, .n
            push bc
            ld e, a
            ld d, 0
            ld hl, an_x_t
            add hl, de
            cp AN_UT - 1
            ld c, (hl)
            push af
            ld a, b
            call an_sor
            pop af
            ld a, EFF_TALAL
            call z, hg_effekt
            pop bc
.n:         inc b
            ld a, c
            sub AN_LEP
            ld c, a
            jr c, .ny
            ld a, b
            cp SC_DB
            jr nz, .s
.ny:        pop af
            inc a
            cp AN_VEG
            jr nz, .f
            ret
.mind:      pop af
            xor a
.m:         push af
            ld c, 0
            call an_sor
            pop af
            inc a
            cp SC_DB
            jr nz, .m
            ret
an_x_t:     db 96, 64, 40, 22, 10, 3, 0
; A = a sor, C = még ennyiszer két képpontra van a helyétől: a két fele a rétegek közt
an_sor:     ld b, 0                     ; BC = az eltolás fél képpontban
            sla c
            rl b
            sla c
            rl b
            rrca                        ; a párosak balról
            push af
            rlca
            add a, a                    ; * 14
            ld e, a
            add a, a
            add a, a
            add a, a
            sub e
            ld e, a
            ld d, 0
            ld iy, tab_sor
            add iy, de
            pop af
            ld hl, KP_X
            jr c, .jobb
            or a
            sbc hl, bc
            jr .b
.jobb:      add hl, bc
.b:         call .fel
            ld de, 256
            add hl, de
            ld e, 7
            ld d, 0
            add iy, de
; HL = X: kívül van-e
.fel:       ld (iy + 1), 0
            bit 7, h
            ret nz
            push hl
            ld de, -(KP_X + 512)
            add hl, de
            pop hl
            ret c
            ld (iy + 2), l
            ld a, h
            rlca
            rlca
            rlca
            rlca
            or 80h
            ld (iy + 1), a
            ret

; ---- a botkormány és a nyilak -> A: b0 jobbra, b1 balra, b2 fel, b4 le, b5 tűz
bot_be:     ld a, 7
            out (0B5h), a
            in a, (0B5h)
            cpl
            ld e, a
            ld d, 0
            ld hl, bot_t
            ld b, 4
.k:         ld a, (hl)
            inc hl
            and e
            jr z, .n
            ld a, d
            or (hl)
            ld d, a
.n:         inc hl
            djnz .k
            call bemenet.joy
            ret
bot_t:      db 04h, 1,  20h, 2,  08h, 4,  02h, 10h
; -> A = az újonnan lenyomott billentyű jele, 0 ha nincs
billentyuk: ld hl, bill_v
            ld ix, bill_j
            ld bc, 10 * 256             ; C = a jel
            xor a
.s:         push bc
            push af
            out (0B5h), a
            in a, (0B5h)
            cpl
            ld e, (hl)
            ld (hl), a
            inc hl
            ld d, a                     ; most igen, az előbb nem
            ld a, e
            cpl
            and d
            ld b, 8
.b:         rrca
            jr nc, .n
            ld c, (ix)
.n:         inc ix
            djnz .b
            ld a, c
            ld (.c + 1), a
            pop af
            pop bc
.c:         ld c, 0
            inc a
            djnz .s
            ld a, c
            ret
bill_j:     db "N", 0, "BCVXZ", 0
            db "H", 0, "GDFSA", 0
            db "UQYRTEW", 0
            db "7164532", 0
            ds 8
            db "8", 0, "9-0", 0, 8, 0
            db "J", 0, "K", 0, "L:", 0, 0
            db 0, 0, 0, 0, 0, 0, 13, 0
            db "M", 8, ",", 0, ".", 0, 13, 0   ; (a SPACE a tűzgomb: kész a név)
            db "I", 0, "O", 0, "P", 0, 0, 0
            assert $ - bill_j == 80
bill_v:     ds 10

; ---- a ranglista fájlja; ha nem lehet írni, a memóriában akkor is megmarad
SC_H        equ 16 + SC_DB * SC_MERET
hnev:       db 11, "NIGHTEP.SCR"
hnev2:      db 16, "FILE:NIGHTEP.SCR"
pont_be:    ld a, 1
            ld (sc_volt), a
            call exos_vissza
            ld de, hnev
            ld hl, hnev2
            call nyit
            jr nz, .v
            ld de, lista
            ld bc, SC_H
            call olvas.ide
            jr nz, .v
            ld hl, lista
            ld de, sc_fej
            ld b, 16
.f:         ld a, (de)
            cp (hl)
            jr nz, .v
            inc hl
            inc de
            djnz .f
            ld bc, SC_H - 16
            ldir
.v:         call zar
            di
            jp jatek_it
ment:       call exos_vissza
            ld de, hnev
            call .letre
            jr z, .ir
            ld de, hnev2
            call .letre
            jr nz, .v
.ir:        ld a, 1
            ld de, sc_fej
            ld bc, SC_H
            rst 30h
            db 8
.v:         call zar
            di
            call jatek_it
            ld hl, hz_tabla
            call hg_zene
            ei
            ret
.letre:     push de
            call zar
            pop de
            ld a, 1
            rst 30h
            db 2
            or a
            ret

vs_meret:   db 1, 128, 240, 2, 128, 240, 19, 128, 44, 20, 128, 44
BE_I        = 21
            DUP 2 * (SC_DB + 2)
            db BE_I, 128, 11
BE_I        = BE_I + 1
            EDUP
            db 41, 128, 240, 42, 128, 240, 43, 64, 48, 44, 64, 48, 45, 96, 11, 46, 144, 21, 0
; a két kép rétegei
            MACRO RETEG n, jel, px, sor, lap
            db n, jel | (KP_X + 2 * px) >> 8 << 4 | (KP_Y + sor) >> 8 << 3, low (KP_X + 2 * px), low (KP_Y + sor), 0
            dw lap
            ENDM
CIM_DB      equ 8
cim_t:      RETEG 1, 80h, 0, 0, CSILL_C
            RETEG 2, 80h, 128, 0, CSILL_C + 3Ch
            RETEG 41, 80h, 0, 0, 0
            RETEG 42, 80h, 128, 0, 3Ch
            RETEG 43, 0, 4, 60, IZZO_C
            RETEG 44, 0, 190, 60, IZZO_C + 6
            RETEG 45, 80h, 80, 227, FOK_C
            RETEG 46, 0, 56, 198, KERD_C
cim_izzo    equ vs_h + 4 * 7 + 1
cim_fok     equ vs_h + 6 * 7
cim_kerd    equ vs_h + 7 * 7
TAB_DB      equ 4 + 2 * (SC_DB + 2)
tab_t:      RETEG 1, 80h, 0, 0, CSILL_C
            RETEG 2, 80h, 128, 0, CSILL_C + 3Ch
            RETEG 19, 80h, 0, 0, FEJ_C
            RETEG 20, 80h, 128, 0, FEJ_C + 0Bh
            RETEG 21, 80h, 0, 47, SOR_C
            RETEG 22, 80h, 128, 47, SOR_C + 4
BE_I        = 0
            DUP SC_DB
            RETEG 23 + 2 * BE_I, 0, 0, SC_Y + 18 * BE_I, SOR_C + 8 + 8 * BE_I
            RETEG 24 + 2 * BE_I, 0, 128, SC_Y + 18 * BE_I, SOR_C + 12 + 8 * BE_I
BE_I        = BE_I + 1
            EDUP
            RETEG 39, 0, 0, 218, SOR_C + 8 + 8 * SC_DB
            RETEG 40, 0, 128, 218, SOR_C + 12 + 8 * SC_DB
            include "radio.inc"
rad_t:      RETEG 1, 80h, 0, 0, CSILL_C
            RETEG 2, 80h, 128, 0, CSILL_C + 3Ch
            RETEG 19, 80h, 0, 0, RFEJ_C
            RETEG 20, 80h, 128, 0, RFEJ_C + 0Bh
BE_I        = 0
            DUP ZN_BAL
            RETEG 21 + 2 * BE_I, 80h, 0, 48 + 13 * BE_I, SOR_C + 8 * BE_I
            RETEG 22 + 2 * BE_I, 80h, 128, 48 + 13 * BE_I, SOR_C + 4 + 8 * BE_I
BE_I        = BE_I + 1
            EDUP
            RETEG 39, 80h, 0, 210, SOR_C + 8 * 9
            RETEG 40, 80h, 128, 210, SOR_C + 4 + 8 * 9
            RETEG 41, 80h, 0, 226, SOR_C + 8 * 10
            RETEG 42, 80h, 128, 226, SOR_C + 4 + 8 * 10
            RETEG 43, 80h, 12, 167, SAV_C
            RETEG 44, 80h, 76, 167, SAV_C
            RETEG 45, 80h, 140, 167, SAV_C
            RETEG 46, 80h, 204, 167, SAV_C
            assert $ - rad_t == RAD_DB * 7
tab_sor     equ vs_h + 6 * 7
tab_uz      equ vs_h + (6 + 2 * SC_DB) * 7
rt_db:      db 0
spr_alap:   db 47
vs_h:       ds RAD_DB * 7
sor_puf:    ds 11 * 128
            include "keret.inc"
            include "menu_tvc.inc"
