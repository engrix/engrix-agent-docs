# ADR-005 — Dua Engine Storage, Masing-masing untuk yang ia Kuasai

**Status:** Diterima

Catatan ini menjelaskan kenapa state terstruktur dan recall semantik berjalan di engine terpisah.

## Masalah

Agent butuh dua jenis memori yang tidak kompatibel. State terstruktur dan relasional mencakup fakta sesi, posisi task, dan catatan verifikasi, yang semuanya harus konsisten dan bisa di-query. Konten semantik mencakup dokumen, digest percakapan, dan poin knowledge, yang harus ditemukan berdasarkan makna dan bukan kecocokan persis.

Memaksa salah satu jenis itu masuk ke engine yang salah membuat keduanya lebih sulit.

## Solusi

SQLite mode WAL memegang state terstruktur: satu koneksi, write-lock cursor yang dijaga, dan versioning skema dengan migrasi. Qdrant memegang recall semantik lewat client dual-mode, embedded untuk satu instance dan mode server saat instance berjalan paralel.

Layer storage (`storage/`) memegang mekaniknya. Layer memory (`memory/`) memegang maknanya. Kode domain menyentuh storage hanya lewat batas itu.

## Konsekuensi

- Deployment tanpa dependency. Seluruh agent berjalan dari satu folder, dan state terstruktur tidak butuh database server.
- Instance paralel menjadi aman dengan membalik satu setelan dari embedded ke server vector mode, bukan dengan merancang ulang.
- Migrasi mengendalikan evolusi skema, sehingga `ALTER TABLE` tidak tersebar di seluruh kode. Memori yang sudah ada tetap valid lintas versi engine.
