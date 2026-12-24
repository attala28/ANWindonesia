# Review Table — GTA 6 Localization (Chapter 1–5)

> **Status review manusia (22 Desember 2026):** mod ini sedang dalam **progress review oleh manusia**.
> **Prologue: 100% sudah direview** (763/763 baris). **Chapter 1: ~50% sudah direview** (~6.800 dari 13.665 baris).
> Chapter 2–5, World Interactions, dan Remaining subtitles menunggu antrean review.
>
> **Mau membantu re-review atau terjemahan?** Download workbook di folder ini, edit kolom `Indonesia`,
> isi `Status` (`OK` / `Perlu cek` / `Perbaiki`) dan `Catatan`, lalu kirim balik lewat Issues/PR di repo
> ([github.com/attala28/ANWindonesia](https://github.com/attala28/ANWindonesia)).
> Bug report: buka tab **Issues**, sertakan nomor `Line` + teks Inggris + terjemahan sekarang + konteks adegan.

Workbook review per chapter (format v2):

| File | Baris | Misi | Sheet |
|---|---:|---:|---:|
| `chapter1_review_table.xlsx` | 13.665 | 22 | 25 |
| `chapter2_review_table.xlsx` | 4.272 | 15 | 18 |
| `chapter3_review_table.xlsx` | 17.296 | 29 | 32 |
| `chapter4_review_table.xlsx` | 17.667 | 25 | 28 |
| `chapter5_review_table.xlsx` | 5.842 | 10 | 13 |

Isi tiap workbook: `Ringkasan`, `Cara Pakai`, `Review`, lalu satu sheet per misi.

## World Interactions (Opsi A)

File: `world_interaction_review_table.xlsx` — 34.046 baris, 241 scene, 5 kategori, 9 sheet:
`Ringkasan`, `Cara Pakai`, `Daftar Scene` (241 root + judul), `Review`, dan 5 sheet kategori:
`Street encounter`, `Character interaction`, `Ambient conversation`, `Ambient scene`, `World scene`.

- Sheet kategori: `No | Root | Line | Indonesia | English | Pembicara | Lawan Bicara | Label | Status | Catatan`
- Sheet `Review`: `No | Kategori | Root | Line | Indonesia | English | Pembicara | Lawan Bicara | Label | Status | Catatan`
- Sumber: `world_interactions_subtitles\world_interactions_subtitles.tsv`, daftar scene `scenes.tsv`, status `review_status.tsv`.
- Pencocokan label: prefix root + alias prefix (mis. label `IE_ATMCR_*` -> scene `IE_ATCM`, 123 baris) + override label untuk label bersama (`SWS_MOTLHN`/`SWS_MTLHB`); detail di `world_interactions_subtitles\SUMMARY.md`.
- Sync edit world interaction:

```powershell
python tools\sync_world_review_edits.py          # cek diff (dry-run)
python tools\sync_world_review_edits.py --apply  # terapkan + export ulang xlsx
```

## Remaining Subtitles (di luar Chapter 1–5 & World Interactions)

File: `remaining_review_table.xlsx` — 397.509 baris, 6 sheet:
`Ringkasan`, `Cara Pakai`, `Daftar Arc` (25 arc Story), `Review`, `Story`, `Non-story`.

- Sheet `Story`: 151.329 baris (group `story`), kolom `No | Arc | Root | Line | Indonesia | English | Pembicara | Lawan Bicara | Label | Status | Catatan`.
- Sheet `Non-story`: 246.180 baris (core 244.496 + minigame 1.684), kolom `No | Grup | Line | Indonesia | English | Pembicara | Lawan Bicara | Label | Status | Catatan`.
- Sheet `Review`: semua baris dengan kolom `No | Jenis | Grup | Arc | Root | Line | Indonesia | English | Pembicara | Lawan Bicara | Label | Status | Catatan` — filter `Jenis` untuk Story/Non-story, atau `Grup` untuk core/minigame.
- Sumber: `remaining_subtitles\remaining_subtitles.tsv`, ringkasan `story_arcs.tsv` / `stats.json`, status `review_status.tsv`.
- Cakupan: semua dialogue non-kosong di luar Chapter 1–5 dan World Interactions. Total seluruh workbook review = 58.742 (Chapter 1–5) + 34.046 (World) + 397.509 (Remaining) = **490.297** = semua dialogue non-kosong di `en-US.tsv` (494.617 dialogue termasuk 4.320 placeholder kosong).
- 109.359 baris Story belum punya Arc/Root (label tidak punya root di metadata/tanpa `label_name`); tetap disertakan dan bisa difilter dari kolom Arc/Root yang kosong.
- 64 baris "Main story" (`ANT_GIVE` 15 + `ANT_RECOV` 49, semua "Dubious Provenance") sudah dipindahkan ke Chapter 3 sebagai misi 6 & 7 (extra scenes); tidak lagi ada di remaining.
- Sync edit remaining:

```powershell
python tools\sync_remaining_review_edits.py          # cek diff (dry-run)
python tools\sync_remaining_review_edits.py --apply  # terapkan + export ulang xlsx
```

## WhatUp (Pesan HP)

File: `whatup_review_table.xlsx` — 6.935 baris (6.898 pesan berteks + 37 pilihan balasan), 182 thread, 3 sheet: `Ringkasan`, `Cara Pakai`, `Review`.

- Sheet `Ringkasan`: 182 thread (nama thread, Thread ID, partisipan, Chapter, misi pertama, jumlah pesan, baris Review, override).
- Sheet `Review`: `No | Thread | Thread ID | Urutan | Line | Indonesia | English | Pembicara | Lawan Bicara | Label | Tipe | Status | Catatan`.
- `Urutan` = urutan pesan di thread; `170.1` dst = pilihan balasan (reply) yang ditawarkan setelah pesan ke-170.
- Satu teks bisa muncul di beberapa pesan dengan `Line` yang sama; edit di satu baris berlaku untuk semua baris dengan `Line` itu.
- 600 pesan foto/kosong tanpa teks tidak dimasukkan. Sumber pesan: dataset "The phone: contacts, texts, calls and apps" (LeonidaPedia, file game 1.0.2.1).
- Hash `8885c892` (Line 277537, "Car's been dealt with. Still got his stuff though.") bentrok dengan baris 386955 di `en-US.tsv` dan tidak termuat di DLL — ditandai `Perlu cek`.
- Sync edit WhatUp:

```powershell
python tools\sync_whatup_review_edits.py          # cek diff (dry-run)
python tools\sync_whatup_review_edits.py --apply  # terapkan + export ulang xlsx
```

## Pemisahan UI, Social Media, Live Chat + Unlisted (25 Desember 2026)

Empat workbook untuk data yang belum ada di workbook review lama:

| File | Baris | Isi |
|---|---:|---|
| `ui_review_table.xlsx` | 43.069 | `Ringkasan` + `UI` — **UI murni** (prompt, HUD, menu, tombol, tooltip, notifikasi, tips, deskripsi, nama item/tempat); tanpa social media dan live chat |
| `social_media_review_table.xlsx` | 16.029 | `Ringkasan` + `Social Media` — 15.433 dari worklist group `social` + 596 dari UI (iklan sponsor 238, berita/artikel 337, postingan 10, forum 6, akun/handle 4, komentar 1) |
| `live_chat_review_table.xlsx` | 1.412 | `Ringkasan` + `Live Chat` — live stream chat dari UI: core/0726 1.061 + core/0953 351 |
| `unlisted_review_table.xlsx` | 22.242 | `Ringkasan`, `Temuan`, `Daftar File` + `Other text` 82, `DUP` 12.273, `AUTOKEEP` 9.887 (tanpa UI dan tanpa `Social`) |

Dengan keempat workbook ini, **seluruh 579.496 baris worklist sudah terwakili di workbook review**
(496.745 workbook lama + 82.752 empat workbook ini − 1 baris overlap 439596 = 579.496; 82.752 = 43.069 + 16.029 + 1.412 + 22.242).

- `ui_review_table.xlsx` — 43.069 baris UI murni. Kolom: `No | Line | Indonesia | English | Flag | Status | Catatan`.
  Flag: `gue/lo` 1.530 baris; `sebut Jason/Lucia` 661 baris. Sebelumnya 45.077 baris `ui`; 596 baris social media dan 1.412 baris live chat sudah dipindah ke workbook masing-masing.
- `social_media_review_table.xlsx` — 16.029 baris social media. Kolom: `No | Sumber | Jenis | Line | Indonesia | English | Flag | Status | Catatan`.
  `Sumber`: `UI (dipisah dari ui_review_table.xlsx)` 596 baris + `Social (worklist group=social)` 15.433 baris. `Jenis`: Postingan/komentar, Iklan sponsor, Berita/artikel, Postingan, Forum/postingan, Akun/handle, Komentar.
- `live_chat_review_table.xlsx` — 1.412 baris live stream chat. Kolom: `No | Asal | Line | Indonesia | English | Flag | Status | Catatan`.
  `Asal`: `UI — core/0726` (1.061) atau `UI — core/0953` (351).
- `Other text` (unlisted) — 82 baris: `chapter1..5_other_text.tsv` (32) + `world_interactions_subtitles_other_text.tsv` (50).
  Kolom: `No | Sumber | Kategori | Mission/Arc | Line | Indonesia | English | Flag | Status | Catatan`.
  15 baris ditandai Flag `gue/lo`; 2 baris `chapter1_other_text` (Line 351478, 408805) ditandai `Perlu cek`.
- `DUP` (unlisted) — 12.273 baris DUP belum terdaftar (ui 12.100, social 173): duplikat dari canonical TRANS (kolom 4 worklist).
  Kolom: `No | Line | Canonical | Group | Indonesia | English | Status | Catatan`; ID = terjemahan canonical.
- `AUTOKEEP` (unlisted) — 9.887 baris belum terdaftar: 5.473 berteks dipertahankan apa adanya (social 4.661, ui 703,
  speaker_name 109) + 4.414 placeholder kosong (dialogue 4.320, ui 94).
  Kolom: `No | Line | Group | Indonesia | English | Flag | Status | Catatan`; ID = EN (dipertahankan).
  Placeholder kosong ditandai `Placeholder kosong (EN & ID kosong)` di Catatan.
- `Flag` = penanda otomatis: `gue/lo` (ID memakai gue/lo — bukan pasangan Jason↔Lucia), `sebut Jason/Lucia` (EN/ID menyebut Jason/Lucia/Jay/Lu).
- `Temuan` (unlisted) mencatat hasil audit register **Jason ↔ Lucia** (gue/lo → aku/kamu; `Lu`/`Jay` dipertahankan) termasuk sisa 129 baris di thread grup WhatUp yang sudah dikonversi.
- Workbook-workbook ini belum punya skrip sync otomatis; edit `Indonesia` / `Status` / `Catatan` lalu laporkan lewat Issues/PR.
- Judul misi utama (chapter) di UI memakai **default English**: 55 baris (mis. `Prolog` → `Prologue`, `Misi Sarapan` → `Breakfast Run`, `Naikin Gue` → `Buck Me`). Nama misi pada baris `Blip Misi` dan nama job/misi non-main tetap memakai terjemahan Indonesia. Sudah diterapkan ke `ui_review_table.xlsx` + `manual_overrides.tsv`; belum di-pack ulang ke DLL.

## Usulan Baku UI, Social Media, Live Chat (belum diterapkan) — 25 Desember 2026

Tiga workbook usulan baku terpisah untuk diverifikasi. **Belum diterapkan** ke workbook review asli (`ui_review_table.xlsx`, `social_media_review_table.xlsx`, `live_chat_review_table.xlsx`), data permainan, atau DLL.

| File | Baris `Semua` | Usulan berubah | Sheet |
|---|---:|---:|---|
| `ui_baku_review_table.xlsx` | 43.069 (Semua UI) | 3.603 | `Ringkasan`, `Semua UI`, `Perubahan`, `Aturan` (564 pola), `Perlu Cek` (333) |
| `social_media_baku_review_table.xlsx` | 16.029 (Semua) | 11.511 | `Ringkasan`, `Semua`, `Perubahan`, `Aturan` (520 pola), `Perlu Cek` (1.567) |
| `live_chat_baku_review_table.xlsx` | 1.412 (Semua) | 626 | `Ringkasan`, `Semua`, `Perubahan`, `Aturan` (157 pola), `Perlu Cek` (87) |

- Sheet `Semua` / `Semua UI` memuat **semua baris** (termasuk yang tidak berubah seperti prompt loot, mission description, objective, brief); kolom `Usulan baku` = teks sekarang atau teks usulan.
- Sheet `Perubahan` hanya memuat baris yang diusulkan berubah: kolom `Sebelum` vs `Sesudah` + alasan perubahan; `Status` sengaja kosong untuk verifikasi.
- Sheet `Aturan` merangkum semua pola penggantian dan jumlah baris terdampak; `Perlu Cek` memuat baris yang perlu keputusan manual.
- Baris berbahasa asing murni (Spanyol/Inggris) tidak diubah otomatis (deteksi heuristik): 529 baris social media dan 125 baris live chat dilewati; UI memakai daftar baris asing yang sudah ditandai.
- Workbook review asli tidak diubah; usulan ini belum disinkronkan.

## Main Mission Titles — default English (25 Desember 2026)

`main_mission_review_table.xlsx` khusus untuk **judul misi utama (main mission) Chapter 1–5**. Nama misi pada baris `Blip Misi` dan nama job/misi non-main **tidak termasuk** (tetap terjemahan Indonesia).

| File | Baris | Isi |
|---|---:|---|
| `main_mission_review_table.xlsx` | 95 judul unik | `Ringkasan`, `Main Mission`, `Perubahan Main Mission` (55 judul) |

- 95 judul unik dari sheet misi Chapter 1–5: **55 diubah ke default English**, 37 sudah English sejak awal, 3 judul tidak ditemukan baris UI yang sama persis (`What's in the Bag`, `Antique Search`, `PhotoShoot`).
- `Main Mission` — kolom `No | Chapter | Slot Misi | Judul Default English | Line (UI) | Sebelum (Indonesia) | Sesudah (Indonesia sekarang) | Status Ubah | Status | Catatan`.
- `Perubahan Main Mission` — hanya 55 judul yang diubah dari terjemahan Indonesia ke default English; kolom `Status` kosong untuk verifikasi.
- Sudah diterapkan ke `ui_review_table.xlsx` + `manual_overrides.tsv`; DLL belum di-pack ulang.

### Usulan Transcreation Judul Main Mission (belum diterapkan)

`main_mission_transcreation_review_table.xlsx` berisi usulan adaptasi bahasa Indonesia untuk **semua 95 judul misi utama** Chapter 1–5 dengan teknik transcreation (adaptasi idiom, plesetan, nuansa; nama karakter/tempat/geng & istilah ikonik dipertahankan).

| File | Baris | Isi |
|---|---:|---|
| `main_mission_transcreation_review_table.xlsx` | 95 usulan | `Ringkasan`, `Transcreation` (95), `Perubahan` (90) |

- 90 judul diusulkan berubah dari default English; 5 judul tetap/DNT (`Feng Shui`, `Moses`, `Tyrone`, `Sinfrontera National Bank`, `Ocean Beach`).
- Kolom: `No | Chapter | Slot Misi | Line UI | Judul Default English | Usulan Judul Indonesia | Terjemahan Lama (jika ada) | Kategori | Teknik Adaptasi | Nuansa / Alasan | Status`.
- Kolom `Status` kosong untuk verifikasi; **belum diterapkan** ke `ui_review_table.xlsx`, `manual_overrides.tsv`, data, atau DLL.

## Kolom

Sheet misi: `No | Line | Indonesia | English | Pembicara | Lawan Bicara | Label | Status | Catatan`

Sheet `Review` (gabungan semua misi): `No | Misi | Root | Line | Indonesia | English | Pembicara | Lawan Bicara | Status | Catatan`

- `Line` = `line_no` di `en_source/en-US.tsv`; **kunci stabil** untuk bug report dan sinkronisasi (jangan diubah).
- `Indonesia` = teks final yang dipakai build; **edit di sini** untuk memperbaiki terjemahan.
- `Status` = dropdown `OK` / `Perlu cek` / `Perbaiki` (boleh kosong).
- `Catatan` = alasan/usulan perbaikan.
- `—` = tidak ada data; `No Voice` = placeholder suara game; `chr_<hash>` = karakter tanpa nama.

## Alur edit / bug report

1. Edit kolom `Indonesia` di sheet misi (atau sheet `Review`), isi `Status` / `Catatan` bila perlu.
2. Jangan ubah kolom `Line`, `Misi`, `Root`, `English`, `Label`, `Pembicara`, `Lawan Bicara`.
3. Jangan menambah/menghapus baris. Sorting/filter aman selama satu baris tetap utuh.
4. Simpan workbook `.xlsx`.
5. Dari folder proyek jalankan:

```powershell
python tools\sync_review_edits.py --chapter 3          # cek diff (dry-run, belum mengubah file)
python tools\sync_review_edits.py --chapter 3 --apply  # terapkan perubahan
```

`--apply` akan:
- backup file terdampak ke `C:\Users\ANW\AppData\Local\Temp\opencode\sync_review_backup_chN_<waktu>\`;
- menulis perubahan terjemahan ke `en_source\manual_overrides.tsv` (override);
- memperbarui `chapterN_subtitles\chapterN_subtitles.tsv`, `.jsonl`, dan `per_mission\*.tsv`;
- menyimpan `Status`/`Catatan` ke `chapterN_subtitles\review_status.tsv` (bertahan saat export ulang);
- menulis log diff ke `chapterN_subtitles\sync_logs\review_sync_<waktu>.tsv`;
- export ulang workbook `.xlsx`.

6. Kalau perubahan mau masuk ke game: `python tools\pack_dll.py` (build DLL).

## Sumber & script

- Data sumber: `chapterN_subtitles\chapterN_subtitles.tsv`, `world_interactions_subtitles\world_interactions_subtitles.tsv`, dan `remaining_subtitles\remaining_subtitles.tsv` (flat; CSV tidak dibuat lagi).
- Export workbook: `python tools\export_review_table.py --chapter N` (atau tanpa `--chapter` untuk semua), `python tools\export_world_review_table.py`, dan `python tools\export_remaining_review_table.py`.
- Sinkron edit: `python tools\sync_review_edits.py --chapter N [--apply] [--no-export]`, `python tools\sync_world_review_edits.py [--apply] [--no-export]`, dan `python tools\sync_remaining_review_edits.py [--apply] [--no-export]`.
- Build filter: `python tools\filter_chapter_subtitles.py --chapter N`, `python tools\filter_world_interactions.py`, dan `python tools\filter_remaining_subtitles.py`.
- `Status`/`Catatan` hanya anotasi review, tidak ikut di-build ke game.
- Catatan data: Line `471351` (`IE_QQFLTL`) sebelumnya berisi output model loop 255.983 karakter (`F-f-f...`); sudah di-override menjadi `A-anjir...` di `en_source\manual_overrides.tsv` agar workbook valid.
