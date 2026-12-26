# Kontributor & Kredit ANWindonesia

Terima kasih kepada semua yang berkontribusi pada proyek ini.

## Kontributor

- **Attala, ANW** ([@attala28](https://github.com/attala28)) — pemilik proyek, pipeline terjemahan, review manual, QA, dan rilis.
- **[@erezeth](https://github.com/erezeth)** — ide kompatibilitas launcher universal lewat PR #1 *"feat: universal launcher mod compability"*; direalisasikan di v1.2.1 dengan loader Rust bersih (tanpa Ultimate ASI Loader, tanpa `winmm.dll` tambahan).

## Kredit pihak ketiga / sumber ide

- **[@emretascii](https://github.com/emretascii)** — penulis [`gta6-tr-yama`](https://github.com/emretascii/gta6-tr-yama) (MIT, © 2026 gta6-tr-yama contributors), arsitektur `winmm.dll` proxy Rust + hook `fwTextDatabase::FindInBank` yang diadaptasi untuk `loader/` v1.2.1. Lisensi asli ada di `loader/LICENSE.upstream-gta6-tr-yama`.
- **Pemain & komunitas Indonesia** — pelaporan bug/teks janggal dan masukan terjemahan.

## Catatan tentang grafik Contributors GitHub

Grafik *Contributors* otomatis di GitHub hanya menghitung penulis commit yang ada di riwayat repo. Karena PR #1 @erezeth ditutup sebagai *superseded* (tidak di-merge) dan fork-nya sudah tidak tersedia, namanya tidak muncul otomatis di grafik tersebut. Kreditnya dicatat manual di sini, di `README.md`, `docs/CHANGELOG.md`, dan release notes v1.2.1.
