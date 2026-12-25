from design import Screen
import dxmark, shared

BAND, STRIPE, INK = "#3c68d8", "#182c88", shared.INK

title = Screen("title")
title.paper("1,1 1,13")
title.bg("paper", E="#ffffff", L="#a8a8b8", D="#505068", K=INK)
title.bg("edge", W="#b8d0ff", L=BAND, D=STRIPE, K=INK)
# the logo's letter fill runs from pale yellow at the top to orange at the bottom
YELLOW, ORANGE = "#ffe468", "#ff9c18"
for row, fill in zip(range(6, 10), ("#fff8c0", YELLOW, "#ffc430", ORANGE)):
    title.bg("logo%d" % row, W=fill, L=BAND, D=STRIPE, K=INK)
# The mark wears the logo's own yellow and orange and its thin ink outline. It sits on the
# band's lower lines: on the band, and on the paper under it.
title.bg("dx", E=BAND, L=YELLOW, D=ORANGE, K=INK)
title.bg("dx_paper", E="#ffffff", L=YELLOW, D=ORANGE, K=INK)

title.paint("paper")
title.paint("edge", rect=(0, 4, 19, 11))
for row in range(6, 10):
    title.paint("logo%d" % row, rect=(0, row, 19, row))


# The band's two lower lines stop this many pixels short of the mark on each side. Its upper
# lines run up to the mark.
MARK_MARGIN, LOWER_LINES = 4, 92


def mark_cells():
    """-> (cell x, cell y, 8 rows of digits, palette) for the twelve cells under the mark.
    A stamp replaces a whole cell, so the band's own rows are drawn again around the letters."""
    mark = dxmark.gallery()
    left, top = 80 - len(mark[0]) // 2, 84
    clear = range(left - MARK_MARGIN, left + len(mark[0]) + MARK_MARGIN)

    # screen rows 80-103 in these cells: band blue, its dark stripe, its pale line, then paper
    band = "b" + "bb" + "ss" + "b" + "s" + "bbbbb" + "pp" + "ss" + "wwwwwwww"
    logo_feet = {64, 65, 66, 74, 75, 76} | set(range(86, 94))  # the logo's outline in row 80

    # Index of each color in the palettes. Under the letters there is no color left for the
    # band's lines; the two outer cells hold only the outline's edge and keep the band's palette.
    index = {
        10: ("logo7", {"b": 1, "s": 2, "ink": 3, "1": 0, "3": 3}),
        11: ("dx", {"b": 0, "p": 0, "s": 0, "1": 1, "2": 2, "3": 3}),
        12: ("dx_paper", {"w": 0, "2": 2, "3": 3}),
    }
    beside = ("edge", {"b": 1, "p": 0, "s": 2, "3": 3})

    cells = []
    for cy, inner in index.items():
        for cx in range(8, 12):
            palette, of = beside if cy == 11 and cx in (8, 11) else inner
            rows = []
            for y in range(cy * 8, cy * 8 + 8):
                row = ""
                for x in range(cx * 8, cx * 8 + 8):
                    what = "ink" if y == 80 and x in logo_feet else band[y - 80]
                    if what in "sp" and x in clear and y >= LOWER_LINES:
                        what = "b"
                    if 0 <= y - top < len(mark) and 0 <= x - left < len(mark[0]):
                        what = mark[y - top][x - left].replace("0", what)
                    row += str(of[what])
                rows.append(row)
            cells.append((cx, cy, rows, palette))
    return cells


for cx, cy, rows, palette in mark_cells():
    title.stamp(cx, cy, rows, palette)

menu = Screen("menu")
menu.paper("1,3 18,3 1,16")
menu.bg("paper", E="#ffffff", L=shared.MENU_LIGHT, D=shared.MENU_DARK, K="#000000")
menu.bg("bar", E="#ffffff", W="#ffe060", K="#000000")
menu.paint("paper")
menu.paint("bar", rect=(0, 0, 19, 1))

# every game's name wears its own color; the selected one is drawn over it with sprites
for i, (name, (strong, pastel, _)) in enumerate(shared.GAME_COLORS.items()):
    menu.bg(name, E="#ffffff", L=pastel, D=strong, K="#000000")
    menu.paint(name, rect=(1, 3 + 3 * i, 18, 4 + 3 * i))
    menu.raster(24 * (i + 1), name, L=INK, D=strong)

shared.figures(menu, obp0=INK + " #505070 #ffffff", light=shared.SKIN)

option = Screen("option")
option.paper("1,3 18,3 10,8")
option.bg("paper", E="#ffffff", L=shared.MENU_LIGHT, K="#000000")
option.bg("icon", E="#ffffff", W=shared.PEA_GREEN, L="#b0b0c0", K="#000000")
option.paint("paper")
option.paint("icon", rect=(10, 10, 13, 13))

# only the little screen is green: the rest of the Game Boy is white, down to the speaker's holes
option.mark(
    "E",
    [
        (x, y)
        for y in range(80, 112)
        for x in range(80, 112)
        if not (90 <= x < 102 and 86 <= y < 95)
    ],
)

shared.figures(option, light="#f8d030")  # the chosen items are sprites; fill them yellow

SCREENS = [title, menu, option]
