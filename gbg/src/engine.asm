; Game Boy Gallery DX - color engine.
; Assembled once per data bank (-D DX_BANK=n), so the engine never has to switch banks to
; reach the screen data stored after it.

INCLUDE "common.inc"
INCLUDE "generated.inc"         ; FADE_STATES, fade_bgp_values

DEF HIGHLIGHT_ROWS  EQU 5       ; names on the game select screen
DEF NAME_LINES      EQU 16
DEF NAMES_END       EQU 136     ; the scanline below the last name
DEF MOVE_LINES      EQU 3       ; scanlines it takes to give two names their colors, at most
DEF STEP_CHOSEN     EQU 4       ; wStep on game select once a game has been chosen
DEF LAST_PRESS_TIME EQU $2F     ; wPressTime when the chosen name is highlighted for the last time

SECTION "dx engine {DX_BANK}", ROMX[$4000], BANK[DX_BANK]

    jp ApplyScreen
    jp UpdatePalettes
    jp HighlightChosenName
    jp PlaceCovers

; A write of 8 rows (64 bytes) begun by LAST_FULL_LINE ends inside VBlank, and so does one of
; LATE_ROWS begun by LAST_LINE. Measured: 8 rows begun on line 150 ran into line 0.
DEF LAST_FULL_LINE EQU 149
DEF LAST_LINE      EQU 152
DEF LATE_ROWS      EQU 2
ASSERT 8 % LATE_ROWS == 0, "a late write has to end on the border of BG and OBJ palettes"

; Called every VBlank. Writes the colors for the current screen and fade step: BG palettes in
; one call, OBJ palettes in the next. When the game's own VBlank work has run late (in Ball,
; nearly every frame of play) it writes LATE_ROWS instead of nothing.
UpdatePalettes:
    ldh a, [rLY]
    cp 144
    ret c
    cp LAST_LINE + 1
    ret nc

    ldh a, [rBGP]
    ld b, a
    ldh a, [hPalDirty]
    and a
    jr nz, .changed

    ldh a, [hShownBGP]
    cp b
    jr nz, .changed

    ldh a, [hPending]
    and a
    ret z
    ld h, a
    ldh a, [hPending + 1]
    ld l, a
    jr .write

.changed:
    xor a
    ldh [hPalDirty], a
    ldh [hPendingIndex], a
    ld a, b
    ldh [hShownBGP], a

    ldh a, [hPalettes]
    ld l, a
    ldh a, [hPalettes + 1]
    ld h, a

    ; the game fades by stepping BGP; pick the state made for this step
    ld de, FadeBGPValues
    ld c, FADE_STATES
.find:
    ld a, [de]
    cp b
    jr z, .found
    inc de
    dec c
    jr nz, .find
    jr .write                   ; not a fade step: show the plain colors

.found:
    ld a, FADE_STATES
    sub c
    jr z, .write
    ld de, 128
.skip:
    add hl, de
    dec a
    jr nz, .skip

.write:
    ; hl = the colors to write next, [hPendingIndex] = where they go: 0-63 BG, 64-127 OBJ
    ldh a, [hPendingIndex]
    ld e, a
    cp 64
    ld c, LOW(rBCPS)
    jr c, .index
    ld c, LOW(rOCPS)

.index:
    and 63
    ld d, a
    or $80
    ldh [c], a
    inc c                       ; rBCPD or rOCPD

    ld a, 64
    sub d
    rrca
    rrca
    rrca
    ld b, a                     ; = rows of 8 bytes up to the end of the BG or the OBJ palettes

    ; the line is read last, so that as little as possible lies between the test and the writes
    ldh a, [rLY]
    cp 144
    jr c, .keep                 ; most of line 153 already reads as line 0
    cp LAST_FULL_LINE + 1
    jr c, .rows
    cp LAST_LINE + 1
    jr nc, .keep                ; too late in this frame: go on in the next
    ld b, LATE_ROWS

.rows:
    ld d, b
    call WriteRows

    bit 6, e
    jr nz, .objects             ; the names have BG colors: these writes left the highlight alone
    ldh a, [hHighlighted]
    or HIGHLIGHT_LOST
    ldh [hHighlighted], a

.objects:
    ld a, d
    add a
    add a
    add a
    add e
    ldh [hPendingIndex], a
    cp 128
    jr nz, .keep
    ld h, 0

.keep:
    ld a, h
    ldh [hPending], a
    ld a, l
    ldh [hPending + 1], a
    ret

; Writes b rows of 8 bytes from hl to the register c.
WriteRows:
REPT 8
    ld a, [hl+]
    ldh [c], a
ENDR
    dec b
    jr nz, WriteRows
.end:
    ret

FadeBGPValues:
    fade_bgp_values

