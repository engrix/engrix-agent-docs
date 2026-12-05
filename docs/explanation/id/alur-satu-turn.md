# Alur satu turn: apa yang dikerjakan satu iterasi

Kenapa satu pesan tidak langsung menjadi satu jawaban, melainkan lewat ratusan iterasi yang masing-masing punya batas, checkpoint, dan aturan yang berbeda? Halaman ini mengikuti satu pesan lewat modul yang menanganinya, dari route WebSocket sampai render di frontend. Setiap panah menyebut file dan fungsi yang nyata.

## Konteks

Satu turn adalah satu task asynchronous, bukan satu panggilan fungsi. Socket tetap bebas menerima sinyal stop dan klik approval selagi turn berjalan. Setiap iterasi di dalamnya memutuskan tool mana yang terlihat, berapa anggaran konteks yang tersisa, dan apakah hasilnya layak jadi jawaban akhir.

### Jalur lengkapnya

```mermaid
flowchart TD
    U["owner mengetik pesan"] --> WS["transport/routes/realtime.py<br/>websocket_endpoint()"]
    WS --> HUB["transport/ws_hub.py<br/>replay() + daftarkan koneksi"]
    WS --> TASK["asyncio.create_task(<br/>run_chat_turn(session_id, content))"]
    TASK --> CONV["app/conversation.py<br/>run_chat_turn()"]
    CONV --> HIST["memory/history.py<br/>get_model_history(session_id)"]
    CONV --> LOOP["agent/loop.py<br/>run_agent()"]
    LOOP --> PROMPT["personality/prompts/main_prompt.py<br/>build_system_prompt()"]
    LOOP --> TOK["agent/tokens.py<br/>budget + trimming"]
    LOOP --> STREAM["agent/streaming.py<br/>stream provider"]
    STREAM --> EXEC["agent/tool_exec.py<br/>dispatch tool"]
    EXEC --> REG["tools/registry.py<br/>registry hidup"]
    EXEC --> MEM["memory/<br/>fakta, posisi task, verifikasi"]
    EXEC --> STREAM
    STREAM --> EMIT["transport/ws_hub.py<br/>make_emitter() → send()"]
    EMIT --> UI["frontend merender stream"]
```

### Lompatan demi lompatan

1. Socket dibuka sekali. `transport/routes/realtime.py` mengekspos satu route WebSocket, `websocket_endpoint()`. Saat connect ia memanggil `ws_hub.replay()`, yang memutar ulang buffer dari apa yang sudah di-stream supaya browser yang menyambung ulang tidak kehilangan bagian tengah jawaban. Lalu socket didaftarkan di bawah id sesi.

2. Satu turn berjalan sebagai task, bukan di dalam handler request. Konten yang masuk menjadi `asyncio.create_task(run_chat_turn(session_id, content))`. `ws_hub._tasks[session_id]` menyimpan handle task-nya, sehingga pesan kedua tidak bisa memulai turn paralel di room yang sama.

3. `app/conversation.py` memutuskan turn ini jenis apa. `run_chat_turn()` memuat history lewat `db.get_model_history(session_id)`, menangani lampiran dan file pending, lalu memanggil `run_agent()`. Upload dokumen mengambil jalur saudaranya, `run_document_turn()`, yang memakai loop sama dengan konteks masuk berbeda.

4. `run_agent()` di `agent/loop.py:6401` adalah entry point-nya. Jalur provider ada di `_run_agent_openai` (`agent/loop.py:523`). Ia merakit prompt, memanggil provider, men-stream token, mengeksekusi tool yang diminta model, dan menyimpan hasilnya tiap iterasi. Loop tetap satu fungsi karena transisi state itulah yang diuji; upaya memecahnya ke beberapa file sebelumnya membuat mode kegagalannya lebih sulit diikuti.

5. Prompt dirakit, tidak pernah disambung. `personality/prompts/main_prompt.py::build_system_prompt()` membangun aturan dasar dan hanya melampirkan manual tool untuk kategori yang sedang terbuka. `agent/tokens.py` lalu menerapkan budget: soft cap 128.000 token saat context window model tidak diketahui, dan selain itu memakai context length model itu sendiri; plafon efektifnya `min(batas keras, jendela model)` dengan batas keras 1.500.000 token (`agent/loop.py:552-555`).

6. Visibilitas tool diputus sebelum streaming. `resolve_tool_choice()` (`agent/loop.py:2157`) memilih mode tool untuk iterasi ini, lalu `tools_for_choice()` (`agent/loop.py:2180`) mengubahnya menjadi daftar schema. `_compute_current_tools_and_prompt()` di `agent/streaming.py:593` memisahkan subdomain dari parent supaya prompt memuat aturan parent sementara schema memuat subset yang lebih kecil.

7. Streaming terpisah dari memutuskan. `agent/streaming.py` memegang perbedaan antar-provider: race retry, cooldown gagal connect, timeout yang sadar ukuran payload, dan pemangkasan jejak reasoning.

8. Eksekusi tool adalah tempat memory ditulis. `agent/tool_exec.py` men-dispatch panggilan, mencatat entri di history, dan menulis state yang dipakai turn berikutnya. `memory/verification.py` mencatat apa yang diverifikasi, `memory/task_position.py` mencatat keputusan dan pertanyaan aktif, dan `memory/fact.py` mengekstrak fakta secara mekanis. Tiap eksekusi dipoll tiap 0,5 detik supaya sinyal stop bisa membatalkan tool yang berjalan (`agent/loop.py:4432-4439`).

