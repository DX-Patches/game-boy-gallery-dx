#!/usr/bin/env python3
"""Build Game Boy Gallery DX from the original ROM.

usage: build.py ORIGINAL_ROM [OUTDIR]     (default OUTDIR: project-data/gbg/build)
Writes gbg-dx.gbc plus gbg-dx.ips / gbg-dx.bps patches against the original ROM.
"""

import os, subprocess, sys, zlib

import designs, romdata, shared
import lockout, pal, patchfmt
from rombuild import db, fix_checksums, rle, tile_bytes

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_CRC = 0x263FD152
NEW_SIZE = 0x40000
FIRST_BANK = 8
MAX_COVERS = 2  # sprites of our own on one screen, kept in HRAM
ENGINE_ROOM = 0x280  # bytes kept free at the start of each data bank for the engine code


def tile_address(n, lcdc):
    return 0x8000 + n * 16 if lcdc & 0x10 or n >= 128 else 0x9000 + n * 16


def cover_bytes(s):
    """-> how many bytes come next, then each cover as an entry of the sprite list"""
    assert len(s.covers) <= MAX_COVERS, "the engine keeps %d covers" % MAX_COVERS
    sprites = b"".join(
        bytes([c.y + 16, c.x + 8, i, 8 | c.palette]) for i, c in enumerate(s.covers)
    )
    return bytes([len(sprites)]) + sprites


def screen_asm(name, s):
    """-> (assembly text, size estimate) for one screen's record and data"""
    _, tiles, _, dest, lcdc = romdata.SCREENS[name]
    # the patch sets a sprite's palette as the game writes it, from the shade set alone
    if s.objpals and set(s.sprite_table) != {0x10}:
        sys.exit(
            "%s: sprites drawn with OBP0 must use the first OBJ palette and sprites drawn with "
            "OBP1 the second, whatever their tile" % name
        )

    pals = pal.palette_set_bytes(s.bg_colors, s.obj_colors)
    attr = rle(bytes(v for row in s.attr for v in row))
    if s.covers and lcdc & 0x10:
        sys.exit("%s: its background uses the tiles the covers are stored in" % name)
    t = [
        "Screen_%s:\n"
        "    dw Pal_%s\n"
        "    dw %s\n"
        "%s"
        "    dw Cells_%s\n"
        "    dw $%04X\n"
        "    dw Tiles_%s\n"
        "    dw $%04X\n"
        "    dw Attr_%s\n"
        % (
            name, name,
            "Raster_" + name if s.rasters else "0",
            db(cover_bytes(s)),
            name, tiles, name, dest, name,
        )
    ]

    if s.rasters:
        assert len(s.rasters) == 5, "the engine expects one highlight row per game"
        t.append("Raster_%s:\n" % name)
        for line, pname, colors in s.rasters:
            p = s.bgpals[s.palette_index(pname)]
            assert (p.where["L"], p.where["D"]) == (1, 2), (
                "raster colors must sit at indexes 1 and 2"
            )
            both = lambda c: bytes(b for v in c for b in (v & 255, v >> 8))
            t.append(
                "    db %d, $%02X\n%s%s"
                % (
                    line,
                    0x80 | (s.palette_index(pname) * 8 + 2),
                    db(both([colors["L"], colors["D"]])),
                    db(both(p.colors[1:3])),
                )
            )

    t.append("Cells_%s:\n    db %d\n" % (name, len(s.patches)))
    for (x, y), n in sorted(s.patches.items()):
        t.append("    dw $%04X\n    db $%02X\n" % (dest + y * 32 + x, n))

    t.append("Pal_%s:\n%s" % (name, db(pals)))
    t.append("Tiles_%s:\n    db %d\n" % (name, len(s.bank1) + len(s.covers)))
    for n, px in sorted(s.bank1.items()):
        t.append("    dw $%04X\n%s" % (tile_address(n, lcdc), db(tile_bytes(px))))
    for i, c in enumerate(s.covers):
        t.append("    dw $%04X\n%s" % (0x8000 + i * 16, db(tile_bytes(c.rows))))

    t.append("Attr_%s:\n%s" % (name, db(attr)))

    return "".join(t), (
        15 + len(pals) + 2 + 3 * len(s.patches) + 18 * len(s.bank1) + len(attr)
        + 10 * len(s.rasters) + 1 + 22 * len(s.covers)
    )


def overlay_asm():
    _, _, _, dest, _ = romdata.SCREENS["overlay"]
    attr = rle(bytes([7]) * 0x400)
    return (
        "Screen_overlay:\n"
        "    dw 0\n"
        "    dw 0\n"
        "    db 0\n"
        "    dw NoCells\n"
        "    dw 0\n"
        "    dw 0\n"
        "    dw $%04X\n"
        "    dw Attr_overlay\n"
        "NoCells:\n"
        "    db 0\n"
        "Attr_overlay:\n"
        "%s" % (dest, db(attr))
    ), 16 + len(attr)


