# BUILD — Membangun Ulang ANWindonesia.asi dari Source

Dokumen ini menjelaskan cara membangun ulang `release/ANWindonesia_v1.2.0.asi` dari
source code yang dipublikasikan di [`src/`](../src). Semua tool adalah Python 3
(standar library saja, tanpa dependensi pihak ketiga).

## Pipeline terjemahan

```
en-US.tsv (source Inggris, 579.496 baris)
   |  tools/prep_en.py
   v
worklist.tsv (TRANS / DUP / AUTOKEEP)
   |  tools/translate_api.py (API, resumable via checkpoint)
   v
en_source/api_results/<model>/<start>.json   <-- dipublikasikan di repo ini
   |  + en_source/manual_overrides.tsv       <-- dipublikasikan di repo ini
   |  tools/pack_dll.py
   v
ANWindonesia.dll (text pool + hash table di dalam container DLL)
```

1. **Source Inggris** — `en-US.tsv` (579.496 baris) dari dump teks GTA 6
   [psviethoa/gta6-text-lang](https://github.com/psviethoa/gta6-text-lang)
   (dump credit: CyberLeek). Tidak dipublikasikan di repo ini (materi hak cipta
   Rockstar Games); unduh sendiri lalu letakkan di `src/en_source/en-US.tsv`.
2. **Worklist** — `tools/prep_en.py` mengklasifikasikan setiap baris: `TRANS`
   (perlu diterjemahkan), `DUP` (teks duplikat → memakai ulang terjemahan
   pertama), `AUTOKEEP` (handle, emoji, angka, nama → dipertahankan apa adanya).
   Hasilnya: `src/en_source/worklist.tsv`.
3. **Terjemahan** — `tools/translate_api.py` menerjemahkan baris `TRANS` lewat
   API yang kompatibel OpenAI dan menyimpan checkpoint ke
   `api_results/<model>/<start>.json`. **Checkpoint hasil build final ikut
   dipublikasikan di repo ini** (4.712 file), jadi DLL bisa dibangun ulang
   secara lokal.
4. **Review manual** — koreksi manusia tersimpan di
   `src/en_source/manual_overrides.tsv` (16.293 entri; kunci = nomor baris di
   `en-US.tsv`). Override otomatis diekspansi ke semua hash `DUP` yang merujuk
   baris kanonik yang sama (lihat `load_overrides` di `tools/pack_dll.py`).
5. **Packing** — `tools/pack_dll.py` menulis ulang text pool + hash table di
   dalam container DLL tanpa mengubah ukuran file, mengganti notice lisensi
   container dengan notice ANW, lalu menulis signature ke trailer padding.

## Isi src/

| Path | Isi | Dipublikasikan? |
|---|---|---|
| `src/tools/*.py` | Seluruh tool pipeline (29 skrip) | Ya |
| `src/en_source/manual_overrides.tsv` | Koreksi manual / review (16.293 entri) | Ya |
| `src/en_source/api_results/<model>/*.json` | Checkpoint terjemahan API (4.712 file) | Ya |
| `src/en_source/en-US.tsv` | Source Inggris (~50 MB, teks Rockstar) | Tidak — unduh |
| `src/container/GTA6_container.dll` | Container DLL asli (36.973.568 byte) | Tidak — lihat bawah |
| `src/en_source/worklist.tsv` | Worklist (di-regenerate `prep_en.py`) | Tidak — regenerate |

## Prasyarat

- Python 3.x (standar library saja).
- `en-US.tsv` diletakkan di `src/en_source/en-US.tsv` (unduh dari
  [psviethoa/gta6-text-lang](https://github.com/psviethoa/gta6-text-lang)).
- DLL basis. Dua opsi:
  - **Container asli:** `GTA6_container.dll` → simpan di
    `src/container/GTA6_container.dll` (atau set env `GTA6_CONTAINER_DLL` /
    argumen `--dll`).
  - **DLL rilis yang sudah dipublikasikan:** tabel hash tidak pernah berubah,
    jadi `release/ANWindonesia_v1.2.0.asi` bisa dipakai sebagai base repack — hasil
    identik byte-for-byte.
- (Hanya jika menerjemahkan ulang) kredensial layanan terjemahan disediakan lewat
  environment variable atau file lokal yang tidak dipublikasikan.

## Langkah rebuild

```powershell
# 1. Siapkan data
#    - en-US.tsv -> src\en_source\en-US.tsv
#    - container -> src\container\GTA6_container.dll (atau pakai DLL rilis)

# 2. Generate worklist dari en-US.tsv
python src\tools\prep_en.py

# 3. (Opsional) translate ulang baris TRANS. Tanpa langkah ini, checkpoint
#    api_results yang dipublikasikan dipakai apa adanya.
python src\tools\translate_api.py --start 0 --workers 20 --batch 100 --model <model>

# 4. Pack (manual overrides di src\en_source\manual_overrides.tsv diterapkan otomatis)
python src\tools\pack_dll.py --out src\out\ANWindonesia.dll

# 5. Verifikasi: SHA-256, tidak ada teks upstream tersisa, signature ada.
Get-FileHash src\out\ANWindonesia.dll -Algorithm SHA256
```

## Catatan teknis

- **Ukuran file & alamat dipertahankan.** Hanya field `rel`/`len` tabel, text
  pool, blok notice, dan trailer padding yang berubah; semua byte lainnya
  identik dengan container.
- **Quirk lookup `upper_bound`.** Lookup hash di mod mengembalikan teks record
  `i+1` untuk hash `i` — `pack_dll.py` menggeser semua teks satu record
  (diverifikasi in-game).
- **Ekspansi DUP.** Satu override pada baris kanonik otomatis diterapkan ke
  semua hash `DUP` yang merujuknya.
- **Notice & signature.** Keduanya size-preserving: notice mengganti blok
  container dengan padding spasi; signature menempati 47 byte trailer padding
  terakhir (`Indonesia Localization (c) 2026 ANW`).
- **AUTOKEEP.** Sekitar 10.200 string language-neutral dipertahankan apa
  adanya (bukan fallback Inggris).

## Tool di luar pipeline utama

`tools/analyze_*.py`, `tools/scan_*.py`, `tools/probe_*.py`, `tools/compare_*.py`
dll. adalah skrip QA/forensik dari proses pengembangan (sebagian membaca
`container_text.txt`, ekstraksi text pool container — hasilkan dengan
`tools/extract_text.py`). Dipublikasikan untuk kelengkapan audit.