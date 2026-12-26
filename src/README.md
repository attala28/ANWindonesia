# src/ — Source Code Pipeline Lokalisasi

Folder ini berisi source code pipeline terjemahan ANWindonesia:

| Path | Isi |
|---|---|
| `tools/` | Skrip Python (standar library saja, tanpa dependensi pihak ketiga) |
| `tools/export_loader_tsv.py` | Ekstrak container v1.2.0 → `release/ANWindonesia/ANWindonesia_p01.tsv`..`p06.tsv` (kamus loader v1.2.1) |
| `en_source/manual_overrides.tsv` | Koreksi manual / review (16.293 entri) |
| `en_source/api_results/` | Checkpoint terjemahan (4.712 file) — build dapat direproduksi secara lokal |

Sejak **v1.2.1**, loader Rust di [`loader/`](../loader) membaca kamus
`ANWindonesia/ANWindonesia_p01.tsv`..`p06.tsv` yang dihasilkan `tools/export_loader_tsv.py`
dari container v1.2.0 (git tag `v1.2.0`). Container 37 MB tidak lagi dikirim di
branch `main`.

Panduan rebuild lengkap: [`docs/BUILD.md`](../docs/BUILD.md).

Tidak disertakan (dan alasannya):

- `en-US.tsv` — teks Inggris dari game (hak cipta Rockstar); unduh dari
  [psviethoa/gta6-text-lang](https://github.com/psviethoa/gta6-text-lang).
- `GTA6_container.dll` — container DLL asli (biner); lihat BUILD.md.
- `worklist.tsv` — di-regenerate oleh `tools/prep_en.py`.
