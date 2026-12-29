; ============================================================================
; beszed.asm - a bemondás a TVC saját hangjának 16 fokozatú hangerejével; a vSID közben zenél tovább
; A hangáramkör 400 órajelenként kér megszakítást (7812,5 Hz), képkockánként pontosan 157 minta fér el. A hang és a kép
; megszakítása egy bit, ezért a mintákban a 40h jelzi, hogy a soros kérés a képé. Az időzítő minden képnél újraindul,
; 200-400 órajellel a kérés után: így a kép kérése mindig két minta közé esik, és nem veszhet el.
; A minták (32 KB) a kártya 14-15. lapján vannak, innen 128 bájtonként kerülnek egy 512 bájtos gyűrűbe.
; ============================================================================
BEM_LAP     equ 14
BEM_GYURU   equ 7C00h               ; (a res 1, h miatt itt)
BEM_N       equ 4096 - 25
            assert fo_kep + 192 <= BEM_GYURU

; a táj kifutása alatt 16 képkockán át: 2 KB a 14-15. lapra
bem_tolt:   ld hl, bem_db
            ld a, (hl)
            inc (hl)
            add a, a
            add a, a
            add a, a
            ld l, a
            ld h, high (BEM_LAP * 64)
            set 7, l
            ld (foly_par + 1), hl
            res 7, l
            ld h, 0
            ld de, FO_TAR + 80h
            ld a, (lassu)
.be:        add hl, de
            add a, h
            ld h, a
            ld (foly_par + 4), hl
            jp foly_kuld
            assert low (BEM_LAP * 64) == 80h

; GAME OVER: a hang és a záró zene az 1. pálya fájljában utazik (a mozgó csempék ott üres helyén), a WARNING helyére kerül
go_tolt:    ld hl, bem_db
            ld a, (hl)
            inc (hl)
            add a, a
            add a, a
            add a, a
            ld l, a
            ld h, high (BEM_LAP * 64)
            set 7, l
            ld (foly_par + 1), hl
            res 7, l
            ld h, 0
            ld de, H_MOZGO
            ld a, LASSU
            jr bem_tolt.be
; az első darab elején a zene: a pálya zenéjének a helyére, az már nem kell
go_kezd:    di
            call bem_allj
            ld hl, hz_csend
            call hg_zene            ; (engedélyezve jön vissza, vagy a go_tolt engedélyezi)
            xor a
            ld (bem_db), a
            call go_tolt
            ld a, BEM_LAP
            call lap
            ld hl, 8000h
            ld de, VEGE_ITT
            ld bc, VEGE_H
            ldir
            ld a, 3
            call lap
            ld hl, VEGE_ITT
            ret
; képkockánként a GAME OVER alatt
go_mond:    ld a, (bem_db)
            cp 8
            jr c, go_tolt
            jp nz, bem_potol
            ld a, 9
            ld (bem_db), a
            ld a, 4
            jr bem_kerj
; a beszéd mellett nem mindig jut egy képkocka alatt mindenre idő: ilyenkor minden kör pontosan kettőig tart (lassítva mozog a kép)
go_var:     ld a, (allapot)
            cp 2
            ret nz
.v:         call bem_potol
            ld a, (bem_k)
            or a
            ret z
            rrca
            jr nc, .v
            ret
; A = 0, 2, 4: a mondandó
bem_kerj:   ld l, a
            ld h, 0
            ld de, bem_reszek
            add hl, de
            ld a, (hl)
            ld (bem_d), a
            inc hl
            ld a, (hl)
            ld (bem_k), a
            ld hl, BEM_GYURU
            ld (bem_p), hl
            ld (bem_w), hl
            call bem_potol.ujra
            ld hl, bem_ker
            inc (hl)
            ret

; képkockánként: a gyűrű feltöltése (egy képnyi fogy, legalább kettő marad benne)
bem_potol:  ld a, (0039h)
            cp low irq
            ret z                   ; most nem szól
.ujra:      ld hl, (bem_w)
            ld de, (bem_p)
            or a
            sbc hl, de
            ld a, h
            and 1
            jr z, .kell             ; 384 alatt van benne
            bit 7, l
            ret nz
.kell:      ld a, (bem_d)
            rlca
            and 1
            add a, BEM_LAP
            call lap
            ld hl, bem_d
            ld a, (hl)
            inc (hl)
            add a, a
            srl a
            rra
            ld h, a
            ld a, 0
            rra
            ld l, a
            set 7, h
            ld de, (bem_w)
            ld bc, 128
            ldir
            res 1, d
            ld (bem_w), de
            ld a, 3
            call lap
            jr .ujra

; a képmegszakítás elején: innentől a hangáramkör is kér
bem_indit:  xor a
            ld (bem_ker), a
            ld hl, bem_p            ; a 0. minta helyén ez a kép áll
            inc (hl)
            ld hl, bem_irq
            ld (0039h), hl
            ld a, low BEM_N
            out (4), a
            ld a, 20h + high BEM_N
            out (5), a
            in a, (5Bh)             ; újraindul
            out (7), a
            ei
            ret

bem_irq:    push af
            push hl
            out (7), a
            ld hl, (bem_p)
            ld a, (hl)
            out (6), a
            inc hl
            res 1, h
            ld (bem_p), hl
            add a, a
            jp m, .kep
            pop hl
            pop af
            ei
            ret
.kep:       pop hl
            push bc
            push de
            push hl
            ld hl, bem_k
            dec (hl)
            jr z, .vege
            ex (sp), hl
            ex (sp), hl
            in a, (5Bh)
            out (7), a              ; ha az újraindítás előtt kért még egyet, az nem számít
            ei                      ; a kép dolga közben is szól
            jp irq_kep
.vege:      call bem_allj
            jp irq_kep

; (letiltott megszakítással)
bem_allj:   xor a
            ld (bem_ker), a
            ld (bem_k), a
            ld a, (0039h)
            cp low irq
            ret z                   ; most nem szól
            xor a
            out (5), a
            ld a, 2                 ; a játék 16 színű képe
            out (6), a
            out (7), a
            ld a, HANGERO
            ld (cel_hang), a
            ld hl, irq
            ld (0039h), hl
            ret
            assert low irq != low bem_irq
bem_p:      dw 0
bem_w:      dw 0
bem_d:      db 0
bem_k:      db 0
bem_ker:    db 0
