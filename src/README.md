# src/ — Source Code Pipeline Lokalisasi

Folder ini berisi source code yang membangun `ANWindonesia.dll`:

| Path | Isi |
|---|---|
| `tools/` | 29 skrip Python (standar library saja, tanpa dependensi pihak ketiga) |
| `en_source/manual_overrides.tsv` | Koreksi manual / review (6.079 entri) |
| `en_source/api_results/` | Checkpoint terjemahan API (4.712 file) — build dapat direproduksi tanpa API key |

Panduan rebuild lengkap: [`docs/BUILD.md`](../docs/BUILD.md).

Tidak disertakan (dan alasannya):

- `en-US.tsv` — teks Inggris dari game (hak cipta Rockstar); unduh dari
  [psviethoa/gta6-text-lang](https://github.com/psviethoa/gta6-text-lang).
- `GTA6_container.dll` — container DLL asli (biner); lihat BUILD.md (DLL rilis
  yang sudah dipublikasikan juga bisa dipakai sebagai base repack).
- `worklist.tsv` — di-regenerate oleh `tools/prep_en.py`.