# BUILD — Membangun ulang Loader + Kamus ANWindonesia v1.2.1

Dokumen ini menjelaskan cara membangun ulang dua artefak rilis v1.2.1 dari
source code yang dipublikasikan di repo ini:

| Artefak | Dibangun dari | Tool |
|---|---|---|
| `release/ANWindonesia_v1.2.1.dll` (`winmm.dll`) | [`loader/`](../loader) | Rust (MSVC) |
| `release/ANWindonesia/ANWindonesia_p01.tsv`..`p06.tsv` | container v1.2.0 (tag `v1.2.0`) | Python 3 (stdlib) |

Pipeline terjemahan (opsional, hanya jika mengubah teks) tetap memakai
`src/tools/pack_dll.py` untuk membangun container v1.2.0, lalu kamus diekspor
ke TSV.

## 1. Build loader Rust

Prasyarat:

- Rust stable (`rustc`/`cargo` 1.85+; rilis v1.2.1 dibangun dengan rustc 1.100.0)
  untuk target `x86_64-pc-windows-msvc` + linker MSVC (Visual Studio Build Tools).
- Tidak ada crate eksternal; `Cargo.lock` hanya berisi package ini.

```powershell
cd loader
cargo test --release
cargo build --release
# hasil: loader\target\release\winmm.dll
```

`loader/.cargo/config.toml` mengaktifkan `+crt-static` supaya DLL tidak
bergantung pada `VCRUNTIME140.dll`/`api-ms-win-crt-*`. `build.rs` membaca
`winmm_exports.txt` (180 export standar) dan menghasilkan thunk proxy + file
`.def`.

Tes `loads_repo_release_pack_cleanly` memuat semua `release/ANWindonesia/ANWindonesia_p*.tsv` (6 part)
dan memastikan 574.984 entri aktif termuat (arena ±20,68 MB, ±190 ms di build
release).

Salin hasil build ke folder rilis:

```powershell
Copy-Item loader\target\release\winmm.dll release\ANWindonesia_v1.2.1.dll
Copy-Item loader\target\release\winmm.dll release\ANWindonesia_v1.2.1.asi
```

## 2. Generate ulang kamus TSV dari container v1.2.0

File container 37 MB sudah tidak ada di branch `main` sejak v1.2.1; ambil dari
tag `v1.2.0`:

```powershell
git show v1.2.0:release/ANWindonesia_v1.2.0.dll > ANWindonesia_v1.2.0.dll
python src\tools\export_loader_tsv.py --src ANWindonesia_v1.2.0.dll --split-rows 100000
# hasil: release\ANWindonesia\ANWindonesia_p01.tsv .. ANWindonesia_p06.tsv
```

Script memvalidasi layout resource `GTA6TR01`, urutan hash, UTF-8, terminator
NUL, dan round-trip escape/unescape, lalu menulis 575.000 baris
`HASH_HEX<TAB>TEKS` (16 di antaranya kosong dan dilewati loader → 574.984 entri
aktif). Default `--split-rows 100000` membagi kamus menjadi 6 part (100.000 baris
× 5 + 75.000 baris); `--split-rows 0` menghasilkan satu file `ANWindonesia.tsv`
(26.863.842 byte, SHA-256
`23b12a7c39690c42faf40e3b93ac5209f007f8f55c4f714e9723e4d505722f04`).
Output 6 part yang diharapkan: total **26.864.589 byte**; hash dan ukuran tiap
part tercatat di `release/loader_manifest_v1.2.1.txt` (dipakai di
`README.md` dan `docs/INSTALL.md`).

## 3. Pipeline terjemahan & container legacy (jika teks diubah)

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
ANWindonesia.dll container 37 MB (legacy v1.2.0)
   |  tools/export_loader_tsv.py
   v