def main():
    src = sys.argv[1]
    out = (
        sys.argv[2]
        if len(sys.argv) > 2
        else os.path.join(HERE, "..", "project-data", "gbg", "build")
    )
    os.makedirs(out, exist_ok=True)

    orig = open(src, "rb").read()
    if zlib.crc32(orig) != BASE_CRC:
        sys.exit("wrong ROM: expected CRC32 %08X" % BASE_CRC)

    rom_path = os.path.join(out, "gbg-dx.gbc")
    if os.path.exists(rom_path):
        os.remove(rom_path)  # a failed build must not leave a stale ROM to test
    base = os.path.join(out, "base.gb")
    open(base, "wb").write(orig + b"\xff" * (NEW_SIZE - len(orig)))

    parts = [("overlay",) + overlay_asm()]
    screens = designs.compile_all(orig)
    for name, s in screens.items():
        parts.append((name,) + screen_asm(name, s))

    banks = [[]]
    room = 0x4000 - ENGINE_ROOM
    for name, text, size in parts:
        if size > room:
            banks.append([])
            room = 0x4000 - ENGINE_ROOM
        banks[-1].append((name, text))
        room -= size

    with open(os.path.join(out, "generated.inc"), "w") as f:
        f.write("DEF DX_FIRST_BANK EQU %d\n" % FIRST_BANK)
        f.write("DEF DX_LAST_BANK EQU %d\n" % (FIRST_BANK + len(banks) - 1))
        f.write("DEF FLAGMAN_PIPE EQU %d\n" % screens["flagman_game"].palette_index("pipe"))
        f.write("DEF FADE_STATES EQU %d\n" % len(pal.FADE_BGP))
        f.write("DEF CEMENT_SLEEVE_Y EQU %d\n" % (screens["cement_game"].covers[0].y + 16))
        f.write(
            "MACRO fade_bgp_values\n    db %s\nENDM\n"
            % ", ".join("$%02X" % v for v in pal.FADE_BGP)
        )

    run = lambda *a: subprocess.run(a, check=True)
    srcdir = os.path.join(HERE, "src")
    objs = []

    for i, screens in enumerate(banks):
        bank = FIRST_BANK + i
        bdir = os.path.join(out, "bank%d" % bank)
        os.makedirs(bdir, exist_ok=True)

        with open(os.path.join(bdir, "data.inc"), "w") as f:
            f.write("ScreenTable:\n")
            for name, _ in screens:
                f.write(
                    "    db %d\n    dw $%04X\n    dw Screen_%s\n"
                    % (romdata.SCREENS[name][0], map_end(orig, name), name)
                )
            f.write("    db $FF\n\n" + "\n".join(text for _, text in screens))

        objs.append(os.path.join(out, "engine%d.o" % bank))
        engine = os.path.join(srcdir, "engine.asm")
        includes = ["-I", out, "-I", bdir, "-I", srcdir]
        run("rgbasm", "-D", "DX_BANK=%d" % bank, *includes, "-o", objs[-1], engine)

    with open(os.path.join(out, "lockout_data.inc"), "w") as f:
        f.write(lockout.data(shared.LOCKOUT))

    objs.append(os.path.join(out, "hooks.o"))
    includes = ["-I", out, "-I", srcdir, "-I", os.path.join(HERE, "..", "tools", "dx")]
    run("rgbasm", *includes, "-o", objs[-1], os.path.join(srcdir, "hooks.asm"))
    run("rgblink", "-O", base, "-o", rom_path, "-n", os.path.join(out, "gbg-dx.sym"), *objs)

    rom = bytearray(open(rom_path, "rb").read())
    assert len(rom) == NEW_SIZE, len(rom)
    fix_checksums(rom)
    open(rom_path, "wb").write(rom)
    rom = bytes(rom)

    for ext, make, apply in (
        ("ips", patchfmt.ips, patchfmt.apply_ips),
        ("bps", patchfmt.bps, patchfmt.apply_bps),
    ):
        patch = make(orig, rom)
        assert apply(orig, patch) == rom, ext + " patch does not reproduce the ROM"
        open(os.path.join(out, "gbg-dx." + ext), "wb").write(patch)

    print(
        "built %s  crc32 %08X  data banks %d-%d"
        % (rom_path, zlib.crc32(rom), FIRST_BANK, FIRST_BANK + len(banks) - 1)
    )


def map_end(rom, name):
    bank, _, mp, _, _ = romdata.SCREENS[name]
    return romdata.decode_map(rom, bank, mp)[1]


try:
    main()
except designs.design.DesignError as e:  # a design mistake: the message is the whole story
    sys.exit("design error: %s" % e)
