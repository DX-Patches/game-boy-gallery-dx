"""Record what each SCREEN can contain, by playing the game in PyBoy.

usage: survey.py ROM OUTDIR menus | games [PASSES [FIRST]]
  menus  scripted visit of the title, game select, every pre-game screen and the option screen
  games  play every game (A and B) with random input, 7,000 frames each with its own screen up;
         PASSES passes with other random presses each, numbered from FIRST (default 0)

Samples are sorted by the tilemap last loaded to $9800, because random play wanders between
screens. Each pass adds to what earlier passes found (state.pkl) and rewrites
OUTDIR/<screen>.json:
  bg9800 / bg9c00: {"x,y": [tile numbers seen]} for cells that showed more than one tile
  sprites: {"tile": [attr bytes seen]}; frame_done_ly; sprite_count; lcdc; frames; obp
  behind_pixels: {"x,y": 16 hex digits}: per cell, the pixels (row by row, bit 7 = left) that an
                 opaque pixel of a sprite with attribute bit 7 (behind the background) ever covered
and saves snapshots <screen>_<n>.bin: one whenever a cell shows a tile, or a sprite tile
appears, for the first time, so every combination seen exists in at least one snapshot.
"""

import sys, os, json, collections, pickle

from session import *

FRAMES = 7000  # of each game and mode in a pass, counted while its own screen is up


class Bucket:
    def __init__(self):
        self.seen = {0x9800: collections.defaultdict(set), 0x9C00: collections.defaultdict(set)}
        self.sprites = collections.defaultdict(set)
        self.done_ly = collections.Counter()
        self.nspr = collections.Counter()
        self.lcdc = collections.Counter()
        self.frames = 0
        self.shots = 0
        self.pals = collections.Counter()
        self.behind = collections.defaultdict(int)  # cell -> 64-bit pixel mask


