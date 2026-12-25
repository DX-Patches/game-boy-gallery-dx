; Shared definitions for Game Boy Gallery DX.

DEF rLCDC  EQU $FF40
DEF rSTAT  EQU $FF41
DEF rLY    EQU $FF44
DEF rSCY   EQU $FF42
DEF rSCX   EQU $FF43
DEF rVBK   EQU $FF4F
DEF rBGP   EQU $FF47
DEF rBCPS  EQU $FF68
DEF rBCPD  EQU $FF69
DEF rOCPS  EQU $FF6A
DEF rOCPD  EQU $FF6B
DEF rROMB  EQU $2100

; --- the original game ---
DEF Init            EQU $01A3
DEF LoadTiles       EQU $08C2   ; hl = RLE tile data, fills $8000-$97FF
DEF LoadMapNext     EQU $093D   ; LoadTilemap, just after its end-of-data test
DEF ClearTilemap    EQU $0987   ; fills $9800-$9BFF with the blank tile
DEF wMenuItem       EQU $C014   ; the chosen game, 0-4
DEF wMenuPress      EQU $D862   ; nonzero while the chosen name is pushed down by d scanlines
DEF wStep           EQU $D006   ; which part of a screen is running, from 0; each screen has its own
DEF wPressTime      EQU $D00C   ; frames since a game was chosen on game select
DEF hOAMDMA         EQU $FFB6
DEF wSpriteList     EQU $CF00   ; 40 entries of 4 bytes, copied to the screen every VBlank
DEF wSpriteNext     EQU $D00B   ; low byte of the next free entry of the sprite list
DEF wPaused         EQU $D01F   ; nonzero while the game stands still under a box: pause, game over
DEF wCurBank        EQU $D009   ; the game writes this before every bank switch

; --- our variables: the game uses no HRAM besides its DMA routine ---
DEF hDataBank       EQU $FF80   ; bank with the current screen's colors, 0 before the first screen
DEF hPalettes       EQU $FF81   ; pointer to its 7 fade states x 128 bytes
DEF hPalDirty       EQU $FF84   ; nonzero: the screen changed, rewrite the palettes
DEF hShownBGP       EQU $FF85   ; BGP value the palettes on screen were made for
DEF hPending        EQU $FF86   ; pointer (hi, lo) to colors still to write, hi = 0 if none
DEF hHighlights     EQU $FF88   ; pointer to the colors for the chosen name on game select, 0 = none
DEF hPendingIndex   EQU $FF8A   ; where the pending colors go: 0-63 BG, 64-127 OBJ palette memory
DEF hCoverBytes     EQU $FF8B   ; how many bytes of covers this screen has
DEF hCovers         EQU $FF8C   ; the covers, 4 bytes each: sprites of our own
DEF hCoverPlaces    EQU $FF94   ; low byte of the list entry each cover went to, or NO_PLACE
DEF hHighlighted    EQU $FF96   ; the name on game select in its highlight colors, from 1, 0 = none
DEF HIGHLIGHT_LOST  EQU $80     ; added to it when the BG colors have been written since
DEF NO_PLACE        EQU $FF

; --- engine entry points, at the same address in every data bank ---
DEF EngineApplyScreen    EQU $4000
DEF EngineUpdatePalettes EQU $4003
DEF EngineHighlightName  EQU $4006
DEF EnginePlaceCovers    EQU $4009