; Called every VBlank on a screen with covers, before the sprite list is copied: the game clears its
; unused entries, so the covers go into the last free ones each time. An entry above or below the
; screen counts as free: in Cement Factory the list is full when the man comes back.
PlaceCovers:
    ; none in the frame after a load or a fade step: OBJ colors are written a frame after the BG's
    ldh a, [hPalDirty]
    and a
    ret nz
    ldh a, [hShownBGP]
    ld c, a
    ldh a, [rBGP]
    cp c
    ret nz

    ld c, LOW(hCovers)
    ld de, hCoverPlaces
    ld hl, wSpriteList + 160 - 4
    ld a, [wSpriteNext]
    ld b, a
    and a
    jr nz, .find

    ; under a box the last list stays, though wSpriteNext is 0 then, so the covers keep their places
    ld a, [wPaused]
    and a
    jr nz, .again

.find:
    ld a, l
    cp b
    jr nc, .free
    ld a, [hl]
    dec a
    cp 144 + 16 - 1
    jr nc, .free                ; y is 0, or 160 and up
    ld a, l
    sub 4
    ld l, a
    jr nc, .find

.full:
    ld a, NO_PLACE              ; all 40 are on the screen
    ld [de], a
    ret

.free:
    ld a, l
    ld [de], a
    inc e
    call WriteCover
    ret z
    ld a, l
    sub 8
    ld l, a
    jr nc, .find
    jr .full

.again:
    ld a, [de]
    cp NO_PLACE
    ret z
    ld l, a
    inc e
    call WriteCover
    jr nz, .again
    ret

; Copies the cover at c to the entry at hl. Out: z = it was the last one.
WriteCover:
REPT 4
    ldh a, [c]
    ld [hl+], a
    inc c
ENDR

    ldh a, [hCoverBytes]
    add a, LOW(hCovers)
    cp c
    ret

; Color version of the game's HighlightName, whose waits for scanlines set the menu's pace. Every
; name has a palette of its own, so the chosen one stays highlighted when the game gets here too
; late for a frame. In: d = scanlines the name is pushed down.
HighlightChosenName:
    ldh a, [hHighlights + 1]
    and a
    ret z

    ld a, [wMenuItem]
    cp HIGHLIGHT_ROWS
    jr c, .row
    xor a                       ; the game treats any other value as the first name, too

.row:
    inc a
    ld c, a
    call FindHighlight
    ldh a, [hHighlighted]
    cp c
    call nz, MoveHighlight

.first:
    ldh a, [rLY]
    cp b
    jr nz, .first
    ld a, [wMenuPress]
    and a
    jr z, .last
    ldh a, [rSCY]
    sub d
    ldh [rSCY], a

.last:
    ldh a, [rLY]
    sub NAME_LINES - 1
    cp b
    jr nz, .last
    ld a, [wMenuPress]
    and a
    jr z, .pushed
    ldh a, [rSCY]
    add a, d
    ldh [rSCY], a

.pushed:
    ldh a, [hHighlighted]
    cp c
    call nz, MoveHighlight      ; the first call was too late to move it above name c

    ld a, [wPressTime]
    cp LAST_PRESS_TIME
    ret nz
    ld a, [wStep]               ; before the choice, wPressTime can hold the title's frame count
    cp STEP_CHOSEN
    ret nz

    ; the game shows the name plain for a moment before the screen fades out
    xor a
    ldh [hHighlighted], a
    ld a, c
    jr WritePlainColors

; Moves the highlight to name c, so that no frame shows two names or none in it: if one of the two
; has begun in this frame, after the last name's end, or in a later call while name c is still
; ahead. In: b = name c's first scanline. b and c stay as they are.
MoveHighlight:
    ld l, b
    ldh a, [hHighlighted]
    dec a
    cp HIGHLIGHT_ROWS
    jr nc, .check               ; no name is highlighted for certain

    inc a
    push bc
    call FindHighlight
    ld a, b
    sub MOVE_LINES
    pop bc

    ld l, b
    dec l
    cp l
    jr nc, .check
    ld l, a

.check:
    ldh a, [rLY]
    cp l                        ; l = the first scanline that is too late for this frame
    jr c, .write
    cp b
    ret c
    cp NAMES_END
    jr c, .check

.write:
    ldh a, [hHighlighted]
    push bc
    push af
    ld a, c
    ldh [hHighlighted], a       ; before the colors: VBlank may write over them
    call FindHighlight
    call WriteTwoColors

    pop af
    pop bc
    and LOW(~HIGHLIGHT_LOST)
    ret z
    cp c
    ret z

    push bc
    call WritePlainColors
    pop bc
    ret

; Gives name a its plain colors, but not while it's being drawn.
WritePlainColors:
    call FindHighlight
    inc hl
    inc hl
    inc hl
    inc hl

.drawn:
    ldh a, [rLY]
    inc a
    sub b
    cp NAME_LINES
    jr c, .drawn
    ; falls through

; Writes the 4 bytes at hl to palette position e in the next HBlank.
WriteTwoColors:
    ld a, e
    ldh [rBCPS], a
    ld c, LOW(rBCPD)

.hblank:
    ldh a, [rSTAT]
    and 3
    jr nz, .hblank

