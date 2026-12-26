# TECHNICAL — Loader v1.2.1 & translation pipeline

Dokumentasi teknis ringkas. Catatan reverse-engineering lengkap disimpan di
dokumen internal proyek (tidak dipublikasikan).

## 1. Arsitektur rilis v1.2.1

Sejak v1.2.1 rilis terdiri dari dua bagian yang terpisah:

| Bagian | File | Ukuran | Isi |
|---|---|---:|---|
| Loader | `ANWindonesia_v1.2.1.dll` (identik dengan `.asi`) | 270.336 byte | `winmm.dll` proxy Rust + hook teks |
| Kamus | `ANWindonesia/ANWindonesia_p01.tsv`..`p06.tsv` | 26.864.589 byte total (6 file) | 575.000 baris `HASH_HEX<TAB>TEKS` |

Loader membaca kamus dari folder `ANWindonesia\` yang berada **di folder yang
sama dengan file loader** (ditentukan dari `GetModuleFileNameW(hmodule)`), jadi
cara yang sama bekerja untuk:

- `winmm.dll` di folder `larp.exe` / `victory.exe` (dimuat game sebagai proxy),
- `ANWindonesia_v1.2.1.dll` di folder `mods\` VODKA,
- `ANWindonesia_v1.2.1.asi` di folder `mods\` LMB / ASI loader lain.

Rilis v1.2.0 (container 37 MB dari "Turkce Oyna") sudah tidak dipakai lagi dan
hanya tersisa di git tag `v1.2.0`. Isi terjemahan tidak berubah.

## 2. Loader (`loader/`)

- **Bahasa/build:** Rust `cdylib` (`crate-type = ["cdylib"]`, nama lib `winmm`),
  tanpa crate eksternal, `opt-level = "z"`, LTO, `panic = "abort"`,
  `strip = "symbols"`, CRT statis (`-C target-feature=+crt-static`).
- **Export:** `build.rs` menghasilkan 180 thunk `winmm` standar dari
  `winmm_exports.txt` + `DllMain` (dan helper `winmm_ensure_loaded`), total 183
  export. Setiap thunk meneruskan panggilan ke
  `%SystemRoot%\System32\winmm.dll` yang di-`LoadLibraryW` malas saat pertama
  dipakai — jadi game tetap mendapat fungsi `winmm` asli (audio, timer, dsb.).
- **Import:** hanya `KERNEL32.dll`, `ntdll.dll`, `bcryptprimitives.dll`, dan
  `api-ms-win-core-synch-l1-2-0.dll`. Tidak ada WinHTTP, User32, GDI+,
  ShellExecute, atau VCRUNTIME140.
- **Deteksi game:** `DllMain` menyimpan `hmodule`, mendaftarkan
  `ntdll!LdrRegisterDllNotification`, lalu memanggil `install_on_loaded_modules()`
  (menghitung modul via `K32EnumProcessModules`). Modul dianggap game jika
  `SizeOfImage > 0x0500_0000` dan byte di dua RVA di bawah cocok persis.

### Hook teks (`src/hook.rs`)

Target: `game_scarlett_master.exe` v1.0.2.1 (ImageBase `0x140000000`).

| Simbol | RVA | Catatan |
|---|---:|---|
| Call site `fwTextDatabase::FindInBank` | `0x03758453` | byte `E8 B8 79 DA FC` (`call +0x04FFE10`) |
| `fwTextDatabase::FindInBank` | `0x004FFE10` | 16 byte awal `56 48 83 EC 20 89 C8 F7 D0 A9 FF FF 3F 00 0F 84` |
| `GetBank` (dump mode) | `0x004FFEF0` | dipakai `dump_banks` |
| Out-buffer ctor (dump mode) | `0x00C3F620` | dipakai `read_entry_english` |

Jika byte tidak cocok, loader **tidak** mem-patch apa pun dan menulis
`skipped large module ... (bytes differ)` ke log.

Pemasangan hook:

1. Alokasikan satu halaman RWX dalam jarak `±0x7800_0000` dari call site
   (`VirtualQuery` + `VirtualAlloc`).
2. Tulis stub 12 byte `mov rax, hook_find_in_bank; jmp rax` di trampoline.
3. `VirtualProtect` 5 byte call site jadi `E8 rel32` menuju trampoline, lalu
   `FlushInstructionCache`.

Saat game memanggil `FindInBank(bank_slot: u32, hash: u32)`:

1. Panggil `FindInBank` asli; jika `null`, kembalikan `null`.
2. `PatchState::load()` (sekali, `OnceLock`) memuat semua `*.tsv` di folder data.
3. Jika `hash` ada di map, kembalikan pointer ke `ProxyTextEntry` milik loader:
   `{ vtable, orig, tr_ptr }` dengan `vtable` statis 8 slot; slot 1
   (`vtable[1](entry, variant, out_buf)`) memanggil implementasi asli lalu
   menulis `tr_ptr` ke `*(out_buf + 0x18)` — alamat string UTF-8 yang dibaca
   game. Slot lain diteruskan ke `orig`.
4. Jika hash tidak ada, kembalikan `orig` (teks asli game).

Karena `tr_ptr` menunjuk ke arena byte tunggal yang di-`Box<[u8]>` dan tidak
pernah diubah setelah load, pointer stabil selama proses hidup. `entries`
(`Box<[ProxyTextEntry]>`) juga dipin sebelum alamatnya dipakai.

### Kamus & performa

- File: `ANWindonesia\*.tsv` (urut nama; `dump_en.tsv` dilewati). Rilis dibagi 6 part `ANWindonesia_p01.tsv`..`p06.tsv` (100.000 baris/part; part terakhir 75.000); loader menggabungkan semuanya.
- Format: `HASH_HEX<TAB>TEKS` (2 kolom) atau `HASH_HEX<TAB>EN<TAB>TEKS`
  (3 kolom; kolom ke-3 kosong dilewati). Escape: `\\`, `\t`, `\n` (CR dibuang).
- Loader memindai 575.000 baris → **574.984 entri aktif** (16 slot teks sumber
  kosong dilewati; game tetap memakai string kosong aslinya). Arena string
  ≈ 20,68 MB. Waktu muat di build release (test lokal): **±190 ms**, sekali di
  pemanggilan `FindInBank` pertama.
- `ANWindonesia.ini` (opsional): `enabled`, `log`, `dump_en`, `dump_banks`.
- Log: `ANWindonesia\ANWindonesia.log` (`hook installed`, `active`, `first
  Indonesian translation served`, `skipped ... bytes differ`).
- Mode `dump_en`/`dump_banks` hanya untuk pengembang; menulis `dump_en.tsv`
  (`hash<TAB>english<TAB>`) yang otomatis dilewati loader.

## 3. Asal kamus TSV (dari container v1.2.0)

`src/tools/export_loader_tsv.py` mengekstrak data dari
`release/ANWindonesia_v1.2.0.dll` (git tag `v1.2.0`):

- Resource `GTA6TR01` di offset `0x7FD84`; hash table di `0x7FDB0`
  (575.000 record × 16 byte: `[u32 0, u32 rel, u32 len, u32 hash]`, urut naik
  berdasarkan hash); text pool UTF-8 NUL-terminated di `0x945F3C..0x20D42E5`.
- Lookup container memakai `upper_bound`, sehingga packer v1.2.0 menggeser teks:
  record `j` berisi teks untuk `hash[j-1]` (record 0 = teks hash terakhir).
  Script membalik pergeseran itu: `teks(hash[i]) = record[(i+1) % 575000]`.
- Domain hash container = domain hash yang dipakai `FindInBank` di game
  (diverifikasi: 572.424 dari 572.462 hash di kamus Türkçe Yama v1.0.3 ada di
  tabel container; sisanya perbedaan versi dump).
- Validasi script: urutan hash ketat, UTF-8 valid, terminator NUL, tidak ada NUL
  tertanam, dan round-trip escape/unescape untuk semua 575.000 entri.
- 16 entri berteks kosong tidak ditulis sebagai entri aktif (baris kosong
  dilewati loader).

## 4. Pipeline terjemahan (tidak berubah)

```
dump teks game ──> en-US.tsv (579.459 hash unik)
                       │
                       ▼
             en_source\worklist.tsv
             (458.133 baris terjemahan + baris keep-as-is/DUP)
                       │ pipeline API (batch, resumable checkpoint JSON,
                       │ fallback model saat konten terfilter, streaming)
                       ▼
             en_source\api_results\<model>\<start>.json
                       │ coverage-based resume
                       ▼
 merge (mtime terbaru menang) + DUP resolve
 + manual_overrides.tsv (menang)
                       ▼
 tools\pack_dll.py  ── container v1.2.0 (backup DLL game asli, lokal)
                       │ shift 1 record (upper_bound quirk)
                       ▼
             out\ANWindonesia.dll (container 37 MB, legacy)
                       │ tools\export_loader_tsv.py (v1.2.1)
                       ▼
             ANWindonesia\ANWindonesia_p01.tsv..p06.tsv + loader Rust (winmm.dll ~270 KB)
