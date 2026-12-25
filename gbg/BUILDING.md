# Building Game Boy Gallery DX

The build reads the original ROM, assembles the color engine with RGBDS, compiles the screen designs, and writes the patched ROM (`gbg-dx.gbc`) and both patches to `project-data/gbg/build/`. Run the commands from the repository's root folder.

1. Install [RGBDS](https://rgbds.gbdev.io/) (`rgbasm` and `rgblink`), Python 3, [Pillow](https://python-pillow.org/), and [PyBoy](https://github.com/Baekalfen/PyBoy). The patch was built with RGBDS 1.0.4 and PyBoy 2.9.0.
2. Record what each screen can show. This runs the game in PyBoy, the menus by script and every game with random input, and takes about 10 minutes. Run the two passes one after the other, starting from an empty folder:

   ```sh
   python3 gbg/tools/survey.py path/to/rom.gb project-data/gbg/screens menus
   python3 gbg/tools/survey.py path/to/rom.gb project-data/gbg/screens games
   ```

   Put the ROM's path in quotes if its file name has spaces or parentheses.

   The recording decides part of the ROM. Where a design colors parts of a tile differently, the build makes a recolored copy of that tile, and only for a place where the recording showed it. The random input uses fixed seeds, so the same two commands give the same recording and the same ROM. A tile that the recording never saw in some place still appears there as the game drew it, in that place's colors.

3. Build:

   ```sh
   python3 gbg/build.py path/to/rom.gb
   ```

The build stops with a list of problems if a design would show wrong pixels in any recorded frame, change which pixels of a sprite the background hides, or freeze a tile the game animates. It also applies each patch to the original ROM and compares the result with the ROM it built.
