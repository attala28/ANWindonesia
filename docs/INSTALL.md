# Installing Indonesia Localization

## Requirements

- GTA 6 + a PC port/loader that has a `mods` folder (for example VODKA, with `mods` beside `vodka.exe`).
- The `ANWindonesia_v1.1.1.dll` file from the `release\` folder in this repo.

> Only VODKA has been tested so far. Other ports may work if they load `.dll` mods from a `mods` folder, but they have not been verified yet.

## Installation steps

1. **Close the game completely** (a running game can lock the DLL).
2. Find the `mods` folder inside your port's folder (the folder that contains the port's `.exe`). Create the folder if it does not exist.
3. Copy `release\ANWindonesia_v1.1.1.dll` into that `mods` folder.
   - **The file name can be anything.** The loader scans the whole `mods` folder and does not depend on a specific name. What matters is that the mod file is inside `mods\`.
4. Launch the game through your port/launcher.

## Verifying success

Signs the mod is active:

- Pause menu: **Peta / Game / Store / Bantuan / Photo Studio / Settings**.
- Bottom prompts: **PILIH / KEMBALI**.
- Story recap: **RINGKASAN CERITA** / **FENG SHUI** with Indonesian narration.
- NPC dialogue: Indonesian slang that fits the character; police and military dialogue uses formal Indonesian.

A small number of texts (official names, handles, emoji, song titles) are kept as-is on purpose.

File integrity check (optional):

```powershell
Get-FileHash -Algorithm SHA256 release\ANWindonesia_v1.1.1.dll
# expected:
# e897b06d371c07d77463b94e0eaa482c7ddb15e4ee9f5d2bc1bcf1efe248657c
```

## Rollback (back to original)

1. Close the game.
2. Delete `ANWindonesia_v1.1.1.dll` from the port's `mods` folder. The game returns to the original text.

## Updating to a new build

1. Close the game.
2. Replace `ANWindonesia_v1.1.1.dll` in the port's `mods` folder with the latest `release\ANWindonesia_v1.1.1.dll` (match the sha256 with the manifest/README).
3. Launch the game.

## Common installation issues

- **Game crash / broken text after installing**: verify the sha256 (the copy may be truncated), make sure the game was closed while copying, then install again.
- **Still seeing English text**: report the line (see FAQ); some texts are kept as-is on purpose (names, handles, emoji).
- **Mod not detected**: make sure the file is actually inside the port's `mods\` folder (next to the port's `.exe`, not another folder) and that no old conflicting mod file is in the same folder.
