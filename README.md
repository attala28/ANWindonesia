# Indonesian Localization untuk GTA 6

![Banner Indonesia Localization](docs/assets/banner.jpg)

> ### THIS PROJECT IS COMPLETELY FREE
> **Proyek ini 100% gratis dan tidak untuk dijual.** Jika kamu mendapatkannya dengan membayar, itu penipuan.
> mods should be free and should never be locked behind a paywall.


[![Terjemahan](https://img.shields.io/badge/Terjemahan-98.99%25-brightgreen?style=flat-square)](#status-terjemahan)
[![Worklist](https://img.shields.io/badge/Worklist-100%25-brightgreen?style=flat-square)](#status-terjemahan)
[![Review Manusia](https://img.shields.io/badge/Review_Manusia-16.293_baris_dimodifikasi-yellow?style=flat-square)](#status-review-manusia)
[![Platform](https://img.shields.io/badge/Platform-Windows%20x64-blue?style=flat-square)](#cara-pasang)
[![Loader](https://img.shields.io/badge/Loader-Rust%20%C2%B7%20Open%20Source-purple?style=flat-square)](#cara-pasang)
[![Lisensi](https://img.shields.io/badge/Lisensi-MIT-green?style=flat-square)](LICENSE)
[![100% FREE](https://img.shields.io/badge/100%25-FREE-brightgreen?style=for-the-badge&labelColor=111111)](#this-project-is-completely-free)

**Indonesia Localization** adalah mod yang menampilkan teks GTA 6 dalam **Bahasa Indonesia**: menu, tombol, petunjuk layar, dan dialog karakter. Sejak v1.2.1 mod memakai **loader Rust kecil open-source (~270 KB)** + kamus eksternal di folder `ANWindonesia\` (6 file `ANWindonesia_p01.tsv`..`p06.tsv`), menggantikan container DLL 37 MB dari v1.2.0.

## Fitur

- **Menu dan antarmuka** berbahasa Indonesia, termasuk menu pause, Settings, Store, Peta, dan Bantuan.
- **Dialog karakter** dengan gaya bahasa yang disesuaikan: slang Jakarta untuk jalanan, bahasa baku untuk polisi dan militer.
- **Humor dan sarkasme** tetap dipertahankan, bukan diterjemahkan secara kaku.
- **Tag teks game** (misalnya `~sl:`, `~1b~`) tetap utuh, jadi tampilan dan fungsi game tidak rusak.
- **Tidak menyentuh save atau file game.** Loader hanya mengganti teks yang dikembalikan fungsi pencarian teks game di memori.
- **Loader open-source & ringan (v1.2.1):** hanya meng-import API inti Windows (tanpa WinHTTP, User32, GDI+, atau runtime VC++ eksternal), tanpa container pihak ketiga.

## Showcase

Hasil tampilan mod di dalam game:

| Menu Senjata & Tas | Menu Pause |
|---|---|
| [![Menu Senjata](docs/assets/screenshots/01-menu-senjata-jason.jpg)](docs/assets/screenshots/01-menu-senjata-jason.jpg) | [![Menu Pause](docs/assets/screenshots/02-menu-pause.jpg)](docs/assets/screenshots/02-menu-pause.jpg) |
| **Peta & Misi** | **Progres Geng** |
| [![Peta Misi](docs/assets/screenshots/03-peta-misi.jpg)](docs/assets/screenshots/03-peta-misi.jpg) | [![Progres Geng](docs/assets/screenshots/04-progres-geng.jpg)](docs/assets/screenshots/04-progres-geng.jpg) |
| **Ponsel & Pengingat** | **Mode Kamera** |
| [![Ponsel](docs/assets/screenshots/05-ponsel-pengingat.jpg)](docs/assets/screenshots/05-ponsel-pengingat.jpg) | [![Kamera](docs/assets/screenshots/06-kamera.jpg)](docs/assets/screenshots/06-kamera.jpg) |
| **Bantuan WAiNK Locations** | **Progres Hewan** |
| [![Bantuan](docs/assets/screenshots/07-bantuan-waink-locations.jpg)](docs/assets/screenshots/07-bantuan-waink-locations.jpg) | [![Hewan](docs/assets/screenshots/08-progres-hewan.jpg)](docs/assets/screenshots/08-progres-hewan.jpg) |

## Status Terjemahan

| Item | Nilai |
|---|---|
| Slot teks di DLL | 575.000 (terisi penuh) |
| Diterjemahkan ke Bahasa Indonesia | **569.221** (98,99%) |
| Dibiarkan apa adanya | 5.779 (handle media sosial, emoji, angka/simbol, nama resmi) |
| Teks Inggris yang tersisa | **0** |
| Baris worklist terjemahan | 458.133 dari 458.133 (100%) |
| Build terbaru | 27 Desember 2026 (v1.2.1) |

Teks yang dibiarkan apa adanya sengaja tidak diterjemahkan, karena mengubahnya justru membuat maknanya salah. Contohnya nama resmi, handle akun, dan emoji. Isi terjemahan v1.2.1 **sama persis dengan v1.2.0**; yang berubah hanya loader dan paket rilis.

## Status Review Manusia

> **Mod ini saat ini sedang dalam progress review oleh manusia** — baris demi baris dikoreksi manual oleh owner.

| Dataset | Line dimodifikasi |
|---|---:|
| Chapter 1–5 | 2.552 |
| Remaining | 7.622 |
| World Interactions | 665 |
| WhatUp | 1.221 |
| UI murni | 3.769 |
| Social Media | 453 |
| Live Chat | 4 |
| DUP/lain-lain | 7 |
| **Total** | **16.293** |

*Line dimodifikasi = jumlah baris yang punya override manual di `manual_overrides.tsv` (total 16.293). Rincian dihitung dari workbook review masing-masing per 25 Desember 2026.*

Baris yang belum terselesaikan review manusia masih memakai hasil terjemahan mesin + QA otomatis.

> **Catatan owner:** Ini side project dan dikerjakan oleh 1 orang. Review manual memang lama prosesnya — dan saat saya review, ternyata tidak banyak yang diganti karena hasil terjemahan AI hampir sempurna.

Data historis review owner hingga 23 Desember 2026 (39 baris edit langsung + 163 override terkait review): [`docs/OWNER_REVIEW.md`](docs/OWNER_REVIEW.md) · lampiran TSV: [`docs/owner_modifications.tsv`](docs/owner_modifications.tsv).

## Bantu Review / Laporkan Bug

**Menemukan bug atau teks yang janggal?** Laporkan lewat tab **Issues** — sertakan:

- nomor `Line` (kolom `Line` di workbook review = kunci stabil),
- teks Inggris aslinya,
- terjemahan sekarang,
- konteks adegan/misi.

**Mau membantu re-review atau menerjemahkan?** Tabel review-nya bisa di-download dan dipakai langsung:

1. Buka folder [`Localization Table/`](Localization%20Table) di repo ini.
2. Download workbook `.xlsx` sesuai bagian yang mau direview (Chapter 1–5, World Interactions, atau Remaining subtitles).
3. Periksa kolom `English` vs `Indonesia`. Kalau ada yang perlu dikoreksi: edit kolom `Indonesia`, isi `Status` (`OK` / `Perlu cek` / `Perbaiki`) dan `Catatan` (alasan/usulan).
4. Kirim balik lewat **Issues** (lampirkan file `.xlsx`-nya) atau pull request.

Panduan lengkap pengisian tabel: [`Localization Table/README.md`](Localization%20Table/README.md).

## Cara Pasang

> **Hapus dulu `ANWindonesia_v1.2.0.dll` lama dari folder `mods`** supaya tidak dobel dengan loader baru.

Loader butuh dua item: **file loader** (`ANWindonesia_v1.2.1.dll` atau `.asi`) dan **folder data `ANWindonesia\`** (berisi `ANWindonesia_p01.tsv`..`ANWindonesia_p06.tsv` + `ANWindonesia.ini`). Folder `ANWindonesia\` harus berada **di folder yang sama** dengan file loader.

| Port / Launcher | Yang disalin | Ke folder |
|---|---|---|
| **VODKA / vodka-rdna** | `ANWindonesia_v1.2.1.dll` + folder `ANWindonesia\` | folder `mods` VODKA (yang berisi `vodka.exe`, atau mods lokal di `%LOCALAPPDATA%\vodka\mods` untuk v0.9.0+) |
| **Larp More Better (LMB)** | `ANWindonesia_v1.2.1.asi` + folder `ANWindonesia\` | folder `mods` LMB |
| **LarpCity / CNF-Larp, VIctory, dan port lain yang memuat `winmm.dll` dari folder exe** | rename `ANWindonesia_v1.2.1.dll` → **`winmm.dll`** + folder `ANWindonesia\` | folder yang berisi `larp.exe` / `victory.exe` (`bin\` untuk LarpCity) |
| Launcher lain yang memindai `.dll`/`.asi` di folder mods | file loader + folder `ANWindonesia\` | folder mods launcher tersebut |

Langkah singkat (VODKA):

1. **Tutup game** sepenuhnya.
2. Ambil `ANWindonesia_v1.2.1.dll` dan folder `ANWindonesia/` dari [`release/`](release) di repo ini.
3. Salin keduanya ke folder `mods` di dalam folder port/launcher kamu.
4. Jalankan game. Jika menu pause sudah berbahasa Indonesia, mod aktif.

Panduan lengkap per launcher, verifikasi, rollback, dan troubleshooting ada di [`docs/INSTALL.md`](docs/INSTALL.md). Loader v1.2.1 ditargetkan untuk **GTA VI PC build 1.0.2.1 (`game_scarlett_master.exe`)**; di build lain loader tidak mem-patch apa pun (aman) dan menulis catatan di `ANWindonesia\ANWindonesia.log`.

## Verifikasi File

Pastikan file yang kamu unduh tidak rusak atau berubah dengan membandingkan SHA-256-nya:

```powershell
Get-FileHash -Algorithm SHA256 release\ANWindonesia_v1.2.1.dll
Get-ChildItem release\ANWindonesia\*.tsv | Get-FileHash -Algorithm SHA256
```

Hasilnya harus (build terbaru — v1.2.1):

```
2ee5872ed14d52af0ba0f7fb17c0bd526f47536644c2fcb5bfb30c61c6e2d641  ANWindonesia_v1.2.1.dll  (270.336 byte)
cdda188d7994a68d1679fe618b0fcbb4215a16f7134339b83d69b0ae0aaffba0  ANWindonesia_p01.tsv     (4.792.296 byte)
cd616a84470ccf5d43c99a35f2d14f47b4e9b4aeea992947810e49c22eafb2f6  ANWindonesia_p02.tsv     (4.666.779 byte)
6f7b339c3632d4cd75d027b7233ecc8e55b862cb16b3fea53deb1226c65682eb  ANWindonesia_p03.tsv     (4.649.940 byte)
04cb40355d9a4898f5d1bceba7a11252be1f7238316445d51da9b63d526a8b10  ANWindonesia_p04.tsv     (4.625.688 byte)
9e56ee39d3e032788bcbf63d1910617b0bdb987a06d8863cfe22f6a3268fbb3a  ANWindonesia_p05.tsv     (4.620.517 byte)
67a72a7466b28b9db11b739069a7293c7f51433f295534cd444fde344099fe40  ANWindonesia_p06.tsv     (3.509.369 byte)
```

Kamus total **26.864.589 byte** (6 file, 575.000 baris data). `ANWindonesia_v1.2.1.asi` adalah salinan byte-identik dari `ANWindonesia_v1.2.1.dll` (hanya ekstensi berbeda). Rincian build ada di [`release/loader_manifest_v1.2.1.txt`](release/loader_manifest_v1.2.1.txt).

Rilis sebelumnya (container DLL 37 MB, tidak dipakai lagi di v1.2.1): v1.2.0 SHA-256 `09c966e8a5bd888ff20cc36d1e9b18f81a99c08281be9723453e330da23d41da` (36.973.568 byte); v1.1.2 `278ec610d687693d361007e0070e847c842c301fbd1b73149f1291edec934de6`; v1.1.1 `1e2aafddefa4f5102ac137f330309a716da7a2ac2a2aca05190d4edb34972b25`; v1.0.0 `e897b06d371c07d77463b94e0eaa482c7ddb15e4ee9f5d2bc1bcf1efe248657c`.

## Pertanyaan Umum

Jawaban lengkap ada di [`docs/FAQ.md`](docs/FAQ.md). Ringkasannya:

- **Apakah nama file loader boleh diubah?** Untuk mode `mods\` boleh (selama folder `ANWindonesia\` tetap di sebelahnya); untuk mode beside-exe di LarpCity/VIctory namanya harus `winmm.dll`. Ekstensi `.asi` dipakai untuk LMB/ASI loader.
- **Apakah mod ini mengubah save game atau file game?** Tidak. Loader hanya mengganti teks di memori game.
- **Kok antivirus masih flag?** Loader v1.2.1 jauh lebih bersih dari v1.2.0, tapi DLL proxy/hook tetap bisa terkena false positive ML sesekali. Cek hash, bandingkan dengan manifest, dan laporkan link VirusTotal-nya.
- **Bagaimana cara melaporkan terjemahan yang kurang tepat?** Buka tab Issues dan sertakan teks Inggris, terjemahan sekarang, dan konteks adegannya.

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [`docs/INSTALL.md`](docs/INSTALL.md) | Cara pasang per launcher, verifikasi, update, rollback, dan troubleshooting |
| [`docs/FAQ.md`](docs/FAQ.md) | Pertanyaan umum dan cara melapor |
| [`docs/CHANGELOG.md`](docs/CHANGELOG.md) | Riwayat rilis |
| [`CONTRIBUTORS.md`](CONTRIBUTORS.md) | Daftar kontributor & kredit |
| [`docs/OWNER_REVIEW.md`](docs/OWNER_REVIEW.md) | Progress review manusia + data modifikasi owner |
| [`docs/manual_overrides.txt`](docs/manual_overrides.txt) | Daftar 16.293 koreksi manual (line_no, teks, catatan) |
| [`docs/TECHNICAL.md`](docs/TECHNICAL.md) | Arsitektur loader v1.2.1 dan pipeline terjemahan |
| [`docs/BUILD.md`](docs/BUILD.md) | Membangun ulang loader + kamus TSV dari source code |
| [`loader/`](loader) | Source code loader Rust (MIT) + build script |
| [`src/`](src) | Source code pipeline terjemahan + data |

## Source Code

Seluruh source code dipublikasikan di repo ini:

- **Loader v1.2.1:** [`loader/`](loader) — Rust, tanpa crate eksternal, CRT statis, export `winmm` standar, hook `fwTextDatabase::FindInBank` di `game_scarlett_master.exe` v1.0.2.1. Adaptasi dari [`emretascii/gta6-tr-yama`](https://github.com/emretascii/gta6-tr-yama) (MIT).
- **Kamus:** [`release/ANWindonesia/`](release/ANWindonesia) (`ANWindonesia_p01.tsv`..`p06.tsv` + `ANWindonesia.ini`), dihasilkan oleh [`src/tools/export_loader_tsv.py`](src/tools/export_loader_tsv.py) dari container v1.2.0 (tag `v1.2.0`).
- **Pipeline terjemahan:** [`src/`](src) — tool Python, tabel koreksi manual, dan checkpoint terjemahan.

Panduan rebuild: [`docs/BUILD.md`](docs/BUILD.md).

## English Overview

**Indonesia Localization (ANWindonesia) v1.2.1** is an open-source Indonesian translation mod for **Grand Theft Auto VI** on Windows x64 (PC build 1.0.2.1). It uses a small open-source Rust loader (`ANWindonesia_v1.2.1.dll` / `.asi`, 270 KB) plus the `ANWindonesia\` data folder (`ANWindonesia_p01.tsv`..`p06.tsv` + `ANWindonesia.ini`) in your launcher's `mods` folder — or the loader renamed to `winmm.dll` beside the game executable for launchers that load `winmm.dll` from there (LarpCity, VIctory, etc.). The translation covers all 575,000 text slots: 569,221 translated into Indonesian and 5,779 intentionally kept as-is (social handles, emoji, numbers, official names). Translation content is unchanged from v1.2.0; v1.2.1 replaces the flagged 37 MB container DLL with a clean, auditable loader. **This project is completely FREE — if you paid for it, you were scammed.**

## Lisensi

Proyek ini memakai **MIT License** (lisensi open source). Teks lengkapnya ada di [`LICENSE`](LICENSE); lisensi loader + atribusi pihak ketiga ada di [`loader/LICENSE`](loader/LICENSE) dan [`THIRD-PARTY.md`](THIRD-PARTY.md).

Artinya:
- **Boleh** dipakai, disalin, dibagikan, dimodifikasi, dan dijual, termasuk untuk keperluan komersial.
- Satu-satunya syarat: sertakan copyright notice dan salinan lisensi ini di setiap salinan atau versi modifikasi.
- Software diberikan "sebagaimana adanya" tanpa garansi.

## Catatan Hukum

Mod ini tidak berafiliasi dengan Rockstar Games atau Take-Two Interactive. Mod ini adalah proyek penggemar untuk pemain Indonesia. Rincian lisensi lengkap: [`LICENSE`](LICENSE); komponen pihak ketiga: [`THIRD-PARTY.md`](THIRD-PARTY.md).

## Kontributor & Kredit

Daftar lengkap ada di [`CONTRIBUTORS.md`](CONTRIBUTORS.md).

- **Kontributor:**
  - **Attala, ANW** — pemilik proyek, pipeline terjemahan, review manual, QA, dan rilis.
  - **[@erezeth](https://github.com/erezeth)** — ide kompatibilitas launcher universal lewat PR #1 *"feat: universal launcher mod compability"*; direalisasikan di v1.2.1 dengan loader Rust bersih (tanpa Ultimate ASI Loader, tanpa `winmm.dll` tambahan).
- **Kredit pihak ketiga:** **[@emretascii](https://github.com/emretascii)** — [`gta6-tr-yama`](https://github.com/emretascii/gta6-tr-yama) (MIT, © 2026 gta6-tr-yama contributors), arsitektur loader Rust + hook yang diadaptasi untuk `loader/` v1.2.1.
- **Asistensi AI:** pipeline terjemahan berbantuan AI, dilanjutkan review manual dan QA konsistensi oleh owner.
