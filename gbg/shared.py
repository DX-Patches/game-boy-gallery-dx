"""Colors and sprite defaults shared by the Game Boy Gallery screen designs."""

# what a Game Boy, a Game Boy Pocket or a Super Game Boy shows instead of the game
LOCKOUT = ["GAME BOY GALLERY DX", "", "", "THIS GAME ONLY PLAYS", "", "ON A GAME BOY COLOR."]

SKIN = "#f8c898"
INK = "#101030"
# The games keep the art's white as paper, as the Classic games of Game & Watch Gallery 2 and 3
# do, with their neutral grays where nothing is colored.
PAPER, GRAY, DARK = "#f8f8f8", "#a8a8a8", "#505050"
CLOUD, WATER = "#b0d4f8", "#3088f0"
# the light and the dark shade on the menu screens, and the screen of the Game Boy drawn there
MENU_LIGHT, MENU_DARK, PEA_GREEN = "#a0b0d0", "#284890", "#b8d890"
# Characters stay uncolored as in those games. Their light shade can't be white: some figures
# have no outline and would vanish into the paper.
FIGURE = GRAY

# each game's signature color: (strong, pastel, deep)
GAME_COLORS = {
    "ball":    ("#f8d030", "#f8e488", "#a87808"),
    "vermin":  ("#58c848", "#a8e490", "#1c7820"),
    "flagman": ("#58a8f0", "#a0d0f8", "#1c58b0"),
    "manhole": ("#f0a060", "#f8c8a0", "#b05818"),
    "cement":  ("#98b0c8", "#c4d0dc", "#486888"),
}


def figures(screen, obp0="#000000 %s %s" % (DARK, GRAY), light=FIGURE):
    """Default sprite colors: figures drawn with OBP1 keep the art's light gray, white and
    black, as Gallery 2 and 3 leave their Classic figures uncolored; sprites drawn with OBP0 keep
    their three grays."""
    # in this order: the patch gives OBP0 sprites the first OBJ palette and OBP1 sprites the second
    screen.obj("shade", obp0)
    screen.obj("figure", light + " #ffffff #000000")
    screen.sprite("shade", range(256), obp=0)
    screen.sprite("figure", range(256), obp=1)
