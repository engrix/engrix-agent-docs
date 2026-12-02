# Sub-agent

Halaman ini membahas modul sub-agent, kontrak divisi, model evidence, batas spawn, dan report yang diterima parent.

Pekerja paralel yang melapor sukses tanpa bukti lebih buruk daripada tidak ada pekerja sama sekali. Ia mengubah "belum dicek" menjadi "sudah dicek", dan itu kegagalan yang hendak dicegah agent berbasis verifikasi. Subsistem ini dibangun di sekitar batasan itu.

## Apa yang sudah ada

`subagent/` memegang seluruh lifecycle-nya lewat modul berikut:

| Modul | Memegang |
|---|---|
| `contracts.py` | 13 kontrak divisi. Masing-masing menyatakan core tool, backup tool, dan apakah read-only |
| `runner.py` | Admission spawn, cek slot per task dan RAM, eksekusi child, jalur stop |
| `evidence.py` | Penghitungan bukti mekanis, verdict, redaksi rahasia, filter injeksi |
| `report_form.py` | Bentuk report tetap yang wajib dikembalikan child |
| `artifacts.py` | Di mana output child mendarat di disk, di luar sandbox sekali pakai |
| `resume_context.py` | Mengembalikan konteks child yang sudah selesai untuk run lanjutan |
| `watchdog.py` | Penegakan deadline |
| `worktree.py` | Isolasi git worktree untuk coding child paralel (keputusan D30). Modulnya sudah dibangun dan belum ter-wire ke jalur spawn |

## Divisi: pool-nya adalah kontraknya

Child tidak mewarisi tool parent. Ia menerima sebuah divisi, salah satu dari tiga belas kunci, dan divisi itu menyatakan kategori mana yang boleh dijangkau child:

| Divisi | Bentuk |
|---|---|
| `coding` | filesystem, git, dan test runner, plus LSP dan terminal sebagai backup |
| `analysis` | read-only: LSP, code search, debugger, read |
| `qc` | read-only: test, diagnostik, diff, read |
| `research` | web search, ekstraksi, crawl, knowledge base, sesi lalu |
| `browser` | navigasi, teks, klik dan isi, screenshot, devtools |
| `documents` | PDF, DOCX, dan XLSX baca, buat, sunting |
| `data` | SQL, ekspor CSV/XLSX/PDF, kernel Python |
| `ops` | shell VPS, systemd, status server, proses background |
| `devices` | kontrol ADB, input dan capture desktop |
| `github` | baca, cari, tree, history repo, PR, issue, branch, gist |
| `email` | Gmail dan IMAP baca, kirim, draft, label |
| `telegram` | posting bot plus akses akun pribadi |
| `design` | render HTML dan SVG, operasi gambar, chart, mockup |

Divisi read-only dipagari per tool, bukan hanya per kategori. Child read-only tidak bisa menulis meskipun kategorinya juga memuat tool tulis. Pagarnya ditegakkan di host alih-alih diminta lewat prompt, karena aturan di level prompt bisa diabaikan child.

## Bukti, bukan laporan sendiri

Setiap run child diukur. `evidence.py` mengagregasi apa yang dilakukan run itu: berapa panggilan tool, berapa di antaranya panggilan bertipe verifikasi, berapa yang sukses, berapa edit yang mendarat, berapa iterasi. `evidence_verdict()` mengubah penghitung itu menjadi label.

Child yang mengklaim sukses sementara penghitung buktinya nol dilaporkan sebagai belum terverifikasi, seberapa pun yakin prosanya. Dua prefiks membawa hasil itu ke konteks parent: run yang punya panggilan tool tapi tanpa bukti verifikasi, dan run read-only yang tidak memverifikasi apa pun.

Ringkasan juga difilter sebelum sampai ke parent. `redact_secrets()` membuang string berbentuk kredensial, dan `_is_injection_line()` membuang baris yang tampak seperti instruksi yang disuntikkan halaman yang dibaca child. Child yang disuruh situs web untuk melaporkan sukses adalah child yang gagal, dan pipeline melaporkannya begitu.

## Lifecycle dan batasnya

Spawn dikendalikan admission:

- Plafon konkurensi global (`SUBAGENT_MAX_CONCURRENT`, default 50) berlaku lintas semua room.
- Pagar RAM dievaluasi per task di dalam loop. Mengevaluasinya sekali per panggilan akan meloloskan batch pertama dan membiarkan batch lima puluh task menjatuhkan mesin.
- Task di luar salah satu batas ditolak dengan alasan, tidak pernah diam-diam diantrekan.
- Watchdog menegakkan deadline. Child yang melewati batas dihentikan, dan artefak parsialnya tetap bisa diperiksa.
- `resume_context.py` melanjutkan child yang sudah selesai di sesi yang sama, dengan baris run lama tetap tersimpan sebagai jejak audit alih-alih ditimpa.

## Apa yang diterima parent

Parent menerima bentuk report tetap alih-alih prosa bebas. `report_form.py` mendefinisikan field-nya, dan parent membaca handback terstruktur plus statistik bukti mekanis. Struktur itu membuat parent bisa membandingkan dua puluh child tanpa membaca ulang dua puluh esai, dan memisahkan child yang memverifikasi klaimnya dari child yang menulis dengan yakin.

Lanjut: [Antarmuka](interfaces.md).
