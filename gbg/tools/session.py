"""Game Boy Gallery play sessions in PyBoy (navigation + random play)."""

import os, re, sys, random

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
from gbrun import Run
import romdata

GAMES = ["ball", "vermin", "flagman", "manhole", "cement"]
MAX_RUNS = 20


def tap(r, btn, wait=12):
    r.pb.button(btn, 4)
    r.tick(wait)


def to_pregame(r, game):
    r.tick(400)
    tap(r, "start")
    r.tick(60)
    for _ in range(GAMES.index(game)):
        tap(r, "down")
    tap(r, "a")
    r.tick(170)


def choose_game_b(r):
    """from the screen before a game: Game B is chosen on the option screen, which comes back to
    the same screen with the cursor on START"""
    tap(r, "down")
    tap(r, "down")
    tap(r, "a")
    r.tick(90)
    tap(r, "right")
    tap(r, "down")
    tap(r, "down")
    tap(r, "a")
    r.tick(220)  # a press during the fade back is lost


def start_game(r, game, mode_b=False):
    to_pregame(r, game)
    if mode_b:
        choose_game_b(r)
    tap(r, "a")
    r.tick(150)


def random_play(r, frames, seed=1, each=None):
    """press random buttons; each(r) is called every frame"""
    rng = random.Random(seed)
    held = None
    for f in range(frames):
        if f % 6 == 0:
            if held:
                r.pb.button_release(held)
                held = None
            b = rng.choice(["left", "right", "a", "b", "left", "right", "up", "down", None, None])
            if b:
                r.pb.button_press(b)
                held = b

        r.tick(1)
        if each:
            each(r)
    if held:
        r.pb.button_release(held)


def watch_screen(r, data):
    """-> a dict whose "screen" is kept at the name (romdata.SCREENS) of the tilemap the original
    ROM last loaded to $9800; data = that ROM's bytes"""
    st = {"screen": None}
    pb, m = r.pb, r.m

    def onmap(_):
        rf = pb.register_file
        if (rf.B << 8 | rf.C) == 0x9800:
            st["screen"] = romdata.BY_MAP.get((m[0xD009], rf.HL))

    for mt in re.finditer(rb"\xcd\x3a\x09", data):
        o = mt.start()
        b = o // 0x4000
        pb.hook_register(b, o if b == 0 else 0x4000 + o % 0x4000, onmap, None)
    return st


def palette_screens(symfile):
    """-> {(bank, address): screen name}: where a build keeps each screen's colors"""
    found = re.findall(r"^(\w\w):(\w{4}) Pal_(\w+)$", open(symfile).read(), re.M)
    return {(int(bank, 16), int(addr, 16)): name for bank, addr, name in found}


def engine_screen(m, screens):
    """the screen whose colors the patched ROM's engine holds now (its hDataBank and hPalettes)"""
    return screens.get((m[0xFF80], m[0xFF81] | m[0xFF82] << 8))


def play_in_game(new_run, game, mode_b, frames, in_game, each=None, seed=1, after=None):
    """Random play of one game until its own screen (in_game(r)) has been up for `frames` frames.
    Random play can leave a game through EXIT after a game over; then new_run() gives a fresh
    emulator, at most MAX_RUNS times. each(r) runs every frame, after(r) before an emulator stops.
    -> (frames with the game's screen up, emulators used)"""
    played = runs = 0
    while played < frames and runs < MAX_RUNS:
        r = new_run()
        start_game(r, game, mode_b)
        runs += 1
        here = [0]

        def every(r):
            here[0] += bool(in_game(r))
            if each:
                each(r)

        chunk = 0
        while played + here[0] < frames:
            before = here[0]
            random_play(r, 300, seed=seed + 100 * runs + chunk, each=every)
            chunk += 1
            if here[0] == before:
                break

        played += here[0]
        if after:
            after(r)
        r.pb.stop(save=False)
    return played, runs