class Sampler:
    def __init__(self, rom, outdir):
        self.rom, self.outdir = rom, outdir
        self.data = open(rom, "rb").read()
        self.state = os.path.join(outdir, "state.pkl")
        self.buckets = (
            pickle.load(open(self.state, "rb"))
            if os.path.exists(self.state)
            else collections.defaultdict(Bucket)
        )

    def start(self):
        """a fresh emulator with the hooks that tell us which screen is up"""
        r = Run(self.rom, cgb=False)
        pb = r.pb
        m = pb.memory
        st = watch_screen(r, self.data)
        st["waiting"] = False

        def vbl(_):
            st["waiting"] = False

        def wait(_):
            if not st["waiting"] and st["screen"]:
                st["waiting"] = True
                bk = self.buckets[st["screen"]]
                bk.done_ly[m[0xFF44]] += 1
                bk.nspr[m[0xD00B] // 4] += 1

        pb.hook_register(0, 0x0153, vbl, None)
        pb.hook_register(0, 0x034F, wait, None)
        r.st = st
        return r

    def sample(self, r):
        m = r.m
        name = r.st["screen"]
        if not name or m[0xFF47] != 0xE4:
            return  # skip fades and loading
        bk = self.buckets[name]
        bk.frames += 1
        bk.pals[(m[0xFF48], m[0xFF49])] += 1

        oam = m[0xFE00:0xFEA0]
        for i in range(0, 160, 4):  # every frame: which pixels could a hidden sprite ever cover?
            y, x, t, a = oam[i : i + 4]
            if not a & 0x80 or not (0 < y < 160 and 0 < x < 168):
                continue

            data = m[0x8000 + t * 16 : 0x8010 + t * 16]
            for row in range(8):
                lo, hi = data[row * 2], data[row * 2 + 1]
                Y = y - 16 + (7 - row if a & 0x40 else row)
                for col in range(8):
                    if not ((lo | hi) >> (7 - col)) & 1:
                        continue
                    X = x - 8 + (7 - col if a & 0x20 else col)
                    if 0 <= X < 160 and 0 <= Y < 144:
                        bk.behind[(X >> 3, Y >> 3)] |= 1 << (63 - ((Y & 7) * 8 + (X & 7)))
        if r.frame % 2:
            return

        new = False
        for base in (0x9800, 0x9C00):
            for i, t in enumerate(m[base : base + 0x240]):
                if t not in bk.seen[base][i]:
                    bk.seen[base][i].add(t)
                    new = True
        for i in range(40):
            y, x, t, a = m[0xFE00 + i * 4 : 0xFE04 + i * 4]
            if 0 < y < 160 and 0 < x < 168 and a not in bk.sprites[t]:
                bk.sprites[t].add(a)
                new = True

        bk.lcdc[m[0xFF40]] += 1
        if new:
            r.dump(os.path.join(self.outdir, "%s_%03d.bin" % (name, bk.shots)))
            bk.shots += 1

    def save(self):
        pickle.dump(self.buckets, open(self.state, "wb"))
        for name, bk in sorted(self.buckets.items()):
            out = {
                "sprites": {"%02X" % t: sorted(a) for t, a in sorted(bk.sprites.items())},
                "frame_done_ly": dict(sorted(bk.done_ly.items())),
                "sprite_count": dict(sorted(bk.nspr.items())),
                "lcdc": {"%02X" % k: v for k, v in bk.lcdc.items()},
                "frames": bk.frames,
                "snapshots": bk.shots,
                "obp": {"%02X/%02X" % k: v for k, v in bk.pals.items()},
                "behind_pixels": {"%d,%d" % c: "%016X" % v for c, v in sorted(bk.behind.items())},
            }
            for base, key in ((0x9800, "bg9800"), (0x9C00, "bg9c00")):
                out[key] = {
                    "%d,%d" % (i % 32, i // 32): sorted(s)
                    for i, s in sorted(bk.seen[base].items())
                    if len(s) > 1
                }

            json.dump(out, open(os.path.join(self.outdir, name + ".json"), "w"))
            ly = bk.done_ly
            print(
                "%-13s frames %5d snaps %3d | dyn cells %3d/%3d | sprite tiles %3d | "
                "max sprites %2d | work done by LY %3d | LCDC %s | OBP %s"
                % (
                    name,
                    bk.frames,
                    bk.shots,
                    len(out["bg9800"]),
                    len(out["bg9c00"]),
                    len(bk.sprites),
                    max(bk.nspr or [0]),
                    max((l for l in ly if l < 144), default=0),
                    out["lcdc"],
                    out["obp"],
                )
            )


def games(sm, passes=1, first=0):
    for n in range(first, first + passes):
        for game in GAMES:
            for mode_b in (False, True):

                def each(r):
                    sm.sample(r)
                    if r.frame % 400 == 0:
                        r.pb.button("a", 3)  # retry after game over
                    if r.frame % 2311 == 0:
                        r.pb.button("start", 3)  # pause now and then

                played, runs = play_in_game(
                    sm.start,
                    game,
                    mode_b,
                    FRAMES,
                    lambda r: r.st["screen"] == game + "_game",
                    each,
                    seed=5 + mode_b + 10 * GAMES.index(game) + 1000 * n,
                )
                print(
                    "pass %d %-8s %s: %d frames in the game over %d runs"
                    % (n, game, "B" if mode_b else "A", played, runs)
                )


def menus(sm):
    def go(r, n):
        for _ in range(n):
            r.tick(1)
            sm.sample(r)

    def tap(r, b, wait=40):
        r.pb.button(b, 4)
        go(r, wait)

    r = sm.start()
    go(r, 1500)  # sit on the title
    tap(r, "start", 200)

    for b in ["down"] * 5 + ["up"] * 5:
        tap(r, b, 60)  # walk the game list both ways
    r.pb.stop(save=False)

    for i in range(len(GAMES)):
        r = sm.start()
        go(r, 400)
        tap(r, "start", 100)
        for _ in range(i):
            tap(r, "down", 30)

        tap(r, "a", 400)  # pre-game screen, watch its animation
        for b in ("right", "left", "down", "up", "down", "down", "up", "up"):
            tap(r, b, 50)

        go(r, 900)
        tap(r, "down", 30)
        tap(r, "down", 30)
        tap(r, "a", 300)  # OPTION
        for b in (
            "right", "left", "down", "right", "left", "down", "up", "up", "right", "down", "down",
        ):
            tap(r, b, 60)

        tap(r, "a", 300)
        go(r, 200)

        # the picture left of the scores shows the MUSIC setting: see the screen with the other one
        tap(r, "down", 30)
        tap(r, "down", 30)
        tap(r, "a", 300)

        for b in ("down", "right", "down"):
            tap(r, b, 60)
        tap(r, "a", 300)
        go(r, 400)
        r.pb.stop(save=False)


if __name__ == "__main__":
    rom, outdir, what = sys.argv[1:4]
    os.makedirs(outdir, exist_ok=True)
    sm = Sampler(rom, outdir)
    if what == "games":
        games(sm, *(int(a) for a in sys.argv[4:6]))
    else:
        menus(sm)
    sm.save()
