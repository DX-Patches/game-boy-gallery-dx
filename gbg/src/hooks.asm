; Game Boy Gallery DX - patches to the original code, and the bank 0 stubs they call.

INCLUDE "common.inc"
INCLUDE "generated.inc"         ; DX_FIRST_BANK, DX_LAST_BANK, FLAGMAN_PIPE, CEMENT_SLEEVE_Y

SECTION "header CGB flag", ROM0[$0143]
    db $C0                      ; Game Boy Color only

SECTION "header ROM size", ROM0[$0148]
    db $03                      ; 256 KB

SECTION "entry hook", ROM0[$0150]
    jp Boot                     ; was: jp Init

SECTION "vblank hook", ROM0[$015A]
    call VBlank                 ; was: call hOAMDMA

; The soft reset (A+B+SELECT+START) turned the background off here, in the middle of the screen, and
; the LCD at line 148. A Game Boy Color can't turn the background off, and would draw a piece of the
; old picture; here the picture stays whole up to VBlank.
SECTION "reset, screen off", ROM0[$01F1]
ScreenOff:
    xor a
    ldh [rSTAT], a
    ld hl, rLCDC
    set 7, [hl]                 ; without the LCD, rLY stands still

.wait:
    ldh a, [rLY]
    cp 144
    jr c, .wait

    xor a
    ld [hl], a
    ldh [rSCY], a
    ldh [rSCX], a
    nop
ASSERT @ == $0206

SECTION "reset, clear tilemap", ROM0[$0238]
    call WhiteColors            ; was: call ClearTilemap

; The game writes a sprite's attributes in two places: its sprite emitter, and a routine of
; Ball's that always draws with OBP1.
SECTION "sprite emitter hook", ROM0[$07AC]
    call SpriteAttr             ; was: ld [hl+], a / ld a, l / ld [wSpriteNext], a
    nop
    nop

SECTION "ball sprite attribute", ROMX[$4445], BANK[3]
    ld a, $11                   ; was: ld a, $10

; Flagman's Game B has just drawn two more pipes into the sea; hl = the last cell. LCD is off.
SECTION "flagman pipes hook", ROMX[$4184], BANK[6]
    call FlagmanPipes           ; was: ld a, 0 / ld [hl], a

; Flagman's left leg, then his right one. The right one can be card 3, which hides the left leg
; on a Game Boy (its x is smaller); a Game Boy Color puts the sprite written first in front.
SECTION "flagman legs", ROMX[$501B], BANK[6]
    call $5027                  ; was: call $5022
    call $5022                  ; was: call $5027

; When cement hits a driver, his truck is shown without him for a while. These VBlank routines
; change its cells just before the sprites are copied, so his sleeve goes in the same frame.
SECTION "cement drivers", ROMX[$5B3A], BANK[2]
    dw RightDriverGone          ; was: dw $5CD8
    dw LeftDriverGone           ; was: dw $5D0E
    dw DriversBack              ; was: dw $5D03

SECTION "tilemap loader hook", ROM0[$093A]
    jp MapLoaded                ; was: ld a,[hl+] / or a / ret z

; Game select blackens the chosen name between two scanlines.
SECTION "menu highlight call 1", ROMX[$4124], BANK[1]
    call ChosenName             ; was: call HighlightName

SECTION "menu highlight call 2", ROMX[$4275], BANK[1]
    call ChosenName             ; was: call HighlightName


; $0003-$0027 and $004B-$00FF held junk padding in the original ROM.
SECTION "bank 0 stubs, low", ROM0[$0003]

Boot:
    cp $11                      ; what a Game Boy Color's boot leaves in a
    jp z, Init
    ld a, BANK(Lockout)
    ld [rROMB], a
    jp Lockout

; Calls the engine routine at hl in the bank that holds the current screen's colors.
FarEngine:
    ld a, [wCurBank]
    push af

    ldh a, [hDataBank]
    ld [wCurBank], a
    ld [rROMB], a
    call .go

    pop af
    ld [wCurBank], a
    ld [rROMB], a
    ret

