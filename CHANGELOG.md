# Changelog

Riwayat perubahan yang berdampak pada pembaca repo ini. Formatnya mengikuti Keep a Changelog. ADR tidak masuk daftar ini — riwayatnya ada di `docs/decisions/`.

## [Unreleased]

### Added

- Standar dokumentasi repo: `docs/DOCS-STANDARD.md`. Satu-satunya sumber aturan; semua placeholder template sudah diganti, dan setiap penyimpangan dari standar dicatat di §0.3 beserta alasannya.
- Peta dokumen: `docs/index.md`. Satu peta untuk dua edisi bahasa.
- Health files: `.github/CONTRIBUTING.md`, `.github/CODE_OF_CONDUCT.md`, `.github/SECURITY.md`.
- Gerbang struktur `scripts/check_docs_structure.py`, plus workflow `.github/workflows/verify-docs.yml` yang menjalankannya pada setiap pull request. Gerbang ini tidak butuh engine, jadi bisa jalan di CI; gerbang angka `scripts/verify_docs_claims.py` tetap lokal karena mengukur source engine privat.
- Pemeriksaan paritas dua edisi bahasa: nilai yang dipublikasikan harus sama di edisi Indonesia dan Inggris, dan struktur heading-nya harus sama. Yang tidak sama ditolak gerbang.
- Dua how-to dan satu tutorial di kedua bahasa: menjalankan gerbang klaim, mengusulkan catatan keputusan, dan memverifikasi satu angka dari dokumen sampai ke source engine.
- Tujuh belas catatan keputusan, satu keputusan per file, di `docs/decisions/`.

### Changed

- Pohon dokumen direstrukturisasi ke empat jenis. `en/architecture/` dan `id/architecture/` menjadi `docs/explanation/` dan `docs/reference/`, `en/decisions/` dan `id/decisions/` menjadi `docs/decisions/en/` dan `docs/decisions/id/`, dan `roadmap.md` pindah ke `docs/reference/`. Tiap dokumen tetap punya kembaran Indonesia dengan isi yang sama.
- Catatan keputusan sekarang memakai nomor empat digit dengan awalan `ADR-`, satu nomor per keputusan di kedua edisi, dan seluruh bagian wajib: Status, Tanggal, Keputusan oleh, Konteks, Opsi, Keputusan, Konsekuensi, Lihat juga.
- README ditulis ulang mengikuti lima item wajib §5.1, dan sekarang memuat Status, Why it exists, Quick start, Documentation, Architecture decisions, Contributing, dan License.
- Rekaman audit mentah tidak disimpan di repo. Zona `docs/audit/` dihapus; hanya kesimpulan yang bisa diukur gerbang yang dipublikasikan (ADR-0016). Sebelumnya `.gitignore` memblokir seluruh `docs/`, jadi standards dan peta pun tidak bisa dilacak.

### Fixed

- Klaim yang dipublikasikan dikoreksi terhadap source engine: jumlah tool dan kategori kembali ke nilai yang terukur, dan penjelasannya menunjuk kontrak registry di engine sebagai sumber kebenaran.
- Memory: fakta tidak lagi hanya hasil ekstraksi mekanis — ada penyimpanan klaim yang ditulis model, jadi klaim "hanya mekanis" dihapus.
- Memory: WAL tidak membuat pembaca berjalan bebas di dalam proses. Satu lock global men-serialisasi seluruh akses database, termasuk baca.
- Storage: tidak ada pencacah versi skema. Yang ada adalah migrasi idempoten dan nomor versi untuk payload ringkasan, bukan untuk skema.
- Storage: batas lapisan storage bocor. Ada 28 titik pemanggilan cursor di atas lapisan `memory/` — `agent` 7, `tools` 5, `publication` 13, `subagent` 2, `ml` 1 — dan 9 di antaranya memakai fasad `db._cursor()`, jadi klaim "domain code tidak pernah menyentuh SQL" dihapus.
- Sub-agent: hasil anak membawa tiga penanda, bukan dua, dan pagar read-only gagal terbuka secara sengaja serta hanya mengunci per tool pada divisi read-only.
- Roadmap: kendali Office lewat COM sudah ada di engine, jadi baris "belum dimulai" dihapus.
- Halaman keterbatasan: skrip pengukuran ada di repo ini, bukan di engine; nomor baris yang bergeser diperbarui; dan konvensi hitung baris ditulis eksplisit supaya angkanya bisa direproduksi.
- Batas yang sebelumnya hilang ditambahkan ke halaman yang relevan: tidak ada pengganti model otomatis, API key kosong menghentikan run, tidak ada lapisan auth, dan server menolak alamat non-loopback.
