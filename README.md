# Indonesian Localization untuk GTA 6

![Banner Indonesia Localization](docs/assets/banner.jpg)

> ### THIS PROJECT IS COMPLETELY FREE
> **Proyek ini 100% gratis dan tidak untuk dijual.** Jika kamu mendapatkannya dengan membayar, itu penipuan. Sumber resmi satu-satunya: [github.com/attala28/ANWindonesia](https://github.com/attala28/ANWindonesia).


[![Terjemahan](https://img.shields.io/badge/Terjemahan-98.99%25-brightgreen?style=flat-square)](#status-terjemahan)
[![Worklist](https://img.shields.io/badge/Worklist-100%25-brightgreen?style=flat-square)](#status-terjemahan)
[![Review Manusia](https://img.shields.io/badge/Review_Manusia-Prologue_100%25_%E2%80%A2_Ch1_%7E50%25_%E2%80%A2_Ch2_%7E20%25-yellow?style=flat-square)](#status-review-manusia)
[![Platform](https://img.shields.io/badge/Platform-Windows%20x64-blue?style=flat-square)](#cara-pasang)
[![Loader](https://img.shields.io/badge/Loader-Port%20%2F%20Launcher-purple?style=flat-square)](#cara-pasang)
[![Lisensi](https://img.shields.io/badge/Lisensi-Noncommercial%20%2F%20Boleh%20Dimodifikasi-red?style=flat-square)](LICENSE)
[![100% FREE](https://img.shields.io/badge/100%25-FREE-brightgreen?style=for-the-badge&labelColor=111111)](#this-project-is-completely-free)

**Indonesia Localization** adalah mod yang menampilkan teks GTA 6 dalam **Bahasa Indonesia**: menu, tombol, petunjuk layar, dan dialog karakter. Mod ini dipasang sebagai satu file DLL di folder `mods` pada folder port/launcher yang kamu pakai.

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
| Build terbaru | 23 Desember 2026 (beta18, branch `beta`) |

Teks yang dibiarkan apa adanya sengaja tidak diterjemahkan, karena mengubahnya justru membuat maknanya salah. Contohnya nama resmi, handle akun, dan emoji.

## Status Review Manusia

> **Mod ini saat ini sedang dalam progress review oleh manusia** — baris demi baris dikoreksi manual oleh owner.

| Bagian | Line dimodifikasi | Review manusia |
|---|---:|---|
| **Prologue** (Chapter 1) | 69 | **100% sudah direview** |
| **Chapter 1** (22 misi) | 159 | **~50% sudah direview** |
| **Chapter 2** (15 misi) | 9 | **~20% sudah direview** |
| Chapter 3–5, World Interactions, Remaining | 6.070 | Menunggu antrean review |
| **Total** | **6.238** | |

*Line dimodifikasi = jumlah baris yang punya override manual di `manual_overrides.tsv` (total 6.238). Rincian lainnya: Chapter 3 = 40 · Chapter 4 = 11 · Chapter 5 = 11 · World Interactions = 264 · Remaining = 5.634 · lain-lain (UI/teks di luar TSV chapter) = 110.*

Baris yang belum terselesaikan review manusia masih memakai hasil terjemahan mesin + QA otomatis.

> **Catatan owner:** Ini side project dan dikerjakan oleh 1 orang. Review manual memang lama prosesnya — dan saat saya review, ternyata tidak banyak yang diganti karena hasil terjemahan AI hampir sempurna.

Data lengkap progress review + **data modifikasi oleh owner** (39 baris edit langsung + 163 override terkait review): [`docs/OWNER_REVIEW.md`](docs/OWNER_REVIEW.md) · lampiran TSV: [`docs/owner_modifications.tsv`](docs/owner_modifications.tsv). Kedua file ini juga dilampirkan di [Releases v1.1.0](https://github.com/attala28/ANWindonesia/releases/tag/v1.1.0).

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
2. Unduh `ANWindonesia.dll` dari [Release v1.1.0](https://github.com/attala28/ANWindonesia/releases/tag/v1.1.0)
   (atau dari folder `release/` di repo ini).
3. Salin file tersebut ke folder `mods` di dalam folder port/launcher kamu (folder yang berisi `.exe` port tersebut).
4. Jalankan game. Jika menu pause sudah berbahasa Indonesia, mod aktif.

Panduan lengkap, termasuk cara cek file dan cara kembali ke versi asli, ada di [`docs/INSTALL.md`](docs/INSTALL.md).

## Verifikasi File

Pastikan file yang kamu unduh tidak rusak atau berubah dengan membandingkan SHA-256-nya:

```powershell
Get-FileHash -Algorithm SHA256 release\ANWindonesia.dll
```

Hasilnya harus (build terbaru — rilis v1.1.0):

```
04116893910f408a2946b4552495d3d4c0073bca6a23d4fb5281817cfa116c92
```

Rilis sebelumnya (v1.0.0, tag `v1.0.0`) punya SHA-256 `e897b06d371c07d77463b94e0eaa482c7ddb15e4ee9f5d2bc1bcf1efe248657c`.

Ukuran file yang benar: **36.973.568 byte** (semua build).

## Pertanyaan Umum

Jawaban lengkap ada di [`docs/FAQ.md`](docs/FAQ.md). Ringkasannya:

- **Apakah nama file DLL boleh diubah?** Boleh. Loader memindai seluruh isi folder `mods`.
- **Apakah mod ini mengubah save game?** Tidak.
- **Bagaimana cara melaporkan terjemahan yang kurang tepat?** Buka tab Issues dan sertakan teks Inggris, terjemahan sekarang, dan konteks adegannya.

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [`docs/INSTALL.md`](docs/INSTALL.md) | Cara pasang, verifikasi, update, dan rollback |
| [`docs/FAQ.md`](docs/FAQ.md) | Pertanyaan umum dan cara melapor |
| [`docs/CHANGELOG.md`](docs/CHANGELOG.md) | Riwayat rilis |
| [`docs/OWNER_REVIEW.md`](docs/OWNER_REVIEW.md) | Progress review manusia + data modifikasi owner |
| [`docs/TECHNICAL.md`](docs/TECHNICAL.md) | Struktur DLL dan alur kerja terjemahan |
| [`docs/BUILD.md`](docs/BUILD.md) | Membangun ulang DLL dari source code |
| [`src/`](src) | Source code pipeline + data terjemahan |

## Source Code

Seluruh source code pipeline terjemahan dipublikasikan di [`src/`](src): tool
Python, tabel koreksi manual, dan checkpoint terjemahan API — sehingga DLL bisa
dibangun ulang dan diaudit tanpa API key. Panduan rebuild:
[`docs/BUILD.md`](docs/BUILD.md).

## English Overview

**Indonesia Localization** is an open-source Indonesian translation mod for **Grand Theft Auto VI** on Windows x64. Install `release/ANWindonesia.dll` into the `mods` folder of your PC port/launcher. Only VODKA has been tested so far. The translation covers all 575,000 text slots: 569,221 translated into Indonesian and 5,779 intentionally kept as-is (social handles, emoji, numbers, official names). No English fallback text remains. **This project is completely FREE ? if you paid for it, you were scammed.**

## Lisensi

Proyek ini memakai **PolyForm Noncommercial License 1.0.0**. Teks lengkapnya ada di [`LICENSE`](LICENSE).

Artinya:
- **Boleh** dipakai, disalin, dibagikan, dan dimodifikasi untuk keperluan pribadi atau nonkomersial.
- **Tidak boleh** dijual atau dipakai untuk mencari keuntungan komersial.
- Jika kamu membagikan versi modifikasi, sertakan juga salinan lisensi ini dan credit ke pembuat aslinya.
- **Dilarang menjual** mod ini atau versi modifikasinya dalam bentuk apa pun.

## Catatan Hukum

Mod ini tidak berafiliasi dengan Rockstar Games atau Take-Two Interactive. Mod ini adalah proyek penggemar untuk pemain Indonesia. Rincian lisensi lengkap: [`LICENSE`](LICENSE).

## Kredit

- **Proyek dan pemilik:** Attala, ANW
- **Asistensi AI:** proyek ini terutama menggunakan AI untuk terjemahan —
  model utama `qwen3.8-flash`, fallback `qwen4 uncensored` lokal &
  `claude-haiku-5-5` — lalu review manual + QA konsistensi oleh owner.
