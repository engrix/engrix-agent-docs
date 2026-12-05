# ADR-0015 — Dua Edisi Bahasa, Satu Nomor per Keputusan

**Status:** Accepted
**Tanggal:** 2026-12-05
**Keputusan oleh:** engrix

## Konteks

Repo dokumentasi ini melayani pembaca yang memakai bahasa Indonesia dan bahasa Inggris. Kalau kedua bahasa bercampur di satu file, pembaca dari satu edisi harus membaca separuh dokumen dalam bahasa yang tidak ia pilih. Kalau keduanya dibuat sebagai dokumen terpisah dengan nomor berbeda, revisi di satu edisi tidak bisa dicocokkan dengan edisi lain.

## Opsi yang dipertimbangkan

### Opsi A — Satu file dwibahasa
- plus: satu file untuk dirawat
- minus: pembaca tetap harus menemukan bagian bahasanya, dan bagian lain jadi noise

### Opsi B — Dua edisi dengan nomor yang sama
- plus: tiap pembaca mendapat satu bahasa penuh, dan nomor ADR menunjuk keputusan yang sama
- minus: setiap perubahan harus disalin ke dua file

## Keputusan

Repo menerbitkan edisi Indonesia dan Inggris untuk setiap dokumen. Setiap jenis dokumen punya subfolder `en` dan `id`, misalnya `docs/decisions/id/` dan `docs/decisions/en/`; jenisnya adalah tutorials, how-to, reference, explanation, dan decisions. Nomor ADR mengidentifikasi keputusan; nomor yang sama muncul di kedua edisi, dan yang berbeda hanya slug judulnya. Status dan tanggal juga identik di kedua edisi.

Penyimpangan ini tercatat di `docs/DOCS-STANDARD.md` §0.3, bersama penyimpangan lain yang disepakati repo. Prosa edisi Indonesia memakai bahasa Indonesia dengan identifier, kode, dan path dalam bahasa Inggris.

## Konsekuensi

### Jadi lebih baik
- Pembaca mendapat satu bahasa penuh tanpa bagian yang tidak dipakai
- Nomor ADR menjadi kunci lintas bahasa yang stabil
- Perubahan status di satu edisi bisa diperiksa di edisi lain

### Jadi lebih sulit
- Setiap perubahan harus mendarat di dua file pada commit yang sama
- Angka di kedua edisi harus identik, sehingga gate perlu memeriksanya
- Slug judul boleh berbeda, sehingga tautan internal tidak bisa disalin mentah-mentah

## Lihat juga

- [ADR-0016 — Rekaman Audit Mentah Tidak Disimpan](ADR-0016-rekaman-audit-mentah-tidak-disimpan.md)
- [ADR-0017 — Pintu Klaim yang Memutuskan Angka](ADR-0017-pintu-klaim-memutuskan-angka.md)
