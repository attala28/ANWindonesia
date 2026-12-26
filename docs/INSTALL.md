# Installing Indonesia Localization

## Requirements

- GTA 6 on Windows x64 with a PC port/launcher.
- `release\winmm.dll` (Ultimate ASI Loader 10.1.4 x64) and `release\ANWindonesia_v1.2.0.asi`.

## Installation steps

1. **Close the game completely** (a running game can lock files).
2. Copy `release\winmm.dll` and `release\ANWindonesia_v1.2.0.asi` into the game/launcher folder (the folder that contains the `.exe`).
   - If the game folder already has an original `winmm.dll`, back it up and rename it to `winmmHooked.dll` first (supported by Ultimate ASI Loader).
   - Keep the `.asi` extension. Ultimate ASI Loader loads `.asi` files from the game root folder or from `scripts\`, `plugins\`, or `update\`.
3. Launch the game through your port/launcher.

The method does not depend on a `mods` folder, so it works across Windows x64 ports/launchers that load the game from the `.exe` folder.

## Verifying success

Signs the mod is active:

- Pause menu: **Peta / Game / Store / Bantuan / Photo Studio / Settings**.
- Bottom prompts: **PILIH / KEMBALI**.
- Story recap: **RINGKASAN CERITA** / **FENG SHUI** with Indonesian narration.
- NPC dialogue: Indonesian slang that fits the character; police and military dialogue uses formal Indonesian.

A small number of texts (official names, handles, emoji, song titles) are kept as-is on purpose.

File integrity check (optional):

```powershell
Get-FileHash -Algorithm SHA256 release\ANWindonesia_v1.2.0.asi
Get-FileHash -Algorithm SHA256 release\winmm.dll
# expected:
# 09c966e8a5bd888ff20cc36d1e9b18f81a99c08281be9723453e330da23d41da  ANWindonesia_v1.2.0.asi
# c4248c3cf49f2647d15a32d546cd30bfb5f572e5c95c80e62b0389baaf8920d68  winmm.dll
```

`winmm.dll` is Ultimate ASI Loader 10.1.4 x64.

## Rollback (back to original)

1. Close the game.
2. Delete `ANWindonesia_v1.2.0.asi` and `winmm.dll` from the game folder. If you backed up the original `winmm.dll` as `winmmHooked.dll`, rename it back to `winmm.dll`.

The game returns to the original text.

## Updating to a new build

1. Close the game.
2. Replace `ANWindonesia_v1.2.0.asi` in the game folder with the latest `release\ANWindonesia_v1.2.0.asi`. Update `winmm.dll` only if its sha256 in the README changed.
3. Launch the game.

## Common installation issues

- **Game crash / broken text after installing**: verify the sha256 (the copy may be truncated), make sure the game was closed while copying, then install again.
- **Still seeing English text**: report the line (see FAQ); some texts are kept as-is on purpose (names, handles, emoji).
- **Mod not detected**: make sure `ANWindonesia_v1.2.0.asi` is in the game/launcher folder (next to the `.exe`) or in `scripts\`, `plugins\`, or `update\`, and that its extension is `.asi`. Also make sure `winmm.dll` is next to the `.exe`.
