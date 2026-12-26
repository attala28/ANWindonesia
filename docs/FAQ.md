# FAQ

## About the translation

**Q: How complete is the translation?**
A: Seluruh worklist terjemahan (458.133 baris) sudah selesai 100%. Semua 575.000
slot teks di DLL terisi: 569.221 hasil terjemahan + 5.779 string yang sengaja
dipertahankan apa adanya (handle media sosial, emoji/markup, angka/simbol, nama
resmi).

**Q: Are some lines intentionally left untranslated?**
A: Ya. Handle akun, emoji/markup, angka/simbol, nama tempat/orang resmi, judul
lagu, dan sebagian ungkapan asing dipertahankan demi konteks. Ini bukan bug.

**Q: Ada hash yang tidak bisa ditampilkan oleh DLL?**
A: Dump teks sumber berisi lebih banyak hash unik (579.459) daripada kapasitas
tabel DLL (575.000 slot). Hash di luar tabel tidak dapat ditampilkan oleh layout
DLL ini tanpa mengubah struktur resource — di luar cakupan proyek.

**Q: Menu pause "Game / Store / Photo Studio / Settings" masih Inggris?**
A: Build terbaru sudah menerjemahkan label-label tersebut. Jika masih muncul di
game, pastikan DLL terbaru sudah tersalin dan game di-relaunch.

## Melaporkan teks yang kurang tepat

Sertakan: **line_no** (atau teks EN), teks asli EN, terjemahan sekarang, usulan
perbaikan, dan konteks (siapa yang bicara / situasinya). Laporan dicatat di
dokumen internal proyek dan diperbaiki lewat mekanisme koreksi manual saat build
berikutnya.

Contoh jenis kesalahan yang biasa dilaporkan:

- idiom yang maknanya meleset
- sapaan yang kurang sesuai konteks
- baris ber-tag bahasa yang belum diterjemahkan
- istilah UI yang tidak konsisten

## Technical & general

**Q: Apakah nama file DLL bisa diganti?**
A: Ekstensi `.asi` wajib dipertahankan dan `winmm.dll` jangan di-rename. Ultimate ASI Loader memuat semua file `.asi` dari folder game atau `scripts\`, `plugins\`, `update\`.

**Q: Apakah mod menyentuh save file?**
A: Tidak. Mod hanya menulis ulang tabel string di dalam file DLL (in-place;
ukuran file & offset tidak berubah). Save tidak tersentuh.

**Q: Cara rollback ke teks asli?**
A: Salin kembali file backup asli container (disimpan lokal di folder proyek,
tidak dipublikasikan), atau hapus `ANWindonesia_v1.2.0.asi` dan `winmm.dll` dari
folder game (kembalikan `winmmHooked.dll` jika ada). Detail di
`docs/INSTALL.md`.

**Q: Game crash setelah pasang?**
A: Verifikasi sha256 (salinan mungkin terpotong), pastikan game ditutup saat
menyalin, lalu pasang ulang. Jika masih: rollback dan laporkan.

**Q: Kenapa nama mod ANWindonesia?**
A: Nama ini dipakai sejak 2026-12-20 untuk file mod `ANWindonesia_v1.2.0.asi`.

**Q: Untuk kolaborator — di mana dokumentasi pipeline lengkap?**
A: Dokumen internal proyek (tidak dipublikasikan di repo ini). Ringkasan
arsitektur ada di `docs\TECHNICAL.md`.

**Q: VirusTotal / antivirus mendeteksi ANWindonesia_v1.2.0.asi sebagai trojan?**
A: Itu false positive. DLL mod game di-load ke proses game (DLL injection/hijack), jadi heuristik antivirus — biasanya berlabel `DLLhijack`, `ML/Generic`, `high.ml.score` — sering ikut menandai. File ini dibuat dari container game asli dan hanya tabel teks yang diubah in-place (ukuran & offset sama; verifikasi build: byte sebelum tabel & sesudah pool identik). Source code + pipeline build ada di `src/` (`docs/BUILD.md`) — bisa dibangun ulang sendiri dan bandingkan SHA-256-nya.
