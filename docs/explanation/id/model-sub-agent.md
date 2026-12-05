# Model sub-agent: divisi, bukti, dan laporan

Kenapa child run dinilai dari jejak mekanis, bukan dari prosa yang ia tulis sendiri? Halaman ini menjawabnya dari kontrak divisi, pagar yang membatasi tool, penanda bukti, dan batas admission-nya.

## Konteks

Pekerja paralel yang melapor sukses tanpa bukti lebih buruk daripada tidak ada pekerja sama sekali. Ia mengubah "belum dicek" menjadi "sudah dicek", dan itu kegagalan yang hendak dicegah agent berbasis verifikasi. Subsistem ini dibangun di sekitar batasan itu.

`subagent/` memegang seluruh lifecycle-nya lewat modul berikut:

| Modul | Memegang |
|---|---|
| `contracts.py` | 13 kontrak divisi. Masing-masing menyatakan core tool, backup tool, dan apakah read-only |
| `runner.py` | Admission spawn, cek slot per task dan RAM, eksekusi child, jalur stop |
| `evidence.py` | Penghitungan bukti mekanis, verdict, redaksi rahasia, filter injeksi |
| `evidence_store.py` | File bukti per run dengan plafon ukuran |
| `report_form.py` | Bentuk report tetap yang wajib dikembalikan child |
| `artifacts.py` | Di mana output child mendarat di disk, di luar sandbox sekali pakai |
| `resume_context.py` | Mengembalikan konteks child yang sudah selesai untuk run lanjutan |
| `watchdog.py` | Penegakan deadline |
| `worktree.py` | Isolasi git worktree untuk coding child paralel. Modulnya sudah dibangun dan belum ter-wire ke jalur spawn |

## Opsi yang dipertimbangkan

Dua cara menentukan vonis child itu mungkin:

- Mempercayai prosa child sendiri dan membiarkan parent membacanya. Ini ditolak karena child yang yakin dan child yang terverifikasi menulis paragraf yang sama.
- Menghitung apa yang benar-benar dilakukan run dan memberi label pada laporan dari penghitung itu. Ini desain saat ini. Panggilan tool, panggilan verifikasi, edit, dan iterasi berasal dari rekaman mekanis, bukan dari child.

## Tradeoff

Menghitung itu jujur tapi kasar. Child yang memverifikasi hal yang salah tetap mendapat hitungan verifikasi, jadi labelnya berarti "memeriksa sesuatu", bukan "memeriksa dengan benar". Parent membaca handback terstruktur plus statistik bukti, sehingga bisa membandingkan banyak child tanpa membaca ulang esai mereka.

### Divisi: pool-nya adalah kontraknya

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

Pool anak adalah reverse lookup kategori dari pool divisi, bukan cermin tool parent (`runner.py:2245-2251`). `SECURITY_MAIN_ONLY` tidak pernah diberikan ke anak (`contracts.py:296-301`).

Pagar read-only punya batas yang perlu disebut. Mekanisme host bekerja pada granularitas kategori, sehingga child divisi read-only masih bisa melihat tool tulis yang kebetulan satu kategori dengan pool-nya. Presisi per-tool hanya ada untuk divisi `read_only` (`runner.py:362-367`), lewat hook yang dipasang di `agent/tool_exec.py:737-747`. `tools/division_fence.py:13-15` menyatakan "Fail-open by design": bila import gagal, API berubah, atau divisi kosong, hook mengembalikan `None` dan tool jalan. Pagar utamanya tetap kontrak `DIVISIONS.read_only` di runner dan prompt; hook ini lapis kedua, bukan satu titik kegagalan.

### Bukti, bukan laporan sendiri

Setiap run child diukur. `evidence.py` mengagregasi berapa panggilan tool, berapa di antaranya panggilan bertipe verifikasi, berapa yang sukses, berapa edit yang mendarat, dan berapa iterasi. `evidence_verdict()` mengubah penghitung itu menjadi label.

Child yang mengklaim sukses sementara penghitung buktinya nol dilaporkan sebagai belum terverifikasi, seberapa pun yakin prosanya. Tiga penanda membawa hasil itu ke konteks parent (`evidence.py:430-435`):

| Penanda | Diberikan saat |
|---|---|
| `MARKER_NO_EVIDENCE` | Status `completed` dengan verdict `no_evidence` |
| `[UNVERIFIED-FAILED-VERIFY] ` | `completed` dengan verdict `unverified_failed_verify` |
| `[UNVERIFIED-READ-ONLY] ` | `completed` dengan verdict `unverified_readonly` |

