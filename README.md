# Indonesian Localization untuk GTA 6

![Banner Indonesia Localization](docs/assets/banner.jpg)

> ### THIS PROJECT IS COMPLETELY FREE
> **Proyek ini 100% gratis dan tidak untuk dijual.** Jika kamu mendapatkannya dengan membayar, itu penipuan.
> mods should be free and should never be locked behind a paywall.


[![Terjemahan](https://img.shields.io/badge/Terjemahan-98.99%25-brightgreen?style=flat-square)](#status-terjemahan)
[![Worklist](https://img.shields.io/badge/Worklist-100%25-brightgreen?style=flat-square)](#status-terjemahan)
[![Review Manusia](https://img.shields.io/badge/Review_Manusia-16.293_baris_dimodifikasi-yellow?style=flat-square)](#status-review-manusia)
[![Platform](https://img.shields.io/badge/Platform-Windows%20x64-blue?style=flat-square)](#cara-pasang)
[![Loader](https://img.shields.io/badge/Loader-Ultimate%20ASI%20Loader-purple?style=flat-square)](#cara-pasang)
[![Lisensi](https://img.shields.io/badge/Lisensi-MIT-green?style=flat-square)](LICENSE)
[![100% FREE](https://img.shields.io/badge/100%25-FREE-brightgreen?style=for-the-badge&labelColor=111111)](#this-project-is-completely-free)

**Indonesia Localization** adalah mod yang menampilkan teks GTA 6 dalam **Bahasa Indonesia**: menu, tombol, petunjuk layar, dan dialog karakter. Mod ini dipasang sebagai `ANWindonesia_v1.2.0.asi` bersama Ultimate ASI Loader (`winmm.dll`) di folder game/launcher Windows x64.

## Fitur

- **Menu dan antarmuka** berbahasa Indonesia, termasuk menu pause, Settings, Store, Peta, dan Bantuan.
- **Dialog karakter** dengan gaya bahasa yang disesuaikan: slang Jakarta untuk jalanan, bahasa baku untuk polisi dan militer.
- **Humor dan sarkasme** tetap dipertahankan, bukan diterjemahkan secara kaku.
- **Tag teks game** (misalnya `~sl:`, `~1b~`) tetap utuh, jadi tampilan dan fungsi game tidak rusak.
- **Data save tidak tersentuh.** Mod hanya mengganti teks di dalam DLL.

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
| Build terbaru | 25 Desember 2026 (v1.2.0) |

Teks yang dibiarkan apa adanya sengaja tidak diterjemahkan, karena mengubahnya justru membuat maknanya salah. Contohnya nama resmi, handle akun, dan emoji.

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

1. **Tutup game** sepenuhnya.
2. Ambil `winmm.dll` dan `ANWindonesia_v1.2.0.asi` dari folder [`release/`](release) di repo ini.
3. Salin kedua file ke folder game/launcher kamu (folder yang berisi `.exe`).
4. Jalankan game. Jika menu pause sudah berbahasa Indonesia, mod aktif.

> Mod memakai Ultimate ASI Loader 10.1.4 x64 dan tidak bergantung pada folder `mods`, jadi bisa dipakai di port/launcher Windows x64 yang memuat game dari folder `.exe` tersebut. Jika folder game sudah punya `winmm.dll` asli, backup dulu dan rename ke `winmmHooked.dll`. Ekstensi `.asi` wajib dipertahankan.

Panduan lengkap, termasuk cara cek file dan cara kembali ke versi asli, ada di [`docs/INSTALL.md`](docs/INSTALL.md).

## Verifikasi File

Pastikan file yang kamu unduh tidak rusak atau berubah dengan membandingkan SHA-256-nya:

```powershell
Get-FileHash -Algorithm SHA256 release\ANWindonesia_v1.2.0.asi
Get-FileHash -Algorithm SHA256 release\winmm.dll
```

Hasilnya harus (build terbaru — v1.2.0):

```
09c966e8a5bd888ff20cc36d1e9b18f81a99c08281be9723453e330da23d41da  ANWindonesia_v1.2.0.asi
c4248c3cf49f2647d15a32d546cd30bfb5f572e5c95c80e62b0389baaf8920d68  winmm.dll
```

`winmm.dll` adalah Ultimate ASI Loader 10.1.4 x64.

Rilis sebelumnya: v1.1.2 (tag `v1.1.2`) SHA-256 `278ec610d687693d361007e0070e847c842c301fbd1b73149f1291edec934de6`; v1.1.1 SHA-256 `1e2aafddefa4f5102ac137f330309a716da7a2ac2a2aca05190d4edb34972b25`; v1.0.0 SHA-256 `e897b06d371c07d77463b94e0eaa482c7ddb15e4ee9f5d2bc1bcf1efe248657c`.

Ukuran file yang benar: **36.973.568 byte** untuk `.asi`, dan **7.920.488 byte** untuk `winmm.dll`.

## Pertanyaan Umum

Jawaban lengkap ada di [`docs/FAQ.md`](docs/FAQ.md). Ringkasannya:

- **Apakah nama file DLL boleh diubah?** Ekstensi `.asi` wajib dipertahankan; `winmm.dll` juga jangan di-rename.
- **Apakah mod ini mengubah save game?** Tidak.
- **Bagaimana cara melaporkan terjemahan yang kurang tepat?** Buka tab Issues dan sertakan teks Inggris, terjemahan sekarang, dan konteks adegannya.

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [`docs/INSTALL.md`](docs/INSTALL.md) | Cara pasang, verifikasi, update, dan rollback |
| [`docs/FAQ.md`](docs/FAQ.md) | Pertanyaan umum dan cara melapor |
| [`docs/CHANGELOG.md`](docs/CHANGELOG.md) | Riwayat rilis |
| [`docs/OWNER_REVIEW.md`](docs/OWNER_REVIEW.md) | Progress review manusia + data modifikasi owner |
| [`docs/manual_overrides.txt`](docs/manual_overrides.txt) | Daftar 16.293 koreksi manual (line_no, teks, catatan) |
| [`docs/TECHNICAL.md`](docs/TECHNICAL.md) | Struktur DLL dan alur kerja terjemahan |
| [`docs/BUILD.md`](docs/BUILD.md) | Membangun ulang DLL dari source code |
| [`src/`](src) | Source code pipeline + data terjemahan |

## Source Code

Seluruh source code pipeline terjemahan dipublikasikan di [`src/`](src): tool
Python, tabel koreksi manual, dan checkpoint terjemahan — sehingga DLL bisa
dibangun ulang dan diaudit secara lokal. Panduan rebuild:
[`docs/BUILD.md`](docs/BUILD.md).

## English Overview

**Indonesia Localization** is an open-source Indonesian translation mod for **Grand Theft Auto VI** on Windows x64. Copy `release/winmm.dll` (Ultimate ASI Loader) and `release/ANWindonesia_v1.2.0.asi` into the game/launcher folder (the folder containing the `.exe`). The translation covers all 575,000 text slots: 569,221 translated into Indonesian and 5,779 intentionally kept as-is (social handles, emoji, numbers, official names). No English fallback text remains. **This project is completely FREE ? if you paid for it, you were scammed.**

## Lisensi

Proyek ini memakai **MIT License** (lisensi open source). Teks lengkapnya ada di [`LICENSE`](LICENSE).

Artinya:
- **Boleh** dipakai, disalin, dibagikan, dimodifikasi, dan dijual, termasuk untuk keperluan komersial.
- Satu-satunya syarat: sertakan copyright notice dan salinan lisensi ini di setiap salinan atau versi modifikasi.
- Software diberikan "sebagaimana adanya" tanpa garansi.

## Catatan Hukum

Mod ini tidak berafiliasi dengan Rockstar Games atau Take-Two Interactive. Mod ini adalah proyek penggemar untuk pemain Indonesia. Rincian lisensi lengkap: [`LICENSE`](LICENSE); komponen pihak ketiga: [`THIRD-PARTY.md`](THIRD-PARTY.md).

## Kredit

- **Proyek dan pemilik:** Attala, ANW
- **Asistensi AI:** pipeline terjemahan berbantuan AI, dilanjutkan review manual dan QA konsistensi oleh owner.
