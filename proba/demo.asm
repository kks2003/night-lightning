; ---- bemutató: ha senki nem nyúl a címképhez, a negyedik ranglista helyett az első pálya indul, és a gép játszik -----------
;      (demo) az állandó részben: a kihagyott ranglisták száma, 80h: megy a bemutató
DEMO_IDO    equ 1700                ; 34 mp
S_DEMO      equ 12                  ; a felirat két sprite-ja, az utolsó két lövés helyén; a harmadik változik
; a pálya elején: a felirat a GAME OVER sprite-jainak helyére, és mindig más fegyver
demo_kezd:  ld hl, demo
            bit 7, (hl)
            ret z
            ld a, 2
            call lap
            ld hl, demo_kep
            ld de, 8000h + K_SZOV * 256
            call dzx7_standard
            ld hl, DEMO_IDO
            ld (demo_t), hl
            ld a, 1
            ld (szint), a
            call veletlen
            ld a, (mag)
.m:         sub 3
            jr nc, .m
            add a, 3
            ld (fegyver), a
            ret
demo_vege:  xor a
            ld (demo), a
            jp ujcim
; az irányítás beolvasása után: ha bárki hozzányúl, vége, különben a gép gombjai -> A
demo_jatek: ld a, (gombok)
            and 7Fh
            jr nz, demo_vege
            ld hl, (demo_t)
            dec hl
            ld (demo_t), hl
            ld a, h
            or l
            jr z, demo_vege
            ld hl, 0
            ld (eg_dx), hl
            ld a, (hajok)           ; az utolsó hajóval vége, a GAME OVER már nem kell
            or a
            jr nz, .el
            ld a, (rob_t)
            cp 60
            jr nc, demo_vege
.el:        ld hl, szint            ; három lövésnyi hely van: a legerősebb nem fér bele
            ld a, (hl)
            cp 3
            jr c, .sz
            ld (hl), 2
.sz:        ld a, (ido)             ; négy képkockánként dönt
            and 3
            jr nz, .regi
            call .dont
            ld (demo_g), a
.regi:      ld a, (demo_g)
            ld b, a
            ld a, (fegyver)         ; tűz: csak ha az első három helyre fér
            ld e, a
            ld d, 0
            ld hl, demo_n
            add hl, de
            ld c, (hl)
            ld a, (lov)
            or a
            jr nz, .l1
            dec c
.l1:        ld a, (lov + L_MERET)
            or a
            jr nz, .l2
            dec c
.l2:        ld a, (lov + 2 * L_MERET)
            or a
            jr nz, .l3
            dec c
.l3:        bit 7, c
            jr nz, .tuz
            ld a, c
            or a
            jr nz, .nt
.tuz:       set 5, b
.nt:        ld a, b
            ld (gombok), a
            ret
; -> A = merre: kitér, ha jön valami; különben a felvehetőért, vagy egy gép alá megy
.dont:      ld bc, 0                ; B = a legközelebbi veszély távolsága (256-tól lefelé), C = az X-e
            ld ix, golyo + 1        ; (+1: X, +3: Y egésze)
            ld iy, N_GOL
.g:         ld a, (ix - 1)
            or a
            jr z, .gk
            ld d, (ix + 1)
            ld e, (ix + 3)
            call .veszely
.gk:        ld de, G_MERET
            add ix, de
            dec iyl
            jr nz, .g
            ld ix, ell
            ld iyl, N_ELL
            ld hl, 0                ; H = a cél Y-a, L = az X-e
.e:         ld a, (ix)
            dec a
            jr nz, .ek
            ld d, (ix + 2)
            ld e, (ix + 3)
            call .veszely
            ld a, (haj_y)           ; cél: a legalsó, ami még jóval fölötte van
            sub 40
            jr c, .ek
            cp e
            jr c, .ek
            ld a, e
            cp 30
            jr c, .ek
            cp h
            jr c, .ek
            ex de, hl
            ld a, h                 ; (D = X, E = Y volt)
            ld h, l
            ld l, a
