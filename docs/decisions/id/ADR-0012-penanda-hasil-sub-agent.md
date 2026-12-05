# ADR-0012 — Tiga Penanda Menandai Apa yang Tidak Boleh Dipercayai Parent

**Status:** Accepted
**Tanggal:** 2026-11-04
**Keputusan oleh:** engrix

## Konteks

Sebagian child memang sah mengembalikan nol bukti, misalnya run riset read-only. Kalau hasil seperti itu tampil polos, parent bisa mengira ia membaca laporan terverifikasi. Dibutuhkan penanda yang melekat pada hasil, plus pagar yang mencegah divisi read-only memakai tool tulis.

## Opsi yang dipertimbangkan

### Opsi A — Meneruskan status `completed` apa adanya
- plus: sederhana dan tidak mengubah tampilan
- minus: run tanpa verifikasi tampil sama dengan run terverifikasi

### Opsi B — Tiga penanda hasil plus pagar read-only
- plus: ketidakpercayaan terlihat jelas di konteks parent
- minus: penanda harus dijaga tetap konsisten di semua jalur pelaporan

## Keputusan

Ada tiga penanda hasil di `subagent/evidence.py:430-435`. Penanda pertama adalah `MARKER_NO_EVIDENCE` untuk run tanpa panggilan tool atau dengan edit tanpa verifikasi. Penanda kedua adalah `[UNVERIFIED-FAILED-VERIFY]` saat verifikasi dijalankan tetapi semuanya gagal. Penanda ketiga adalah `[UNVERIFIED-READ-ONLY]` untuk kerja read-only tanpa verifikasi dan tanpa pembebasan. Ketiganya hanya melekat pada status `completed`, bukan pada status `failed` atau `partial`; ketiga penanda itu mencakup tiga kasus yang tidak bisa dipercayai parent.

Pagar read-only berada di `tools/division_fence.py:25` `check_division_write`, dengan prinsip "Fail-open by design" di `:13-15`: bila import gagal atau divisi kosong, tool tetap jalan dan pagar utama tetap kontrak `DIVISIONS.read_only`. Pesan blokirnya ada di `:62-67`. Pagar dipasang di `agent/tool_exec.py:737-747`. Presisi per-tool hanya ada untuk divisi `read_only`, seperti tercatat di `subagent/runner.py:362-367`.

## Konsekuensi

### Jadi lebih baik
- Run tanpa bukti tidak pernah tampil polos di konteks parent
- Divisi read-only punya lapis pertahanan kedua di host, bukan hanya di prompt
- Kegagalan pagar tidak menjatuhkan tool di luar kontrak

### Jadi lebih sulit
- Fail-open berarti pagar kedua bukan sumber kebenaran tunggal; kontrak divisi tetap yang utama
- Presisi per-tool tidak berlaku untuk divisi biasa, sehingga granularitasnya tidak seragam
- Penanda baru perlu sinkron dengan kosakata verdict di modus lain

## Lihat juga

- [ADR-0009 — Anak Mendapat Divisi, Bukan Tool Parent-nya](ADR-0009-kontrak-divisi-sub-agent.md)
- [ADR-0013 — Kontrol Admisi Sebelum Mesin Mati](ADR-0013-kontrol-admisi-sub-agent.md)
