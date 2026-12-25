from design import Screen
import shared

PAPER = shared.PAPER

game = Screen("flagman_game")
game.paper("2,3 2,10 17,10")
game.bg("sky",   E=PAPER, W="#ffffff", L=shared.CLOUD, K="#000000")
game.bg("hud",   E=PAPER, D=shared.DARK, K="#000000")
game.bg("man",   E=PAPER, W="#ffffff", L=shared.FIGURE, D=shared.DARK, K="#000000")
game.bg("signs", E=PAPER, W="#ffffff", L=shared.CLOUD, D="#2860e0", K="#102060")
game.bg("pipe",  E=PAPER, L="#78e870", D="#20a838", K="#0c5020")
# the sea is animated in place, so its tiles must keep their original indexes: no foam color
game.bg("water", E=PAPER, L=shared.WATER, K="#000000")

game.paint("sky")
game.paint("hud", rect=(1, 1, 18, 1))
game.paint("hud", rect=(18, 2, 18, 2))
game.paint("man", rect=(7, 5, 12, 11))
game.paint("pipe", rect=(8, 13, 11, 15))
game.paint("water", rect=(0, 15, 19, 16))
game.paint("pipe", rect=(9, 15, 10, 15))
game.paint("pipe", rect=(16, 13, 18, 14))

# Game B stands two more pipes in the sea; FlagmanPipes in hooks.asm colors these cells for it
game.paint_second("pipe", cells="13,15 14,15 15,15 17,15", tiles=[0x24, 0x25, 0x26, 0x00])

game.paint("signs", rect=(1, 4, 2, 13))
shared.figures(game)

SCREENS = [game]