```

## 5. Manual overrides

Koreksi manual disimpan di `en_source\manual_overrides.tsv` (TSV: `line_no`,
`fix`, `note`), dibaca packer setelah merge checkpoint dan **menang** atas output
checkpoint. File ini dipublikasikan di `src/en_source/manual_overrides.tsv`
(16.293 entri).

## 6. Kenapa false positive antivirus turun di v1.2.1

| | v1.2.0 container | v1.2.1 loader |
|---|---|---|
| Ukuran DLL | 36.973.568 B | 270.336 B |
| Export | 181 fungsi `winmm` + resource 24 MB | 180 thunk `winmm` + `DllMain` |
| Import berat | WinHTTP, User32, GDI+, ShellExecuteW, ole32, SHLWAPI | hanya KERNEL32, ntdll, bcryptprimitives, synch |
| Jaringan / UI | ada kode WinHTTP + window GDI+ | tidak ada |
| Sumber | container tertutup "Turkce Oyna" | Rust MIT, source di `loader/` |
| Data | tertanam di DLL | TSV teks murni terpisah |
| Runtime | perlu VCRUNTIME140 | CRT statis |

Loader tetap berupa DLL proxy/hook yang di-load ke proses game, jadi heuristik
ML antivirus bisa saja masih sesekali memberi false positive (seperti mod Rust
open-source lain), tetapi profil file jauh lebih bersih dan bisa diaudit.
Kedua file rilis tidak ditandatangani (unsigned); verifikasi lewat SHA-256 di
README/`release/loader_manifest_v1.2.1.txt`.

## 7. Quality maintenance

- Prompt diterjemahkan dalam beberapa versi (v1–v7) dengan snapshot dan manifest
  cutoff per batch disimpan internal untuk audit.
- Aturan kualitas utama: konsistensi istilah UI, sapaan sesuai jumlah/konteks,
  baris ber-tag bahasa tetap diterjemahkan (prefix & kata asing dipertahankan),
  interjeksi karakter dipertahankan, tidak menambah kata kasar di luar sumber.
- Audit berkala membandingkan hasil terjemahan dengan teks Inggris sumber;
  koreksi diterapkan lewat override.

## 8. Run operations notes

- Log run terjemahan disimpan lokal (tidak dipublikasikan).
- Stop aman: hentikan proses Python; checkpoint tersimpan dan resume otomatis
  berbasis coverage.
- Timeout pada mode streaming berfungsi sebagai penjaga stall; batch yang gagal
  dialihkan ke model fallback.
