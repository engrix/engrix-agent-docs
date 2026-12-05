# ADR-0002 — Sistem Laci untuk Ratusan Tool

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Inventaris tool terus bertambah, tetapi tampilan per-request model harus tetap terbatas. Dua desain yang paling jelas sama-sama gagal. Semua schema dimuat di prompt membuat biaya token meledak, nama yang mirip saling melebur, dan kualitas pemilihan turun. Pencarian kemiripan atas deskripsi tool menebak tool yang mungkin relevan; tebakan salah sulit di-debug, dan model tidak pernah melihat katalog penuh sehingga tidak tahu apa yang bisa diminta.

## Opsi yang dipertimbangkan

### Opsi A — Semua schema selalu di prompt
- plus: model melihat seluruh katalog tanpa satu panggilan pun
- minus: biaya token naik bersama inventaris, dan nama mirip menurunkan akurasi pemilihan

### Opsi B — Retrieval kemiripan deskripsi tool
- plus: payload kecil dan bisa menyesuaikan permintaan
- minus: pemilihan jadi tebakan yang sulit di-debug dan katalog penuh tidak pernah terlihat

### Opsi C — Taksonomi laci yang dimuat on-demand
- plus: payload awal stabil, pemilihan eksplisit, dan katalog tetap terlihat
- minus: butuh satu panggilan router saat laci dibuka, serta katalog yang akurat

## Keputusan

Engine memakai taksonomi laci tiga lapis. `tool_categories.py:70` mendefinisikan `TOOL_CATEGORIES`, `:1025` `ALWAYS_ON_TOOLS`, dan `:621` `SUBDOMAINS`. Katalog penuh selalu terdaftar dengan nama dan contoh trigger; schema penuh hanya dimuat saat laci dibuka.

Angka live yang terverifikasi: 557 tool, 27 kategori, 17 always-on, 55 sub-domain di bawah 9 parent, dan 539 tool berkategori. Persamaannya `539 + 17 + 1 = 557`, di mana satu adalah `open_tool_category`. Keluarga `code_workspace` di `tool_categories.py:598` membuka lima laci kode sekaligus, dan aturan hot memakai kategori yang muncul dalam tiga task terakhir.

Pemilihan tetap presisi karena routing bersifat eksplisit: model menyebut laci, router me-resolve persis itu. Deskripsi penuh hanya untuk kategori hot dan kategori yang sudah terbuka; kategori cold menyimpan nama dan contoh (`tool_categories.py:1225-1227`). Angka inventaris dijaga oleh gate, bukan oleh prosa ADR.

## Konsekuensi

### Jadi lebih baik
- Payload iterasi ke-0 tetap kecil seberapa pun inventaris tumbuh
- Menambah tool hanya membesarkan laci yang memuatnya
- Kategori yang kebesaran bisa dipecah jadi sub-domain tanpa mengubah laci lain

### Jadi lebih sulit
- Ada panggilan router tambahan setiap kali laci dibutuhkan
- Kategori dengan contoh trigger yang kabur membuat model membuka laci salah, dan kegagalannya tampak seperti kesalahan penalaran
- Taksonomi perlu perawatan saat inventaris berubah arah

## Lihat juga

- [ADR-0003 — Registry Tool yang Eksplisit dan Terverifikasi](ADR-0003-registry-tool-yang-eksplisit.md)
- [ADR-0010 — Setiap Run Diukur](ADR-0010-penghitungan-bukti-sub-agent.md)
