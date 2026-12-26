# TECHNICAL — DLL structure & translation pipeline

Dokumentasi teknis ringkas. Catatan reverse-engineering lengkap disimpan di
dokumen internal proyek (tidak dipublikasikan).

## 1. Data structure inside the DLL

- DLL adalah PE x64 biasa; data mod dimuat melalui resource API Windows
  (`FindResourceW` / `LoadResource` / `LockResource`). Pohon resource
  (`IMAGE_RESOURCE_DIRECTORY`) berada di offset **0x69A00**; resource besar mulai
  di offset **0x7FD84** (header 44 byte + tabel + pool).
- **Hash table:** offset **0x7FDB0 .. 0x945F30** — **575.000 record × 16 byte**,
  little-endian: `[u32 0, u32 rel, u32 len, u32 hash]`.
  - `hash` = kolom hash dari `en-US.tsv`; tabel terurut naik berdasarkan hash.
  - `rel` = offset relatif terhadap awal pool **0x945F3C**; `len` = panjang string
    dalam byte **termasuk NUL**; string UTF-8, NUL-terminated.
- **Text pool:** offset **0x945F3C .. 0x20D42E5** = 24.699.817 byte.
  Byte 0..0x2D = satu string yatim (dipertahankan); record mulai di `rel=0x2D`.
- Modifikasi bersifat **in-place**: ukuran file dan semua offset tidak berubah;
  byte sebelum tabel dan setelah pool tidak disentuh (terverifikasi identik).

## 2. Critical quirk: mod lookup = upper_bound (off-by-one)

Lookup hash pada mod mengembalikan string record **berikutnya** (hash pertama yang
lebih besar dari yang diminta), bukan record yang cocok.

**Perbaikan di packer:** field hash pada tabel TIDAK diubah; teks digeser 1 record:
`record j (j>=1) = teks hash j-1`, `record 0 = teks hash terakhir` (wrap).
Verifikasi simulasi lookup: `sim_bad=0`, terverifikasi di game. Kasus tepi: hash
terbesar `0xffffe9e1` out-of-range — sama seperti perilaku container asli.

## 3. Rebuild container

DLL dibangun ulang dari **dump teks Inggris (`en-US.tsv`) + terjemahan proyek**;
isi container lama tidak dipakai. Semua 575.000 slot ditulis ulang.

## 4. Stray-keys guard (checkpoint parser)

Parser respons hanya menerima `LINE n:` untuk `n` yang diminta dalam batch; key di
luar batch diabaikan. Packer juga melewati key `k < start`. Checkpoint lama yang
terdampak sudah dibersihkan (backup internal).

## 5. Manual overrides

Koreksi manual disimpan di `en_source\manual_overrides.tsv` (TSV: `line_no`,
`fix`, `note`), dibaca packer setelah merge checkpoint dan **menang** atas output
checkpoint. File ini bersifat internal dan tidak dipublikasikan di repo.

## 6. Translation pipeline architecture

```
dump teks game ──> en-US.tsv (579.459 hash unik)
                       │
                       ▼
             en_source\worklist.tsv
             (458.133 baris terjemahan + baris keep-as-is/DUP)
                       │  pipeline API (batch, resumable checkpoint JSON,
                       │  fallback model saat konten terfilter, streaming)
                       ▼
             en_source\api_results\<model>\<start_line>.json
                       │  coverage-based resume: batch pending hanya jika ada
                       │  baris yang belum ada di checkpoint mana pun
                       ▼
             merge (mtime terbaru menang) + DUP resolve
                       + manual_overrides.tsv (menang)
                       ▼
             tools\pack_dll.py  ── container: backup DLL game asli (lokal)
                       │            shift 1 record (upper_bound quirk)
                       │            hitung slot: terjemahan + keep-as-is
                       ▼
             out\ANWindonesia.dll + dll_pack_manifest.txt
                       │            (rename ke ANWindonesia_v1.2.0.asi untuk rilis)
                       ▼
             install: salin .asi + winmm.dll (Ultimate ASI Loader) ke folder game/launcher
```

## 7. How to re-pack (dari folder proyek internal)

```
python tools\pack_dll.py
```

- Input: backup container DLL game asli + checkpoint
  `en_source\api_results\*\*.json` + `en_source\manual_overrides.tsv`.
- Output: `out\ANWindonesia.dll` + manifest `en_source\dll_pack_manifest.txt`.
- Deterministik: input sama ⇒ sha256 sama.
- Install: rename `out\ANWindonesia.dll` menjadi `.asi`, lalu salin bersama `winmm.dll` (Ultimate ASI Loader) ke folder game/launcher.

## 8. Quality maintenance

- Prompt diterjemahkan dalam beberapa versi (v1–v7) dengan snapshot dan manifest
  cutoff per batch disimpan internal untuk audit.
- Aturan kualitas utama: konsistensi istilah UI, sapaan sesuai jumlah/konteks,
  baris ber-tag bahasa tetap diterjemahkan (prefix & kata asing dipertahankan),
  interjeksi karakter dipertahankan, tidak menambah kata kasar di luar sumber.
- Audit berkala membandingkan hasil terjemahan dengan teks Inggris sumber; koreksi
  diterapkan lewat override.

## 9. Run operations notes

- Log run disimpan lokal (tidak dipublikasikan).
- Stop aman: hentikan proses Python; checkpoint tersimpan dan resume otomatis
  berbasis coverage.
- Timeout pada mode streaming berfungsi sebagai penjaga stall; batch yang gagal
  dialihkan ke model fallback.
