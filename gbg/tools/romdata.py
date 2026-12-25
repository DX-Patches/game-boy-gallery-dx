"""Static decoders for Game Boy Gallery's graphics data, plus the screen inventory.

usage: romdata.py ROM OUTDIR   (draws every screen as the ROM holds it, in grays)
"""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools", "dx"))


def off(bank, addr):
    return addr if addr < 0x4000 else bank * 0x4000 + addr - 0x4000


def _rle(rom, o):
    """yield bytes of the game's RLE stream starting at file offset o; its end goes to _rle.end"""
    while True:
        n = rom[o]
        o += 1
        if n == 0:
            break
        if n & 0x80:
            for _ in range(n & 0x7F):
                yield rom[o]
                o += 1
        else:
            for _ in range(n):
                yield rom[o]
            o += 1
    _rle.end = o


def decode_map(rom, bank, addr):
    """-> (tile numbers as bytes, address just past the terminator)"""
    data = bytes(_rle(rom, off(bank, addr)))
    return data, addr + (_rle.end - off(bank, addr))


def decode_tiles(rom, bank, addr):
    """-> 0x1800 bytes of 2bpp tile data; the stream has bitplane 0 of all tiles, then bitplane 1"""
    out = bytearray(0x1800)
    pos = 0
    for b in _rle(rom, off(bank, addr)):
        if pos >= 0x1801:
            break
        out[pos] = b
        pos += 2
        if pos == 0x1800:
            pos = 1
    return bytes(out)


# name: (bank, tiles addr, map addr, map destination, LCDC while shown)
SCREENS = {
    "title": (1, 0x5306, 0x6569, 0x9800, 0x93),
    "menu": (1, 0x592F, 0x6659, 0x9800, 0x93),
    "option": (1, 0x5FB0, 0x677C, 0x9800, 0x93),
    "overlay": (1, None, 0x686E, 0x9C00, 0x9B),
    "cement_pre": (2, 0x5D83, 0x7645, 0x9800, 0x93),
    "cement_game": (2, 0x6374, 0x7772, 0x9800, 0x83),
    "ball_game": (3, 0x560D, 0x60EE, 0x9800, 0x93),
    "ball_pre": (3, 0x61DF, 0x6698, 0x9800, 0x93),
    "manhole_pre": (5, 0x764B, 0x7CA4, 0x9800, 0x93),
    "manhole_game": (5, 0x62CA, 0x752B, 0x9800, 0x83),
    "flagman_pre": (6, 0x55EE, 0x6680, 0x9800, 0x93),
    "flagman_game": (6, 0x5B4F, 0x67AD, 0x9800, 0x93),
    "vermin_pre": (7, 0x5647, 0x6911, 0x9800, 0x93),
    "vermin_game": (7, 0x5B70, 0x6A3E, 0x9800, 0x83),
}
BY_MAP = {(v[0], v[2]): k for k, v in SCREENS.items()}


def fake_dump(rom, name, tiles_from=None):
    """build a render.Dump-like object for a screen straight from the ROM"""
    import render

    bank, t, m, dest, lcdc = SCREENS[name]
    if t is None:
        bank_t, t, lcdc = SCREENS[tiles_from][0], SCREENS[tiles_from][1], SCREENS[tiles_from][4] | 8
    else:
        bank_t = bank

    vram = bytearray(0x2000)
    vram[:0x1800] = decode_tiles(rom, bank_t, t)
    for i in range(0x1800, 0x2000):
        vram[i] = 0xFF
    data, end = decode_map(rom, bank, m)
    vram[dest - 0x8000 : dest - 0x8000 + len(data)] = data

    d = render.Dump.__new__(render.Dump)
    io = bytearray(0x80)
    io[0x40] = lcdc
    io[0x47] = 0xE4
    io[0x48] = 0x6C
    io[0x49] = 0xC4

    d.vram, d.oam, d.io = bytes(vram), bytes(0xA0), bytes(io)
    d.map_len, d.map_end = len(data), end
    return d


if __name__ == "__main__":
    import render

    rom = open(sys.argv[1], "rb").read()
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for name in SCREENS:
        d = fake_dump(rom, name, tiles_from="ball_game")
        render.render(d).save(os.path.join(out, name + ".png"))
        print(
            "%-10s bank %d map %04x len %4d end %04x"
            % (name, SCREENS[name][0], SCREENS[name][2], d.map_len, d.map_end)
        )