ANWindonesia/ANWindonesia_p01.tsv..p06.tsv  +  loader Rust v1.2.1
```

1. **Source Inggris** — `en-US.tsv` (579.496 baris) dari dump teks GTA 6
   [psviethoa/gta6-text-lang](https://github.com/psviethoa/gta6-text-lang)
   (dump credit: CyberLeek). Tidak dipublikasikan di repo ini (materi hak cipta
   Rockstar Games); unduh sendiri lalu letakkan di `src/en_source/en-US.tsv`.
2. **Worklist** — `tools/prep_en.py` mengklasifikasikan setiap baris: `TRANS`
   (perlu diterjemahkan), `DUP` (teks duplikat → memakai ulang terjemahan
   pertama), `AUTOKEEP` (handle, emoji, angka, nama → dipertahankan apa adanya).
3. **Terjemahan** — `tools/translate_api.py` menerjemahkan baris `TRANS` lewat
   API yang kompatibel OpenAI dan menyimpan checkpoint ke
   `api_results/<model>/<start>.json`. Checkpoint hasil build final ikut
   dipublikasikan di repo ini (4.712 file).
4. **Review manual** — koreksi manusia tersimpan di
   `src/en_source/manual_overrides.tsv` (16.293 entri; kunci = nomor baris di
   `en-US.tsv`). Override otomatis diekspansi ke semua hash `DUP` yang merujuk
   baris kanonik yang sama (lihat `load_overrides` di `tools/pack_dll.py`).
5. **Packing container** — `tools/pack_dll.py` menulis ulang text pool + hash
   table di dalam container DLL tanpa mengubah ukuran file:
   - container asli: `src/container/GTA6_container.dll` (atau `--dll`), atau
   - DLL rilis v1.2.0 dari tag `v1.2.0` sebagai base repack.
   Quirk `upper_bound` (lookup mengembalikan record berikutnya) dikompensasi
   dengan menggeser teks 1 record; `export_loader_tsv.py` membalik pergeseran
   itu saat mengekspor TSV.
6. **Ekspor TSV** — jalankan langkah 2 pada container hasil packing.

### Isi `src/`

| Path | Isi | Dipublikasikan? |
|---|---|---|
| `loader/` | Source loader Rust v1.2.1 + build.rs + ekspor winmm | Ya |
| `src/tools/*.py` | Seluruh tool pipeline + `export_loader_tsv.py` | Ya |
| `src/en_source/manual_overrides.tsv` | Koreksi manual / review (16.293 entri) | Ya |
| `src/en_source/api_results/<model>/*.json` | Checkpoint terjemahan API (4.712 file) | Ya |
| `src/en_source/en-US.tsv` | Source Inggris (~50 MB, teks Rockstar) | Tidak — unduh |
| `src/container/GTA6_container.dll` | Container DLL asli (36.973.568 byte) | Tidak — lihat atas |
| `src/en_source/worklist.tsv` | Worklist (di-regenerate `prep_en.py`) | Tidak — regenerate |

## 4. Verifikasi rilis v1.2.1

```powershell
Get-FileHash -Algorithm SHA256 release\ANWindonesia_v1.2.1.dll
# 2ee5872ed14d52af0ba0f7fb17c0bd526f47536644c2fcb5bfb30c61c6e2d641  (270.336 byte)

Get-ChildItem release\ANWindonesia\*.tsv | Get-FileHash -Algorithm SHA256
# 6 part; cocokkan tiap hash dengan release\loader_manifest_v1.2.1.txt
# total 26.864.589 byte (575.000 baris data)

Get-FileHash -Algorithm SHA256 release\ANWindonesia_v1.2.1.asi
# harus sama dengan .dll
```

Hash loader bergantung pada versi toolchain Rust; jika rebuild dengan toolchain
berbeda menghasilkan hash berbeda, perbarui `README.md`,
`docs/INSTALL.md`, `docs/FAQ.md`, dan `release/loader_manifest_v1.2.1.txt`.
Cek cepat isi loader:

- ukuran ±270 KB, 183 export (`180 winmm + DllMain + winmm_ensure_loaded`);
- import hanya `KERNEL32.dll`, `ntdll.dll`, `bcryptprimitives.dll`,
  `api-ms-win-core-synch-l1-2-0.dll` (tanpa WinHTTP/User32/GDI+/VCRUNTIME140);
- file `ANWindonesia_p*.tsv` hanya berisi teks terjemahan + hash, bukan file game.

## 5. Checklist rilis v1.2.1

- [ ] `release/ANWindonesia_v1.2.1.dll` + `release/ANWindonesia_v1.2.1.asi`
- [ ] `release/ANWindonesia/ANWindonesia_p01.tsv`..`p06.tsv` + `ANWindonesia.ini`
- [ ] `release/loader_manifest_v1.2.1.txt` diperbarui (hash & ukuran)
- [ ] `README.md`, `docs/INSTALL.md`, `docs/FAQ.md`, `docs/CHANGELOG.md` diperbarui
- [ ] Tag `v1.2.1` + GitHub Release (lampirkan zip berisi loader + folder data)

Format zip rilis yang disarankan (satu zip per metode pasang agar tidak ada
dua loader sekaligus):

```
ANWindonesia_v1.2.1-VODKA.zip            ANWindonesia_v1.2.1-ASI-LMB.zip
├── ANWindonesia_v1.2.1.dll              ├── ANWindonesia_v1.2.1.asi
└── ANWindonesia\                        └── ANWindonesia\
    ├── ANWindonesia_p01.tsv .. p06.tsv      ├── ANWindonesia_p01.tsv .. p06.tsv
    └── ANWindonesia.ini                     └── ANWindonesia.ini

ANWindonesia_v1.2.1-winmm.zip
├── winmm.dll
└── ANWindonesia\
    ├── ANWindonesia_p01.tsv .. p06.tsv
    └── ANWindonesia.ini
```
