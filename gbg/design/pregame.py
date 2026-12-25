from design import Screen
import shared

SCREENS = []
for name, (strong, _, _) in shared.GAME_COLORS.items():
    s = Screen(name + "_pre")
    s.paper("1,1 1,12 18,12")
    s.bg("paper",  E="#ffffff", L=shared.MENU_LIGHT, D=shared.MENU_DARK, K=shared.INK)
    s.bg("banner", E="#ffffff", L=strong, K=shared.INK)
    # the little Game Boy gets a pea-green screen
    s.bg("icon",   E="#ffffff", W=shared.PEA_GREEN, L="#c0c0cc", D="#202030", K="#202030")

    s.paint("paper")
    s.paint("banner", rect=(1, 3, 18, 7))
    s.paint("icon", rect=(1, 8, 4, 11))

    # the screen's frame and the menu box's border wear the color behind the game's name
    s.bg("frame", E="#ffffff", K=strong)
    for rect in ((0, 0, 19, 0), (0, 17, 19, 17), (0, 0, 0, 17), (19, 0, 19, 17)):
        s.paint("frame", rect=rect)
    for rect in ((4, 13, 15, 13), (4, 13, 4, 16), (15, 13, 15, 16)):
        s.paint("frame", rect=rect)

    shared.figures(s, light=shared.MENU_LIGHT)  # the unselected letter is a sprite in this tone
    SCREENS.append(s)
