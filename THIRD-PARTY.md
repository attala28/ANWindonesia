# Third-Party Components

THIRD-PARTY COMPONENTS

1. **Loader v1.2.1** (`release/ANWindonesia_v1.2.1.dll`, `.asi`, source in
   `loader/`) — adapted from
   [`emretascii/gta6-tr-yama`](https://github.com/emretascii/gta6-tr-yama)
   (MIT License, Copyright (c) 2026 gta6-tr-yama contributors): Rust `winmm.dll`
   proxy export generator, `LdrRegisterDllNotification` module detection,
   `fwTextDatabase::FindInBank` hook, proxy `CTextEntry` vtable, and TSV arena
   loader architecture. The original MIT text is preserved in
   `loader/LICENSE.upstream-gta6-tr-yama`; the combined MIT notice is in
   `loader/LICENSE`. Modifications for ANWindonesia (dictionary format/paths,
   Indonesian defaults, static CRT config, export tooling) are
   Copyright (c) 2026 Attala, ANW, MIT License.

2. **Legacy base container (v1.2.0 and earlier only)** — (c) 2026 Turkce Oyna
   (https://turkceoyna.com). Proprietary closed-source software, all rights
   reserved. Container-based DLLs up to v1.2.0 kept the container binary
   structure (winmm.dll proxy and text lookup engine) with only the embedded
   localization catalog rewritten. **Starting with v1.2.1 this container is no
   longer shipped in `main`**; `release/ANWindonesia_v1.2.0.dll` remains
   available only in git tag `v1.2.0` for historical/reproducibility purposes.
   `release/ANWindonesia/ANWindonesia_p01.tsv`..`p06.tsv` contain only the extracted
   Indonesian translation data + hashes, no container code.

3. **Game text** — (c) Rockstar Games / Take-Two Interactive. The English
   source strings (`en-US.tsv`, 579,496 rows) are extracted game text and are
   not redistributed in this repository.

4. **Indonesian translation text, manual corrections, tooling, and
   documentation** — (c) 2026 Attala, ANW, licensed under the MIT License above.
