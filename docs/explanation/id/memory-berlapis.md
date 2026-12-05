# Memory berlapis: fakta, klaim, dan pemadatan

Kenapa database menyimpan semua output tool penuh, sementara model membaca versi yang dipadatkan? Halaman ini menjawabnya dari store domain, lapisan storage di bawahnya, dan batas yang berlaku saat history dibaca.

## Konteks

Chat history naif gagal dengan dua cara. Ia tumbuh sampai model kehilangan awal task, atau ia terpotong dan agent lupa apa yang sedang dikerjakannya. Keduanya tidak bisa diterima untuk sesi panjang.

Proyek ini dimulai dengan pertanyaan soal konteks: bagaimana agent menjaganya di dalam satu task panjang dan lintas task. Memory adalah layer domain (`memory/`) dengan store terpisah, dan tiap store menangani satu jenis lupa. Ada juga store ketiga yang bukan storage: `backend/src/engrix/state.py:10` memegang request state in-memory plus loop eviction-nya, terpisah dari SQLite.

| Store | Peran |
|---|---|
| **Claims (Layer 4)** | Sumber kebenaran tunggal memori jangka panjang per room. `claim_text` ditulis model, `quote` wajib substring verbatim dari sumber sebagai jangkar, dan rantai `supersedes` eksplisit. (`storage/sqlite.py:462-489`). |
| **Facts (Layer 1)** | Tabel harvest regex yang lebih tua, `session_facts`. Masih bisa dibaca untuk room lama, tapi berhenti ditulis sejak PR-2 ketika claims store hadir (`memory/fact.py:1`). |
| **History** | Message history dengan sanitasi blok tool dan compaction saat baca. Output tool panjang yang dipadatkan, bukan maknanya. |
| **Task position** | Blok `TASK_CONTEXT` yang diinjeksi di setiap turn model: task mana yang aktif, di langkah mana, apa yang sudah diputuskan. |
| **Task summaries** | Grade dan ringkasan per task, dengan `segments_json` sebagai tampilan yang dipertahankan (`storage/sqlite.py:312`). |
| **Verification state** | Apa yang benar-benar diverifikasi di task ini, dan apakah buktinya masih segar, sehingga sebuah klaim tidak bisa diam-diam hidup lebih lama dari pengecekannya. |
| **Episode index** | Digest lintas sesi yang diformat untuk prompt. Pengalaman lalu tersedia saat diminta, tidak pernah dibuang ke prompt secara default. |
| **Cross-room topics** | Hanya penunjuk. Indeks mencatat apa yang dibahas percakapan lain; isinya diambil saat diminta dari vector store. |

Store-store itu mengisi satu turn loop seperti ini:

```mermaid
flowchart TD
    TURN["model turn starts"]
    TASK["task_position<br/>TASK_CONTEXT block — always injected"]
    HIST["history<br/>compacted messages, tool noise stripped"]
    EP["episode index<br/>past sessions, on demand"]
    TURN --> TASK
    TURN --> HIST
    HIST -->|too deep?| COMP["compaction — compress outputs, keep the skeleton"]
    COMP --> HIST
    EP -.->|"only when relevant"| TURN
    TASK --> PROMPT["assembled prompt"]
    HIST --> PROMPT
    PROMPT --> OUT["model answers"]
    OUT -->|claims with quote| CLAIM["claims store (model-written, quoted)"]
    OUT -->|task closes| SUM["task summary + grade"]
    OUT -->|tool ran| VER["verification state"]
    VER -.->|"stale?"| TASK
    SUM -.->|"next session"| EP
```

Chat makin dalam dan makin banyak yang dipadatkan, sementara kerangka task-nya tetap di prompt.

### Compaction terjadi saat baca

Database menyimpan output tool penuh. `memory/history.py:88-92` menerapkan batas saat membaca history untuk model, dan record tersimpan tidak pernah ditulis ulang ke bentuk terpadat. UI masih bisa menampilkan output penuh yang diterima agent sementara model melihat ringkasan bergaya pointer.

Jendelanya dibatasi dengan sengaja:

| Batas | Nilai | Sumber |
|---|---|---|
| Turn bertool yang tetap utuh | 5 | `memory/history.py:93` |
| Ringkasan turn lama | 220 karakter | `memory/history.py:95` |
| Plafon keras blok tool | 40 | `memory/history.py:80` |
| Anggaran token history | 50% jendela, default 80.000 | `memory/history.py:129-136` |
| Task tertua | dibuang lebih dulu | `memory/history.py:108` |
| `max_messages` | default 20 | `config.py:431` |

Blok task-context di-inject ulang tiap iterasi (`memory/compact_summary.py:129`), jadi keputusan lama tidak ikut hilang saat baris history dibuang.

### Apa yang dilihat agent setiap turn

