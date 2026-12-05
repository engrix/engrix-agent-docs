# ADR-0005 — Dua Engine Storage, Masing-masing untuk yang ia Kuasai

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Agent butuh dua jenis memori yang tidak kompatibel. State terstruktur dan relasional mencakup fakta sesi, posisi task, dan catatan verifikasi, yang harus konsisten dan bisa di-query. Konten semantik mencakup dokumen dan poin knowledge, yang harus ditemukan berdasarkan makna, bukan kecocokan persis. Memaksa salah satu masuk ke engine yang salah membuat keduanya lebih sulit.

## Opsi yang dipertimbangkan

### Opsi A — Satu engine untuk semua
- plus: satu dependency dan satu model konsistensi
- minus: pencarian makna dan query relasional saling mengorbankan, salah satunya pasti jadi kompromi

### Opsi B — Dua engine per kekuatan
- plus: tiap jenis data dipegang engine yang memang dirancang untuknya
- minus: dua sistem untuk dijaga, dan batas antar keduanya harus disiplin

## Keputusan

SQLite memegang state terstruktur. `sqlite.py:570` menyalakan WAL, `:586` `busy_timeout = 5000`, dan `:901` `_db_write_lock`. Lock itu men-serialisasi semua lalu lintas `_cursor()` di dalam proses, termasuk baca, karena `:905-916` membungkus cursor dengan lock yang sama. Checkpoint WAL memakai lock itu juga (`:929-930`). `_migrate_schema()` di `:592` menjalankan ALTER yang idempoten. Tidak ada `PRAGMA user_version`, jadi nilai live-nya 0 dan tidak ada pencacah versi skema. `SUMMARY_SCHEMA_VERSION = 2` di `compact_summary.py:61` memversi payload ringkasan, bukan skema database.

Qdrant memegang recall semantik, dengan mode server di `knowledge.py:281` dan path embedded di `:283`; setelannya di `config.py:346` `QDRANT_URL`. Deployment tidak benar-benar tanpa dependency: produksi menjalankan Qdrant sebagai container Docker (`docs/docker.md:10`), sementara SQLite tidak butuh server.

`storage/db.py:1-3` menyebut fasad kompatibilitas Wave 17 dan mewajibkan kode baru mengimpor `engrix.memory.*`. Label Wave 17 itu penanda legacy, bukan versi skema, dan fasad tersebut sedang dijadwalkan untuk dihapus.

## Konsekuensi

### Jadi lebih baik
- Query relasional dan recall semantik masing-masing memakai alat yang tepat
- Instance paralel bisa beralih dari embedded ke server tanpa merancang ulang model data
- Satu koneksi SQLite dengan WAL menjaga konsistensi state terstruktur

### Jadi lebih sulit
- DDL tidak terpusat: `memory/telemetry.py:43-73`, `memory/subagent_runs.py:73-81`, dan `storage/sqlite.py:592+` masing-masing punya pernyataan sendiri
- Batas storage bocor: ada 28 titik pemanggilan cursor di atas lapisan `memory/` — `agent` 7, `tools` 5, `publication` 13, `subagent` 2, `ml` 1 — dan 9 di antaranya memakai fasad `db._cursor()`. `agent/preflight.py:189` menjalankan `SELECT` mentah.
- Lock yang sama untuk baca dan tulis membatasi konkurensi dalam proses
- Tidak ada pencacah versi skema, sehingga evolusi skema bergantung pada ALTER idempoten

## Lihat juga

- [ADR-0006 — Pemadatan yang Mempertahankan Inti](ADR-0006-pemadatan-yang-mempertahankan-inti.md)
- [ADR-0007 — Layering Satu Arah](ADR-0007-layering-satu-arah.md)
