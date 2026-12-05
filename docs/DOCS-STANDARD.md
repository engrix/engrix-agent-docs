# Standar dokumentasi: Engrix Agent

**File ini sumber aturan dokumentasi untuk repo ini.** Aturan di sini mengikat penulisan, penamaan, dan publikasi di `engrix-agent-docs`.

**Berlaku untuk:** Engrix Agent · repo `engrix-agent-docs` · owner `engrix` · jenis `docs-only`
**Versi standar:** 1.0 · **Terakhir diverifikasi:** 2026-12-05

Standar ini diinstansiasi dari template generik. Semua placeholder template sudah diganti dengan nilai repo ini (§0.2). Penyimpangan dari template dicatat dan beralasan di §0.3.

Cara pakai singkat:

1. Baca §0.1 sampai §0.3 sebelum menulis atau menyunting dokumen.
2. Cek §6 dulu sebelum membuat file baru.
3. Jalankan checklist §11 sebelum commit.
4. Jalankan `python scripts/verify_docs_claims.py` sebelum publish angka terukur.

---

## Daftar isi

- [0. Cara pakai dokumen ini](#0-cara-pakai-dokumen-ini)
- [1. Prinsip yang dipegang](#1-prinsip-yang-dipegang)
- [2. Peta repo](#2-peta-repo)
- [3. Empat jenis dokumen](#3-empat-jenis-dokumen)
- [4. ADR — Architecture Decision Records](#4-adr--architecture-decision-records)
- [5. README](#5-readme)
- [6. Topik → dokumen mana](#6-topik--dokumen-mana)
- [7. GitHub Pages](#7-github-pages)
- [8. Repo health files](#8-repo-health-files)
- [9. Konvensi nama, bahasa, dan heading](#9-konvensi-nama-bahasa-dan-heading)
- [10. Riwayat dan versioning dokumen](#10-riwayat-dan-versioning-dokumen)
- [11. Checklist review](#11-checklist-review)
- [12. Anti-pattern](#12-anti-pattern)
- [13. Referensi](#13-referensi)
- [Lampiran A–F — File siap tempel](#lampiran-af--file-siap-tempel)

---

## 0. Cara pakai dokumen ini

### 0.1 Untuk agent yang bekerja di repo ini

Baca urutan ini sebelum menulis atau mengubah file apa pun di repo:

1. **§1 Prinsip** — 6 prinsip yang tidak bisa ditawar.
2. **§2 Peta repo** — di mana file dokumentasi hidup.
3. **§3 Empat jenis dokumen** — menentukan folder tujuan sebelum menulis.
4. **§6 Topik → dokumen mana** — tabel lookup. Cek ini dulu sebelum bikin file baru.

Aturan keras untuk agent:

| # | Aturan | Kenapa |
| --- | --- | --- |
| A1 | **Satu topik, satu dokumen.** Sebelum membuat file, cari apakah topiknya sudah punya rumah (§6). Kalau sudah ada, edit file itu — jangan bikin file kedua. | Dua dokumen tentang topik yang sama = fakta yang bisa berbeda antar file. Repo jadi tidak bisa dipercaya. |
| A2 | **Satu versi, bukan banyak.** Kalau butuh perubahan, edit + commit. Jangan bikin `foo-v2.md`, `foo-final.md`, `foo-terbaru.md`. | Versi adalah commit, bukan nama file. |
| A3 | **Dokumen besar tidak pernah diperbarui.** Kalau satu dokumen sudah melewati ±2 halaman dan masih tumbuh, pecah berdasarkan §3. | Dokumen besar mandek; dokumen kecil modular ada peluang hidup. |
| A4 | **Jangan tulis alasan sebelum ada keputusan.** Kalau belum ada keputusan, tulis ADR (§4), bukan paragraf penjelasan. | Yang sulit dilacak bukan keputusan, tapi motivasi di belakangnya. |
| A5 | **Prosa untuk manusia, identifier untuk mesin.** Teks dokumentasi ditulis untuk dibaca; nama file, nama modul, nama fungsi, ID, dan nilai yang dibandingkan dengan kode tidak boleh diganti diam-diam. | Kalau identifier berubah, semua pembaca dan pemanggilnya harus berubah bersamaan. |
| A6 | **Selesai berarti selesai.** File yang ditulis tidak boleh berisi penanda pekerjaan belum selesai, penanda tempat, atau bagian kosong yang hanya berisi bentuk. Kalau belum yakin, jangan commit — catat di issue. | Template kosong di repo publik = standar yang diabaikan. |
| A7 | **Jangan tambah tanggung jawab di luar scope.** Kalau dokumen baru dipakai untuk membenarkan posisi yang belum disepakati, ajukan dulu lewat ADR (§4). | Standar ini mengatur bentuk; isi tetap butuh keputusan owner. |

### 0.2 Hasil substitusi placeholder template

Tabel ini mencatat nilai akhir untuk tiap placeholder di template. Tidak ada placeholder yang tersisa di file ini.

| Placeholder di template | Nilai di repo ini |
| --- | --- |
| `NAMA-PROJECT` | `engrix-agent` (tampilan: Engrix Agent) |
| `NAMA-REPO` | `engrix-agent-docs` |
| `NAMA-OWNER` | `engrix` |
| `JENIS-PROJECT` | `docs-only` |
| `BAHASA-DOKUMEN` | `id` sebagai prosa utama, dengan `en` sebagai edisi paralel |
| `TANGGAL` | `2026-12-05`, tanggal verifikasi terakhir terhadap source tree dan gate |
| `ISI` | Diisi dengan isi repo yang sebenarnya, bukan contoh umum |

### 0.3 Penyimpangan yang diizinkan di repo ini

Standar ini berlaku penuh, kecuali lima penyimpangan di bawah. Tiap penyimpangan beralasan dan berlaku konsisten di seluruh repo. Penyimpangan lain butuh ADR (§4).

| # | Penyimpangan | Alasan |
| --- | --- | --- |
| D1 | **Edisi paralel dua bahasa.** Repo menerbitkan dua edisi lengkap, `en` dan `id`, untuk dokumen yang sama. Pohon empat jenis jadi `docs/tutorials/`, `docs/how-to/`, `docs/reference/`, dan `docs/explanation/`, masing-masing dengan subfolder `en` dan `id`, bukan satu folder per jenis saja. | Pembaca memakai bahasa Indonesia dan Inggris. Satu dokumen, dua edisi, isi yang sama — fakta tidak boleh berbeda antar edisi. §11 memeriksa kesamaan angkanya. |
| D2 | **File standar ini hanya satu bahasa.** `docs/DOCS-STANDARD.md` ditulis dalam bahasa Indonesia, sementara dokumen yang diaturnya terbit dalam dua bahasa. | Aturan yang diduplikasi akan melenceng. Aturan bersifat netral bahasa; prosa tidak. Satu aturan, satu rumah. |
| D3 | **Rekaman audit mentah tidak disimpan di repo ini.** Tidak ada folder audit lokal; catatan mentah dibuang setelah temuannya diringkas ke `docs/explanation/` dan `docs/reference/`. | Catatan audit adalah snapshot terhadap commit engine tertentu: ia bisa basi tanpa salah, dan ia membawa detail engine privat. Repo ini hanya menerbitkan yang bisa diukur gerbang. Lihat ADR-0016. |
| D4 | **Repo membawa satu artefak eksekutabel:** `scripts/verify_docs_claims.py`, gerbang klaim. | Doktrin engine: gerbang yang bisa dijalankan adalah sumber kebenaran angka terukur, bukan prosa. §10 menetapkan aturan akibatnya: angka di prosa hanya boleh dipublikasikan kalau gate mengeceknya; saat prosa dan gate berbeda, gate yang menang. |
| D5 | **Halaman yang diterbitkan mendeskripsikan sistem privat.** Tidak ada source engine, kredensial, atau endpoint privat yang dipublikasikan di sini. | Repo ini adalah permukaan publik dari engine privat. Yang dipublikasikan adalah arsitektur, ukuran yang bisa diverifikasi, dan rekaman perilaku. |

Kalau ada konvensi repo lain yang bertentangan dengan standar ini dan tidak termasuk D1–D5, konvensi standar ini yang dipakai sampai ADR baru disetujui.

### 0.4 Definition of Done — dokumentasi

Sebuah perubahan dokumentasi dianggap siap kalau semua ini benar:

- [ ] README root bisa dibaca 30 detik: apa ini, untuk siapa, cara mulai, di mana minta bantuan, siapa yang merawat (§5.1).
- [ ] `docs/` mengikuti peta §2 dan tiap file masuk folder yang benar menurut §3.
- [ ] Tiap dokumen punya dua edisi, `en` dan `id`, dengan angka yang identik (D1, §11).
- [ ] Semua ADR punya Status, Tanggal, Keputusan oleh, Konteks, Opsi, Keputusan, Konsekuensi, dan Lihat juga — satu keputusan per file (§4).
- [ ] `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, dan workflow `verify-docs.yml` ada (§8).
- [ ] GitHub Pages terbit dari branch `gh-pages` untuk situs proyek (§7). Pengaturan di sisi GitHub tidak bisa dicek dari repo, jadi yang dicek di sini adalah isi branch-nya, bukan status di GitHub.
- [ ] Tidak ada file yang hanya berbeda `v2`, `final`, atau `copy`.
- [ ] Tidak ada penanda pekerjaan yang belum selesai maupun janji konten yang akan datang di file yang dipublikasikan.
- [ ] Semua link internal hidup, dicek dari file-nya.
- [ ] Angka yang muncul di lebih dari satu dokumen nilainya sama di kedua edisi.
- [ ] Setiap angka terukur yang dipublikasikan dicek oleh `scripts/verify_docs_claims.py` (D4, §10).
- [ ] Lolos checklist §11.

---

## 1. Prinsip yang dipegang

| # | Prinsip | Sumber |
| --- | --- | --- |
| P1 | **Dokumentasi tanpa nilai tidak berguna.** Dokumentasi yang tidak dipakai tidak pernah diperbarui; yang kecil dan modular ada peluang. | Nygard, *Documenting Architecture Decisions* (Cognitect, 2011) |
| P2 | **Dokumentasi punya empat jenis kebutuhan, dan tiap jenis punya bentuk sendiri.** Tutorial, how-to guide, reference, explanation. Mencampur jenis = sumber utama keluhan. | Diátaxis |
| P3 | **Satu keputusan, satu dokumen.** Yang sulit dilacak bukan keputusannya, tapi motivasi di belakangnya. | Nygard 2011 |
| P4 | **README adalah pintu masuk.** Isinya: apa yang dikerjakan, mengapa berguna, cara mulai, di mana minta bantuan, siapa yang merawat dan berkontribusi. | GitHub Docs — *About the repository README file* |
| P5 | **Gaya: kalimat pendek, bahasa manusia.** "Use bigger ideas, fewer words." · "Write like you speak." · Pakai contractions. | Microsoft Writing Style Guide |
| P6 | **Hierarki style guide:** 1) panduan spesifik repo ini → 2) style guide → 3) referensi pihak ketiga. Klaritas dan konsistensi domain menang atas pedoman umum. | Google developer documentation style guide |

---

## 2. Peta repo

Peta berikut adalah struktur target yang diadopsi repo ini. Setiap folder jenis punya dua edisi: `en` dan `id`.

```
engrix-agent-docs/
├── README.md
├── LICENSE
├── CHANGELOG.md
├── .github/
│   ├── CONTRIBUTING.md
│   ├── CODE_OF_CONDUCT.md
│   ├── SECURITY.md
│   └── workflows/verify-docs.yml
├── docs/
│   ├── DOCS-STANDARD.md
│   ├── index.md
│   ├── tutorials/
│   │   ├── en/
│   │   └── id/
│   ├── how-to/
│   │   ├── en/
│   │   └── id/
│   ├── reference/
│   │   ├── en/
│   │   └── id/
│   ├── explanation/
│   │   ├── en/
│   │   └── id/
│   └── decisions/
│       ├── en/ADR-0001-one-process-architecture.md
│       └── id/ADR-0001-satu-proses-melayani-semua.md
├── assets/
└── scripts/
    ├── verify_docs_claims.py   # gerbang angka — butuh checkout engine
    └── check_docs_structure.py # gerbang struktur — jalan tanpa engine
```

**Aturan struktur:**

- `docs/` hanya berisi dokumen. Kode, skrip, dan aset tidak masuk `docs/`.
- Skrip gate hidup di `scripts/`, bukan di `docs/`, karena ia dijalankan dan diuji sebagai kode (D4).
- Aset gambar dan video hidup di `assets/`.
- `docs/index.md` adalah peta, bukan duplikat isi. Isinya: daftar dokumen dan satu kalimat penjelas tiap entri.
- Folder kosong dihapus, bukan diisi placeholder.
- Jumlah dokumen tidak ditulis di prosa. Peta ini dan gate yang menentukan isi repo saat ini.

---

## 3. Empat jenis dokumen

Empat folder, empat bentuk. Menentukan jenis = menentukan bentuk. Untuk engine portfolio ini, "reference" berarti angka terukur dan antarmuka; "explanation" berarti kenapa engine dibentuk seperti itu.

| Folder | Pertanyaan pembaca | Bentuk yang benar | Kesalahan yang paling sering |
| --- | --- | --- | --- |
| `tutorials/` | "Aku mau belajar, ajari aku." | Langkah bernomor, menyebut apa yang akan dilihat, memakai "kita", tidak menawarkan pilihan | Menjelaskan teori arsitektur di tengah tutorial |
| `how-to/` | "Aku mau mencapai X, gimana?" | Judul "How to ...", resep langkah, prasyarat eksplisit | Mengajar seperti tutorial atau memberi saran seperti explanation |
| `reference/` | "Apa persisnya?" | Tabel parameter, definisi, angka terukur, cara pengukuran, tanpa narasi | Menjelaskan kenapa angka itu penting, padahal itu urusan explanation |
| `explanation/` | "Kenapa engine-nya begini?" | Konteks, opsi yang dipertimbangkan, tradeoff, sejarah keputusan | Memberi instruksi langkah demi langkah |

### 3.1 Deteksi otomatis

Vale + paket style Diátaxis bisa dipakai untuk memeriksa jenis per folder. Jalur mencakup kedua edisi:

```ini
StylesPath = styles
Packages = Diataxis

[tutorials/en/*.md]
[tutorials/id/*.md]
BasedOnStyles = Tutorial

[how-to/en/*.md]
[how-to/id/*.md]
BasedOnStyles = HowTo

[reference/en/*.md]
[reference/id/*.md]
BasedOnStyles = Reference

[explanation/en/*.md]
[explanation/id/*.md]
BasedOnStyles = Explanation
```

Paket Vale tersedia di repo `jdkato/diataxis` (folder `Diataxis/`). Vale butuh Node.js. Kalau Vale tidak terpasang, dokumen ini tetap berlaku — konfigurasi itu untuk automation, bukan syarat. Vale tidak menggantikan gate angka (D4).

### 3.2 Kapasitas per jenis

| Jenis | Ideal | Batas keras | Alasan |
| --- | --- | --- | --- |
| Tutorial | 1 skenario, 1 hasil | ±3 halaman | Kalau butuh lebih, pecah per skenario |
| How-to | 1 tujuan | ±2 halaman | Kalau butuh lebih, pecah per tujuan |
| Reference | Sesuai luas data | Tanpa batas, harus bisa dicari | Reference memang panjang; yang dilarang adalah narasi |
| Explanation | 1 pertanyaan | ±3 halaman | Explanation terlalu panjang = pecah per pertanyaan |
| ADR | 1 keputusan | ±2 halaman | 1 keputusan per file, tanpa kecuali |

---

## 4. ADR — Architecture Decision Records

### 4.1 Kapan ADR ditulis

- Ada keputusan yang mengubah bentuk sistem: teknologi, struktur, protokol, format data, naming convention.
- Ada tradeoff yang menolak opsi lain.
- Ada keputusan yang mengubah arah, misalnya revisi keputusan lama.
- Ada keputusan yang sulit ditebak dari membaca kode.

Bukan keputusan yang perlu ADR: pilihan implementasi harian, formatting, penamaan variabel lokal, koreksi typo.

### 4.2 Format

File: `docs/decisions/en/ADR-NNNN-judul-kebab.md` dan pasangan `docs/decisions/id/ADR-NNNN-judul-kebab.md`. `NNNN` adalah nomor empat digit berurutan. Contoh nyata: `ADR-0001-one-process-architecture.md` dan `ADR-0001-satu-proses-melayani-semua.md`.

Bagian yang harus ada, dengan urutan ini:

```markdown
# ADR-0001 — Satu Proses Melayani Semua

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Web UI dan API melayani audience yang sama di satu mesin. Deployment terpisah
membawa dua pipeline build, konfigurasi CORS, dan version skew antara yang
diharapkan frontend dan yang disajikan backend.

## Opsi yang dipertimbangkan

### Opsi A — Satu proses menyajikan frontend hasil build

- plus: satu port, satu versi, tidak ada version skew
- minus: startup perlu health endpoint dan graceful shutdown

### Opsi B — Microservice terpisah untuk UI dan API

- plus: pipeline build terpisah
- minus: menambah mode gagal distribusi yang tidak dibutuhkan deployment satu mesin

## Keputusan

Backend FastAPI menyajikan build React dari disk. Satu proses, satu port, satu
versi. Refresh browser mengambil build baru tanpa restart engine.

## Konsekuensi

### Jadi lebih baik

- Version skew tidak mungkin terjadi. UI yang dimuat adalah UI yang disajikan engine ini.
- Menambah surface UI tidak menambah biaya operasional. Shell Electron memuat build yang sama dengan flag query.

### Jadi lebih sulit

- Satu proses butuh disiplin startup dan shutdown.

## Lihat juga

- [Bentuk sistem](../explanation/id/bentuk-sistem.md)
- [Antarmuka](../reference/id/antarmuka.md)
```

Tanggal pada contoh di atas adalah tanggal keputusan ADR-0001, diambil dari riwayat git repo ini. ADR baru mengisi Tanggal dengan tanggal keputusan dibuat, ditulis sebagai `YYYY-MM-DD`.

### 4.3 Aturan lifecycle

| Aturan | Detail |
| --- | --- |
| Satu keputusan per file | Aturan keras. Rekaman yang memuat dua keputusan dipecah menjadi dua ADR dengan nomor baru. |
| Nomor tidak pernah dipakai ulang | ADR yang dibatalkan tetap ada dan ditandai `Superseded by ADR-NNNN`, dengan nomor pengganti ditulis lengkap di badan teks. |
| Tidak dihapus | Menghapus ADR menghapus jejak reasoning. Tandai statusnya, jangan hapus. |
| Judul menjelaskan keputusan | "Satu proses melayani semuanya" lebih baik dari "Arsitektur". Judul harus bisa dibaca tanpa isi. |
| Konteks ditulis ulang dengan catatan | Konteks lama bisa basi. Tambahkan catatan bertanggal di bawah Konteks, jangan menimpa tulisan lama. |
| Konsekuensi tidak boleh kosong | Tanpa konsekuensi, ADR cuma catatan keputusan, bukan rekaman. |
| Status yang dipakai | `Proposed`, `Accepted`, `Deprecated`, `Superseded`. Kalau `Deprecated`, sebut ADR penggantinya. Nilai enum ini berbahasa Inggris di kedua edisi; label field mengikuti bahasa edisi: `Tanggal`/`Date`, `Keputusan oleh`/`Decided by`. |
| Dua edisi sinkron | Perubahan status di `en` harus mengubah status di `id` pada commit yang sama (D1). |

### 4.4 Penamaan dan penempatan

- Nomor: empat digit, berurutan, tidak pernah dipakai ulang.
- Nomor menunjuk KEPUTUSAN, bukan file. Satu keputusan punya satu nomor di kedua edisi: `ADR-0001-one-process-architecture.md` dan `ADR-0001-satu-proses-melayani-semua.md` adalah satu keputusan yang terbit dua kali, bukan dua nomor yang sama.
- Judul file: kebab-case, ringkas, mengikuti bahasa edisi.
- Nomor yang sama dipakai kedua edisi. Yang berbeda hanya slug judul.
- Memecah satu rekaman menjadi dua keputusan memberi dua nomor baru. Nomor lama tetap dipakai rekaman pertama; tidak ada nomor yang dibuang.
- Heading H1 di dalam file boleh lebih lengkap dari nama file.

---

## 5. README

### 5.1 README root repo — lima item wajib

Lima item ini yang GitHub sebut sebagai isi README (P4). Urutannya mengikuti urutan baca pembaca.

```markdown
# Engrix Agent

Satu kalimat: agent engineering self-hosted yang berjalan di satu mesin dan
mengoperasikannya langsung.

Paragraf 2–4 kalimat: untuk siapa, masalah apa yang diselesaikan, dan kenapa
repo ini ada. Repo ini mendokumentasikan arsitektur dan ukuran sistem;
source engine bersifat privat.

## Status

Area yang sudah dipakai harian, area yang sudah ship, dan area yang belum
dibangun. Rincian ada di roadmap.

## Why it exists

Masalah nyata yang diselesaikan, dengan angka terukur bila ada. Setiap angka
harus dicek oleh scripts/verify_docs_claims.py.

## Quick start

Perintah untuk menjalankan gate klaim docs:

    python scripts/verify_docs_claims.py

## Documentation

| Section | What it answers | Start here |
| --- | --- | --- |
| Architecture overview | Apa sistemnya dan bagaimana paketnya disusun? | docs/explanation/en/overview.md |
| Flow of one turn | Apa yang terjadi pada satu pesan? | docs/explanation/en/flow.md |
| Tool system | Bagaimana 557 tool dimuat? | docs/reference/en/tool-system.md |
| Memory | Bagaimana konteks bertahan saat kompresi? | docs/explanation/en/memory.md |
| Sub-agents | Bagaimana child run dinilai? | docs/explanation/en/subagents.md |
| Known limitations | Di mana engine gagal? | docs/explanation/en/known-limitations.md |
| Decisions | Keputusan apa yang sudah dibuat? | docs/decisions/en/ |
| Roadmap | Apa yang belum dibangun? | docs/explanation/en/roadmap.md |

## Architecture decisions

- ADR-0001 — satu proses melayani semuanya
- ADR-0002 — drawer tool system

## Contributing

Cara membantu: issue, koreksi, usulan ADR. Lihat .github/CONTRIBUTING.md.

## License

MIT. Lihat LICENSE.
```

Isi lengkap dan aktual ada di Lampiran A. Aturan README:

- **30 detik.** Pembaca harus tahu apa ini, untuk siapa, dan di mana buktinya dalam 30 detik.
- **README bukan tempat semua detail.** Detail masuk `docs/`.
- **Link hidup.** Dicek dari file-nya, bukan dari editor.
- **Angka sama.** Kalau angka muncul di README dan dokumen lain, nilainya identik di kedua edisi.
- **Badge harus menjelaskan sesuatu.** Badge maintenance-only boleh; badge yang tidak dipahami, jangan dipasang.

### 5.2 Profile README

Kalau owner punya repo profil (nama persis sama dengan username GitHub, public, ada `README.md` di root, isinya tidak kosong), README-nya muncul otomatis di halaman profil.

Empat syarat itu dari GitHub Docs. Repo yang dibuat sebelum Juli 2020 tidak otomatis muncul — perlu "Share to profile" manual.

Isinya: positioning satu baris, flagship project, cara kerja, background, education, kontak. Detail project tidak ada di sini.

---

## 6. Topik → dokumen mana

Tabel ini lookup utama. Sebelum membuat file dokumentasi baru, cari baris yang cocok.

| Kalau topiknya ini... | Taruh di | Format |
| --- | --- | --- |
| "Gimana cara pakai X dari nol?" | `docs/tutorials/en/` dan `docs/tutorials/id/` | Tutorial (P2) |
| "Gimana cara achieve X?" | `docs/how-to/en/` dan `docs/how-to/id/` | How-to (P2) |
| "Apa parameter, antarmuka, atau angka terukurnya?" | `docs/reference/en/` dan `docs/reference/id/` | Reference (P2), angka dicek gate (D4) |
| "Kenapa engine-nya begini?" | `docs/explanation/en/` dan `docs/explanation/id/` | Explanation (P2) |
| "Apa yang sudah jalan, apa yang direncanakan?" | `docs/reference/en/` dan `docs/reference/id/` | Reference (P2) — roadmap sebagai tabel status |
| "Kita memutuskan X, kenapa?" | `docs/decisions/en/` dan `docs/decisions/id/` | ADR (§4) |
| "Apa ini projectnya?" | `README.md` | §5.1 |
| "Apa saja yang ada di docs?" | `docs/index.md` | Peta, bukan duplikat |
| "Apa yang berubah?" | `CHANGELOG.md` | §10 |
| "Gimana cara contribute?" | `.github/CONTRIBUTING.md` | §8 |
| "Gimana cara lapor bug atau kerentanan?" | `.github/SECURITY.md` | §8 |
| "Standar perilaku?" | `.github/CODE_OF_CONDUCT.md` | §8 |
| "Situsnya di mana?" | `docs/index.md` dan README | Link ke `https://engrix.github.io/engrix-agent-docs/` |

### 6.1 `docs/index.md` — peta dokumen

```markdown
# Indeks dokumentasi

Peta ini mencakup arsitektur, ukuran terukur, batasan, dan keputusan Engrix Agent. Setiap dokumen terbit dalam dua edisi, Indonesia dan Inggris; nomor ADR menunjuk keputusan yang sama di keduanya.

## Learn

- [Verifikasi satu klaim](tutorials/id/verifikasi-satu-klaim.md) / [English](tutorials/en/verify-a-claim.md) — menelusuri satu angka dari dokumen ke source engine.

## Do

- [Jalankan pintu klaim](how-to/id/jalankan-pintu-klaim.md) / [English](how-to/en/run-the-claim-gate.md) — menjalankan gerbang yang mengukur angka publikasi terhadap source engine.
- [Usulkan ADR](how-to/id/usulkan-adr.md) / [English](how-to/en/propose-an-adr.md) — menulis satu catatan keputusan yang lolos standar repo.

## Look up

- [Antarmuka](reference/id/antarmuka.md) / [English](reference/en/interfaces.md) — port, rute, dan empat permukaan.
- [Sistem tool](reference/id/sistem-tool.md) / [English](reference/en/tool-system.md) — 557 tool di balik 27 laci dan 9 parent sub-domain.
- [Keterbatasan yang diketahui](reference/id/keterbatasan-yang-diketahui.md) / [English](reference/en/known-limitations.md) — cacat terukur: ukuran, state test, eksposur nyata.
- [Roadmap](reference/id/roadmap.md) / [English](reference/en/roadmap.md) — apa yang sudah jalan dan apa yang direncanakan.

## Understand

- [Bentuk sistem](explanation/id/bentuk-sistem.md) / [English](explanation/en/system-shape.md) — kenapa satu proses, satu store, satu build.
- [Alur satu turn](explanation/id/alur-satu-turn.md) / [English](explanation/en/turn-flow.md) — apa yang benar-benar terjadi dalam satu iterasi.
- [Memory berlapis](explanation/id/memory-berlapis.md) / [English](explanation/en/layered-memory.md) — kenapa pemadatan terjadi saat baca.
- [Model sub-agent](explanation/id/model-sub-agent.md) / [English](explanation/en/sub-agent-model.md) — kenapa anak dinilai dari jejak mekanis, bukan dari laporannya.
- [Batas epistemik](explanation/id/batas-epistemik.md) / [English](explanation/en/epistemic-limits.md) — apa yang salah pada agent ini dan apa yang terukur tentangnya.

## Decisions

- [ADR-0001 — Satu Proses Melayani Semua](decisions/id/ADR-0001-satu-proses-melayani-semua.md) / [English](decisions/en/ADR-0001-one-process-architecture.md) — UI dan API dilayani satu proses.
- [ADR-0005 — Dua Engine Storage](decisions/id/ADR-0005-dua-engine-storage.md) / [English](decisions/en/ADR-0005-dual-storage.md) — SQLite dan Qdrant, masing-masing untuk yang ia kuasai.
- [ADR-0017 — Pintu Klaim yang Memutuskan Angka](decisions/id/ADR-0017-pintu-klaim-memutuskan-angka.md) / [English](decisions/en/ADR-0017-the-gate-decides-the-numbers.md) — angka publikasi tunduk pada gerbang, bukan sebaliknya.
```

Aturan: satu kalimat per entri. Kalau butuh dua kalimat, cakupan dokumen itu belum jelas.

Indeks yang benar-benar diterbitkan mencantumkan seluruh ADR, bukan hanya contoh di atas, karena peta adalah satu-satunya tempat pembaca bisa menemukan keputusan yang tidak mereka cari.

---

## 7. GitHub Pages

### 7.1 Dua tipe situs

| | Situs user/org | Situs proyek |
| --- | --- | --- |
| Repo | `engrix.github.io` | `engrix-agent-docs` |
| Alamat | `https://engrix.github.io` | `https://engrix.github.io/engrix-agent-docs` |
| Batas | 1 situs per akun | 1 situs per repo |
| Syarat | repo public, GitHub Free cukup | repo public, GitHub Free cukup |

Repo ini memakai situs proyek. Alamatnya sudah dipakai README untuk tautan rekaman.

### 7.2 Cara publish

1. Repo harus public.
2. `Settings` → `Pages` → `Source`: **Deploy from a branch**.
3. Branch: `gh-pages`, folder `/ (root)`. Branch `main` adalah sumber kebenaran Markdown; branch `gh-pages` hanya memuat halaman demo rekaman, bukan dokumentasinya.
4. Perubahan di source branch otomatis dipublish.
5. Workflow `.github/workflows/verify-docs.yml` menjalankan `python scripts/check_docs_structure.py` pada setiap pull request. Gerbang angka `scripts/verify_docs_claims.py` tidak bisa jalan di CI karena butuh checkout engine privat, jadi ia tetap dijalankan lokal.

Kalau butuh build step, tulis GitHub Actions workflow untuk publish. GitHub menyediakan template workflow untuk skenario umum.

### 7.3 Konvensi URL

```
engrix.github.io                      → landing page owner
engrix.github.io/engrix-agent-docs    → situs dokumentasi publik
github.com/engrix/engrix-agent-docs   → sumber truth, Markdown
github.com/engrix/engrix-agent        → engine privat, tidak dipublikasikan
```

Dua repo dengan dua peran: satu sumber truth yang bisa dibaca, satu engine yang tetap privat.

### 7.4 Checklist halaman

- LCP ≤ 2,5 detik, INP ≤ 200 ms, CLS ≤ 0,1 — diukur pada persentil ke-75, dipisah mobile dan desktop (web.dev, Web Vitals).
- Mobile-first: mayoritas pembaca buka dari HP.
- Aksesibilitas: kontras teks, `alt` untuk gambar, navigasi keyboard, teks link yang deskriptif.
- SEO dasar: elemen title per halaman, meta description, heading berurutan H1 → H2 → H3.
- Navigasi antar edisi lewat peta `docs/index.md`: setiap entri peta menaut ke edisi Indonesia dan edisi Inggris.

---

## 8. Repo health files

Murah, dan langsung kelihatan apakah repo dirawat atau ditinggalkan.

| File | Isi | Status |
| --- | --- | --- |
| `LICENSE` | MIT, sudah ada di repo. | Ada |
| `README.md` | §5.1 dan Lampiran A. | Ada |
| `CONTRIBUTING.md` | Cara contribute: issue, koreksi, propose ADR, ekspektasi reviewer. | Dibuat |
| `CODE_OF_CONDUCT.md` | Standar perilaku dan kanal pelaporan. | Dibuat |
| `SECURITY.md` | Cara lapor kerentanan. Repo ini docs-only dengan satu skrip gate; jangan pernah memasukkan path, kredensial, atau endpoint engine privat ke dalam laporan publik. | Dibuat |
| `CHANGELOG.md` | Riwayat perubahan yang berdampak pada pembaca. | Dibuat |
| `.github/workflows/verify-docs.yml` | Menjalankan `python scripts/check_docs_structure.py` pada setiap pull request. | Dibuat |
| `accessibility.md` | Halaman aksesibilitas bila ada konten web/HTML khusus. | Bila ada |
| `CITATION.cff` | Metadata sitasi. | Bila dibutuhkan |

Semua file di atas punya halaman resmi GitHub Docs ("Setting up your project for healthy contributions"). Pakai template bawaan, jangan menulis dari nol.

---

## 9. Konvensi nama, bahasa, dan heading

### 9.1 Nama file dan folder

| Jenis | Aturan | Contoh |
| --- | --- | --- |
| Folder docs | kebab-case | `docs/how-to/en/` |
| File docs | kebab-case, `.md` | `run-the-claim-gate.md` |
| ADR | `ADR-NNNN-judul-kebab.md` | `ADR-0001-satu-proses-melayani-semua.md` |
| Config | nama tool aslinya | `vale.ini`, `pyproject.toml` |
| Gambar dan video | kebab-case + ekstensi | `agent-working.png`, `demo-poster.jpg` |
| Skrip | kebab-case, `.py` | `verify_docs_claims.py` |

Jangan pakai: spasi di nama file, `Title_Case`, `v2`, `final`, `copy`, `baru`, `terbaru`.

### 9.2 Bahasa

Prosa dokumentasi default bahasa Indonesia. Edisi Inggris diterbitkan paralel dengan isi yang sama (D1). Identifier, kode, nama file, dan string yang dibaca mesin memakai Inggris.

| Elemen | Bahasa |
| --- | --- |
| Prosa tutorial, how-to, reference, explanation | Indonesia di `id`, Inggris di `en` |
| Isi ADR | Indonesia di `id`, Inggris di `en`, nomor ADR sama |
| `docs/index.md` | Indonesia, dengan tautan ke edisi Inggris untuk tiap entri |
| `docs/DOCS-STANDARD.md` | Indonesia saja (D2) |
| Kode, identifier, nama fungsi, variabel, class | Inggris |
| Nama file, nama folder, nama branch | Inggris, kebab-case |
| Commit subject | Inggris, netral, deskriptif |
| String ke user, termasuk pesan error gate | Inggris |
| Komentar di kode | Inggris |

Tidak ada kalimat campur bahasa di dalam satu string. Terjemahkan menurut makna, bukan kata per kata. Data literal — kunci lookup, nama kolom, field JSON, sentinel yang dibandingkan — tidak diterjemahkan. Mengubahnya berarti migrasi penulis dan semua pembaca dalam satu commit.

### 9.3 Heading

- Tepat satu H1 per file.
- H1 diawali topik file dalam bahasa dokumen, lalu tambahan opsional berupa tanda titik dua dan deskriptor. Contoh: `# Alur satu turn: dari pesan ke tool`.
- Level heading tidak boleh melompat, misalnya H2 langsung ke H4.
- Heading tanpa titik di akhir.
- Judul yang lemah dilarang: "Overview", "Ini apa", "Intro". Judul harus menyebut topiknya.
- Bahasa heading mengikuti bahasa edisi (§9.2).
- Aturan ini berlaku untuk file baru dan file yang disunting. Penyesuaian H1 lama dilakukan di commit terpisah.

### 9.4 Gaya kalimat

- Shorter is always better. "Use bigger ideas, fewer words."
- Write like you speak. Bacakan keras; kalau tersendat, tulis ulang.
- Pakai contractions dalam prosa Inggris: "it's", "you're", "we're".
- Kalimat aktif, bukan pasif.
- Satu ide per paragraf. Kalau paragraf butuh dua sub-ide, itu dua paragraf.
- Hindari "simply", "just", "obviously", "of course".

---

## 10. Riwayat dan versioning dokumen

| Aturan | Detail |
| --- | --- |
| Versi = commit | Dokumen tidak berversi lewat nama file. Sejarah ada di git. |
| Otoritas angka | Angka di prosa hanya boleh dipublikasikan kalau `scripts/verify_docs_claims.py` mengeceknya. Saat prosa dan gate berbeda, gate yang menang (D4). |
| Gate tidak diam | Gate gagal saat angka di dokumen tidak lagi cocok dengan source engine. Kegagalan dilaporkan, bukan di-skip. |
| Angka tanpa pengukuran | Fakta yang tidak bisa diukur tidak dipublikasikan sebagai klaim angka. Contoh: jumlah test yang lolos bukan milik docs repo, melainkan CI engine. |
| `CHANGELOG.md` | Hanya perubahan yang berdampak pada pembaca: perilaku, struktur docs, format, atau klaim yang berubah. Typo tidak masuk changelog. |
| Format changelog | Keep a Changelog: `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`, newest first. |
| ADR tidak masuk changelog | ADR adalah riwayat keputusan, bukan daftar perubahan. |
| Commit subject | Inggris, netral, deskriptif. Contoh: `document the docs claim gate failure modes`. Bukan `wip`, `fix stuff`, atau task ID saja. |
| Satu perubahan logis = satu commit | Perubahan edisi `en` dan `id` untuk fakta yang sama masuk commit yang sama. |
| Tanggal di dokumen | Tanggal menandai kejadian yang sudah diverifikasi. Jangan dipakai sebagai penanda kesegaran. |

---

## 11. Checklist review

Dipakai sebagai gerbang sebelum commit yang menyentuh `docs/`, `README.md`, atau `scripts/`.

**Struktur**

- [ ] File baru masuk folder yang benar menurut §6, dengan pasangan edisi `en` dan `id`.
- [ ] Tidak ada file duplikat yang hanya berbeda `v2`, `final`, atau `copy`.
- [ ] Folder kosong dihapus, bukan diisi placeholder.
- [ ] `docs/index.md` diperbarui kalau ada dokumen baru.

**Isi**

- [ ] Semua penanda tempat dan penanda pekerjaan belum selesai sudah diganti isi nyata.
- [ ] Setiap angka yang dipublikasikan dicek oleh `scripts/verify_docs_claims.py`.
- [ ] Angka identik di edisi `en` dan `id`.
- [ ] Angka yang sama di README, docs, dan changelog punya nilai identik.
- [ ] Link internal hidup, dicek dari file-nya.
- [ ] Judul file dan H1 konsisten.
- [ ] Tidak ada source, kredensial, atau endpoint engine privat di halaman publik.

**Bentuk**

- [ ] Panjang sesuai jenis (§3.2).
- [ ] Jenis dokumen tidak tercampur.
- [ ] Setiap paragraf satu ide.
- [ ] Heading tanpa titik di akhir dan level tidak melompat.
- [ ] Tepat satu H1 per file (§9.3).

**ADR**

- [ ] Satu keputusan per file. Kalau ada dua, sudah dipecah dengan nomor baru.
- [ ] Bagian Status, Tanggal, Keputusan oleh, Konteks, Opsi, Keputusan, Konsekuensi, dan Lihat juga lengkap.
- [ ] Tiap opsi punya plus dan minus.
- [ ] Nomor empat digit tidak bentrok dan tidak dipakai ulang.
- [ ] Status di kedua edisi sama.

**Repo**

- [ ] `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, dan `CHANGELOG.md` ada.
- [ ] `.github/workflows/verify-docs.yml` menjalankan gate.
- [ ] GitHub Pages aktif.
- [ ] Commit subject Inggris, netral, deskriptif.
- [ ] `python scripts/verify_docs_claims.py` dijalankan dan exit code 0.

---

## 12. Anti-pattern

| Jangan | Kenapa | Ganti dengan |
| --- | --- | --- |
| Bikin `setup-v2.md` karena yang lama kurang lengkap | Versi bukan nama file; dua file = dua sumber kebenaran | Edit file lama, commit |
| Satu `docs/` berisi semua jenis | Pembaca cari "cara pakai" dan ketemu teori | Pecah per §3 |
| Menulis alasan sebelum keputusan ada | Yang sulit dilacak bukan keputusannya, tapi motivasinya | Tulis ADR |
| Menyalin README jadi docs | Dua sumber, pasti berbeda | README ringkas, link ke docs |
| Menulis detail di README | README panjang tidak pernah dibaca penuh | Pindah ke `docs/` |
| Menaruh kode atau aset di `docs/` | `docs/` bukan tempat build artifact | `scripts/` dan `assets/` |
| Badge tanpa penjelasan | Menambah noise, tidak menambah kredibilitas | Badge yang menjelaskan apa |
| Menyisipkan penanda pekerjaan belum selesai di file publik | Standar yang diabaikan jadi sia-sia | Selesaikan, atau jangan commit |
| Mengubah istilah atau format tanpa memperbarui semua pembaca | Pembaca lama dan baru jadi salah baca | Ubah penulis dan pembaca di commit yang sama |
| Menambah section "Tentang kami" yang kosong info | Padding | Tulis yang bisa dipakai pembaca |
| Docs dengan bahasa campuran dalam satu string | String jadi tidak natural dan sulit dicari | Satu bahasa per string |
| Angka di `en` berbeda dengan angka di `id` | Dua edisi, satu fakta — beda berarti salah satu bohong | Perbaiki keduanya, jalankan gate |
| Angka di prosa tidak dicek gate | Angka itu klaim yang bisa basi tanpa pemberitahuan | Tambahkan ke `scripts/verify_docs_claims.py` |
| Menerbitkan path, kredensial, atau endpoint engine privat | Repo ini permukaan publik dari sistem privat | Ringkas menjadi arsitektur dan angka terukur |
| Menyamakan catatan audit dengan dokumen publik | Catatan audit adalah snapshot terhadap commit tertentu | Publikasikan hanya kesimpulan yang sudah diukur gerbang (D3) |

---

## 13. Referensi

Semua sumber di bawah sudah diverifikasi dengan membaca sumbernya langsung.

| Sumber | URL | Dipakai untuk |
| --- | --- | --- |
| Michael Nygard, "Documenting Architecture Decisions" (Cognitect, 15 Nov 2011) | https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions | P1, P3, §3.2, §4 |
| Diátaxis | https://diataxis.fr | P2, §3, §3.2 |
| GitHub Docs — "About the repository README file" | https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes | P4, §5.1 |
| GitHub Docs — "Managing your profile README" | https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme | §5.2 |
| GitHub Docs — "Setting up your project for healthy contributions" | https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions | §8 |
| GitHub Docs — "What is GitHub Pages?" | https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages | §7.1 |
| GitHub Docs — "Creating a GitHub Pages site" | https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site | §7.2 |
| GitHub Docs — "Configuring a publishing source for your GitHub Pages site" | https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site | §7.2 |
| Microsoft Writing Style Guide — "Top 10 tips for Microsoft style and voice" | https://learn.microsoft.com/en-us/style-guide/top-10-tips-style-voice | P5, §9.4 |
| Microsoft Writing Style Guide — "Welcome" | https://learn.microsoft.com/en-us/style-guide/welcome/ | P5 |
| Google developer documentation style guide | https://developers.google.com/style | P6, §9.4 |
| web.dev — "Web Vitals" | https://web.dev/articles/vitals | §7.4 |
| Vale — "Styles" | https://vale.sh/docs/topics/styles/ | §3.1 |
| Vale style Diátaxis (`jdkato/diataxis`) | https://github.com/jdkato/diataxis | §3.1 |
| Keep a Changelog | https://keepachangelog.com/en/1.1.0/ | §10 |
| Repo ini — `scripts/verify_docs_claims.py` | `scripts/verify_docs_claims.py` | D4, §10, §11 |
| Repo ini — `README.md` | `README.md` | §5.1, Lampiran A |

---

## Lampiran A–F — File siap tempel

Salin isi tiap lampiran ke file yang namanya sudah ditentukan.

### Lampiran A — `README.md` (root repo)

README repo ini adalah contoh yang berlaku. Salin strukturnya, jangan salin isinya: menyalin README ke dokumen lain menciptakan dua sumber kebenaran (§12).

Bagian wajib, urutannya tetap:

1. `# <Nama project>` — satu kalimat: apa ini, tanpa jargon.
2. Satu paragraf 2–4 kalimat: untuk siapa, masalah apa yang diselesaikan, kenapa project ini ada.
3. `## Status` — status project dan versinya.
4. `## Why it exists` — masalah nyata yang diselesaikan; angka yang dipakai harus diukur gate.
5. `## Quick start` — perintah yang bisa dijalankan pembaca repo ini.
6. `## Documentation` — tabel `Section | What it answers | Start here`, dengan tautan ke tiap edisi.
7. `## Architecture decisions` — daftar ADR.
8. `## Contributing` — cara membantu, ke mana melapor, siapa yang merawat.
9. `## License` — lisensi dan tautan ke LICENSE.

Aturan isi: bisa dibaca 30 detik, tautan hidup, angka sama dengan dokumen lain di repo, tidak ada badge yang tidak menjelaskan apa. README bukan tempat semua detail — detail tinggal di `docs/`.

### Lampiran B — `docs/index.md`

Isi lengkap ada di §6.1. Pola entri: satu kalimat per dokumen, tautan ke edisi `id` dan `en` dalam satu baris, lalu blok `Decisions` yang mencantumkan seluruh ADR. Indeks ini satu-satunya peta repo — tidak ada indeks `en` terpisah, karena peta yang sama berlaku untuk dua edisi.

### Lampiran C — `docs/decisions/en/ADR-0001-one-process-architecture.md`

Isi lengkap ada di §4.2. Pasangan Indonesianya adalah `docs/decisions/id/ADR-0001-satu-proses-melayani-semua.md` dengan nomor yang sama dan status yang sama.

### Lampiran D — `docs/how-to/en/run-the-claim-gate.md`

```markdown
# How to run the claim gate

Check that every measured number published in this repository still matches the private engine source.

## Prasyarat

- A local checkout of the private engine, or an explicit path to it.
- Python 3.12 on PATH.
- Read access to the engine source tree. No credentials are published in this repository.

## Langkah

1. From the repository root, run the gate with the default engine path:

       python scripts/verify_docs_claims.py

2. If the engine lives elsewhere, point the gate at it first. In PowerShell:

       $env:ENGRIX_REPO = "D:\path\to\engrix-agent"

3. Read every FAIL line. Each one names the claim whose published value no longer matches the measured value.

4. Update the page that cites the claim in both editions, then run the gate again.

## Hasil yang diharapkan

The command exits with code 0 and every check prints OK. A non-zero exit code means at least one published claim is stale.

## Troubleshooting

| Gejala | Penyebab | Solusi |
| --- | --- | --- |
| FATAL: engine source not found | The engine checkout is not at the default path | Set ENGRIX_REPO to the actual checkout path |
| A check reports a stale claim | The engine changed and the page still cites the old value | Edit the citing page in en and id, then rerun the gate |
| The gate passes but a number looks wrong | That number is not covered by the gate | Add a measurement to scripts/verify_docs_claims.py before publishing it |

## Lihat juga

- tool system reference in docs/reference/en/tool-system.md
- standards and gate authority in docs/DOCS-STANDARD.md
```

Padanan Indonesian: `docs/how-to/id/jalankan-pintu-klaim.md`, dengan Prasyarat, Langkah, Hasil yang diharapkan, Troubleshooting, dan Lihat juga.

### Lampiran E — `docs/reference/en/tool-system.md`

```markdown
# Tool system: 557 tools behind 27 drawers

The registered tool surface, how it is measured, and where each number comes from.

## Counts

| Name | Value | Source of truth |
| --- | --- | --- |
| Registered tools | 557 | `EXPECTED_REGISTRY_COUNT` in the engine's registry check |
| Categories | 27 | Live category map in the engine source |
| Always-on | 17 | Live always-on set in the engine source |
| Sub-domains | 55 under 9 parents | Live sub-domain map in the engine source |

## Category parents

| Parent | Tools | Purpose |
| --- | --- | --- |

## Gate interface

| Name | Type | Default | Notes |
| --- | --- | --- | --- |
| ENGRIX_REPO | environment variable | engine checkout path | Path to the private engine checkout |
| exit code 0 | process result | none | Every published claim matches measured source |
| exit code 2 | process result | none | Engine source was not found |
| non-zero exit | process result | none | At least one claim is stale |

## Lihat juga

- how to run the gate in docs/how-to/en/run-the-claim-gate.md
- known limitations in docs/reference/en/known-limitations.md
```

Padanan Indonesian: `docs/reference/id/sistem-tool.md`, dengan angka yang identik.

### Lampiran F — `.github/CONTRIBUTING.md`

```markdown
# Berkontribusi ke dokumentasi Engrix Agent

## Cara membantu

| Jenis bantuan | Di mana | Cara |
| --- | --- | --- |
| Melaporkan bug atau kalimat yang menyesatkan | Issues | Pakai template bug report, sebutkan halaman dan edisinya |
| Memperbaiki typo atau kalimat | Issues atau PR langsung | Edit file yang relevan di `en` dan `id` |
| Mengusulkan keputusan | PR dengan ADR baru di `docs/decisions/` | Ikuti §4 di `docs/DOCS-STANDARD.md` |
| Menambah topik baru | Issue dulu, diskusikan cakupannya | Cek §6 sebelum membuat file |
| Melaporkan kerentanan | `.github/SECURITY.md` | Jangan buka issue publik untuk detail privat |

## Commit

- Subject: Inggris, netral, deskriptif.
- Body: kenapa, bukan apa. Yang apa sudah terlihat di diff.
- Referensi issue: `Closes #12`.
- Perubahan edisi `en` dan `id` untuk fakta yang sama masuk commit yang sama.

## Docs

Semua perubahan dokumentasi mengikuti `docs/DOCS-STANDARD.md`. Jalankan checklist §11, `python scripts/check_docs_structure.py`, dan `python scripts/verify_docs_claims.py` sebelum PR.

## Batasan

Jangan memasukkan source engine, kredensial, path privat, atau endpoint privat ke dalam issue, PR, maupun halaman publik. Yang dipublikasikan adalah arsitektur, angka terukur, dan kesimpulan audit.
```

---

Standar ini mengikat repo `engrix-agent-docs`. Penyimpangan baru butuh ADR (§4) dan pembaruan §0.3 pada commit yang sama.
