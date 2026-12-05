# ADR-0013 — Kontrol Admisi Sebelum Mesin Mati

**Status:** Accepted
**Tanggal:** 2026-11-04
**Keputusan oleh:** engrix

## Konteks

Batch besar child bisa menjatuhkan mesin sebelum pekerjaan selesai. Evaluasi sekali per panggilan meloloskan batch pertama tanpa syarat, dan di situlah lima puluh task bisa habis mengambil RAM. Plafon waktu juga perlu jelas supaya satu run tidak menyita mesin tanpa batas.

## Opsi yang dipertimbangkan

### Opsi A — Evaluasi sumber daya sekali di awal batch
- plus: lebih cepat karena pemeriksaan dilakukan satu kali
- minus: tidak melihat kenyataan di dalam loop saat batch berjalan

### Opsi B — Admisi per task di dalam loop
- plus: pagar RAM mengikuti kondisi mesin yang berubah
- minus: ada biaya evaluasi untuk setiap task

## Keputusan

`subagent/runner.py:112` menetapkan `SUBAGENT_MAX_CONCURRENT` dengan default 50, hasil keputusan owner 2026-11-02. Pagar RAM dievaluasi per task di dalam loop di `:1660-1676`, bukan sekali per panggilan. Task yang ditolak tercatat sebagai `cap_exceeded` di `:1756`.

Batas waktu berada di `subagent/contracts.py:71-78`: `TOTAL_TIME_CAP_S = 7_200` (dua jam, keputusan owner 2026-12-02, sebelumnya lima puluh menit), `WRAP_UP_WARNING_S = 7_200`, `BARRIER_CLAMP_MAX_S = 7_200`, dan `IDLE_TIMEOUT_S = 7_200`. Watchdog memakai default 7200 di `watchdog.py:44`. Angka 7_200 detik itu berlaku seragam untuk kontrak, clamp barrier, dan watchdog.

## Konsekuensi

### Jadi lebih baik
- Batch besar ditolak sebelum menguras mesin
- Task yang ditolak punya alasan yang bisa dibaca, bukan kegagalan misterius
- Batas waktu yang seragam memudahkan penalaran soal durasi run

### Jadi lebih sulit
- Plafon konkurensi 50 bisa membatasi pekerjaan yang sebenarnya masih muat di mesin besar
- Evaluasi per task menambah biaya kecil pada setiap admisi
- Perubahan batas waktu perlu dicatat karena nilainya pernah berubah dari 50 menit menjadi dua jam

## Lihat juga

- [ADR-0012 — Tiga Penanda Menandai Apa yang Tidak Boleh Dipercayai Parent](ADR-0012-penanda-hasil-sub-agent.md)
- [ADR-0014 — Pindai Kosong Adalah Kegagalan, Bukan Lolos](ADR-0014-pindai-kosong-adalah-kegagalan.md)
