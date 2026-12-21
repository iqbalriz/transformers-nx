<p align=center><img src="docs/icon.jpg" width=256 alt=""></p>

<h1 align=center>transformers-nx</h1>

<p align=center>Transformers: The Game (Xbox 360) on the Nintendo Switch, as homebrew.<br>
Version 1.3.0 by Iqbalriz.</p>

## Install

Use the web installer with your own copy of the game (the disc, as an `.iso` or its extracted folder) and Title
Update 1; the DLC "Unlocks Pack" is optional:
**https://iqbalriz.github.io/transformers-nx-installer/**

It makes the whole `switch/transformers-nx/` folder for your SD card, in your browser: nothing is uploaded. The NRO
alone is on the [releases page](https://github.com/iqbalriz/transformers-nx/releases), for updating an installed copy.

## Features

- The game with Title Update 1 (required: the port is recompiled from the updated code) and the Unlocks Pack when
  you have it.
- A native Switch renderer (Renut on deko3d): the 3D image at 1280x720 handheld and docked, up to 60 frames a second
  (the game's own cap is 30). About 56 fps in gameplay and 60 in the menus, handheld. The post-processing is drawn at
  the Xbox 360's own 8 bits, its bloom included. MSAA and SMAA are there, off by default (the Xbox 360 used 2x MSAA;
  `msaa_level = 2` gives it back at a GPU cost).
- The game menu (hold A+B+X+Y+L+R): language, frame cap, resolution and dynamic resolution for each mode, MSAA and SMAA,
  brightness, crowd density, frame generation, rumble, the button layout, sideways Joy-Cons and the menu's own look.
  Its **Cheats / 金手指** tab carries the four toggles from the Xbox 360 XYZEngine trainer (Demi God Mode, Instant Kill,
  No Reload + Inf Ammo, Infinite Nitro), adapted from TU0 to this port's TU1 code. The menu has Simplified and
  Traditional Chinese text and embeds the GameHan 16 px Hei Chinese UI face for Chinese languages / CJK fallback
  (`menu_font` still defaults to `System`). Select `简体中文` or `繁體中文` for the menu's language and restart;
  the menu keeps Chinese even though the game title itself falls back to English. See
  [docs/transformers-cheats-zh.md](docs/transformers-cheats-zh.md).
- **Chinese font credit:** [GameHanFont](https://github.com/kiler398/GameHanFont) © 2026 kx, used under the SIL Open
  Font License 1.1; see [the bundled license](app/resources/GameHanFont-16px-hei.LICENSE.txt).
- **Crowd density** (100 / 75 / 50 / 25 %, default 100 %: as on the Xbox 360): fewer pedestrians in the open world's
  streets, a little less work for the CPU (40 % gave about 4.5 % more frames on the console).
- **Frame generation (LSFG)**, off by default: one generated frame between each two real ones, from
  [blacklight_reswitch](https://github.com/lemasterxar5/blacklight_reswitch)'s LSFG on deko3d. 30 x2 / 25 x2 / 20 x2
  hold the game at 30, 25 or 20 real frames and show twice that; 25 x2 suits this game's open world (about 25 real
  and 52 shown on the console). It needs a shader cache made from **your own copy of `Lossless.dll`** (Lossless
  Scaling): the installer makes it in your browser when you give it the DLL. Fast motion and the HUD can show
  artifacts; it pauses while the game menu is open.
- Smaller on the SD card: the movies as H.265 (played by the Switch's video hardware) when the installer re-encodes
  them, and the game's files LZ4-packed. Without the re-encode, the original movies play exactly as the game's own
  decoder shows them.
- Built with PGO and LTO, trained on a console play session; the game's code recompiled with the ultimate base's
  optimisations (machine copies of the hot functions, checked exact on the PC) and this game's own memory prefetch and
  run-ahead rules; logging off.
- Every shader in the game's own shader archive (`TRANS.DAT`'s `shaders.pak`, unpacked by
  `tools/transformers_trans_dat.py`) is carried in the NRO, with those the game compiles itself that play has met, so
  the later maps are drawn whole too.

## Building

This repository holds no game files: the build makes the recompiled code and the shaders from your own copy.
See [docs/building.md](docs/building.md) (the base's build, which this port follows); every finding of this port is in
[docs/transformers-notes.md](docs/transformers-notes.md), and its day-by-day log in
[docs/progress-log.md](docs/progress-log.md).

## Credits

- **Iqbalriz**: this port.
- **ChanseyIsTheBest**: the base it is built on,
  [renut_nx_ultimate_base](https://github.com/ChanseyIsTheBest/renut_nx_ultimate_base), and the ports whose fixes and
  tools it carries ([docs/ultimate-fixes.md](docs/ultimate-fixes.md)), among them
  [culdcept-nx](https://github.com/ChanseyIsTheBest/culdcept-nx) (the WMV movie hook and its H.265 path) and
  [pgr3-nx](https://github.com/ChanseyIsTheBest/pgr3-nx) (the installer's shaders and README).
- **[lemasterxar5](https://github.com/lemasterxar5/blacklight_reswitch)**: the LSFG frame generation of
  blacklight_reswitch 1.2.0 (its deko3d present code and installer step, from
  [celosia-nx](https://github.com/lemasterxar5/celosia-nx)), and the crowd density idea; **PalindromicBreadLoaf**:
  lsfg-deko3d (through [Cemu-nx](https://github.com/NaGaa95/Cemu-nx)).
- **[kanelynch-nx](https://github.com/iqbalriz/kanelynch-nx)** and its installer: the movie hook as this port uses it,
  and the installer's fixes.
- **reNut and [masterspike52](https://github.com/masterspike52/reNut)**: Renut's Direct3D-level renderer (reused with
  its author's permission).
- **[Tom Clay](https://github.com/rexglue/rexglue-sdk)**: the ReXGlue SDK, built on the work of the
  **[Xenia](https://xenia.jp)** team.
- **[StevensND](https://github.com/StevensND/nfsmw-nx)**, **[nebadasSwifty](https://github.com/nebadasSwifty/masseffect-nx)**,
  **[hedge-dev](https://github.com/hedge-dev/XenosRecomp)**, **[plume](https://github.com/renderbag/plume)**,
  **[deko3d](https://github.com/devkitPro/deko3d)** and **[uam](https://github.com/devkitPro/uam)** by fincs,
  **[devkitPro](https://devkitpro.org)**, **[switchbrew](https://github.com/switchbrew/libnx)**,
  **[KhronosGroup](https://github.com/KhronosGroup/SPIRV-Cross)**, **[FFmpeg](https://ffmpeg.org)**, and the other
  libraries in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Legal

No affiliation with Hasbro, Activision, Traveller's Tales, Microsoft or Nintendo. Transformers is a trademark of
Hasbro; Transformers: The Game is published by Activision. You must provide your own legally obtained copy of the game.
Running homebrew requires custom firmware, which violates Nintendo's terms of service and can get a console banned.

The source code is under the GPL-3.0 License ([LICENSE](LICENSE)), like the ports it builds on; the SDK keeps its
BSD-3-Clause license ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
