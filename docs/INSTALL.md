# Installing Indonesia Localization (ANWindonesia) v1.2.1

## Requirements

- GTA 6 on Windows x64, PC build **1.0.2.1** (`game_scarlett_master.exe`).
- A PC port/launcher such as VODKA / vodka-rdna, Larp More Better (LMB), LarpCity / CNF-Larp, or VIctory.
- From the [`release/`](../release) folder in this repo:
  - `ANWindonesia_v1.2.1.dll` (or `ANWindonesia_v1.2.1.asi` — byte-identical, same loader)
  - the whole `ANWindonesia/` data folder (`ANWindonesia_p01.tsv`..`p06.tsv` + `ANWindonesia.ini`)

> **Upgrading from v1.2.0 or older?** Delete the old `ANWindonesia_v1.2.0.dll` (or any older `ANWindonesia_v*.dll`) from your `mods` folder first. Do not run the old container DLL and the new loader together.

> **How it works:** the loader is a small `winmm.dll` proxy. It looks for the `ANWindonesia\` folder **in the same folder as the loader file**, hooks the game's text lookup in memory, and serves the Indonesian strings from `ANWindonesia\*.tsv`. The game's files and saves are never modified.

## Installation steps

1. **Close the game completely** (a running game locks loaded DLLs).
2. Pick your launcher below and copy **both** items (loader file **and** the `ANWindonesia\` folder) to the target folder.
3. Launch the game through your port/launcher.
4. Open the pause menu — if it is in Indonesian, the mod is active.

### VODKA / vodka-rdna

1. Open VODKA's mods folder: **Mods → Open mods folder** (local mods). On VODKA v0.9.0+ this is usually `%LOCALAPPDATA%\vodka\mods`; on older builds it is the `mods` folder beside `vodka.exe`.
2. Copy `ANWindonesia_v1.2.1.dll` and the `ANWindonesia\` folder there:

```
mods\
├── ANWindonesia_v1.2.1.dll
└── ANWindonesia\
    ├── ANWindonesia_p01.tsv .. p06.tsv
    └── ANWindonesia.ini
```

3. In VODKA: **Refresh**, make sure local mods and `ANWindonesia_v1.2.1.dll` are enabled, then **Play**.

### Larp More Better (LMB)

LMB loads `.asi` files from its `mods` folder:

```
larp-more-better\
└── mods\
    ├── ANWindonesia_v1.2.1.asi
    └── ANWindonesia\
        ├── ANWindonesia_p01.tsv .. p06.tsv
        └── ANWindonesia.ini
```

`ANWindonesia_v1.2.1.asi` is the same binary as `ANWindonesia_v1.2.1.dll`, only renamed. The loader detects that the game executable is already mapped and hooks it immediately.

### LarpCity / CNF-Larp, VIctory, and other ports that load `winmm.dll`

These ports load a `winmm.dll` placed beside the game executable (`larp.exe`, `victory.exe`, ...). Rename the loader file to **`winmm.dll`** and put it next to the executable with the data folder:

```
Larp\bin\
├── larp.exe
├── winmm.dll                  (renamed from ANWindonesia_v1.2.1.dll)
└── ANWindonesia\
    ├── ANWindonesia_p01.tsv .. p06.tsv
    └── ANWindonesia.ini
