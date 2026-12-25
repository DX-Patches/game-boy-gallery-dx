from design import Screen
import shared

PAPER = shared.PAPER
YELLOW = "#f8d030"

game = Screen("cement_game")
game.paper("1,1 1,5 18,5 1,12 18,12")
game.bg("hud",    E=PAPER, L=shared.GRAY, D=shared.DARK, K="#000000")
game.bg("steel",  E=PAPER, L="#a0b8d0", D="#507090", K="#000000")
# F: the drivers, where they share a cell with their yellow truck
game.bg("hazard", E=PAPER, W=YELLOW, L=YELLOW, D="#000000", K="#000000", F=shared.FIGURE)
game.bg("hopper", E=PAPER, W="#ffffff", L="#c0c8d0", D="#e86820", K="#000000")
game.bg("bucket", E=PAPER, W="#ffffff", L="#a0c0d8", D="#3878b0", K="#000000")
game.bg("truck",  E=PAPER, W="#ffffff", L=YELLOW, D=shared.DARK, K="#000000")
game.bg("ground", E=PAPER, L="#c8a060", D="#806030", K="#000000")

game.paint("hud")

game.paint("steel", rect=(8, 1, 11, 16))
for y in (8, 11):
    game.paint("steel", rect=(4, y, 7, y))
    game.paint("steel", rect=(12, y, 15, y))
game.paint("steel", rect=(4, 12, 7, 15))
game.paint("steel", rect=(12, 12, 15, 16))
game.paint("steel", rect=(6, 6, 7, 10))
game.paint("steel", rect=(14, 6, 14, 7))

game.paint("hopper", rect=(4, 3, 7, 5))
game.paint("hopper", rect=(6, 1, 7, 2))
game.paint("hopper", rect=(12, 0, 13, 3))
game.paint("hopper", rect=(12, 3, 15, 5))
game.paint("hopper", cells="14,2")

for x0 in (1, 15):
    for y in (6, 9):
        game.paint("bucket", rect=(x0, y, x0 + 3, y + 1))

game.paint("steel", rect=(12, 5, 13, 5))
game.paint("steel", rect=(7, 1, 7, 1))

game.paint("truck", rect=(0, 12, 3, 15))
game.paint("truck", rect=(16, 12, 19, 15))

# The drivers. Once cement hits one, the game shows his truck without him: the yellow keeps the
# art's own index in the shared cells, so that these tiles need no copy.
for x in (0, 1, 18, 19):
    game.paint("hud", rect=(x, 12, x, 14))
game.paint("hazard", cells="1,13 1,14 18,13 18,14")

HANDS = [(8, 114), (9, 114), (8, 115), (9, 115), (8, 116)]
for x, y in [(x, y) for y in range(104, 112) for x in range(8, 13)] + HANDS:
    game.ink("F", [(x, y), (159 - x, y)])
for x, y in [(x, y) for y in range(104, 112) for x in range(8, 16)] + [(15, 117), (15, 118)]:
    game.mark("E", [(x, y), (159 - x, y)])

game.paint("ground", rect=(0, 16, 19, 17))
game.paint("steel", rect=(5, 16, 13, 16))
game.paint("steel", cells="7,0")
game.paint("hazard", rect=(8, 0, 11, 0))
game.paint("hazard", rect=(8, 17, 11, 17))

shared.figures(game)

# The drivers' sleeves, a fifth color in their cells; hooks.asm hides one while its driver is away.
for x in (8, 144):
    game.cover("shade", 2, of="D", rect=(x, 107, x + 7, 113))

SCREENS = [game]
