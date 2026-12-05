# Bentuk sistem: satu proses, satu store, satu build

Kenapa engine ini berbentuk satu proses yang melayani satu frontend, satu store SQLite, dan satu build yang dipakai empat permukaan? Halaman ini menjawabnya dari tata letak paket, aturan layering, dan batas yang masih melekat pada bentuk itu.

## Konteks

Engine-nya adalah agent engineering local-first. Satu proses backend FastAPI melayani satu frontend React, dan shell Electron opsional memakai ulang frontend yang sama sebagai copilot desktop always-on-top. Ia berjalan di Windows, di mesin owner, dan dipakai harian.

Setiap angka terukur di sini berasal dari source tree langsung. `scripts/verify_docs_claims.py` mengukurnya ulang dan gagal saat sebuah dokumen melenceng dari kode.

### Tata letak paket

Engine-nya paket Python (`engrix/`) dengan layering satu arah. Layer atas boleh mengimpor layer bawah, dan layer bawah tidak pernah mengimpor ke atas:

```
engrix/
├── config.py        konfigurasi & path (tidak bergantung apa pun)
├── paths.py         tata letak filesystem, satu accessor per lokasi data
├── storage/         INFRASTRUKTUR: koneksi SQLite, skema, migrasi
├── memory/          DOMAIN: apa yang agent "tahu" (history, fakta, task)
├── knowledge.py     retrieval semantik (vector store)
├── formatting/      rendering output
├── curation/        pipeline kurasi pengetahuan
├── routing/         state laci kategori & petunjuk routing
├── personality/     persona & perakitan prompt
├── tools/           permukaan kapabilitas yang bisa dieksekusi
├── ml/              online learning & ranking
├── agent/           loop orkestrasi (planning, eksekusi, verifikasi)
├── subagent/        child run: kontrak, evidence, report, lifecycle
├── publication/     penyimpanan artefak di balik panel
├── evaluation/      capture engine — apa yang benar-benar dilihat & dilakukan agent
├── transport/       route HTTP dan hub WebSocket
├── app/             orkestrasi percakapan, approval, model request
├── bootstrap/       wiring: menyambungkan semuanya saat startup
└── main.py          entry point FastAPI (hanya perakitan app)
```

Empat aturan mendefinisikan layering-nya:

- Tidak ada modul di `agent/` maupun `app/` yang mengimpor `engrix.storage.sqlite` langsung. Modul lama masih mengimpor fasad kompatibilitas `engrix.storage.db` — `agent/loop.py:14`, `agent/models.py:14`, `agent/tokens.py:14`, `agent/streaming.py:16`, `agent/tool_exec.py:15`, `agent/guardrails.py:14`, `agent/_loop_helpers.py:20`, dan `agent/preflight.py:178,258`. Docstring fasad di `storage/db.py:1-3` menyatakan kode baru wajib mengimpor `engrix.memory.*` dan fasad dihapus di wave pembersihan.
- `memory/` memegang domain dan `storage/` memegang mekaniknya. Mengganti engine storage berarti menyentuh satu layer, bukan dua puluh call site.
- `transport/` memegang HTTP dan socket, dan `app/` memegang arti sebuah turn. Handler route mem-parse request lalu mendelegasikan, dan tidak pernah berisi logika agent.
- `bootstrap/` satu-satunya tempat yang tahu bagaimana bagian-bagian tersambung. Modul lain bisa diimpor dan dites terisolasi.

### Satu proses, banyak permukaan

Backend melayani frontend hasil build-nya sendiri, jadi satu deployment adalah satu proses, satu port, satu versi:

```mermaid
flowchart LR
    subgraph clients["Klien"]
        B["Browser — workspace penuh"]
        D["Electron copilot — always-on-top"]
    end
    subgraph engine["Satu proses (port 8420)"]
        M["FastAPI main.py"]
        TR["transport/ route + ws_hub"]
        APP["app/ percakapan"]
        A["agent/ loop orkestrasi"]
        T["tools/ 27 laci"]
        SA["subagent/ child run"]
        MEM["memory/ + storage/ + knowledge/"]
    end
    subgraph externals["Jangkauan"]
        GH["GitHub"]
        BR["Browser"]
        VP["VPS lewat SSH"]
        DV["Android + desktop"]
        EM["Email + Telegram"]
    end
    B --> M
    D --> M
    M --> TR
    TR --> APP
    APP --> A
    A --> T
    A --> SA
    A --> MEM
    T --> externals
```

