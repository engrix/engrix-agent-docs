# Sistem Tool

Engine ini mendaftarkan 557 tool. Model tidak pernah melihat semuanya sekaligus, dan batasan itu justru inti desainnya.

Aritmetikanya tutup persis: `ter-register = terkategori + always-on + 1 meta-tool`. `open_tool_category`, si pembuka laci itu sendiri, sengaja berada di luar kategori. Setiap angka di halaman ini diukur dari registry hidup oleh `scripts/verify_docs_claims.py`, yang menggagalkan dokumen ini kalau angkanya melenceng.

## Masalah dengan dua jawaban yang paling jelas

Masukkan setiap schema tool ke setiap request, dan prompt membengkak sampai kualitas pemilihan runtuh: nama yang mirip saling melebur, model memilih `read_*` yang salah, dan biaya token tumbuh mengikuti besar inventaris, bukan besar task.

Sembunyikan seluruh tool, dan model tidak tahu tool itu ada. Ia akan memakai perintah shell generik padahal ada tool khusus yang lebih aman dan lebih murah.

Engine butuh pilihan ketiga: tampilan kecil yang besarnya tetap, tapi tetap memberi tahu model semua yang tersedia.

## Tiga lapis

Katalognya selalu terlihat; hanya rak yang dibutuhkan yang dibawa.

| Lapis | Apa itu | Jumlah |
|---|---|---|
| **Always-on** | Tool planning, search, dan manajemen-diri yang dibutuhkan setiap request | 17 |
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

Saat task dimulai, model membaca menu ringkas: nama kategori, jumlah tool, dan contoh trigger pendek. Membuka kategori memuat schema penuh laci itu beserta aturan pemakaian detail untuk sisa sesi, jadi tidak perlu dibuka ulang. Shortcut keluarga (`code_workspace`) membuka lima laci terkait kode sekaligus untuk sesi engineering berat.

Lacinya sengaja tidak seimbang karena kerja nyata juga tidak seimbang. `github` (83) dan `vps` (48) adalah ekosistem; `code_search` (2) dan `debugger` (3) bersifat bedah. Satu keluarga `code_exec` dipecah menjadi enam laci granular supaya "jalankan pytest" tidak menyeret terminal, kernel, LSP, dan operasi file sekaligus.

## Menjaga pemilihan tetap presisi

Tiga mekanisme yang mengerjakannya.

**Routing eksplisit, bukan pencarian kemiripan.** Model memilih kategori berdasarkan nama lewat router berbasis aturan. Tidak ada layer embedding yang menebak tool mana yang mungkin relevan. Model menalar soal niat, dan router me-resolve persis apa yang diminta.

**Pengelompokan berdasarkan pemakaian nyata, bukan penamaan.** Kategori mengikuti bagaimana kerja benar-benar terjadi: GitHub dan Gist berbagi satu laci karena ekosistemnya sama, sementara git lokal dan GitHub remote sengaja dipisah karena domainnya berbeda dan mencampurnya menghasilkan panggilan yang salah.

**Peredupan hot/cold.** Kategori yang tidak dipakai selama tiga task kehilangan deskripsi penuhnya dari menu statis; nama dan contoh trigger tetap ada. Payload always-on tetap kecil, dan deskripsi penuh kembali hanya saat kategori itu aktif lagi.

## Kenapa inventarisnya bisa dipercaya

Registry adalah kontrak yang diverifikasi. `scripts/check_registry_sync.py` membandingkan definisi kategori dengan apa yang benar-benar ter-register saat import, lalu gagal keras pada ghost (didefinisikan tapi tidak ter-register), tool hilang, drift always-on, dan duplikat. `scripts/check_contracts.py` menerapkan gagasan yang sama ke literal kategori, sub-domain, dan set always-on, dengan self-test yang membuktikan gate-nya memang bisa gagal.

Ini bukan formalitas. Lima insiden terpisah melahirkannya: satu kategori tool hilang dari jangkauan agent karena satu import paket terlupa. Tidak ada yang crash. Tool-nya hanya diam-diam berhenti ada bagi model, dan itu mode kegagalan terburuk sebuah agent, jadi gate ini ada untuk membuatnya berisik.

Setiap penambahan melewati protokol registrasi empat titik yang eksplisit, terdokumentasi di [keputusan registry](../decisions/003-explicit-tool-registry.md).

Lanjut: [Memory Berlapis](memory.md).
