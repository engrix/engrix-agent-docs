# ADR-0011 — Anak Mengembalikan Bentuk Laporan yang Tetap

**Status:** Accepted
**Tanggal:** 2026-11-04
**Keputusan oleh:** engrix

## Konteks

Dua puluh child yang mengembalikan esai bebas tidak bisa dibandingkan dengan cepat. Parent perlu membaca hasil yang sudah punya tempat tetap untuk status, bukti, masalah, klaim, asumsi, bagian yang tidak dicek, dan keyakinan. Tanpa bentuk yang tetap, perbedaan antara run terverifikasi dan run yang ditulis dengan yakin hanya bisa disimpulkan dari nada.

## Opsi yang dipertimbangkan

### Opsi A — Laporan teks bebas
- plus: child bisa menulis apa pun yang dianggap penting
- minus: parent harus membaca ulang setiap laporan dan tidak bisa membandingkannya

### Opsi B — Tujuh kolom dengan kolom mesin yang menang
- plus: laporan bisa dibandingkan dan kolom fakta tidak bisa ditimpa klaim
- minus: bentuknya kaku dan model perlu diingatkan untuk mengisinya dengan benar

## Keputusan

`subagent/report_form.py:2` menyatakan "Laporan 7 kolom anak: dirakit KODE, diisi model". Kolom mekanis `status`, `evidence`, dan `problems` diisi kode jalur run; isian model untuk kolom itu diabaikan (`:6-9`). Kolom model `claim`, `assumptions`, `unchecked`, dan `confidence` diisi anak dan divalidasi di situ. Kontrak prompt di `personality/prompts/subagent_registry/prompt_blocks.py:400` berbunyi "Fill these 7 fields, in this order, as labelled lines", dengan `:403` "claim: what you did, 3-7 short lines" dan `:419` "Technical English, under 8000 characters".

Host membatasi ukuran ringkasan: `runner.py:145` `SUMMARY_MAX_CHARS = 32768`, dengan tail reserve 400 karakter di `:924-925` agar field penting di ekor tidak terpotong.

## Konsekuensi

### Jadi lebih baik
- Dua puluh laporan bisa dibandingkan tanpa membaca dua puluh esai
- Klaim anak tidak pernah menimpa fakta mesin
- Ekor laporan yang berisi field wajib selamat dari pemotongan

### Jadi lebih sulit
- Model bisa mengisi kolom model dengan buruk, sehingga validasi tetap diperlukan
- Urutan dan label harus persis sama dengan kontrak prompt
- Batas 8000 karakter pada prompt dan 32768 pada host harus dijaga agar tidak saling bertabrakan

## Lihat juga

- [ADR-0010 — Setiap Run Diukur](ADR-0010-penghitungan-bukti-sub-agent.md)
- [ADR-0012 — Tiga Penanda Menandai Apa yang Tidak Boleh Dipercayai Parent](ADR-0012-penanda-hasil-sub-agent.md)
