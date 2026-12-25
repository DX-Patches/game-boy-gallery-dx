from design import Screen
import shared

PAPER = shared.PAPER
LEAF, GREEN = "#80d850", "#30a030"
BARK, SAND = "#b07840", "#e0b870"

game = Screen("vermin_game")
game.paper("2,2 10,2")
game.paper("3,6 9,6 16,8 0,8 19,8", region="F")              # the air under the trees
game.paper("1,12 5,12 9,12 13,12 18,12", region="G")         # the vegetable patch
game.bg("sky",    E=PAPER, L=shared.GRAY, D=shared.DARK, K="#000000")
# the rails and the leaves' first lines: one dark gray in the art, in the same cells
game.bg("rail",   E=PAPER, L=GREEN, D=shared.DARK, K="#000000")
game.bg("green",  F=PAPER, G=PAPER, L=LEAF, D=GREEN, K="#000000")
# holds the bush in front of the left trunk, too
game.bg("trunk",  F=PAPER, L=BARK, D=GREEN, K="#000000")
game.bg("path",   F=PAPER, L=SAND, D=GREEN, K="#000000")
# K stays black in every palette that touches the screen frame
game.bg("turnip", G=PAPER, W="#ffffff", L="#e0a0d0", D="#286820", K="#000000")
game.bg("soil",   G=PAPER, L="#c08848", D="#805020", K="#000000")

game.paint("sky")
game.paint("rail", rect=(0, 4, 19, 4))
game.ink("L", [(x, y) for x in range(3, 157) for y in (37, 38, 39)], of="D")
game.paint("green", rect=(0, 5, 19, 9))
game.paint("trunk", cells="6,8 14,7 14,8 14,9")
game.paint("path", rect=(0, 10, 19, 10))
game.paint("trunk", cells="6,9")

# the bushes' light gray dots, white like their other highlights
game.ink("W", "7,77 3,78 15,77 45,79 42,80 55,77 149,79 146,80 155,78")

game.paint("green", rect=(0, 11, 19, 11))
game.paint("soil", rect=(0, 12, 19, 17))
for x in (3, 7, 11, 15):
    game.paint("turnip", rect=(x, 12, x + 1, 13))

shared.figures(game)

# the right trunk's foot: no palette has room for both its brown and the path's sand
game.obj("bark", BARK + " #ffffff #000000")
game.cover("bark", 1, of="L", rect=(113, 80, 118, 84))

SCREENS = [game]
