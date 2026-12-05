# ADR-0001 — Satu Proses Melayani Semua

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Web UI dan API yang di-deploy terpisah bisa berbeda versi. Dua pipeline build berarti dua artefak yang bisa meleset, konfigurasi CORS perlu dijaga, dan frontend bisa mengharapkan endpoint yang belum dilayankan backend. Untuk produk yang dipakai satu orang, langkah deploy berlapis itu menambah risiko tanpa menambah nilai.

## Opsi yang dipertimbangkan

### Opsi A — Dua proses, dua deployment
- plus: frontend dan backend bisa dirilis berbeda-beda, sehingga eksperimen UI tidak menunggu rilis engine
- minus: dua pipeline dan dua konfigurasi, plus risiko ketidakcocokan versi yang hanya muncul saat dipakai

### Opsi B — Satu proses yang melayani keduanya
- plus: satu artefak dirilis, satu port dijaga, dan versi UI identik dengan versi engine
- minus: proses yang lebih besar, sehingga disiplin startup dan shutdown jadi tanggung jawab bersama

## Keputusan

Backend FastAPI melayani build frontend dari disk yang sama. Aplikasi dibangun sebagai aset statis, lalu `main.py:465` menunjuk `_WEB_DIST_DIR` ke `frontend/dist`, `main.py:468` memasang `/assets`, dan `main.py:470` memasang catch-all `/{full_path:path}` untuk halaman React. Header no-cache di `main.py:504` membuat refresh browser mengambil build baru tanpa memulai ulang proses. Prosesnya dijalankan lewat `uvicorn.run(app, ...)` di `main.py:515`, dengan default `127.0.0.1:8420` dari `config.py:479,486`.

Satu proses berarti satu hal yang dinyalakan. Shell desktop tidak membawa engine kedua; ia menyambung ke proses yang sudah ada.

## Konsekuensi

### Jadi lebih baik
- Ketidakcocokan versi menjadi mustahil secara struktural, karena UI yang dibuka adalah UI yang dilayankan engine itu
- Menambah permukaan UI tidak menambah beban operasional
- Refresh browser cukup untuk mengambil build baru

### Jadi lebih sulit
- Startup dan graceful shutdown harus disiplin, karena health endpoint dipakai juga oleh shell desktop dan tooling restart
- Perubahan frontend perlu build ulang sebelum proses melayani versi baru
- Skalakan horizontal tidak bisa memisahkan UI dari API sebagai dua layanan independen

## Lihat juga

- [ADR-0008 — Empat Permukaan dari Satu Build](ADR-0008-empat-permukaan-dari-satu-build.md)
- [ADR-0015 — Dua Edisi Bahasa, Satu Nomor per Keputusan](ADR-0015-tata-letak-publikasi-bilingual.md)
