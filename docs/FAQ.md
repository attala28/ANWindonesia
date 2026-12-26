# FAQ

## About the translation

**Q: How complete is the translation?**
A: Seluruh worklist terjemahan (458.133 baris) sudah selesai 100%. Semua 575.000
slot teks sudah terisi: 569.221 hasil terjemahan + 5.779 string yang sengaja
dipertahankan apa adanya (handle media sosial, emoji/markup, angka/simbol, nama
resmi). Isi terjemahan v1.2.1 sama dengan v1.2.0.

**Q: Are some lines intentionally left untranslated?**
A: Ya. Handle akun, emoji/markup, angka/simbol, nama tempat/orang resmi, judul
lagu, dan sebagian ungkapan asing dipertahankan demi konteks. Ini bukan bug.

**Q: Ada hash yang tidak bisa ditampilkan?**
A: Dump teks sumber berisi lebih banyak hash unik (579.459) daripada kapasitas
tabel rilis (575.000 slot). Hash di luar 575.000 slot itu memang tidak ikut
diterjemahkan. Selain itu ada 16 slot yang teks sumbernya kosong; loader
melewatinya sehingga game tetap menampilkan string kosong aslinya. Total entri
yang dilayani loader: **574.984**.

**Q: Menu pause "Game / Store / Photo Studio / Settings" masih Inggris?**
A: Build terbaru sudah menerjemahkan label-label tersebut. Jika masih muncul di
game, pastikan loader + folder `ANWindonesia\` sudah tersalin, file lama
`ANWindonesia_v1.2.0.dll` sudah dihapus, dan game di-relaunch.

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

**Q: Apakah nama file loader bisa diganti?**
A: Tergantung launcher. Di folder `mods\` (VODKA dan launcher yang memindai DLL)
namanya bebas selama folder data `ANWindonesia\` berada di folder yang sama
dengan loader. Di LMB gunakan ekstensi `.asi` (`ANWindonesia_v1.2.1.asi`). Di
LarpCity/VIctory dan port lain yang memuat `winmm.dll` dari folder exe, nama
filenya harus persis `winmm.dll`.

**Q: Apakah mod menyentuh save file atau file game?**
A: Tidak. Sejak v1.2.1 loader hanya meng-hook fungsi pencarian teks game di
memori dan mengembalikan string Indonesia dari `ANWindonesia\*.tsv`. Tidak ada
file game, `.rpf`, save, atau `.exe` yang ditulis.

**Q: Cara rollback ke teks asli?**
A: Tutup game, hapus file loader (`.dll`/`.asi`/`winmm.dll`) dan folder
`ANWindonesia\`. Jika kamu mengganti `winmm.dll` asli di folder game, kembalikan
backup-nya. Detail di `docs/INSTALL.md`.

**Q: Game crash setelah pasang?**
A: Verifikasi SHA-256 loader dan semua file `ANWindonesia_p*.tsv` terhadap manifest (salinan mungkin terpotong),
pastikan game ditutup saat menyalin, dan pastikan hanya ada satu salinan loader.
Jika masih: rollback dan laporkan dengan log `ANWindonesia\ANWindonesia.log`.

**Q: Launcher apa saja yang didukung?**
A: Loader v1.2.1 ditargetkan untuk **GTA VI PC build 1.0.2.1**
(`game_scarlett_master.exe`) dan bekerja di VODKA / vodka-rdna (DLL di `mods\`),
Larp More Better (`.asi` di `mods\`), serta LarpCity/CNF-Larp, VIctory, dan port
lain yang memuat `winmm.dll` dari folder `.exe` (rename loader ke `winmm.dll`).
Di build game lain loader tidak mem-patch apa pun dan menulis
`skipped large module ... (bytes differ)` di log.

**Q: Kenapa loader diganti di v1.2.1?**
A: Rilis v1.2.0 memakai container DLL 37 MB dari pihak ketiga ("Turkce Oyna")
yang mengekspor 181 fungsi `winmm`, menanam resource 24 MB, dan meng-import
WinHTTP, User32, GDI+, serta ShellExecute. Profil seperti itu sering dianggap
mencurigakan oleh heuristik/ML antivirus. Loader v1.2.1 adalah DLL Rust ~270 KB
open-source yang hanya meng-import API inti Windows (tanpa jaringan/GUI/runtime
VC++ eksternal), memakai `winmm` proxy standar + hook teks, dan membaca kamus
dari file TSV terpisah. Source lengkap ada di `loader/`.

**Q: Kenapa nama mod ANWindonesia?**
A: Nama ini dipakai sejak 2026-12-20 untuk file mod `ANWindonesia`.

**Q: Untuk kolaborator — di mana dokumentasi pipeline lengkap?**
A: Dokumen internal proyek (tidak dipublikasikan di repo ini). Ringkasan
arsitektur ada di `docs\TECHNICAL.md`.

**Q: VirusTotal / antivirus mendeteksi ANWindonesia sebagai virus?**
A: Untuk rilis **v1.2.0 dan sebelumnya** yang terdeteksi adalah **container DLL
37 MB** yang sudah tidak dipakai lagi — lihat pertanyaan sebelumnya. Untuk
**v1.2.1**, file yang dirilis hanya loader Rust kecil (270.336 byte, sha256
`2ee5872ed14d52af0ba0f7fb17c0bd526f47536644c2fcb5bfb30c61c6e2d641`) dan kamus
6 file teks murni `ANWindonesia_p01.tsv`..`p06.tsv` (total 26.864.589 byte; sha256 per file ada di `release/loader_manifest_v1.2.1.txt`). Keduanya
dibangun dari source di repo ini (`loader/`, `src/tools/export_loader_tsv.py`).

DLL mod game tetap berupa proxy/hook yang di-load ke proses game, jadi sebagian
kecil mesin antivirus (biasanya heuristik ML) sesekali masih bisa memberi
false positive — sama seperti mod DLL open-source lain (Türkçe Yama, IndoMod).
Kalau itu terjadi: cocokkan SHA-256 dengan manifest, pastikan file berasal dari
repo resmi, lalu kirim link VirusTotal/ nama deteksinya lewat Issues supaya bisa
dicek bersama. Jangan matikan antivirus untuk file lain yang tidak jelas.