Konteks yang diinjeksi bisa diperiksa. Setiap turn model menerima blok task-context terstruktur berisi task aktif, langkah saat ini, dan keputusan sejauh ini, plus message history yang sudah dipadatkan. Saat diminta, ia juga menerima digest sesi lalu dan penunjuk apa yang dibahas room lain. Karena perakitannya eksplisit, apa pun di dalamnya bisa diaudit. Men-debug apa yang dilihat model bisa dilakukan dengan membaca database — klaim dan tampilan yang dipertahankan memang disimpan di sana, bukan hanya versi terpadatnya.

### State verifikasi dan ranking

`memory/verification.py` mengklasifikasi panggilan tool berdasarkan apakah ia memverifikasi sesuatu, mencatat kejadiannya, dan melaporkan apakah verifikasi sebuah task masih segar. Plan yang ditutup tanpa verifikasi dilabeli begitu alih-alih disajikan sebagai sudah teruji.

Retrieval mengembalikan kandidat; ia tidak memutuskan apa yang dilihat model. Layer rerank mengurutkan ulang chunk dengan memanggil `https://api.jina.ai/v1/rerank` (`knowledge.py:464,486,491`). Hit lemah dilabeli lemah alih-alih disajikan sebagai jawaban solid. Layer online learning kecil (`ml/`) menyimpan baseline preferensi per sesi dan pemilihan route; ukurannya sengaja kecil.

## Opsi yang dipertimbangkan

Dua keputusan yang membentuk store ini sudah di-ADR dan tidak diulang di sini:

- Dua engine storage, bukan satu: [ADR-0005](../../decisions/id/ADR-0005-dua-engine-storage.md).
- Pemadatan yang mempertahankan inti, bukan membuang baris: [ADR-0006](../../decisions/id/ADR-0006-pemadatan-yang-mempertahankan-inti.md).

## Tradeoff

### Skema dan migrasi

Layer infrastruktur (`storage/`) memegang satu koneksi SQLite dalam mode WAL dengan foreign key dan busy timeout. `_SCHEMA` (`storage/sqlite.py:118-516`) mendefinisikan 18 tabel pengguna; database live memiliki 23. Tidak ada pencacah versi skema: `PRAGMA user_version` tidak dipakai dan nilainya 0. Yang ada adalah migrasi `ALTER TABLE` idempoten berbasis `PRAGMA table_info` di `_migrate_schema()` (`storage/sqlite.py:592+`). `SUMMARY_SCHEMA_VERSION = 2` (`memory/compact_summary.py:61`) memversi payload ringkasan, bukan skema database.

### Konkurensi

WAL tidak membantu thread di dalam engine. `storage/sqlite.py:898-900` menyatakan lock men-serialisasi semua lalu lintas `_cursor()` dalam proses — termasuk baca — dan checkpoint WAL memakai lock yang sama (`:929-930`). WAL hanya membantu proses atau koneksi lain.

"One engine process per database" adalah konvensi deployment, bukan aturan kode. Engine membolehkan dua instance bila store semantik berjalan dalam mode server lewat `QDRANT_URL` (`config.py:342-346`); tiap instance tetap memakai file SQLite sendiri.

### Data di disk

Database live ada di `data/db/conversation_history.sqlite3` di dalam checkout engine. File `conversation_history.sqlite3` di root engine berukuran 62 MB dan merupakan salinan lama yang dikuarantin, menunggu restart dan approval owner (`docs/PETA-DATA.md:120-127`). Salinan root ini lebih kecil dari database live — jangan memakainya sebagai sumber kebenaran.

## Sejarah

Urutan lapisan berubah dua kali. Awalnya ekstraksi fakta mekanis satu-satunya memori jangka panjang. Claims store ditambahkan sebagai Layer 4 pada 2026-12-01 dalam revisi memory-continuity PR-2: kini model yang menulis klaim, dengan kutipan verbatim sebagai jangkar anti-halusinasi. Tabel lama tetap terbaca untuk room yang sudah ada.

Pemadatan juga berubah. Versi awal membuang baris; versi sekarang mempertahankan ringkasan satu baris per turn lama. rollback-nya langsung: kembalikan kode pembaca history, data di database tidak tersentuh.

## Bacaan terkait

- [Alur satu turn](alur-satu-turn.md) — di mana blok task-context diinjeksi
- [Batas epistemik](batas-epistemik.md) — apa yang tidak bisa dipercaya dari sumber yang diambil
- [Model sub-agent](model-sub-agent.md) — ringkasan child yang ikut masuk ke memory
- [Sistem tool](../../reference/)id/sistem-tool.md) — tool yang outputnya dipadatkan saat baca
- [Registry tool yang eksplisit](../../decisions/)id/ADR-0003-registry-tool-yang-eksplisit.md) — kenapa kategori dibuka satu per satu
