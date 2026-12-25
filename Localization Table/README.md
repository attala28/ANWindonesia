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
  Flag: `gue/lo` 7 baris (sisa baris manual); `sebut Jason/Lucia` 661 baris. Sebelumnya 45.077 baris `ui`; 596 baris social media dan 1.412 baris live chat sudah dipindah ke workbook masing-masing.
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
- Judul main mission di UI sudah final hasil review manual: **82 transcreation bahasa Indonesia + 13 tetap English/DNT** (dari 95 judul unik; 3 judul tidak ada baris UI). Nama misi pada baris `Blip Misi` dan nama job/misi non-main tetap memakai terjemahan Indonesia. Sudah diterapkan ke `ui_review_table.xlsx` + `manual_overrides.tsv` dan di-pack ke DLL 25/12/2026 (sha256 `09c966e8…`, terpasang di `VODKA\mods\ANWindonesia_v1.2.0.dll`).

## Baku UI, Social Media Selektif, Live Chat - UI & Social selektif diterapkan; Live Chat belum (25 Desember 2026)

Tiga workbook usulan baku terpisah. **UI sudah diterapkan** ke `ui_review_table.xlsx` + `manual_overrides.tsv` (override E43) dan di-pack ke DLL 25/12/2026 (sha256 `09c966e8…`, terpasang di `VODKA\mods\ANWindonesia_v1.2.0.dll`). **Social Media diterapkan selektif** untuk Berita/artikel + Iklan sponsor (override E45, 423 baris); **Live Chat belum diterapkan**.

| File | Baris `Semua` | Usulan berubah | Status |
|---|---:|---:|---|
| `ui_baku_review_table.xlsx` | 43.069 (Semua UI) | 3.603 (3.596 diterapkan; 7 manual dipertahankan) | Diterapkan ke UI + override |
| `social_media_baku_review_table.xlsx` | 16.029 (Semua) | 11.511 (423 diterapkan selektif; 5 iklan dikecualikan) | Diterapkan selektif (Berita/artikel + Iklan sponsor); non-formal tidak diterapkan |
| `live_chat_baku_review_table.xlsx` | 1.412 (Semua) | 626 | Belum diterapkan |

- Sheet `Semua` / `Semua UI` memuat **semua baris** (termasuk yang tidak berubah seperti prompt loot, mission description, objective, brief); kolom `Usulan baku` = teks sekarang atau teks usulan.
- Sheet `Perubahan` memuat baris yang diusulkan berubah: kolom `Sebelum` vs `Sesudah` + alasan perubahan. Untuk UI, kolom `Status` menandai `Diterapkan` (3.596) atau `Manual dipertahankan` (7).
- UI: **3.596 dari 3.603 usulan diterapkan**. Tujuh baris yang sudah memiliki override manual sebelumnya dipertahankan apa adanya: Line 246096, 246108, 249692, 257153, 275512, 275617, 278886. Perubahan manual UI lain seperti `Loot`, `Tenangkan`, `WAiNK IT`, `Damage`, dan judul main mission juga tidak diubah.
- Sheet `Aturan` merangkum semua pola penggantian dan jumlah baris terdampak; `Perlu Cek` memuat baris yang perlu keputusan manual (belum diterapkan).
- Baris berbahasa asing murni (Spanyol/Inggris) tidak diubah otomatis (deteksi heuristik): 529 baris social media dan 125 baris live chat dilewati; UI memakai daftar baris asing yang sudah ditandai.
- Social Media selektif: **423 baris** diterapkan (Berita/artikel 256 + Iklan sponsor 167). Lima baris iklan dikecualikan agar nada iklan tetap santai: Line 307339, 307624, 312272, 316983, 322105. Postingan/komentar/forum/akun/komentar (15.454 baris) tidak diubah.
- Audit typo menyeluruh (E44): 70 baris diperbaiki (41 UI, 28 Remaining, 1 World); 8 baris `sama sama` dipertahankan.
- `live_chat_review_table.xlsx` belum diubah; usulan baku Live Chat masih menunggu verifikasi.

## Main Mission Titles — final hasil review manual (25 Desember 2026)

`main_mission_review_table.xlsx` khusus untuk **judul misi utama (main mission) Chapter 1–5**. Nama misi pada baris `Blip Misi` dan nama job/misi non-main **tidak termasuk** (tetap terjemahan Indonesia).

| File | Baris | Isi |
|---|---:|---|
| `main_mission_review_table.xlsx` | 95 judul unik | `Ringkasan`, `Main Mission` (95), `Perubahan Main Mission` (79) |
| `main_mission_transcreation_review_table.xlsx` | 95 usulan final | `Ringkasan`, `Transcreation` (95), `Perubahan` (82) |

- 95 judul unik dari sheet misi Chapter 1–5: **82 transcreation bahasa Indonesia**, **13 tetap English/DNT** (`Feng Shui`, `Moses`, `Tyrone`, `Sinfrontera National Bank`, `Ocean Beach`, `Buck Me`, `Home Sweet Home`, `Girls' Trip`, `Slam Dunk`, `Thrillbillies`, `Checking Out`, `Cooties`, `VC Baby`), 3 judul tidak ada baris UI yang sama persis (`What's in the Bag`, `Antique Search`, `PhotoShoot`).
- `Main Mission` — kolom `No | Chapter | Slot Misi | Judul Default English | Line (UI) | Sebelum (Indonesia) | Sesudah (Indonesia sekarang) | Status Ubah | Status | Catatan`.
- `Perubahan Main Mission` — 79 judul transcreation yang punya baris UI; kolom `Status` kosong.
- `main_mission_transcreation_review_table.xlsx` — hasil review manual user (29 judul diedit manual dari usulan awal); sheet `Transcreation` 95 judul, `Perubahan` 82 judul non-DNT; kolom `Kategori` = `Transcreation` / `DNT / tetap`.
- Sudah diterapkan ke `ui_review_table.xlsx` (92 baris judul) + `manual_overrides.tsv` (override E41, 92 entri) dan di-pack ke DLL 25/12/2026 (sha256 `09c966e8…`).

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
- backup file terdampak ke `sync_review_backup_chN_<waktu>\`;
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