.ek:        ld de, E_MERET
            add ix, de
            dec iyl
            jr nz, .e
            ld a, b
            or a
            jr z, .bizt
            ld a, (haj_x)           ; kitérés arra, amerre közelebb a széle
            cp c
            jr z, .kozep
            jr c, .balra
            cp 186
            jr c, .jobbra
            jr .balra
.kozep:     cp 108
            jr nc, .balra
.jobbra:    ld a, 1
            jr .fugg
.balra:     ld a, (haj_x)
            cp 30
            jr c, .jobbra
            ld a, 2
            jr .fugg
.bizt:      ld a, (targy_f)
            or a
            jr z, .nincs
            ld a, (haj_y)
            add a, 16
            ld e, a
            ld a, (targy_y)
            cp e
            jr nc, .nincs
            cp 60
            jr c, .nincs
            ld a, (targy_x)
            ld l, a
            jr .oda
.nincs:     ld a, h
            or a
            jr nz, .oda
            ld l, 108               ; nincs semmi: középre
.oda:       ld a, (haj_x)
            sub l
            add a, 5
            cp 11
            ld a, 0
            jr c, .fugg
            ld a, (haj_x)
            cp l
            ld a, 1
            jr c, .fugg
            inc a
.fugg:      ld c, a
            ld a, h                 ; Arc, ha van kire, és már jócskán feltöltődött
            or a
            jr z, .narc
            ld a, (toltes)
            cp 70
            jr c, .narc
            set 6, c
.narc:      ld a, (haj_y)           ; a magassága lassan hullámzik
            ld e, a
            ld a, (demo_t)
            and 80h
            ld a, 205
            jr z, .m
            ld a, 170
.m:         sub e
            jr z, .kesz
            jr c, .fel
            cp 3
            jr c, .kesz
            set 4, c
            jr .kesz
.fel:       cp 254
            jr nc, .kesz
            set 2, c
.kesz:      ld a, c
            ret
; D = X, E = Y: ha a hajó fölött 70 képponton belül és közel egyvonalban van, és közelebb az eddiginél: B, C
.veszely:   ld a, (haj_y)
            add a, 14
            sub e
            ret c
            cp 84
            ret nc
            cpl                     ; minél közelebb, annál nagyobb
            cp b
            ret c
            push af
            ld a, (haj_x)
            sub d
            add a, 22
            cp 45
            jr nc, .nem
            pop af
            ld b, a
            ld c, d
            ret
.nem:       pop af
            ret
; a képkocka végén: villogó DEMO MODE, ha van hozzá szabad sprite
demo_ir:    ld a, (demo_t)
            and 20h
            ret z
            ld a, (ron)
            ld hl, ron + G_MERET
            or (hl)
            ld hl, villam_t
            or (hl)
            ld hl, allapot          ; (robbanáskor a szikráké)
            or (hl)
            ret nz
            ld a, (targy_f)         ; a harmadik: ami épp szabad a kapszula, az utolsó gép és az utolsó lövedék helye közül
            ld e, S_TARGY
            or a
            jr z, .van
            ld a, (ell + (N_ELL - 1) * E_MERET)
            ld e, N_ELL - 1
            or a
            jr z, .van
            ld a, (golyo + (N_GOL - 1) * G_MERET)
            ld e, S_GOL + N_GOL - 1
            or a
            ret nz
.van:       ld bc, (K_SZOV + 2) * 256 + 84 + 48
            call .egy
            ld e, S_DEMO
            ld bc, K_SZOV * 256 + 84
            call .egy
            ld e, S_DEMO + 1
            ld bc, (K_SZOV + 1) * 256 + 84 + 24
; E = sprite, B = fázis, C = X
.egy:       ld d, 0
            ld hl, s_faz
            add hl, de
            ld (hl), b
            ld hl, s_elo
            add hl, de
            ld (hl), 1
            ld hl, s_be
            add hl, de
            ld (hl), 1
            ld hl, s_x
            add hl, de
            add hl, de
            ld (hl), c
            ld e, 32
            add hl, de
            ld (hl), 76
            ret
demo_n:     db 1, 3, 2              ; ennyi szabad hely kell egy lövéshez, fegyverenként
demo_g:     db 0
demo_t:     dw 0
demo_kep:   incbin "build/demo.zx7"
