"""Loads the screen designs in gbg/design/ and compiles them against the ROM and the snapshots."""

import glob, importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# scripts that import this find tools/dx and gbg/tools through it, so they import it first
for p in (os.path.join(HERE, "..", "tools", "dx"), os.path.join(HERE, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)
import design, render, romdata, shared

SNAPSHOTS = os.path.join(HERE, "..", "project-data", "gbg", "screens")


def frames_for(rom, name):
    """the pristine screen from the ROM, then every snapshot the survey filed under it"""
    first = romdata.fake_dump(rom, name, tiles_from="ball_game")
    out = [first]

    for p in sorted(glob.glob(os.path.join(SNAPSHOTS, name + "_*.bin"))):
        d = render.Dump(p)
        if d.io[0x40] & 0x10 != first.io[0x40] & 0x10:
            raise SystemExit("%s uses another tile addressing mode than %s" % (p, name))
        out.append(d)
    return out


def load_designs():
    screens = {}
    for path in sorted(glob.glob(os.path.join(HERE, "design", "*.py"))):
        spec = importlib.util.spec_from_file_location("design_" + os.path.basename(path)[:-3], path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        for s in mod.SCREENS:
            screens[s.name] = s
    return screens


def box(game):
    """the pause and game over box's colors: its frame and dim text in the game's own color"""
    strong, _, deep = shared.GAME_COLORS[game]
    return dict(E="#f8f8f0", L=strong, D=deep, K="#000000")


def compile_all(rom, only=None):
    """-> {name: compiled Screen} for every screen that has its own palettes (not the overlay)"""
    designed = load_designs()
    out = {}

    for name in romdata.SCREENS:
        if name == "overlay" or (only and name not in only):
            continue
        if name not in designed:
            raise SystemExit("no design for screen %s in gbg/design/" % name)

        s = designed[name]
        # the pause / game over box is drawn from a second tilemap that always uses palette 7
        if name.endswith(("_pre", "_game")):
            if len(s.bgpals) > 7 and s.bgpals[7] is not None and s.bgpals[7].name != "box":
                raise SystemExit(
                    "%s: BG palette 7 is reserved for the box, found %s" % (name, s.bgpals[7].name)
                )
            if len(s.bgpals) < 8 or s.bgpals[7] is None:
                s.bg("box", slot=7, **box(name.split("_")[0]))

        s.frames = frames_for(rom, name)
        survey = os.path.join(SNAPSHOTS, name + ".json")
        if os.path.exists(survey):
            masks = json.load(open(survey)).get("behind_pixels")
            if masks is not None:
                s.behind_pixels = {
                    tuple(int(v) for v in cell.split(",")): [
                        [int(bits, 16) >> (63 - (r * 8 + c)) & 1 == 1 for c in range(8)]
                        for r in range(8)
                    ]
                    for cell, bits in masks.items()
                }

        out[name] = s.compile(s.frames)
    return out
