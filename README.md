# Game Boy Gallery DX

A Game Boy Color colorization of *Game Boy Gallery*, Nintendo's 1995 collection of five Game & Watch games for the Game Boy, released in Europe and Australia. This patch adds color to the menus and to all five games. The patched game plays on a Game Boy Color only. This is an IPS and BPS patch for the original ROM.

<p align="center"><img src="gbg/images/title.png" width="320" height="288" alt="The title screen: GAMEBOY GALLERY in yellow-to-orange letters on a blue band, with a small DX mark in the same yellow and orange, outlined like the letters, between the band's two lower lines."></p>

## Screenshots

<p align="center">
  <img src="gbg/images/vermin.png" width="320" height="288" alt="Vermin: a gray figure with two mallets under green trees, above a row of turnips and a brown mole."><br>
  <em>Vermin, with green trees above the turnips and a brown mole.</em>
</p>

<p align="center">
  <img src="gbg/images/flagman.png" width="320" height="288" alt="Flagman: a gray figure on a green pipe in a blue sea, beside a column of five blue signs."><br>
  <em>Flagman on a green pipe in a blue sea, beside the five signs.</em>
</p>

<p align="center">
  <img src="gbg/images/cement.png" width="320" height="288" alt="Cement Factory: orange hoppers, blue buckets, and two yellow trucks with gray drivers."><br>
  <em>Cement Factory, with orange hoppers, blue buckets and two trucks.</em>
</p>

## Patching

1. Find your own copy of the ROM.
   - File: `Game Boy Gallery - 5 Games in 1 (Europe, Australia) (SGB Enhanced).gb`
   - CRC32: `263FD152`
   - SHA-1: `07b6174a413858f84bfc480169945c7fd1a372b9`
2. Download `gbg-dx.bps` or `gbg-dx.ips` from the [latest release](https://github.com/DX-Patches/game-boy-gallery-dx/releases/latest). Use the BPS patch if your patcher supports it.
3. Apply it with a patcher, such as [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) in a browser or [Floating IPS](https://github.com/Alcaro/Flips). The BPS patch refuses a ROM that isn't the one above. The IPS patch doesn't check.
4. Check the result. The build names it `gbg-dx.gbc`. The current build has CRC32 `69C23196` and SHA-1 `ee14a9bc684f6d3481b261fdb6f7274542192f72`.

## Playing

The patched ROM is 256 KB, twice the size of the original, and still uses the MBC1 mapper. It needs a Game Boy Color, or an emulator or flash cart that runs Game Boy Color games. A Game Boy Advance plays Game Boy Color games too.

## Building

To build the patch yourself, see [BUILDING.md](gbg/BUILDING.md).

## Credits

- **Game Boy Gallery** by Nintendo
- **RGBDS** by gbdev, the assembler and linker
- **mGBA** by endrift, the emulator it was tested in
- **PyBoy** by Mads Ynddal, the emulator that records the game's screens

## License

Game Boy Gallery DX is free software under the [GNU General Public License, version 3 or later](LICENSE).

Game Boy Gallery DX isn't affiliated with Nintendo.

---

*This project was made with AI assistance. For more information, see [my AI usage statement](https://github.com/cmyksoda/cmyksoda/blob/main/AI_USAGE.md).*
