# ADR-0017 — Pintu Klaim yang Memutuskan Angka

**Status:** Accepted
**Tanggal:** 2026-12-05
**Keputusan oleh:** engrix

## Konteks

Angka yang dipublikasikan di docs bisa melenceng dari engine tanpa ada yang menyadarinya. Prosa yang ditulis sekali lalu dibiarkan akan basi saat registry, rute, atau kontrak berubah. Sebaliknya, angka yang hanya ada di kode tidak membantu pembaca docs kalau tidak pernah ditarik ke dalam dokumen. Perlu ada otoritas yang jelas saat keduanya berbeda.

## Opsi yang dipertimbangkan

### Opsi A — Prosa sebagai otoritas angka
- plus: angka selalu mengikuti kalimat yang menjelaskannya
- minus: tidak ada yang memberi tahu saat engine berubah

### Opsi B — Gate sebagai otoritas angka
- plus: angka diturunkan ulang dari source setiap kali gate jalan
- minus: gate butuh akses ke engine privat yang tidak dimiliki semua pembaca

## Keputusan

Pintu klaim adalah `scripts/verify_docs_claims.py`. Gate ini menurunkan ulang angka yang dipublikasikan dari checkout engine dan gagal saat nilainya berbeda. Karena itu gate membutuhkan checkout engine privat dan dijalankan secara lokal. Saat gate dan prosa berbeda, gate yang menang.

CI tidak menjalankan gate berbasis engine itu. Yang berjalan di pull request adalah pemeriksaan struktural kedua yang tidak memerlukan engine; ia menjaga bentuk dan konsistensi docs tanpa mengukur angka dari source privat. Pemeriksaan itu membandingkan angka yang dipublikasikan di kedua edisi bahasa: setiap pasangan harus memuat himpunan nilai numerik yang sama. Pembagian ini membuat kontribusi publik tetap bisa diverifikasi, sementara otoritas angka tetap di tangan gate yang bisa mengukur. Penyimpangan ini tercatat di bagian 03 dari `docs/DOCS-STANDARD.md`.

Keputusan ini melengkapi [ADR-0014](ADR-0014-pindai-kosong-adalah-kegagalan.md): gerbang hanya berarti kalau ia benar-benar memindai sesuatu.

## Konsekuensi

### Jadi lebih baik
- Angka di docs tidak bisa diam-diam berbeda dari engine
- Kontributor tanpa akses engine tetap mendapat pemeriksaan struktural di CI
- Sumber otoritasnya satu dan dinyatakan eksplisit

### Jadi lebih sulit
- Penulis docs lokal perlu checkout engine privat untuk menjalankan gate penuh
- CI hanya menangkap masalah struktural, bukan angka yang melenceng
- Setiap angka baru yang dipublikasikan harus ditambahkan ke gate agar ikut diverifikasi

## Lihat juga

- [ADR-0014 — Pindai Kosong Adalah Kegagalan, Bukan Lolos](ADR-0014-pindai-kosong-adalah-kegagalan.md)
- [ADR-0016 — Rekaman Audit Mentah Tidak Disimpan](ADR-0016-rekaman-audit-mentah-tidak-disimpan.md)
