# Memory Berlapis

History chat naif gagal dengan dua cara. Ia tumbuh sampai model kehilangan awal task di tengah-tengah, atau ia dipotong dan agent lupa apa yang sedang dikerjakannya. Keduanya tidak bisa diterima untuk sesi yang berjalan berjam-jam.

## Masalah asalnya

Pertanyaan pertama di balik proyek ini adalah bagaimana menjaga agent tidak kehilangan konteks, di dalam satu task panjang maupun lintas task. Memory adalah layer domain (`memory/`) dengan store khusus, masing-masing memecahkan satu jenis lupa.

| Store | Peran |
|---|---|
| **Facts (Layer 1)** | Fakta sesi yang diekstrak persisten. Ekstraksi mekanis saja, tidak pernah ditulis model, dengan filter stopword terhadap entri hasil konfabulasi |
| **History** | Message history dengan sanitasi blok tool dan compaction bawaan. Output tool panjang dipadatkan, bukan maknanya |
| **Task position** | Blok `TASK_CONTEXT` yang diinjeksi di setiap turn model: task mana yang aktif, di langkah mana, apa yang sudah diputuskan |
| **Task summaries** | Grade dan ringkasan per task. History sebuah room mengecil, bukan membesar, seiring pekerjaan berjalan |
| **Verification state** | Apa yang benar-benar diverifikasi di task ini, dan apakah buktinya masih segar, sehingga sebuah klaim tidak bisa diam-diam hidup lebih lama dari pengecekannya |
| **Episode index** | Digest lintas sesi yang diformat untuk prompt. Pengalaman lalu tersedia saat diminta, tidak pernah dibuang ke prompt secara default |
| **Cross-room topics** | Hanya penunjuk. Indeks mencatat apa yang dibahas percakapan lain; isinya diambil saat diminta dari vector store |

Cara bagian-bagian itu mengisi satu turn loop:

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
    OUT -->|facts worth keeping| FACT["facts store (mechanical extraction only)"]
    OUT -->|task closes| SUM["task summary + grade"]
    OUT -->|tool ran| VER["verification state"]
    VER -.->|"stale?"| TASK
    SUM -.->|"next session"| EP
```

Prinsipnya: makin dalam chat, makin banyak yang dipadatkan, tapi intinya tetap. Agent di jam keempat sebuah sesi masih punya kerangka task-nya di depan mata pada setiap turn.

## Compaction terjadi saat baca, bukan merusak

Database menyimpan output tool penuh. `memory/history.py` menerapkan batas saat membaca history untuk model, dan record tersimpan tidak pernah ditulis ulang ke bentuk terpadat. UI masih bisa menampilkan output penuh yang diterima agent sementara model melihat ringkasan bergaya pointer: sesi yang sama pada dua tingkat kedetailan, keduanya jujur.

Jendelanya dibatasi dengan sengaja: batas keras berapa turn pembawa tool yang tetap utuh, plus batas pesan dari `config.conversation.max_messages`. Turn lama mengempis ke kerangkanya, bukan menghilang.

## State verifikasi, bukan cuma memory

Sebagian besar desain memory berhenti di apa yang dikatakan. Yang ini juga menyimpan apa yang dicek, karena agent yang mengingat kesimpulan tapi tidak bukti di belakangnya akan mengulang kesimpulan yang basi. `memory/verification.py` mengklasifikasi panggilan tool berdasarkan apakah ia benar-benar memverifikasi sesuatu, mencatat kejadiannya, dan melaporkan apakah verifikasi sebuah task masih segar. Plan yang ditutup tanpa verifikasi dilabeli begitu alih-alih disajikan sebagai sudah teruji.

## Ranking dan relevansi

Retrieval mengembalikan kandidat. Ia tidak memutuskan apa yang dilihat model. Layer rerank mengurutkan ulang chunk yang diambil berdasarkan relevansi query, dengan jumlah kandidat dan jumlah yang disimpan yang bisa dikonfigurasi serta ambang skor terkalibrasi yang memisahkan hit yakin, hit lemah yang perlu ditandai, dan miss bersih. Hit lemah dilabeli lemah alih-alih disajikan sebagai jawaban solid, jadi agent tahu kapan buktinya tipis.

Layer online learning kecil (`ml/`) menyimpan model yang punya state bisa dipelajari: baseline preferensi per sesi dan pemilihan route. Ukurannya sengaja sederhana. Tujuannya menutup celah informasi, bukan membuat agent lebih pintar.

## Apa yang dilihat agent setiap turn

Konteks yang diinjeksi bisa diperiksa. Setiap turn model menerima blok task-context terstruktur berisi task aktif, langkah saat ini, dan keputusan sejauh ini; message history yang sudah dipadatkan; dan saat diminta, digest sesi lalu plus penunjuk apa yang dibahas room lain. Karena perakitannya eksplisit, apa pun di dalamnya bisa diaudit. Agent bisa mengutip blok persis yang ia terima, dan pembaca bisa mengecek setiap klaim terhadap apa yang benar-benar diinjeksi.

## Storage di bawahnya

Layer infrastruktur (`storage/`) memegang satu koneksi SQLite dalam mode WAL dengan foreign key, busy timeout, cursor write-lock yang dijaga, versioning skema, dan migrasi. Kode domain tidak pernah menyentuh wiring SQL mentah. Satu layer memegang mekaniknya, satu memegang maknanya.

Konkurensi diselesaikan dengan tetap single-writer. WAL membiarkan pembaca jalan sementara satu write lock dipegang, dan aturan deployment-nya satu proses engine per database. Instance paralel berbagi Qdrant mode server dan tidak pernah berbagi file SQLite yang sama. Semantic recall menumpang vector store terpisah itu, yang berjalan embedded untuk satu instance atau mode server untuk instance paralel.

Lanjut: [Sub-agent](subagents.md).
