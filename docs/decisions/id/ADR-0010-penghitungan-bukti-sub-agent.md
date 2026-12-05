# ADR-0010 — Setiap Run Diukur

**Status:** Accepted
**Tanggal:** 2026-11-04
**Keputusan oleh:** engrix

## Konteks

Ringkasan yang dikembalikan child adalah output model yang dibuat setelah kejadian dan tidak membawa otoritas. Ringkasan yakin atas pekerjaan yang tidak pernah terjadi tidak bisa dibedakan dari ringkasan yakin atas pekerjaan yang benar-benar terjadi, kecuali ada sesuatu yang mekanis di antaranya. Tanpa penghitung, parent tidak bisa membedakan task selesai dari task yang hanya diceritakan.

## Opsi yang dipertimbangkan

### Opsi A — Percaya pada ringkasan child
- plus: paling cepat dan tidak perlu query database tambahan
- minus: klaim tanpa bukti berubah menjadi seolah-olah terverifikasi

### Opsi B — Hitung bukti dari jejak mekanis
- plus: verdict berasal dari data yang tidak bisa ditulis ulang oleh narasi child
- minus: butuh query dan definisi satuan yang jelas

## Keputusan

`subagent/evidence.py:43` `aggregate_run_evidence` mengagregasi satu run child dari baris `verification_events` yang cocok dengan `session_id` dan `run_token`. Penghitung SQL-nya ada di `:75-83`: `n_tool_calls`, `n_verifies`, `n_verify_success`, `n_errors`, `n_edits`, dan `n_iters`. Satuan `n_tool_calls` adalah jumlah event eksekusi `exec`, `edit`, dan `verify`, bukan total baris ledger.

`evidence_verdict` di `:150-190` menghasilkan empat nilai: `verified`, `no_evidence`, `unverified_readonly`, dan `unverified_failed_verify`. Child tanpa panggilan tool sama sekali dilaporkan apa adanya, bukan dirangkum sebagai selesai. Plafon file bukti per run adalah 1,000,000 karakter, ditetapkan sebagai `EVIDENCE_FILE_MAX_CHARS` di `evidence_store.py:49`, supaya satu run tidak bisa membanjiri parent dengan konten mentah.

## Konsekuensi

### Jadi lebih baik
- Parent bisa membedakan pekerjaan terverifikasi dari narasi yang yakin
- Run read-only yang sah tidak dihukum, karena punya verdict tersendiri
- Fail-safe database error menghasilkan statistik nol, yang merupakan kebenaran yang aman

### Jadi lebih sulit
- Setiap run menambah query database dan definisi satuan yang harus dipahami pembaca
- Verdict yang salah sangat mungkin kalau `run_token` tidak dilewatkan dengan benar
- File bukti yang sangat besar ditolak, jadi orang perlu tahu batas satu juta karakter

## Lihat juga

- [ADR-0011 — Anak Mengembalikan Bentuk Laporan yang Tetap](ADR-0011-bentuk-laporan-sub-agent.md)
- [ADR-0012 — Tiga Penanda Menandai Apa yang Tidak Boleh Dipercayai Parent](ADR-0012-penanda-hasil-sub-agent.md)
