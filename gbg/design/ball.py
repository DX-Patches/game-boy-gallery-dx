from design import Screen
import shared

PAPER = shared.PAPER

game = Screen("ball_game")
game.paper("2,2 2,12 17,12")
game.bg("sky",   E=PAPER, L="#f0c030", D="#7088d8", K="#000000")
game.bg("hud",   E=PAPER, L=shared.GRAY, D=shared.DARK, K="#000000")
game.bg("moon",  E=PAPER, W="#ffffff", L="#f8e060", D="#d09028", K="#583808")
game.bg("cap",   E=PAPER, W="#ffffff", L=shared.FIGURE, D=shared.DARK)
game.bg("face",  E=PAPER, W="#ffffff", L=shared.FIGURE, D=shared.DARK, K="#000000")
game.bg("body",  E=PAPER, W="#ffffff", L=shared.FIGURE, D=shared.DARK, K="#000000")
game.bg("floor", E=PAPER, L="#f8ecd0", D="#d03838", K="#000000")

game.paint("sky")
game.paint("hud", rect=(8, 1, 11, 1))
game.paint("hud", rect=(16, 1, 18, 2))
game.paint("moon", rect=(4, 2, 5, 3))
game.paint("cap", rect=(9, 10, 10, 10))
game.paint("face", rect=(8, 11, 11, 12))
game.paint("body", rect=(5, 13, 14, 15))
game.paint("floor", rect=(0, 16, 19, 17))

shared.figures(game)

SCREENS = [game]
