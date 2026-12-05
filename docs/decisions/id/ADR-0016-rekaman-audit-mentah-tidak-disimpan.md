# ADR-0016 — Rekaman Audit Mentah Tidak Disimpan

**Status:** Accepted
**Tanggal:** 2026-12-05
**Keputusan oleh:** engrix

## Konteks

Audit terhadap engine privat menghasilkan catatan mentah: observasi yang terikat pada commit engine tertentu. Catatan itu berguna selama audit berjalan, tapi bukan prosa yang stabil. Commit berikutnya bisa membuat observasi lama basi tanpa membuatnya salah.

Menyimpannya di repo membuat muncul jenis dokumen kedua yang tidak menjawab pertanyaan siapa pun. Repo inichoose salah satu: mempublikasikannya, dan observasi lama mulai terlihat seperti fakta terkini; atau mengabaikannya, dan pohon ini membawa folder yang satu-satunya tugas adalah diabaikan. Entri `.gitignore` adalah janji yang harus dijaga kontributor berikutnya.

Catatan mentah itu juga membawa detail engine privat — path file, nomor baris, internal modul — yang tidak dipublikasikan repo publik ini.

## Opsi yang dipertimbangkan

### Opsi A — Semua catatan audit mentah ikut dipublikasikan

- plus: setiap kesimpulan punya bukti mentah di sebelahnya
- minus: observasi lama terlihat seperti fakta terkini
- minus: detail engine privat bocor ke pohon publik

### Opsi B — Catatan mentah disimpan lokal di folder yang diabaikan

- plus: zona lokal bisa menyimpan detail yang terikat commit tertentu
- minus: pohon ini membawa folder yang satu-satunya tugas adalah diabaikan
- minus: batasnya bergantung pada entri `.gitignore` yang tetap benar

### Opsi C — Tidak ada catatan mentah, hanya publish yang bisa diukur gerbang

- plus: setiap angka yang dipublikasikan diukur gerbang
- plus: pohon ini hanya memegang satu jenis dokumen
- minus: pembaca tidak bisa memeriksa bukti mentah di balik sebuah kesimpulan

## Keputusan

Rekaman audit mentah tidak disimpan di repo ini. Audit adalah bahan kerja: ia dijalankan, temuannya diringkas ke `docs/reference/` dan `docs/explanation/`, lalu bahan kerjanya dibuang.

Setiap angka yang dipublikasikan berasal dari pintu klaim, `scripts/verify_docs_claims.py`, yang mengukurannya ulang dari source engine. Kesimpulan yang tidak bisa diukur tidak dipublikasikan sebagai klaim.

## Konsekuensi

### Jadi lebih baik

- Pohon ini hanya memegang satu jenis dokumen, dan setiap angka yang dipublikasikan bisa diukur.
- Tidak ada snapshot basi yang bisa disalahartikan sebagai fakta terkini.
- Tidak ada satu pun bagian repo yang bergantung pada entri `.gitignore` yang tetap benar.

### Jadi lebih sulit

- Pembaca tidak bisa memeriksa bukti mentah di balik kesimpulan yang dipublikasikan.
- Audit itu sendiri tidak bisa direproduksi dari repo ini; ia harus dijalankan ulang terhadap engine.

## Lihat juga

- [ADR-0015 — Dua Edisi Bahasa, Satu Nomor per Keputusan](ADR-0015-tata-letak-publikasi-bilingual.md)
- [ADR-0017 — Pintu Klaim yang Memutuskan Angka](ADR-0017-pintu-klaim-memutuskan-angka.md)
