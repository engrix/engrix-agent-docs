# ADR-0006 — Pemadatan yang Mempertahankan Inti

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Kebutuhan aslinya blak-blakan: asisten yang bisa melakukan apa saja, jalan di mana saja, dan tidak pernah kehilangan konteks. Chat history sendirian gagal di titik ini. Ia membengkak sampai model kehilangan bagian awal, atau terpotong dan agent lupa task-nya sendiri. Lupa juga mengambil beberapa bentuk: lupa fakta, lupa langkah sekarang, lupa apa yang sudah diverifikasi, lupa sesi lalu, dan lupa apa yang dibahas percakapan saudara.

## Opsi yang dipertimbangkan

### Opsi A — Simpan semua history apa adanya
- plus: tidak ada informasi yang hilang, dan implementasinya paling sederhana
- minus: jendela model penuh oleh blok tool lama, sehingga task aktif tenggelam

### Opsi B — Padatkan saat history dibaca
- plus: database tetap menyimpan rekaman penuh sementara model menerima tampilan ringkas
- minus: ada dua tampilan atas sesi yang sama dengan tingkat kesetiaan berbeda

## Keputusan

Kompresi terjadi saat baca. `memory/history.py:88-92` menyatakan kolom `tool_calls` di DB tidak diubah; kompresi murni read-time. Lima giliran terakhir bertool tetap utuh (`:93`), ringkasan dibatasi 220 karakter (`:95`), dan ada plafon keras 40 blok tool (`:80`). Anggaran history memakai 50 persen jendela dengan default 80.000 token (`:129-136`), dan saat anggaran habis task tertua yang dibuang lebih dulu (`:108`). `config.py:431` menetapkan `max_messages` default 20.

Konsepnya adalah sekumpulan store berlapis: ekstraksi fakta, blok posisi task, state verifikasi dengan kesegaran, indeks episode, dan indeks topik berisi pointer ke vector store.

Fakta tidak hanya masuk lewat ekstraksi mekanis. `sqlite.py:462-489` mendefinisikan LAYER 4 — CLAIMS STORE sebagai "Sumber kebenaran tunggal memori jangka panjang per room", dengan `claim_text` yang ditulis model dan `quote` sebagai jangkar. `sqlite.py:468-469` menyatakan harvest regex `session_facts` berhenti ditulis sejak PR-2.

## Konsekuensi

### Jadi lebih baik
- Agent di jam keempat tetap membawa kerangka task di depan mata setiap turn
- Blok tool lama tidak lagi memakan sebagian besar konteks
- Kesimpulan tidak bisa hidup lebih lama dari buktinya, karena state verifikasi punya sinyal kebasian

### Jadi lebih sulit
- Ada dua tampilan atas sesi yang sama, dan keduanya jujur pada tingkat kesetiaan berbeda
- Debugging apa yang dilihat model tidak bisa hanya membaca tampilan terpadatkan; `memory_claims` (`sqlite.py:470`) dan `task_summaries.segments_json` juga tersimpan di database
- Klaim yang ditulis model perlu jangkar `quote`, bukan sekadar ringkasan bebas

## Lihat juga

- [ADR-0005 — Dua Engine Storage, Masing-masing untuk yang ia Kuasai](ADR-0005-dua-engine-storage.md)
- [ADR-0010 — Setiap Run Diukur](ADR-0010-penghitungan-bukti-sub-agent.md)