Ringkasan juga difilter sebelum sampai ke parent. `redact_secrets()` membuang string berbentuk kredensial, dan `_is_injection_line()` membuang baris yang tampak seperti instruksi yang disuntikkan halaman yang dibaca child. Child yang disuruh situs web untuk melaporkan sukses adalah child yang gagal, dan pipeline melaporkannya begitu.

Keputusan yang mengikatnya ada di [ADR-0009](../../decisions/id/ADR-0009-kontrak-divisi-sub-agent.md): satu kontrak per divisi, dan child dinilai dari jejak mekanis.

### Kontrak laporan

Parent menerima tujuh baris berlabel, bukan prosa bebas. Prompt child menetapkan tujuh field itu secara berurutan (`personality/prompts/subagent_registry/base/prompt_blocks.py:400`).

| Field | Isi |
|---|---|
| `status` | `completed`, `partial`, `failed`, atau `needs_decision` |
| `claim` | beberapa baris pendek (`:403`) |
| `evidence` | Perintah dengan exit code, file yang diubah dengan path, angka yang diukur |
| `problems` | Error, yang masih rusak, yang tidak yakin, dan informasi yang tidak diberikan brief |
| `assumptions` | Keputusan yang diambil sendiri karena brief tidak menyebut |
| `unchecked` | Apa yang tidak diverifikasi dan alasannya |
| `confidence` | `certain`, `probable`, `unverified`, atau `cannot_determine` |

Jawabannya Technical English di bawah 8.000 karakter (`:419`). Field kosong ditulis "none", bukan dihapus. Host membatasi ringkasan 32.768 karakter dengan tail reserve 400 karakter (`runner.py:145,924-925`); file bukti per run dibatasi 1.000.000 karakter (`evidence_store.py:49`).

### Kontrol admisi

Plafon dan deadline ini menentukan apakah sebuah task diterima dan kapan ia dihentikan:

- Plafon konkurensi global `SUBAGENT_MAX_CONCURRENT` default 50, berlaku lintas room (`runner.py:112`). Ini keputusan owner 2026-11-02.
- Pagar RAM dievaluasi per task di dalam loop (`runner.py:1660-1676`, `:1756` `cap_exceeded`). Snapshot sekali di luar loop meloloskan batch pertama dan membiarkan batch lima puluh task menjatuhkan mesin.
- Plafon waktu 7.200 detik: `TOTAL_TIME_CAP_S`, `WRAP_UP_WARNING_S`, `BARRIER_CLAMP_MAX_S`, dan `IDLE_TIMEOUT_S` (`contracts.py:71-78`), dengan watchdog default 7.200 detik (`watchdog.py:44`). Komentar engine mencatat nilai ini tadinya 50 menit sebelum keputusan owner 2026-12-02, karena memotong kerja.
- Task di luar batas ditolak dengan alasan, tidak pernah diam-diam diantrekan. Child yang melewati deadline dihentikan, dan artefak parsialnya tetap bisa diperiksa.
- `resume_context.py` melanjutkan child yang sudah selesai di sesi yang sama, dengan baris run lama tetap tersimpan sebagai jejak audit.

Struktur tujuh field membuat parent bisa membandingkan banyak child tanpa membaca ulang esai mereka, dan memisahkan child yang memverifikasi klaimnya dari child yang menulis dengan yakin. Biayanya: child wajib mengisi "none" untuk field kosong dan menjawab dalam Technical English, meskipun brief-nya bahasa Indonesia.

## Sejarah

Penanda bukti dulu dua: `MARKER_NO_EVIDENCE` dan satu penanda verifikasi. Sekarang ada tiga, supaya run read-only yang tidak memverifikasi apa pun tidak dibingkai sebagai run yang gagal verifikasi setelah melakukan aksi tulis. Pagar per-tool juga ditambahkan belakangan sebagai lapis kedua di `agent/tool_exec.py`, karena mekanisme host pada granularitas kategori tidak cukup untuk divisi read-only.

Nilai waktu ikut berubah. Plafon 50 menit memotong kerja child yang sedang menyusun argumen tool besar; keputusan owner 2026-12-02 menaikkannya ke 7.200 detik dan menghapus nudge wrap-up dini.

## Bacaan terkait

- [Bentuk sistem](bentuk-sistem.md) — satu proses yang menjalankan child ini
- [Alur satu turn](alur-satu-turn.md) — bagaimana turn parent memanggil child
- [Memory berlapis](memory-berlapis.md) — bagaimana ringkasan child masuk ke memori
- [Sistem tool](../../reference/)id/sistem-tool.md) — kategori yang dipakai pool divisi
- [Registry tool yang eksplisit](../../decisions/)id/ADR-0003-registry-tool-yang-eksplisit.md) — aturan routing yang sama untuk anak