9. Tiap iterasi menulis checkpoint lewat `memory/turn_checkpoint.py`. Turn yang dibatalkan atau crash bisa dipulihkan oleh turn berikutnya. Blok task-context di-inject ulang tiap iterasi, jadi task aktif tidak pernah keluar dari jendela.

10. Semua yang dikatakan model sampai ke UI lewat satu emitter. `ws_hub.make_emitter()` membuat pengirim per sesi, dan `send()` menyebarkan teks ke setiap socket yang terdaftar di sesi itu. Turn yang dimulai di jendela desktop dan tab browser yang mengawasi sesi yang sama menampilkan teks yang identik.

### Mekanika iterasi

Nilai-nilai ini menentukan kapan sebuah iterasi berhenti dan kapan turn ditutup:

| Mekanisme | Nilai | Sumber |
|---|---|---|
| Batas iterasi | `AGENT_MAX_ITERATIONS` default 300 | `config.py:556` |
| Penutup saat habis | `classify("iteration_limit")` | `agent/loop.py:6361,6389` |
| Retry turn tak lengkap | maksimal 3 kali | `agent/guardrails.py:179` |
| Tangga content-filter | 4 percobaan | `agent/_loop_helpers.py:27` |
| Batch tool per iterasi | 32 (`_BATCH_EXEC_CAP`) | `agent/loop.py:187` |
| Poll eksekusi tool | tiap 0,5 detik | `agent/loop.py:4432-4439` |
| Checkpoint | ditulis tiap iterasi | `agent/loop.py:1406-1449` |
| Plafon konteks | `min(batas keras, jendela model)` | `agent/loop.py:552-555` |

Checkpoint tiap iterasi memuat langkah aktif, rencana, revisi, dan state yang dulu hilang saat resume. Itu yang dipakai `resume_context` ketika turn dilanjutkan.

## Opsi yang dipertimbangkan

Satu turn tidak bisa direduksi jadi satu panggilan model tanpa kehilangan verifikasi. Dua bentuk yang dipertimbangkan:

- Satu fungsi besar dengan transisi state di dalamnya — dipilih. Mode kegagalan tetap bisa diikuti dalam satu file.
- Loop yang dipecah ke beberapa file per fase — dicoba dan ditolak. Transisi antarfile membuat mode kegagalan lebih sulit diikuti.

Keputusan yang mengikat bentuk ini ada di [ADR-0001](../../decisions/id/ADR-0001-satu-proses-melayani-semua.md) dan [ADR-0003](../../decisions/id/ADR-0003-registry-tool-yang-eksplisit.md).

## Tradeoff

| Kegagalan | Yang terjadi |
|---|---|
| Stream provider mati di tengah jawaban | `streaming.py` retry dengan cooldown; buffer replay hub menyimpan teks parsial supaya UI tidak kosong |
| Provider menjawab refusal di tengah stream | Teks penolakan tidak diletakkan sebagai jawaban akhir. Ladder content-filter memberi 4 percobaan; bila habis, run berakhir dengan `stream_refusal_error_answer()` (`agent/content_filter_policy.py:239`), bukan dengan teks provider (`agent/loop.py:3065`) |
| Model berputar di tool yang sama | Cap iterasi menutup run lewat `classify("iteration_limit")`; jawaban parsial difinalkan oleh `_finalize_answer_text()` alih-alih dibuang |
| Tool melempar error | Error ditangkap ke hasil tool dan dikembalikan ke model, yang bisa mengoreksi arah di iterasi berikutnya |
| Owner mengirim pesan kedua di tengah turn | `ws_hub._tasks` sudah memegang task berjalan untuk sesi itu, jadi pesan kedua ditolak alih-alih berlomba |
| Konteks melewati budget | `tokens.py` memangkas secara mekanis; output tool panjang dipadatkan saat dibaca oleh `memory/history.py` dan tidak pernah ditulis ulang di database |

Batas lain masih melekat: model tidak pernah diganti otomatis, API key kosong itu FATAL, stream yang gagal tidak punya fallback, dan server tidak punya lapisan auth. Rinciannya ada di [batas sistem](bentuk-sistem.md).

## Sejarah

Anggaran iterasi dulu ditulis terpisah di prompt dan runtime. Prompt memakai 145, runtime memakai 150, dan tidak ada yang menyambungkannya. Sekarang `AGENT_MAX_ITERATIONS` di `config.py:556` menjadi satu sumber untuk keduanya. Perbaikan yang sama menyatukan plafon konteks di `agent/loop.py:552-555`.

Setiap panah di atas menyebut modul yang ada di engine, dan `scripts/verify_docs_claims.py` memastikan setiap modul yang disebut masih bisa ditemukan di disk. Kalau sebuah modul diganti nama atau dipindah, halaman ini menggagalkan gate alih-alih menggambarkan sistem yang sudah tidak ada.

## Bacaan terkait

- [Bentuk sistem](bentuk-sistem.md) — batas yang melekat pada satu proses ini
- [Memory berlapis](memory-berlapis.md) — apa yang dipadatkan saat history dibaca
- [Model sub-agent](model-sub-agent.md) — turn turunan dengan batasnya sendiri
- [Sistem tool](../../reference/)id/sistem-tool.md) — katalog yang dibuka per kategori
- [Registry tool yang eksplisit](../../decisions/)id/ADR-0003-registry-tool-yang-eksplisit.md) — kenapa routing tidak memakai similarity search
