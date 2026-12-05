# Berkontribusi ke dokumentasi Engrix Agent

Repo ini berisi dokumentasi publik untuk mesin AI engineering Engrix Agent. Source mesin bersifat privat dan tidak berada di sini. Kontribusi berarti menjaga fakta yang dipublikasikan tetap benar di dua edisi bahasa.

## Cara membantu

| Jenis bantuan | Di mana | Cara |
| --- | --- | --- |
| Melaporkan kesalahan fakta | Issue di `engrix/engrix-agent-docs` | Sebut halaman, angka yang tercetak, dan angka yang diukur ulang lewat `scripts/verify_docs_claims.py` |
| Memperbaiki typo atau kalimat | Issue atau PR langsung | Edit edisi `en/` dan `id/` dari file yang bersangkutan |
| Mengusulkan keputusan (ADR) | PR dengan ADR baru | Satu keputusan per file di `docs/decisions/en/` dan `docs/decisions/id/`, ikuti format di `docs/DOCS-STANDARD.md` |
| Mengusulkan dokumen baru | Issue dulu | Cek tabel lookup di `docs/DOCS-STANDARD.md`, lalu jelaskan topik dan audiensnya sebelum menulis |
| Memperbaiki claim gate | PR ke `scripts/verify_docs_claims.py` | Tulis check yang gagal lebih dulu, lalu perbaiki. Jangan hapus atau lemahkan check yang ada |

## Dua aturan yang tidak bisa ditawar

1. **Angka yang dipublikasikan harus dibuktikan.** Setiap perubahan pada angka yang diukur harus menyertakan hasil `scripts/verify_docs_claims.py` yang menjelaskan nilai baru itu. Angka tanpa bukti tidak masuk.
2. **Satu bahasa berubah, bahasa lain ikut.** Perubahan pada edisi `en/` harus mendarat di edisi `id/` dalam commit yang sama, dan sebaliknya. Satu edisi saja dianggap belum selesai.

## Commit

Subject ditulis dalam bahasa Inggris, netral, dan deskriptif. Body menjelaskan mengapa perubahan dibuat, bukan apa yang berubah — itu sudah terlihat di diff. Tutup dengan referensi issue bila ada, misalnya `Closes #12`.

Baik:

- `document the registry gate failure modes`
- `correct always-on tool count in both editions`

Tidak baik:

- `wip`
- `fix stuff`

Satu perubahan logis adalah satu commit.

## Docs

Struktur dan jenis dokumen mengikuti `docs/DOCS-STANDARD.md`. Sebelum membuat file, cek tabel lookup di standar itu. Dokumen baru masuk ke folder yang ditunjuk tabel tersebut.

Dokumen yang sudah ada tersebar di `docs/reference/`, `docs/explanation/`, dan `docs/decisions/`, masing-masing dengan edisi `en/` dan `id/`. ADR memakai nama `ADR-<NNNN>-<judul>.md` dan satu keputusan per file.

Jangan pakai nama file dengan akhiran `v2`, `final`, atau `copy`. Versi adalah commit, bukan nama file. Satu ADR berisi satu keputusan.

## Menjalankan claim gate

Dari root repo:

```bash
python scripts/verify_docs_claims.py
```

Skrip membaca source engine dari checkout lokal secara default. Lokasi lain diberikan lewat `ENGRIX_REPO`, sesuai baris Usage di skrip:

```bash
ENGRIX_REPO=/path/to/engrix-agent python scripts/verify_docs_claims.py
```

Di PowerShell, variabel lingkungan diset lebih dulu:

```powershell
$env:ENGRIX_REPO = "D:\path\to\engrix-agent"
python scripts/verify_docs_claims.py
```

Tidak ada flag command-line. Exit code `0` berarti semua klaim cocok. Exit code `1` berarti ada klaim yang usang. Exit code `2` berarti source engine tidak ditemukan di path yang dipakai. Kegagalan gate tidak diabaikan: perbaiki halaman yang bertentangan dengan source, atau perbaiki pengukuran di skrip bila pengukurannya yang salah.

## Yang tidak boleh masuk

- Catatan audit mentah. Audit adalah bahan kerja: jalankan, ringkas temuannya ke `docs/reference/` atau `docs/explanation/`, lalu buang bahannya (ADR-0016).
- Kredensial, token, kunci, dan secret.
- Source mesin privat `engrix/engrix-agent`.
- Detail internal baru tentang mesin yang belum dipublikasikan: endpoint, alamat internal, konfigurasi privat, atau data pribadi.

## Lisensi dan kontak

Kontribusi dokumentasi dan media masuk di bawah MIT License yang tercantum di `LICENSE` (Copyright (c) 2026 engrix). Pertanyaan bisa dikirim ke `engrix@users.noreply.github.com`.
