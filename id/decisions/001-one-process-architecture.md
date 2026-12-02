# ADR-001 — Satu Proses Melayani Semua

**Status:** Diterima

Catatan ini menjelaskan bagaimana web UI dan API dijalankan bersama, sehingga keduanya tidak bisa berbeda versi.

## Masalah

Web UI dan API-nya berpisah versi kalau di-deploy sendiri-sendiri. Deployment terpisah membawa dua pipeline build, konfigurasi CORS, ketidakcocokan antara yang diharapkan frontend dan yang dilayankan backend, serta langkah deploy berlapis untuk produk yang dipakai satu orang.

## Solusi

Backend FastAPI melayani build frontend-nya sendiri. Satu proses, satu port, satu versi, sehingga satu deployment adalah satu hal yang dinyalakan. Aplikasi React dibangun menjadi aset statis yang dilayankan engine dari disk. Refresh browser mengambil build baru tanpa memulai ulang proses engine.

## Konsekuensi

- Ketidakcocokan versi menjadi mustahil secara struktural. UI yang dibuka adalah UI yang dilayankan engine ini.
- Menambah permukaan UI tidak menambah beban operasional. Shell desktop Electron memuat build yang sama lewat query flag.
- Satu proses menuntut disiplin startup: health endpoint dan graceful shutdown. Pekerjaan itu tetap terpakai oleh shell desktop dan tooling restart.
