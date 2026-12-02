# Ikhtisar Sistem

## Ini apa

Agent engineering local-first. Satu proses backend FastAPI melayani satu frontend React, dan shell Electron opsional memakai ulang frontend yang sama sebagai copilot desktop always-on-top. Jalan di Windows, di mesin owner, dan dipakai harian.

Pertanyaan desain yang membentuknya: apa yang terjadi kalau sistem seperti ini jalan delapan jam nonstop? Skrip demo sekali jalan itu gampang. Sistem yang masih mengambil keputusan benar di jam kedelapan, dengan konteks terkompresi, puluhan laci tool terbuka, dan tiga side quest dari awal sesi, itu masalah arsitektur.

Setiap angka keras di halaman-halaman ini diukur dari source tree langsung oleh `scripts/verify_docs_claims.py`, yang gagal kalau dokumen melenceng dari kode.

## Kenapa foldernya dipisah

Engine-nya paket Python (`engrix/`) dengan layering satu arah yang ketat. Tiap folder menjawab satu pertanyaan, dan layer atas boleh bergantung ke layer bawah, tidak pernah sebaliknya:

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

Pemisahannya kontrak perawatan, bukan preferensi gaya:

- **`agent/` boleh memanggil `memory/`, tidak pernah `storage/` langsung.** Detail storage tidak boleh bocor ke logika orkestrasi.
- **`memory/` memiliki domain, `storage/` memiliki mekanik.** Mengganti engine storage berarti menyentuh satu layer, bukan dua puluh call site.
- **`transport/` memiliki HTTP dan socket; `app/` memiliki arti sebuah turn.** Handler route mem-parse request lalu mendelegasikan. Ia tidak pernah berisi logika agent.
- **`bootstrap/` satu-satunya tempat yang tahu bagaimana bagian-bagian tersambung.** Modul lain bisa diimpor dan dites terisolasi.

## Satu proses, banyak permukaan

Backend melayani frontend hasil build-nya sendiri, jadi satu deployment itu satu proses, satu port, satu versi:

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

Browser dapat workspace penuh. Electron copilot memuat build identik dengan flag query (`?ui=desktop`), jadi semua mode UI berbagi satu codebase dan satu dist.

## Pemisahan transport, dan kenapa itu terjadi

`main.py` dulu memuat semua route. Sekarang isinya hanya perakitan app: membuat instance FastAPI, mount direktori statis, dan menyertakan satu router per domain. Route-nya tinggal di `transport/routes/`, satu modul per domain untuk sesi, filesystem, publikasi, realtime, subagent, recording, dan sisanya.

Ini penting karena memisahkan sistem dari niat. Pemisahan itu sudah dikirim. `main.py` menyisakan satu route miliknya sendiri, catch-all yang melayani frontend, dan sisanya masuk lewat `app.include_router()`. Hari ini itu 53 route handler di 13 modul domain, dengan `main.py` setebal 515 baris.

## Stack

| Layer | Pilihan |
|---|---|
| Backend | Python 3.12, FastAPI, streaming chat WebSocket |
| Frontend | React + TypeScript + Vite |
| Desktop | Electron (frameless, jendela copilot always-on-top) |
| Storage | SQLite (WAL) + Qdrant (embedded lokal atau mode server) |
| Packaging | Portable pack: source + venv + build frontend, satu launcher `engrix.exe` |

## Alternatif yang dipertimbangkan

**Microservices.** Ditolak. Agent butuh state in-process bersama (registry, state laci, memory) dan deployment satu mesin. Memecahnya hanya membeli masalah sistem terdistribusi yang tidak ada siapa-siapa di sini.

**PostgreSQL dulu.** Ditolak untuk sekarang. Satu writer dengan SQLite embedded mode WAL sudah menutup bebannya, dan layer storage mengisolasi keputusan penggantian. Lihat [dual storage](../decisions/005-dual-storage.md).

**Memory vector-only.** Ditolak. Recall semantik tidak bisa mereproduksi fakta persis. Ekstraksi mekanis dan pencarian vektor memecahkan mode lupa yang berbeda, jadi keduanya tetap ada.

Lanjut: [Sistem Tool](tool-system.md).
