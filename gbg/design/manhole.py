from design import Screen
import shared

PAPER, BRICK, LINE = shared.PAPER, "#f8dc98", "#d89850"
WALLS = [range(0, 6), range(8, 12), range(14, 20)]          # cell columns, edges included
EDGES = (5, 8, 11, 14)
# columns of the edge cells where his eyes are, while he holds one of the upper two lids
EYES = {(8, c) for c in range(5)} | {(11, c) for c in range(3, 8)}
# brick lines that only the wall behind him has
SPARE_LINE = {(72, 108), (75, 125), (75, 126)}
# where his free hand covers a brick line of the empty wall
FINGERS = {(77, 64), (77, 65), (82, 64), (73, 110), (86, 108)}


class Manhole(Screen):
    """The player is drawn with tiles of his own, over the walls. His light gray and the brick
    lines are one shade of the art, and so are his eyes and the wall: told apart here by what
    the empty wall shows at the same pixel."""

    first = None

    def classify(self, frame):
        sem, m = super().classify(frame)
        if self.first is None:
            self.first = sem, m
        sem0, m0 = self.first
        for top in (7, 13):
            for y in range(top, top + 3):
                for x in range(20):
                    his = m[y][x] != m0[y][x]
                    for r in range(8):
                        for c in range(8):
                            self.pixel(sem, sem0, x, y, x * 8 + c, y * 8 + r, r, top, his)
        return sem, m

    def pixel(self, sem, sem0, x, y, X, Y, r, top, his):
        v = sem[Y][X]
        if x in (6, 7, 12, 13):
            if v in "GW":
                sem[Y][X] = "E"
            return
        inside = self.inside(X, Y, top)
        stone = y == top and r < 3
        if v in "EGW":
            eyes = his and top == 7 and y == 7 and r >= 5 and (x, X & 7) in EYES
            sem[Y][X] = "W" if eyes else "G" if inside else "E"
        elif v == "L" and x not in EDGES and (X, Y) not in SPARE_LINE:
            if stone or (his and (sem0[Y][X] != "L" or (X, Y) in FINGERS)):
                sem[Y][X] = "H"

    @staticmethod
    def inside(X, Y, top):
        """whether a pixel belongs to a wall, its dashed outline and the outline's gaps included"""
        r = Y - top * 8
        # the outline's outer edge, per row, in the edge cell (0 = the wall's own side)
        out = [5, 5, 5, 5, 4, 3, 2, 1, 1, 1, 1] + [0] * 13
        if X < 48:
            return X < 40 + out[r]
        if 64 <= X < 96:
            return 64 + (8 - out[r]) <= X < 88 + out[r]
        return X >= 112 + (8 - out[r])


game = Manhole("manhole_game")
game.paper(rect=(1, 5, 18, 6))
game.paper(rect=(0, 11, 19, 12))
game.paper("1,17 10,17 18,17")
for y in (7, 13):                                   # the gaps between the walkways
    game.paper(rect=(6, y, 7, y + 2))
    game.paper(rect=(12, y, 13, y + 2))
game.close_gaps = True                              # the brick faces have dashed outlines
for y in (8, 14):
    game.paper(rect=(1, y, 2, y + 1), region="G")
    game.paper(rect=(17, y, 18, y + 1), region="G")
    game.mark("G", [(79, y * 8 + 6), (80, y * 8 + 12)])

game.bg("sky",   E=PAPER, L=shared.GRAY, D=shared.DARK, K="#000000")
game.bg("cloud", E=PAPER, W="#ffffff", L=shared.CLOUD, K="#000000")
# the player in front of a wall's edge: the wall's lines never reach these cells
game.bg("edge",  E=PAPER, G=BRICK, W=PAPER, L=shared.FIGURE, D="#000000", K="#000000")
# blank tiles inside a wall show brick without a copy in bank 1; H: the stone and the player
game.bg("brick", first="G", G=BRICK, H=shared.FIGURE, L=LINE, D="#000000", K="#000000")
game.bg("ledge", E=PAPER, L="#c8c0b0", D="#585048", K="#000000")
# the waves are animated in place, so their tile must keep its original indexes: no foam color
game.bg("water", E=PAPER, G=PAPER, D=shared.WATER)

game.paint("sky")
game.paint("cloud", rect=(2, 3, 5, 4))
game.paint("cloud", rect=(14, 3, 17, 4))
for y in (7, 13):
    for columns in WALLS:
        game.paint("brick", rect=(columns[0], y, columns[-1], y + 2))
    for x in EDGES:
        game.paint("edge", rect=(x, y, x, y + 2))
    game.paint("ledge", rect=(0, y + 3, 19, y + 3))
    game.paint("water", rect=(5, y + 3, 8, y + 3))
    game.paint("water", rect=(11, y + 3, 14, y + 3))
shared.figures(game)

SCREENS = [game]
