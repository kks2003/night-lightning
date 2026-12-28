; ---- 8 x 16 képpontos szöveg a 16 színű képre (6-7. lap) ------------------------------------------------------
; HL = szöveg (0 a vége), DE = hová, (szin) = négy színsáv
szoveg:     ld a, (hl)
            or a
            ret z
            inc hl
            push hl
            push de
            call betu
            pop de
            ld hl, 4
            add hl, de
            ex de, hl
            pop hl
            jr szoveg
; A = jel, DE = hová; a jel mögötte fekete vagy átlátszó: (betu_h)
betu:       sub 32
            ld l, a
            ld h, 0
            ld b, h
            ld c, l
            add hl, hl              ; * 11
            add hl, hl
            add hl, bc
            add hl, hl
            add hl, bc
            ld bc, betuk
            add hl, bc
            ld ix, sorok_t
            ld b, 11
.s:         push bc
            ld c, (hl)
            inc hl
            push hl
            ld l, (ix)
            inc ix
            ld h, 0
            push de
            ld de, szin
            add hl, de
            pop de
            ld h, (hl)              ; H = a sáv színe, kétszer
            ld b, 4
.p:         ld a, 88h
            rl c
            jr nc, .p1
            ld a, h
            and 0F0h
            or 8
.p1:        rl c
            jr nc, .p2
            and 0F0h
            ld l, a
            ld a, h
            and 0Fh
            or l
.p2:        ld (de), a
            inc de
            djnz .p
            ld hl, 124
            add hl, de
            ex de, hl
            pop hl
            pop bc
            djnz .s
            ret
sorok_t:    db 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3
szin:       db 0FFh, 0FFh, 0BBh, 33h
betuk:      incbin "build/betuk.bin"
