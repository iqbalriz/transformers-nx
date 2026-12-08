# Transformers: The Game port: notes

This file records the port: what each step found, with its evidence. The project starts from the ultimate base
(renut_nx_ultimate_base, `E:\Ports\Xbox Recomp\renut-ultimate\base`, read-only): its SDK, app, tools, Renut renderer on
deko3d and post-codegen passes. The base's own docs (docs/*.md other than this file, docs/transformers-near-exact.md and
docs/progress-log.md) are kept as they came; Katamari's notes are the worked example.

The user's request (2026-12-09): port Transformers: The Game (415607F1) "as we did Kane & Lynch", following the base's
porting prompt (filled in as `E:\Ports\Xbox Recomp\transformers\prompt.txt`). The Switch is the main goal; work
uninterrupted, decisions written down here.

## Decisions (made without asking, as the request said)

| What | Decision | Why |
|---|---|---|
| Game files | `transformers\game` from the disc image (`Transformers - The Game (USA, Europe).iso`, 4.6 GB of files, `tools/extract_iso.py`) | the request's inputs |
| Title update | **Ported with title update #1** (`TU_10LC1VH_...0081`, content 000B0000): its only file, `default.xexp`, copied next to `default.xex` in `transformers\game` (also kept in `transformers\update`); the generator applies it ("base version 0.0.0.1, new version 0.0.1.1") | the latest code the game shipped |
| DLC | "Transformers: The Game - Unlocks Pack" (content type 2, one 9-byte file `Unlock.bonus.content`) extracted to `transformers\dlc`; the runtime installs packages from the `dlc` folder (`app/src/renut_engine/dlc_install.cpp`) | the request's inputs |
| Port folder | `transformers\transformers-nx`, a new git repo whose first commit is the base's files (the same tree kanelynch-nx started from: identical but for line endings) | the request |
| Katamari's pieces | taken out as kanelynch-nx did (its commit d37c355d, renamed), then kanelynch-nx's game-agnostic SDK and tool fixes brought in (`sdk/` whole, autopilot.py, build and run scripts) | "as we did Kane & Lynch"; the same base |
| Host binaries | `sdk/out/win-amd64` (the code generator and the PC libraries), the DXC shim's `dxc-bin` and FFmpeg's generated config copied from kanelynch-nx's build of the same SDK | same sources; saves the host build (the PC build rebuilds them) |
| `app/assets` | a junction to `transformers\game` | the manifest reads `assets/default.xex`; no second copy |
| Commits | author `Iqbalriz`, the user's GitHub noreply address | the user's port rules |
| Ryujinx data folder | `E:\Ports\Xbox Recomp\New folder\ryu-data\transformers` from kanelynch's system folders, keys and firmware (bis, system, profiles, Config.json), empty sdcard | ryu-data has no `katamari` folder; kanelynch's came from the default Ryujinx folder |

## The game (2026-12-09)

- Disc: XGD2. `default.xex` (PE name `transformers_Release.exe`): title **415607F1**, media `2A794C41`, version 0.0.0.1
  (0.0.1.1 with the title update); base `0x82000000`, entry `0x821F3C28`, image 0x950000 (9.3 MB); AES + basic
  compression.
- XDK: every static library **2.0.5426** (XAPILIB / D3D9 2.0.5426.2); **D3D9 and XAUD, not their LTCG forms**, so hooked
  Direct3D functions keep their arguments. Also XMEDIA (the movies), XMP, X3DAUD, XONLINE. Imports xam / xboxkrnl
  2.0.5759. Hexic 2 is the same XDK build (banjo-nx docs/xdk-versions.md).
- Data by kind:

| Kind | Files | Size | Notes |
|---|---|---|---|
| `TRANS.DAT` | 1 | 1,888 MB | the game's one archive |
| `.wmv` | 236 | 2.5 GB | `FMV\ENG` and `FMV\USA` (the same movies twice, e.g. `Transformers_intro.wmv` 79 MB each): XMedia, culdcept-nx's / kanelynch-nx's container |
| `.xma` | 1387 | ~195 MB | `audio\_Dialogue`, `_Music`, `_SoundFX` |
| `.cfg` | 4 | small | `audio\*.CFG` |
| update | 1 | 0.4 MB | `default.xexp` |