.go:
    jp hl

ASSERT @ <= $0028, "low stubs overflow into rst $28"


SECTION "bank 0 stubs", ROM0[$004B]

VBlank:
    ldh a, [hDataBank]
    and a
    jp z, hOAMDMA

    ld [rROMB], a
    ldh a, [hCoverBytes]
    and a
    call nz, EnginePlaceCovers

    call hOAMDMA
    call EngineUpdatePalettes

    ld a, [wCurBank]
    ld [rROMB], a
    ret

; a = the attributes of the sprite being written at hl. A sprite the game draws with OBP1 uses
; OBJ palette 1, the others palette 0. Set here, in the write itself, so the list can never be
; copied to the screen half-colored.
SpriteAttr:
    bit 4, a
    jr z, .store
    set 0, a
.store:
    ld [hl+], a
    ld a, l
    ld [wSpriteNext], a
    ret

ChosenName:
    push hl
    push de
    ld hl, EngineHighlightName
    call FarEngine              ; d = how far the name is pushed down, as HighlightName takes it
    pop de
    pop hl
    ret

; Replaces the head of LoadTilemap's loop. At the end of the map data it asks each data bank
; in turn to color the screen that was just loaded.
MapLoaded:
    ld a, [hl+]
    or a
    jp nz, LoadMapNext

    push bc
    push de
    push hl
    ld a, [wCurBank]
    push af

    ld d, a
    ld a, DX_FIRST_BANK

.try:
    ld [wCurBank], a
    ld [rROMB], a
    call EngineApplyScreen      ; d = bank of the map, hl = end of its data; carry = not mine
    jr nc, .done

    ld a, [wCurBank]
    inc a
    cp DX_LAST_BANK + 1
    jr c, .try

.done:
    pop af
    ld [wCurBank], a
    ld [rROMB], a
    pop hl
    pop de
    pop bc
    xor a                       ; a and the flags as the original `or a / ret z` left them
    ret

; Decodes the game's tile data at d:hl a second time, into VRAM bank 1. Returns to bank e.
LoadTilesBank1::
    push de
    ld a, 1
    ldh [rVBK], a

    ld a, d
    ld [rROMB], a
    call LoadTiles

    xor a
    ldh [rVBK], a
    pop de
    ld a, e
    ld [rROMB], a
    ret

; Gives the pipes' cells that are sea in Game A the pipe's colors, after the last tile.
FlagmanPipes:
    xor a
    ld [hl], a

    inc a
    ldh [rVBK], a
    ld a, FLAGMAN_PIPE
    ld [hl], a                  ; cell 17,15
    ld l, $EF
    ld [hl-], a                 ; cells 15,15 to 13,15
    ld [hl-], a
    ld [hl], a

    xor a
    ldh [rVBK], a
    ret

RightDriverGone:
    xor a
    ldh [hCovers + 4], a        ; a sprite at y 0 is off the screen
    jp $5CD8

LeftDriverGone:
    xor a
    ldh [hCovers], a
    jp $5D0E

DriversBack:
    ld a, CEMENT_SLEEVE_Y
    ldh [hCovers], a
    ldh [hCovers + 4], a
    jp $5D03

; The screens up to the title are blank, but their cells keep the attributes of the one before the
; reset, so every BG color turns white. LCD is off.
WhiteColors:
    ld a, $80
    ldh [rBCPS], a
    ld a, $FF
    ld bc, (64 / 4) << 8 | LOW(rBCPD)

.colors:
REPT 4
    ldh [c], a
ENDR
    dec b
    jr nz, .colors
    jp ClearTilemap

ASSERT @ <= $0100, "bank 0 stubs overflow into the cartridge header"


; the first bank after the color data is free
SECTION "lockout", ROMX[$4000], BANK[DX_LAST_BANK + 1]

INCLUDE "lockout.inc"
