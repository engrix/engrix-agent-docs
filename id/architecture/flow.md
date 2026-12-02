# Alur Satu Turn

Halaman ini mengikuti satu pesan lewat modul yang menanganinya, dari route WebSocket sampai render di frontend. Setiap panah menyebut file dan fungsi yang nyata.

## Jalur lengkapnya

```mermaid
flowchart TD
    U["owner mengetik pesan"] --> WS["transport/routes/realtime.py<br/>websocket_endpoint()"]
    WS --> HUB["transport/ws_hub.py<br/>replay() + daftarkan koneksi"]
    WS --> TASK["asyncio.create_task(<br/>run_chat_turn(session_id, content))"]
    TASK --> CONV["app/conversation.py<br/>run_chat_turn()"]
    CONV --> HIST["memory/history.py<br/>get_model_history(session_id)"]
    CONV --> LOOP["agent/loop.py<br/>run_agent()"]
    LOOP --> PROMPT["personality/main_prompt.py<br/>build_system_prompt()"]
    LOOP --> TOK["agent/tokens.py<br/>budget + trimming"]
    LOOP --> STREAM["agent/streaming.py<br/>stream provider"]
    STREAM --> EXEC["agent/tool_exec.py<br/>dispatch tool"]
    EXEC --> REG["tools/registry.py<br/>registry hidup"]
    EXEC --> MEM["memory/<br/>fakta, posisi task, verifikasi"]
    EXEC --> STREAM
    STREAM --> EMIT["transport/ws_hub.py<br/>make_emitter() → send()"]
    EMIT --> UI["frontend merender stream"]
```

## Lompatan demi lompatan

1. Socket dibuka sekali. `transport/routes/realtime.py` mengekspos satu route WebSocket, `websocket_endpoint()`. Saat connect ia memanggil `ws_hub.replay()`, yang memutar ulang buffer dari apa yang sudah di-stream supaya browser yang menyambung ulang tidak kehilangan bagian tengah jawaban. Lalu socket didaftarkan di bawah id sesi.

2. Satu turn berjalan sebagai task, bukan di dalam handler request. Konten yang masuk menjadi `asyncio.create_task(run_chat_turn(session_id, content))`. Socket tetap bebas menerima sinyal stop dan klik approval selagi turn berjalan. `ws_hub._tasks[session_id]` menyimpan handle task-nya, sehingga pesan kedua tidak bisa memulai turn paralel di room yang sama.

3. `app/conversation.py` memutuskan turn ini jenis apa. `run_chat_turn()` memuat history lewat `db.get_model_history(session_id)`, menangani lampiran dan file pending, lalu memanggil `run_agent()`. Upload dokumen mengambil jalur saudaranya, `run_document_turn()`, yang memakai loop sama dengan konteks masuk berbeda.

4. `agent/loop.py` menjalankan loop iterasi. `run_agent()` merakit prompt, memanggil provider, men-stream token, mengeksekusi tool yang diminta model, dan mengembalikan hasilnya, sampai `AGENT_MAX_ITERATIONS`. Bentuknya tetap satu fungsi karena transisi state loop itulah yang diuji. Upaya memecahnya ke beberapa file sebelumnya justru membuat mode kegagalannya lebih sulit diikuti.

5. Prompt dirakit, tidak pernah disambung. `personality/main_prompt.py::build_system_prompt()` membangun aturan dasar dan hanya melampirkan manual tool untuk kategori yang sedang terbuka. `agent/tokens.py` lalu menerapkan budget: soft cap (`_CONTEXT_TOKEN_SOFT_CAP`, 128000 token) saat context window model tidak diketahui, dan selain itu memakai context length model itu sendiri, dibatasi `_CONTEXT_TOKEN_HARD_MAX` (1.500.000 token).

6. Streaming terpisah dari memutuskan. `agent/streaming.py` memegang perbedaan antar-provider: race retry, cooldown gagal connect, timeout yang sadar ukuran payload, dan pemangkasan jejak reasoning. `_compute_current_tools_and_prompt()` memutuskan tool mana yang boleh dilihat model pada iterasi ini, berdasarkan laci yang terbuka.

7. Eksekusi tool adalah tempat memory ditulis. `agent/tool_exec.py` men-dispatch panggilan, mencatat entri di history, dan menulis state yang dipakai turn berikutnya. `memory/verification.py` mencatat apa yang diverifikasi, `memory/task_position.py` mencatat keputusan dan pertanyaan aktif, dan `memory/fact.py` mengekstrak fakta secara mekanis.

8. Semua yang dikatakan model sampai ke UI lewat satu emitter. `ws_hub.make_emitter()` menghasilkan pengirim per sesi, dan `send()` menyebarkannya ke setiap socket yang terdaftar untuk sesi itu. Turn yang dimulai di jendela desktop dan tab browser yang memantau sesi yang sama karena itu menampilkan teks yang identik.

## Di mana sebuah turn bisa gagal, dan apa yang menangkapnya

| Kegagalan | Yang terjadi |
|---|---|
| Stream provider mati di tengah jawaban | `streaming.py` retry dengan cooldown; buffer replay hub menyimpan teks parsial supaya UI tidak kosong |
| Provider menjawab dengan refusal di tengah stream | Stream sukses yang teks akhirnya refusal diarahkan lewat ladder content-filter (`agent/content_filter_policy.py`, `agent/cf_paraphrase.py`). Refusal terdeteksi di `loop.py`, retry paraphrase terbatas maksimal 4 percobaan per iterasi menjalankan ulang permintaan, dan jawaban non-refusal menggantikan refusal |
| Model berputar di tool yang sama | Cap iterasi mengakhiri turn; jawaban parsial difinalkan oleh `_finalize_answer_text()` alih-alih dibuang |
| Tool melempar error | Error ditangkap ke hasil tool dan dikembalikan ke model, yang bisa mengoreksi arah di iterasi berikutnya |
| Owner mengirim pesan kedua di tengah turn | `ws_hub._tasks` sudah memegang task berjalan untuk sesi itu, jadi pesan kedua ditolak alih-alih berlomba |
| Konteks melewati budget | `tokens.py` memangkas secara mekanis; output tool panjang dipadatkan saat dibaca oleh `memory/history.py` dan tidak pernah ditulis ulang di database |

## Kenapa halaman ini ada

Setiap panah di atas menyebut fungsi yang ada di engine, dan `scripts/verify_docs_claims.py` memastikan setiap modul yang disebut masih bisa ditemukan di disk. Kalau sebuah modul diganti nama atau dipindah, halaman ini menggagalkan gate alih-alih menggambarkan sistem yang sudah tidak ada.

Lanjut: [Memory Berlapis](memory.md).
