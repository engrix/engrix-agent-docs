# Sistem Tool

Halaman ini membahas bagaimana 557 tool terdaftar diekspos ke model lewat menu kategori, dan bagaimana registry yang mendefinisikannya diverifikasi.

Model tidak pernah melihat seluruh 557 tool sekaligus. Setiap request membawa tampilan inventaris yang tetap dan kecil, dan sisanya dimuat saat dibutuhkan.

Aritmetikanya tutup persis: `ter-register = terkategori + always-on + 1 meta-tool`. `open_tool_category`, yaitu pembuka laci itu sendiri, sengaja berada di luar kategori. Setiap angka di halaman ini diukur dari registry hidup oleh `scripts/verify_docs_claims.py`, yang menggagalkan dokumen ini kalau angkanya melenceng.

## Masalah dengan dua jawaban yang paling jelas

Kalau setiap schema tool masuk ke setiap request, prompt membengkak sampai kualitas pemilihan turun. Nama yang mirip saling melebur, model memilih `read_*` yang salah, dan biaya token tumbuh mengikuti besar inventaris alih-alih besar task.

Kalau tool disembunyikan seluruhnya, model tidak bisa tahu tool itu ada. Ia akan memakai perintah shell generik padahal ada tool khusus yang lebih aman dan lebih murah.

Engine memakai opsi ketiga: tampilan kecil dengan ukuran tetap yang tetap memberi tahu model semua yang tersedia.

## Tiga lapis

Katalognya tetap terlihat, dan hanya kategori yang dibutuhkan sebuah task yang dimuat.

| Lapis | Apa itu | Jumlah |
|---|---|---|
| **Always-on** | Tool planning, search, dan manajemen diri yang dibutuhkan setiap request | 17 |
| **Kategori** | Lacinya, dibuka eksplisit saat task membutuhkannya | 27 |
| **Sub-domain** | Laci di dalam laci, untuk kategori terbesar | 55 |

Sub-domain ada untuk sembilan kategori yang cukup besar untuk membutuhkannya: `github` (12), `docker` (8), `vps` (7), `security` (6), `desktop_control` (6), `browser` (5), `design` (5), `device_control` (3), `telethon` (3).

Tampilan per-request tetap datar seberapa dalam pun inventarisnya:

```
tiap request ──▶ [ always-on: 17 tool ]
                 [ menu: 27 nama kategori + jumlah + trigger ]   ◀── kecil, statis
                          │
        model memilih berdasarkan niat, satu panggilan:  open_tool_category("github")
                          │
                          ▼
        sisa sesi ──▶ [ laci github: 83 schema penuh ]  ◀── dimuat sekali
                      [ opsi sub-domain: repo_code (16) · pr (3) · … ]
```

Saat task dimulai, model membaca menu ringkas berisi nama kategori, jumlah tool, dan contoh trigger pendek. Membuka sebuah kategori memuat schema penuh laci itu beserta aturan pemakaian detail untuk sisa sesi, jadi laci itu tidak perlu dibuka ulang. Shortcut keluarga (`code_workspace`) membuka lima laci terkait kode sekaligus untuk sesi engineering yang berat.

Lacinya tidak seimbang karena pekerjaannya juga tidak seimbang. `github` (83 tool) dan `vps` (48 tool) besar; `code_search` (2 tool) dan `debugger` (3 tool) kecil. Satu keluarga `code_exec` dipecah menjadi enam laci granular supaya "jalankan pytest" tidak memuat terminal, kernel, LSP, dan operasi file sekaligus.

## Menjaga pemilihan tetap presisi

Tiga mekanisme menjaga pemilihan tetap presisi.

Routing eksplisit menggantikan pencarian kemiripan. Model memilih kategori berdasarkan nama lewat router berbasis aturan. Tidak ada layer embedding yang menebak tool mana yang mungkin relevan; model menyatakan niatnya dan router me-resolve persis apa yang diminta.

Kategori mengikuti bagaimana pekerjaan terjadi, bukan bagaimana tool dinamai. GitHub dan Gist berbagi satu laci karena keduanya milik layanan yang sama, sementara git lokal dan GitHub remote tetap terpisah karena mencampurnya menghasilkan panggilan yang salah.

Peredupan hot dan cold menjaga menu tetap kecil. Kategori yang tidak dipakai selama tiga task kehilangan deskripsi penuhnya dari menu statis, dan nama serta contoh trigger-nya tetap ada. Deskripsi penuh kembali hanya saat kategori itu aktif lagi.

## Kenapa inventarisnya bisa dipercaya

Registry adalah kontrak yang diverifikasi. `scripts/check_registry_sync.py` membandingkan definisi kategori dengan apa yang benar-benar ter-register saat import, lalu gagal keras pada ghost (didefinisikan tapi tidak ter-register), tool yang hilang, drift always-on, dan duplikat. `scripts/check_contracts.py` menerapkan pemeriksaan yang sama ke literal kategori, sub-domain, dan set always-on, dengan self-test yang membuktikan gate-nya bisa gagal.

Gate itu ada karena lima insiden terpisah. Pada salah satunya, satu kategori tool hilang dari jangkauan agent karena satu import paket terlupa. Tidak ada yang crash, dan tool-nya berhenti ada bagi model. Kegagalan itu senyap, dan itulah yang membuatnya paling merusak bagi sebuah agent.

Setiap penambahan mengikuti protokol registrasi empat titik yang eksplisit, terdokumentasi di [keputusan registry](../decisions/003-explicit-tool-registry.md).

Lanjut: [Memory Berlapis](memory.md).