```

- **Do not overwrite an existing `winmm.dll`** (for example MFG Unlocker or another proxy mod). If one already exists there, keep that file and instead use the launcher's `mods` folder with the `.asi` or `.dll` loader if it supports local mods.
- If the launcher supports `.asi`/`.dll` mods from a `mods` folder, that method works too (the loader hooks the already-loaded game at `DllMain`).

### Other launchers

Any launcher that loads local `.dll`/`.asi` mods from its own `mods` folder can use `ANWindonesia_v1.2.1.dll` (or `.asi`) + `ANWindonesia\`. Compatibility depends on the launcher loading the DLL into the game process. If it does not work, check `ANWindonesia\ANWindonesia.log` and report the launcher name and log.

## Verifying success

Signs the mod is active:

- Pause menu: **Peta / Game / Store / Bantuan / Photo Studio / Settings**.
- Bottom prompts: **PILIH / KEMBALI**.
- Story recap: **RINGKASAN CERITA** / **FENG SHUI** with Indonesian narration.
- NPC dialogue: Indonesian slang that fits the character; police and military dialogue uses formal Indonesian.
- `ANWindonesia\ANWindonesia.log` contains lines like:

```
[ANWindonesia] hook installed | base=0x... size=0x... call_site=+0x3758453 trampoline=0x...
[ANWindonesia v1.2.1] active | dir=...\ANWindonesia | enabled=true | files=6 | entries=574984 | dump_en=false | dump_banks=false
[ANWindonesia] first Indonesian translation served (hash=...)
```

If the log says `skipped large module ... (bytes differ)`, the game build is not the supported **1.0.2.1** build; nothing was patched and the game stays in English.

A small number of texts (official names, handles, emoji, song titles) are kept as-is on purpose.

### File integrity check (optional)

```powershell
Get-FileHash -Algorithm SHA256 release\ANWindonesia_v1.2.1.dll
Get-ChildItem release\ANWindonesia\*.tsv | Get-FileHash -Algorithm SHA256
# expected loader:
# 2ee5872ed14d52af0ba0f7fb17c0bd526f47536644c2fcb5bfb30c61c6e2d641  ANWindonesia_v1.2.1.dll
# expected dictionary (6 parts; full table in release\loader_manifest_v1.2.1.txt):
# cdda188d7994a68d1679fe618b0fcbb4215a16f7134339b83d69b0ae0aaffba0  ANWindonesia_p01.tsv  (4792296)
# cd616a84470ccf5d43c99a35f2d14f47b4e9b4aeea992947810e49c22eafb2f6  ANWindonesia_p02.tsv  (4666779)
# 6f7b339c3632d4cd75d027b7233ecc8e55b862cb16b3fea53deb1226c65682eb  ANWindonesia_p03.tsv  (4649940)
# 04cb40355d9a4898f5d1bceba7a11252be1f7238316445d51da9b63d526a8b10  ANWindonesia_p04.tsv  (4625688)
# 9e56ee39d3e032788bcbf63d1910617b0bdb987a06d8863cfe22f6a3268fbb3a  ANWindonesia_p05.tsv  (4620517)
# 67a72a7466b28b9db11b739069a7293c7f51433f295534cd444fde344099fe40  ANWindonesia_p06.tsv  (3509369)
```

Correct sizes: loader **270.336 byte**, dictionary **26.864.589 byte total** across 6 TSV parts. `ANWindonesia_v1.2.1.asi` has the same SHA-256 as the `.dll`. Semua 6 file `ANWindonesia_p*.tsv` wajib ada di folder `ANWindonesia\`; kalau salah satu hilang, sebagian teks tetap Inggris.

## Configuration (`ANWindonesia\ANWindonesia.ini`)

```ini
[ANWindonesia]
enabled=1      # 1 = aktif, 0 = teks asli game
log=1          # 1 = tulis ANWindonesia\ANWindonesia.log
dump_en=0      # pengembang: catat hash yang tidak ada di kamus
dump_banks=0   # pengembang: dump isi bank teks game
```

The file is optional; without it the defaults above apply. Restart the game after changing it.

## Rollback (back to original)

1. Close the game.
2. Delete the loader file (`ANWindonesia_v1.2.1.dll`, `ANWindonesia_v1.2.1.asi`, or the renamed `winmm.dll`) and the `ANWindonesia\` data folder.
3. If you had replaced an original `winmm.dll`, restore your backup.
4. Launch the game. Texts return to English.

## Updating to a new build

1. Close the game.
2. Replace the loader file with the new one and replace the `ANWindonesia\*.tsv` dictionary. Keep your `ANWindonesia.ini` if you customized it.
3. Check the SHA-256 against the README/manifest, then launch the game.

## Common installation issues

- **Mod not detected / game still English**: make sure the `ANWindonesia\` folder is directly beside the loader file, the loader has the correct name for your launcher (`.dll` in VODKA `mods`, `.asi` in LMB `mods`, `winmm.dll` beside `larp.exe`/`victory.exe`), the old `ANWindonesia_v1.2.0.dll` was removed, and the game build is 1.0.2.1. Check `ANWindonesia\ANWindonesia.log`.
- **Game crash / broken text after installing**: verify the SHA-256 of the loader and all `ANWindonesia_p*.tsv` parts against the manifest (a truncated download is the usual cause), close the game, and copy again. If it still crashes, roll back and report your launcher + log.
- **Antivirus flags `ANWindonesia_v1.2.1.dll`**: see the FAQ. v1.2.1 no longer uses the old 37 MB container; it is a small unsigned proxy DLL, so an occasional ML false positive is still possible. Verify the hash above, only download from this repo, and report the VirusTotal link.
- **Two copies of the loader installed**: install it only once per game (for example EITHER VODKA `mods` OR beside `larp.exe`, not both), otherwise the hook could be applied twice.
