# Changelog

Semua tanggal 2026. Proyek: **ANWindonesia** — lokalisasi Bahasa Indonesia untuk
GTA 6 (PC port/loader VODKA).

## 2026-12-27 - RILIS v1.2.1 (loader Rust open-source, kompatibilitas launcher universal, fix false positive antivirus)

- **Loader baru (clean loader):** rilis tidak lagi memakai container DLL 37 MB dari "Turkce Oyna" (v1.2.0). Diganti loader Rust open-source `ANWindonesia_v1.2.1.dll` (270.336 byte, sha256 `2ee5872ed14d52af0ba0f7fb17c0bd526f47536644c2fcb5bfb30c61c6e2d641`) — `winmm.dll` proxy 180 export + hook `fwTextDatabase::FindInBank` di `game_scarlett_master.exe` v1.0.2.1. Adaptasi MIT dari `emretascii/gta6-tr-yama`; source di `loader/`.
- **Kamus eksternal:** `release/ANWindonesia/ANWindonesia.tsv` (26.863.842 byte, sha256 `23b12a7c39690c42faf40e3b93ac5209f007f8f55c4f714e9723e4d505722f04`), diekspor dari container v1.2.0 (574.984 entri aktif; 16 slot teks kosong dilewati). **Isi terjemahan tidak berubah dari v1.2.0.**
- **Import bersih:** loader hanya meng-import `KERNEL32`, `ntdll`, `bcryptprimitives`, `api-ms-win-core-synch` — tanpa WinHTTP/User32/GDI+/ShellExecute/VCRUNTIME140; CRT statis; tidak ada kode jaringan/UI. Target false positive antivirus turun ke level mod Rust open-source lain (Türkçe Yama / IndoMod).
- **Kompatibilitas launcher (fix PR #1):** satu loader yang sama dipakai sebagai DLL di `mods\` VODKA, `.asi` di `mods\` LMB, atau di-rename `winmm.dll` di folder `larp.exe`/`victory.exe` (LarpCity/VIctory). Port yang memuat `winmm.dll` dari folder `.exe` tidak butuh folder `mods`, dan rilis **tidak** membundel Ultimate ASI Loader. Ide kompatibilitas launcher universal berasal dari [@erezeth](https://github.com/erezeth) (PR #1) — kredit tercantum di README; implementasi akhir memakai loader Rust bersih, bukan rename `.asi` + Ultimate ASI Loader.
- **Folder data:** `ANWindonesia\` (`ANWindonesia.tsv` + `ANWindonesia.ini`) harus di folder yang sama dengan file loader. Loader mendeteksi game via `LdrRegisterDllNotification` + fallback modul yang sudah termuat; gagal aman (tidak mem-patch) jika byte build game tidak cocok, dan menulis `ANWindonesia\ANWindonesia.log`.
- **Paket rilis & zip:** GitHub Release v1.2.1 menyediakan 3 zip (`ANWindonesia_v1.2.1-VODKA.zip`, `ANWindonesia_v1.2.1-ASI-LMB.zip`, `ANWindonesia_v1.2.1-winmm.zip`) berisi loader + folder `ANWindonesia\` (`ANWindonesia.tsv` + `ANWindonesia.ini`) + `CARA-PASANG.txt`, dibangun di server oleh `.github/workflows/release-assets.yml`. DLL/ASI dan kamus saling terhubung lewat folder `ANWindonesia\` di sebelah file loader.
- **Dokumentasi:** README, INSTALL, FAQ, TECHNICAL, BUILD, THIRD-PARTY diperbarui; `release/ANWindonesia_v1.2.0.dll` dihapus dari `main` (tetap tersedia di git tag `v1.2.0`).
- **Tool & manifest:** `src/tools/export_loader_tsv.py` (ekstrak + validasi TSV), `release/loader_manifest_v1.2.1.txt`, `release/ANWindonesia_v1.2.1.asi` (identik dengan `.dll`).
- **Build:** loader 270.336 byte; kamus 26.863.842 byte; `cargo test --release` 5/5 lulus (574.984 entri, ±170 ms).

## 2026-12-25 - RILIS v1.2.0 (UI baku, judul misi, fix typo, Social Media selektif, Jason ↔ Lucia)

- **Rilis penuh v1.2.0** (tag `v1.2.0`) di atas v1.1.2.
- **Baku UI:** 3.596 baris UI murni diterapkan dari 3.603 usulan; 7 baris yang sudah memiliki koreksi manual dipertahankan. Manual UI lain seperti `Loot`, `Tenangkan`, `WAiNK IT`, `Damage`, dan judul main mission tidak diubah.
- **Baku Social Media selektif:** 423 baris diterapkan untuk Berita/artikel (256) + Iklan sponsor (167). Lima baris iklan dikecualikan agar nada iklannya tetap santai; Postingan/komentar/forum/akun/komentar (15.454 baris) tidak diubah. Live Chat belum diterapkan.
- **Judul main mission final:** 92 baris UI final — 82 transcreation bahasa Indonesia + 13 tetap English/DNT (dari 95 judul unik; 3 judul tanpa baris UI). Nama Blip Misi dan job/misi non-main tetap terjemahan Indonesia.
- **Register Jason ↔ Lucia:** 4.816 baris tambahan di Chapter 1–5, Remaining, World Interactions, dan sisa WhatUp menjadi `aku/kamu`; panggilan `Lu`/`Jay` dipertahankan.
- **Perbaikan typo:** 49 baris Chapter 1–5 + 70 baris hasil audit menyeluruh (41 UI, 28 Remaining, 1 World); 8 baris `sama sama` dipertahankan.
- **Workbook review dipisah:** UI murni 43.069, Social Media 16.029, Live Chat 1.412, unlisted 22.242; cakupan worklist 579.496 / 579.496 (100%).
- **Override manual:** `src/en_source/manual_overrides.tsv` 7.316 -> 16.293 entri.
- **Build:** `release/ANWindonesia_v1.2.0.dll` — 36.973.568 byte, sha256 `09c966e8a5bd888ff20cc36d1e9b18f81a99c08281be9723453e330da23d41da` (verify bad=0, sim_bad=0; translated 575.000, fallback 0, autokeep 10.200).

## 2026-12-23 — Lisensi proyek diganti ke MIT (open source)

- **Lisensi:** PolyForm Noncommercial 1.0.0 -> **MIT License** (open source OSI). Boleh dipakai, dimodifikasi, dibagikan, dan dijual, dengan syarat copyright notice + salinan lisensi disertakan.
- `LICENSE` diperbarui (MIT + Third-Party Components), badge Lisensi & bagian Lisensi README diperbarui.
- Notice di DLL (`ANWINDONESIA-NOTICE-v5`) ikut diperbarui ke MIT; build beta22 sha256 `278ec610d687693d361007e0070e847c842c301fbd1b73149f1291edec934de6`.

## 2026-12-23 — v1.1.2 / BETA beta22 (minor WhatUp update + lisensi MIT)

- **beta20:** register chat WhatUp antara Jason ↔ Lucia diubah ke **aku/kamu** (sebelumnya gue/lo): 1.070 baris di thread Jason and Lucia, Creepy Photos, Old Format Messages, dan Jason and Lucia (#2); panggilan "Lu" tetap. Plus 2 editan owner (Line 282545, 283216).
- **beta21:** 6 editan owner tambahan lewat workbook WhatUp (Line 258014, 266480, 267406, 268106, 276783, 286036) + perbaikan 12 typo ejaan WhatUp tanpa ubah makna (Line 255925, 265035, 265856, 271028, 272593, 272857, 273594, 273637, 274347, 284866, 272705, 266480).
- **Workbook:** `Localization Table/whatup_review_table.xlsx` (6.935 baris, 182 thread) + `tools\sync_whatup_review_edits.py`; kolom Ringkasan diperjelas jadi "Unlock Pertama (Chapter)" + "Misi Unlock".
- **Override:** `src/en_source/manual_overrides.tsv` 6.239 -> 7.316 entri.
- **beta22:** notice tertanam di DLL (`ANWINDONESIA-NOTICE-v5`) diperbarui ke **MIT License**; DLL dibangun ulang.
- **Build:** `release/ANWindonesia_v1.1.2.dll` sha256 `278ec610d687693d361007e0070e847c842c301fbd1b73149f1291edec934de6` (verify bad=0).

## 2026-12-23 — RILIS v1.1.1 / BETA beta19 (prompt Loot default English)

- **Rilis penuh v1.1.1** (tag `v1.1.1`) — perbaikan kecil di atas v1.1.0.
- **beta19:** prompt looting mayat UI “Loot” (worklist line 272008 + 4 DUP hash) dikembalikan ke default English “Loot” (sebelumnya “Jarahan” — kaku).
- **Override:** `src/en_source/manual_overrides.tsv` 6.238 -> 6.239 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `1e2aafddefa4f5102ac137f330309a716da7a2ac2a2aca05190d4edb34972b25` (verify bad=0, sim_bad=0).

## 2026-12-23 — RILIS v1.1.0 (full release, build beta18)

- **Rilis penuh v1.1.0 dipublikasikan di GitHub Releases** (tag `v1.1.0`, bukan pre-release).
- **Basis build:** beta18 — `release/ANWindonesia.dll` sha256 `04116893910f408a2946b4552495d3d4c0073bca6a23d4fb5281817cfa116c92`, 36.973.568 byte (verify bad=0, sim_bad=0).
- **Koreksi manual:** 6.238 override (naik dari 6.079 di v1.0.0).
- **Review manusia:** 6.238 baris dimodifikasi (override manual) — lihat `docs/OWNER_REVIEW.md` + lampiran `docs/owner_modifications.tsv`.
- **Perubahan utama sejak v1.0.0:** review owner Chapter 1 (21 baris “man”), Prologue 487265 (“Dia nggak macem-macem”), Chapter 2 Girls’ Trip (4 baris cewek->beb), penghapusan sapaan vocative “cewek” Chapter 1, register wawancara Prologue (36 baris, kamu/aku), 486984 “Duh.”.
- **Catatan owner:** Ini side project dan dikerjakan oleh 1 orang. Review manual memang lama prosesnya — dan saat saya review, ternyata tidak banyak yang diganti karena hasil terjemahan AI hampir sempurna.

## 2026-12-23 — BETA: beta12 (register Prologue, 2 baris tanpa label)

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **beta12:** 2 baris dialog Lucia–Stefanie yang tidak memiliki label percakapan ikut diubah ke register profesional kamu/aku (486840, 486892). Total 36 baris wawancara kini konsisten.
- **Override:** `src/en_source/manual_overrides.tsv` 6.195 -> 6.197 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `4212ef1258f7297626f47cd045706e990c33943ba63136ac1818d37376920f38` (verify bad=0, sim_bad=0).
- **Workbook:** `Localization Table/chapter1_review_table.xlsx` regenerasi.

## 2026-12-23 — BETA: beta13 (hapus sapaan ‘cewek’ vocative filler + 2 edit user)

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **beta13:** 6 baris Prologue — sapaan ‘cewek’ (vocative filler akhir/awal kalimat) dihapus karena terdengar kaku/dubbing; pada 486842 frasa benda ‘cewek bule’ dipertahankan. Ditambah 2 edit user (486796, 487019).
- **Override:** `src/en_source/manual_overrides.tsv` 6.195 -> 6.205 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `4f4eb9a5c88e31c1687140d95d44533ddf4825425e357403200711dcf81e97cc` (verify bad=0, sim_bad=0).

## 2026-12-23 — BETA: beta14 (interjeksi 486984)

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **beta14:** baris 486984 (Prologue) — interjeksi ‘Girl.’ yang sebelumnya ‘Cewek.’ diubah menjadi ‘Duh.’ (interjeksi natural, bukan terjemahan literal).
- **Override:** `src/en_source/manual_overrides.tsv` 6.205 -> 6.206 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `3fea669b641b384603511273bcca206f469a48e1db551cc153e2d7cb9d136582` (verify bad=0, sim_bad=0).

## 2026-12-23 — BETA: beta15 (vocative filler ‘cewek’ Chapter 1 di luar Prologue)

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **beta15:** 5 baris Chapter 1 — sapaan ‘cewek’ (vocative filler) dihapus: 485035, 350978, 351094, 351242, 351699. 351646 ‘Oh, cewek.’ -> ‘Oh.’ (ditandai Status ‘Perlu cek’ + catatan ‘not sure about this’ di workbook untuk direview ulang).
- **Override:** `src/en_source/manual_overrides.tsv` 6.206 -> 6.212 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `450f9ef71d39ded36c80207848790c1ff82313fb2e9b5fbcf9d7dec87e4a9b52` (verify bad=0, sim_bad=0).

## 2026-12-23 — BETA: beta16 (edit user Chapter 1 “man” + bersihkan flag man)

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **beta16:** 21 baris Chapter 1 (Gone Fishing, Pipework, Unwanted Attention, dll.) diedit user — sapaan “man” dihapus/diganti “bro” atau kalimat lain. Edit user diserap via sync review.
- **Review table:** semua flag “man” dihapus (dianggap tone karakter / sudah fine). Fokus review tinggal “cewek” + “girl”.
- **Override:** `src/en_source/manual_overrides.tsv` 6.212 -> 6.233 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `e2063f624628e9daae208c10d7308938698213fd2ad92d0166dbaf49a51f47b7` (verify bad=0, sim_bad=0).

## 2026-12-23 — BETA: beta17 (edit user Chapter 2)

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **beta17:** 4 baris Chapter 2 misi Girls' Trip diedit user: 532235, 532353, 532548 ‘cewek-cewek/cewek’ -> ‘beb’; 532394 hapus kata ‘Gue’.
- **Review table:** 3 flag cewek di Ch2 resolved (dihapus), 1 note 532394 di-refresh (masih ada ‘Girl,’ Inggris).
- **Override:** `src/en_source/manual_overrides.tsv` 6.233 -> 6.237 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `4d7907e0251dafd90fc1c0ad4dd3f04f90a4d53ee6220966c85476ab2e8930ee` (verify bad=0, sim_bad=0).

## 2026-12-23 — BETA: beta18 (edit user Prologue)

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **beta18:** 1 baris Prologue diedit user — 487265: “Dia nggak bohong.” -> “Dia nggak macem-macem” (EN: “He’s straight.”).
- **Override:** `src/en_source/manual_overrides.tsv` 6.237 -> 6.238 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `04116893910f408a2946b4552495d3d4c0073bca6a23d4fb5281817cfa116c92` (verify bad=0, sim_bad=0).

## 2026-12-22 — BETA: beta7–beta11 + Localization Table ke repo

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **beta7:** 8 override review yang tertinggal setelah beta6 ikut ter-build (471351, 386892, 386940, 388717, 482255).
- **beta8:** revisi baris 486669 (Prologue).
- **beta9:** 11 penggantian kata dari review user di Chapter 1 (Prologue + Discharge Time).
- **beta10:** pemulihan 27 override beta6 yang hilang dari file kerja (Recalibration 443480-443497 realign, Pipework 8 baris, Gone Fishing 482740).
- **beta11:** 34 baris dialog wawancara Lucia-Stefanie (Prologue) diubah ke register profesional kamu/aku (dari lo/gue); 486669 disatukan menjadi "Kamu sedang dalam... apa?".
- **Override:** `src/en_source/manual_overrides.tsv` 6.151 -> 6.195 entri.
- **Build:** `release/ANWindonesia.dll` sha256 `1634624d9fc9dff0612788c03786a9809dc5a7fa5e6588318e3b0c9d0c800f69` (verify bad=0, sim_bad=0).
- **Baru:** folder `Localization Table/` — workbook review Chapter 1-5, World Interactions, dan Remaining subtitles + README.

## 2026-12-22 — BETA: review Chapter 1 lanjutan + rebuild (beta6)

- **Status:** rilis beta di branch `beta`; sudah di-push ke GitHub.
- **Recalibration (443480–443497):** terjemahan yang bergeser satu baris diperbaiki; 443497 diterjemahkan ulang.
- **Pipework:** 8 baris direvisi (387237, 387240, 387252, 387253, 387258, 387275, 387301, 387455).
- **Gone Fishing:** 482255 dan 482740 direvisi.
- **Sumber:** `src/en_source/manual_overrides.tsv` (6.151 entri).
- **Build:** `release/ANWindonesia.dll` sha256 `d4d701c673dd428581ba4740a6dde529be92c314df9387608b1eb18b44e64fdc`.
- **Belum dites in-game** untuk beta6.

## 2026-12-22 — BETA lokal: review Chapter 1 (45 override) + rebuild

- **Status:** build beta lokal di branch `beta`; **belum di-push / belum dirilis ke GitHub**.
- **Perbaikan Chapter 1 (45 baris):** 28 edit review manual sebelumnya (Prologue,
  Gone Fishing, Clear Skies, Day Release, Home Sweet Home) + 17 perbaikan
  marker/struktur/teks rusak:
  - marker/timing `~sl:` dikembalikan byte-exact sesuai sumber EN;
  - `~sl` tambahan dihapus (Pipework No 48, Coming Home No 733);
  - teks terpotong dilengkapi (`-Cia.` Down to Earth No 448);
  - dua terjemahan salah/duplikat di Coming Home (No 458, 512) diganti.
- **Sumber:** `src/en_source/manual_overrides.tsv` (6.079 -> 6.124 entri).
- **Build beta:** sha256 `aa7d5a0098d0d14246b3374891d8592f5e4379b20bc15ec32b87ece52bd93819`
  (ukuran 36.973.568 byte; pool spare 2.780.259 byte; `sim_bad=0`, `verify bad=0`).
- **Verifikasi:** lookup 45 override di DLL beta cocok semua; marker 45 baris
  sama dengan EN; tabel hash tetap urut; header resource OK.
- **Catatan:** DLL beta ada di `release/ANWindonesia.dll` pada branch ini;
  DLL stabil yang terpasang di mods tidak diubah.

## 2026-12-21 — fix: header resource tertimpa patch notice (penyebab mod tidak aktif) + rebuild

- **Bug:** `patch_notice` menganggap blok notice ke-2 (0x7F5B2) diakhiri NUL. Padahal blok
  itu langsung diikuti header resource di 0x7FD84 (`GTA6TR01`); pencarian NUL meleset ke
  field versi header (0x7FD8D), sehingga 9 byte header (magic `GTA6TR01` + versi `01`)
  tertimpa spasi/0 → engine mod gagal validasi resource → teks tetap Inggris.
- **Fix:** `patch_notice` meng-cap blok di `RES_START = TAB_START - 44` (0x7FD84); ditambah
  verifikasi header resource (`RES_MAGIC = b"GTA6TR01"`, versi 01) yang menggagalkan build
  bila header rusak. Kedua salinan: `tools/pack_dll.py` + `src/tools/pack_dll.py`.
- **Build baru:** sha256 `e897b06d371c07d77463b94e0eaa482c7ddb15e4ee9f5d2bc1bcf1efe248657c` —
  terjemahan identik; berbeda dari build lama hanya di 9 byte header yang dipulihkan.
  Aset release + ZIP diganti.

## 2026-12-21 — kembali ke PolyForm Noncommercial 1.0.0 + rebuild

- **Lisensi dikembalikan ke PolyForm Noncommercial License 1.0.0** (lisensi
  awal): boleh dipakai/dimodifikasi/didistribusi untuk nonkomersial, **tidak
  boleh dijual**. Berlaku untuk terjemahan + tooling + dokumentasi (c) Attala,
  ANW; engine container Turkce Oyna & teks game Rockstar tetap third-party
  (lihat LICENSE Third-Party Components).
- **LICENSE** dipulihkan ke teks PolyForm NC asli + copyright "Attala, ANW";
  **badge + section Lisensi README** kembali ke rumusan nonkomersial.
- **Notice DLL (NOTICE-v4):** teks lisensi MIT → PolyForm NC (English +
  catatan Indonesia). **Build baru:** sha256
  `51f8df90370f6509c445d1ed2418851f0ddc97c15b5865dd5ad770e2998fa8cd` —
  terjemahan identik byte-per-byte (1.808 byte berbeda hanya di blok notice +
  signature). Aset release v1.0.0 diganti.

## 2026-12-21 — copyright "Attala, ANW" + pulihkan THIRD-PARTY + rebuild

- **Copyright holder** disamakan menjadi **Attala, ANW** di LICENSE, README
  (Kredit), serta notice + signature DLL. Nama proyek "ANWindonesia" tidak berubah.
- **THIRD-PARTY COMPONENTS dipulihkan** di LICENSE (sempat terhapus oleh edit
  web yang tidak sengaja): pengakuan container proprietary, teks game, dan
  terjemahan+tooling.
- **Build baru:** sha256 `c3d379d046f72a4e9c57d2cf3a58074536f642e84451c5198916356d796230bc` — terjemahan identik byte-per-byte (hanya
  blok notice + signature berubah). Aset release v1.0.0 diganti.

## 2026-12-21 — lisensi MIT + rebuild + squash histori

- **Lisensi diganti ke MIT:** PolyForm Noncommercial 1.0.0 → **MIT License** (LICENSE, badge README, section Lisensi, notice tertanam DLL NOTICE-v3).
- **Build baru:** sha256 `13210481f14817f48fe741791c739d2b8abfbc4a04628752a9fd34dcd8583c4d` — terjemahan identik byte-per-byte dengan build sebelumnya (hanya blok notice yang berubah, 1.824 byte).
- **Aset release v1.0.0 diganti** ke build MIT ini.
- **Histori git di-squash** menjadi satu commit bersih.

## 2026-12-21 — README: paragraf disclosure dipindah ke LICENSE

- Catatan Hukum README hanya menyisakan disclaimer Rockstar + pointer ke
  LICENSE; pengakuan basis container proprietary tetap lengkap di LICENSE
  (Third-Party Components) dan notice tertanam di DLL.

## 2026-12-21 — pembersihan: hapus tool QA diagnostik + verifikasi GitHub

- **`src/tools/scan_forensics.py` dihapus** — skrip QA diagnostik (bukan
  bagian pipeline build) yang memindai artefak bahasa non-Indonesia/non-
  Inggris di text pool. Tool pipeline tidak terpengaruh; jumlah tool
  src/ 30 → 29. Marker fungsional `TURKCE OYNA` di `pack_dll.py`/
  `search_dll_english.py` dipertahankan (lokasi blok notice container,
  bukan branding).
- **Verifikasi GitHub ulang:** 0 hit jejak upstream (nama mod lama, proyek
  pembanding) di tree, pesan commit aktif, body release, dan tag; tanpa
  Actions/pages/issues/forks.

## 2026-12-21 — Rilis v1.0.0

- **GitHub Release v1.0.0 dipublikasikan** (repo dipublikasikan sebagai publik):
  asset `ANWindonesia.dll` + `dll_pack_manifest.txt`;
  <https://github.com/attala28/ANWindonesia/releases/tag/v1.0.0>.
- Build rilis: sha256
  `bc32c1c2f29a2846b371fa853a30d47c9aa39f62e72b498a08f4ef3134cd08be`.

## 2026-12-21 — checkpoint terjemahan digabung

- **api_results:** checkpoint terjemahan digabungkan dan dirapikan: 4.713 → 4.712 file. File bentrok
  `194922.json` memakai versi superset (100 baris, lebih baru).
- **Build diverifikasi identik:** sha256 tetap
  `bc32c1c2f29a2846b371fa853a30d47c9aa39f62e72b498a08f4ef3134cd08be`.

## 2026-12-21 — lisensi: third-party notice + purge jejak upstream terakhir

- **LICENSE:** seksi **Third-Party Components** ditambahkan — binary container
  (c) Turkce Oyna (proprietary, semua hak dilindungi), teks game (c) Rockstar
  Games, terjemahan + tooling (c) ANW (PolyForm NC 1.0.0).
- **Notice tertanam v2:** tambahan baris THIRD-PARTY yang mengakui basis
  container Turkce Oyna di dalam DLL.
- **Catatan Hukum README:** pengakuan basis container + orisinalitas karya ANW.
- **Jejak upstream terakhir:** string versi mod lama di container & dump teks
  dinetralkan; repo, DLL, dan `src/` semuanya 0 hit.
- **Build:** `release\ANWindonesia.dll`, sha256
  `bc32c1c2f29a2846b371fa853a30d47c9aa39f62e72b498a08f4ef3134cd08be`.

## 2026-12-21 — source code dipublikasikan

- **Source release:** seluruh pipeline dipublikasikan di `src/`: 30 tool Python,
  tabel koreksi manual (`manual_overrides.tsv`, 6.079 entri), dan 4.713
  checkpoint terjemahan — DLL dapat dibangun ulang secara lokal.
- **Jejak upstream dibersihkan:** referensi nama container lama dihapus dari
  semua tool dan dokumen internal. `en-US.tsv` dan container tetap tidak
  dipublikasikan (unduh / regenerate, lihat `docs/BUILD.md`).
- **Dokumentasi:** `docs/BUILD.md` (panduan rebuild) + seksi Source Code di
  README.

## 2026-12-21 — notice container diganti + jejak upstream dibersihkan

- **Notice tertanam:** dua blok lisensi container di `.rdata` (offset `0x4cd11` dan
  `0x7f5b2`) diganti dengan notice **ANW** (panjang byte dipertahankan, offset tidak
  bergeser). DLL tidak lagi memuat teks upstream; seluruh teks terjemahan identik
  byte-per-byte dengan build sebelumnya (hanya 3.619 byte di blok notice yang berubah).
- **Signature otomatis:** `Indonesia Localization (c) 2026 ANW` kini ditulis otomatis
  oleh pipeline `pack_dll.py` (sebelumnya langkah manual setelah repack).
- **Build:** `release\ANWindonesia.dll`, sha256
  `bc32c1c2f29a2846b371fa853a30d47c9aa39f62e72b498a08f4ef3134cd08be`.

## 2026-12-21 — konsistensi "Bank Jobs & Payday Loans"

- **Review:** string UI `Bank Jobs & Payday Loans` menjadi **Pekerjaan Bank & Pegadaian**
  (sebelumnya masih "Pinjaman Gajian").
- **Build:** `release\ANWindonesia.dll`, sha256
  `bc32c1c2f29a2846b371fa853a30d47c9aa39f62e72b498a08f4ef3134cd08be`.

## 2026-12-21 — label "Fire Style"

- **Review owner:** label stat senjata `Fire Style` diterjemahkan menjadi **Mode Tembak**
  (sebelumnya "Gaya Gokil").
- **Build:** `release\ANWindonesia.dll`, sha256
  `bc32c1c2f29a2846b371fa853a30d47c9aa39f62e72b498a08f4ef3134cd08be`.

## 2026-12-21 — label stat senjata

- **Review owner:** label stat `Damage`/`DAMAGE` pada menu senjata dipertahankan **Damage**
  (sebelumnya "KERUSAKAN"/"Kerusakan"); semua varian hash (termasuk `PROG_WEAPONS_DAMAGE`) ikut diperbaiki.
- **Build:** `release\ANWindonesia.dll`, sha256
  `bc32c1c2f29a2846b371fa853a30d47c9aa39f62e72b498a08f4ef3134cd08be`.

## 2026-12-21 — perbaikan istilah menu perampokan

- **Review owner:** `Payday Loans` di menu perampokan menjadi **Pegadaian** (sebelumnya
  "Pinjaman Gajian"); `Stick Ups` menjadi **Perampokan Kecil** (sebelumnya "Penodongan").
  Istilah UI terkait (toko, lokasi, progres) ikut diseragamkan. 26 override ditambahkan.
- **Build:** `release\ANWindonesia.dll`, sha256
  `ce212d453af7eebb0fbae38b497d2150e601eb0da5c10f86c89e69bf9051b8a4`.

## 2026-12-21 — signature penulis di DLL

- **Trailer signature:** 47 byte padding di akhir `release\ANWindonesia.dll` diisi teks
  `Indonesia Localization (c) 2026 ANW`. Ukuran file tetap 36.973.568 byte; sha256
  baru `056fcd62e6cf61a3aa61186f9493a2d3d1f7ff565d457dc50b7858d2959388a9`.

## 2026-12-21 — rilis lengkap 100%

- **Seluruh worklist terjemahan selesai:** 458.133 / 458.133 baris (100%).
- **Build final:** 575.000 / 575.000 slot DLL terisi — 569.221 hasil terjemahan
  (98,99%) + 5.779 string dipertahankan apa adanya (handle media sosial,
  emoji/markup, angka/simbol, nama resmi).
- **Peningkatan kualitas menyeluruh:** konsistensi istilah UI, sapaan sesuai
  konteks, baris ber-tag bahasa (prefix & istilah asing dipertahankan), dialog
  yang sebelumnya belum diterjemahkan, serta penyesuaian gaya bahasa per karakter.
- **Build:** `release\ANWindonesia.dll` (36.973.568 byte), sha256
  `d04fbe66f817cd8e6669e55c01b4073cb27ae1b072b9c475283e3ba3c505fe00`.
- **Repo:** dokumentasi dirapikan; manifest build tanpa path lokal; file koreksi
  internal tidak dipublikasikan.

## 2026-12-20 — pipeline & build awal

- Pipeline terjemahan otomatis dengan checkpoint resumable dan koreksi manual.
- Build DLL pertama, verifikasi struktur tabel teks, perbaikan lookup record,
  pengujian pemasangan di folder `mods` loader VODKA.
- Audit kualitas awal: konsistensi istilah, sapaan, interjeksi, baris ber-tag
  bahasa, dan penanganan dialog sensitif.

## 2026-12-19 — fondasi

- Ekstraksi teks sumber bahasa Inggris dan penyusunan worklist terjemahan.
- Perancangan pipeline dan skema file kerja.
