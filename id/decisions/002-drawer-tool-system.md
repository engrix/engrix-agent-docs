# ADR-002 — Sistem Laci untuk Ratusan Tool

**Status:** Diterima

Catatan ini menjelaskan bagaimana inventaris tool yang besar tetap terjangkau tanpa setiap request membawa setiap schema.

## Masalah

Pada skala ini, dua desain yang paling jelas sama-sama gagal.

- Semua schema selalu ada di prompt: biaya token meledak, nama tool yang mirip saling melebur, dan kualitas pemilihan turun. Model tenggelam.
- Pencarian kemiripan atas deskripsi tool: layer retrieval menebak tool mana yang mungkin relevan. Tebakan salah dengan cara yang sulit di-debug, dan model tidak pernah melihat katalog penuh sehingga tidak tahu apa yang bisa diminta.

Tampilan per-request model harus tetap terbatas sementara inventarisnya terus tumbuh. Batasan itu menyingkirkan kedua desain di atas.

## Solusi

Taksonomi laci tiga lapis, meniru perpustakaan. Katalog penuh selalu terdaftar dengan nama, jumlah, dan contoh trigger. Schema penuh hanya dimuat saat sebuah laci dibuka.

1. Tool always-on (planning, search, manajemen diri), dibutuhkan setiap request.
2. Kategori, dibuka eksplisit oleh model lewat panggilan router berbasis aturan. Membuka satu kategori memuat schema-nya untuk sisa sesi, dan shortcut keluarga membuka lima laci kode sekaligus.
3. Subdomain, subset dari kategori yang kebesaran, sehingga permintaan khusus devtools tidak menyeret seluruh laci browser.

Jumlah persisnya sengaja tidak ditulis di sini. Angkanya tinggal di kode dan di-assert oleh `scripts/verify_docs_claims.py`, yang menggagalkan dokumen saat sebuah angka melenceng. Catatan keputusan menyatakan keputusannya. Jumlah inventaris adalah pengukuran, dan pengukuran milik gate.

Pemilihan tetap presisi karena tiga alasan.

- Routing bersifat eksplisit. Model menyebut laci yang diinginkan, dan router me-resolve persis itu. Tidak ada tebakan kemiripan di mana pun.
- Kategori dikelompokkan berdasarkan pemakaian nyata. GitHub dan Gist duduk bersama, sedangkan git lokal dan GitHub remote tetap terpisah. Keluarga yang kebesaran dipecah halus supaya pekerjaan kecil tidak membawa payload besar.
- Peredupan hot dan cold. Kategori yang tidak dipakai kehilangan deskripsinya dari menu statis setelah 3 task idle. Nama dan contohnya tetap ada, sehingga model selalu bisa membukanya.

## Konsekuensi

- Payload iterasi ke-0 tetap kecil seberapa besar pun inventaris tool tumbuh.
- Menambah tool tidak pernah menurunkan prompt default. Hanya laci yang memuat tool baru itu yang membesar.
- Tukarannya satu panggilan router tambahan saat laci dibutuhkan. Perilaku yang teramati menunjukkan model membuka laci dengan rajin dan benar kalau contoh trigger-nya ditulis dengan baik.
- Sistem laci bergantung pada menu yang akurat. Kategori dengan contoh trigger yang kabur membuat model membuka laci yang salah, dan kegagalannya tampak seperti kesalahan penalaran alih-alih kesalahan katalog.