Browser mendapat workspace penuh. Electron copilot memuat build yang identik dengan flag query (`?ui=desktop`), sehingga setiap mode UI berbagi satu codebase dan satu dist. Port 8420 adalah default `WEB_PORT` di `config.py:479,486`, dengan host `127.0.0.1`.

### Pemisahan transport

`main.py` menyisakan satu route miliknya sendiri, yaitu catch-all yang melayani frontend. Handler route-nya tinggal di `transport/routes/`, satu modul per domain. Jumlahnya hari ini 53 route handler di 13 modul domain, dengan `main.py` setebal 515 baris.

### Stack

| Layer | Pilihan |
|---|---|
| Backend | Python 3.12, FastAPI, streaming chat WebSocket |
| Frontend | React + TypeScript + Vite |
| Desktop | Electron (frameless, jendela copilot always-on-top) |
| Storage | SQLite (WAL) + Qdrant (embedded lokal atau mode server) |
| Packaging | Portable pack: source + venv + build frontend, satu launcher `engrix.exe` |

## Opsi yang dipertimbangkan

Opsi yang sudah diputuskan tidak dicatat ulang di sini. Tiap keputusan punya satu ADR:

- Satu proses untuk UI dan API, bukan microservice: [ADR-0001](../../decisions/id/ADR-0001-satu-proses-melayani-semua.md).
- Dua engine storage, SQLite untuk fakta dan Qdrant untuk recall: [ADR-0005](../../decisions/id/ADR-0005-dua-engine-storage.md).
- Layering satu arah, bukan import bebas: [ADR-0007](../../decisions/id/ADR-0007-layering-satu-arah.md).
- Satu build untuk empat permukaan: [ADR-0008](../../decisions/id/ADR-0008-empat-permukaan-dari-satu-build.md).

## Tradeoff

Bentuk ini memberi satu versi dan satu titik operasi. Ia juga membawa batas yang tidak bisa dihapus dengan menyusun ulang folder:

- Model tidak pernah diganti otomatis. `agent/models.py:316-320` mencatat fallback lintas-provider dicabut seluruhnya: model A tetap model A, dan penanganan content-filter terjadi di level konteks.
- API key kosong itu fatal, bukan retry. `agent/loop.py:589-610` mengembalikan `StopReason.API_KEY_MISSING` dengan kelas FATAL, karena retry tanpa kunci selalu gagal.
- Stream yang gagal tidak punya fallback model. Setelah retry habis, `agent/loop.py:6747-6750` mengirim error ke user.
- Eksekusi tool dalam satu batch dibatasi 32 (`_BATCH_EXEC_CAP` di `agent/loop.py:187`). Overflow ditolak dengan pesan actionable, bukan dieksekusi buta.
- Server tidak punya lapisan auth. `config.py:504-509` menolak start kecuali `WEB_HOST` loopback, karena endpoint approval dan WebSocket menjalankan aksi yang tidak bisa dibatalkan.

## Sejarah

`main.py` dulu memuat semua route. Sekarang isinya hanya perakitan app: membuat instance FastAPI, mount direktori statis, dan menyertakan satu router per domain. Pemisahan ini yang membuat jumlah handler naik menjadi 53 di 13 modul sementara file entry point menyusut ke 515 baris.

Lapisan storage juga berubah. `storage/db.py` dulu monolith; sekarang fasad kompatibilitas di atas `storage/sqlite.py` dan `memory/*`. Konsumen lama tetap jalan, kode baru diwajibkan mengimpor `engrix.memory.*`, dan fasadnya menunggu wave pembersihan.

## Bacaan terkait

- [Alur satu turn](alur-satu-turn.md) — apa yang dikerjakan satu iterasi di dalam proses ini
- [Memory berlapis](memory-berlapis.md) — satu store SQLite dan apa yang disimpan di dalamnya
- [Model sub-agent](model-sub-agent.md) — bagaimana child run dibatasi di dalam satu proses
- [Sistem tool](../../reference/)id/sistem-tool.md) — 27 laci dan aturan routing eksplisit
- [Registry tool yang eksplisit](../../decisions/)id/ADR-0003-registry-tool-yang-eksplisit.md) — keputusan di balik routing laci