REPT 4
    ld a, [hl+]
    ldh [c], a
ENDR
    ret

; In: a = number of a name, from 1. Out: b = its first scanline, e = BCPS value for the two
; colors that change, hl = their highlight colors, with the plain ones after them.
FindHighlight:
    dec a
    ld l, a
    add a, a
    add a, a
    add a, l
    add a, a                    ; x 10 bytes per row
    ld l, a

    ldh a, [hHighlights]
    add a, l
    ld l, a
    ldh a, [hHighlights + 1]
    adc a, 0
    ld h, a

    ld a, [hl+]
    ld b, a
    ld a, [hl+]
    ld e, a
    ret

; In: d = bank of the tilemap just loaded, hl = end of its data. LCD is off.
; Out: carry set if this bank has no colors for that map (d and hl unchanged).
ApplyScreen:
    ld bc, ScreenTable

.search:
    ld a, [bc]
    cp $FF
    scf
    ret z
    cp d
    jr nz, .next

    inc bc
    ld a, [bc]
    cp l
    jr nz, .next1
    inc bc
    ld a, [bc]
    cp h
    jr z, .match
    dec bc

.next1:
    dec bc
.next:
    inc bc
    inc bc
    inc bc
    inc bc
    inc bc
    jr .search

.match:
    inc bc
    ld a, [bc]
    ld l, a
    inc bc
    ld a, [bc]
    ld h, a                     ; hl = screen record

    ; palettes; a map that only adds to the screen (pause box) has none
    ld a, [hl+]
    ld c, a
    ld a, [hl+]
    ld b, a
    or c
    jr z, .keep

    ld a, c
    ldh [hPalettes], a
    ld a, b
    ldh [hPalettes + 1], a
    ld a, DX_BANK
    ldh [hDataBank], a
    ldh [hPalDirty], a

    ld a, [hl+]
    ldh [hHighlights], a
    ld a, [hl+]
    ldh [hHighlights + 1], a

    ld a, [hl+]
    ldh [hCoverBytes], a
    and a
    jr z, .cells
    ld b, a
    ld c, LOW(hCovers)

.cover:
    ld a, [hl+]
    ldh [c], a
    inc c
    dec b
    jr nz, .cover

    ld a, LOW(wSpriteList + 160 - 4)
    ldh [hCoverPlaces], a
    ld a, LOW(wSpriteList + 160 - 8)
    ldh [hCoverPlaces + 1], a
    jr .cells

.keep:
    inc hl
    inc hl
    inc hl

.cells:
    ; tilemap cells of our own (art the original screen does not have)
    ld a, [hl+]
    ld c, a
    ld a, [hl+]
    ld b, a
    ld a, [bc]
    and a
    jr z, .tiles

    push hl
    push de
    ld h, b
    ld l, c
    inc hl
    ld b, a

.cell:
    ld a, [hl+]
    ld e, a
    ld a, [hl+]
    ld d, a
    ld a, [hl+]
    ld [de], a
    dec b
    jr nz, .cell

    pop de
    pop hl

.tiles:
    ; full copy of the tile set in VRAM bank 1, then the re-indexed tiles on top of it
    ld a, [hl+]
    ld c, a
    ld a, [hl+]
    ld b, a
    or c
    jr z, .attributes

    push hl
    ld h, b
    ld l, c
    ld e, DX_BANK
    call LoadTilesBank1
    pop hl

    ld a, 1
    ldh [rVBK], a
    ld a, [hl+]
    ld c, a
    ld a, [hl+]
    ld b, a
    push hl
    ld h, b
    ld l, c

    ld a, [hl+]
    and a
    jr z, .tilesDone
    ld b, a

.tile:
    ld a, [hl+]
    ld e, a
    ld a, [hl+]
    ld d, a
    ld c, 16
.byte:
    ld a, [hl+]
    ld [de], a
    inc e                       ; a tile never crosses a 256-byte page
    dec c
    jr nz, .byte
    dec b
    jr nz, .tile

.tilesDone:
    pop hl
    jr .attrGo

.attributes:
    inc hl
    inc hl
    ld a, 1
    ldh [rVBK], a

.attrGo:
    ld a, [hl+]
    ld e, a
    ld a, [hl+]
    ld d, a                     ; de = destination tilemap
    ld a, [hl+]
    ld h, [hl]
    ld l, a                     ; hl = attribute map, in the game's own RLE format

.rle:
    ld a, [hl+]
    and a
    jr z, .done
    bit 7, a
    jr nz, .literal
    ld b, a
    ld a, [hl+]
.run:
    ld [de], a
    inc de
    dec b
    jr nz, .run
    jr .rle

.literal:
    and $7F
    ld b, a
.copy:
    ld a, [hl+]
    ld [de], a
    inc de
    dec b
    jr nz, .copy
    jr .rle

.done:
    xor a
    ldh [rVBK], a
    ret                         ; carry is clear

INCLUDE "data.inc"
