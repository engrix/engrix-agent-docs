# Cara menjalankan pintu klaim

Periksa apakah setiap angka terukur yang dipublikasikan di repo ini masih cocok dengan source engine privat.

## Prasyarat

- Python 3.12 ada di PATH.
- Checkout repo ini.
- Checkout engine privat di jalur default, atau jalur eksplisit ke sana. Gate membaca source engine; source itu tidak dipublikasikan di sini.

## Langkah

1. Buka shell di root repo.

2. Jalankan gate dengan jalur engine default:

   ```powershell
   python scripts/verify_docs_claims.py
   ```

3. Kalau engine ada di tempat lain, atur environment variable sebelum menjalankan. Di PowerShell:

   ```powershell
   $env:ENGRIX_REPO = "D:\path\to\engrix-agent"
   ```

   Di shell POSIX:

   ```bash
   ENGRIX_REPO=/path/to/engrix-agent python scripts/verify_docs_claims.py
   ```

4. Baca blok terukur. Blok itu dibuka dengan baris `=== measured from engine source ===`. Blok itu mencantumkan nilai yang diukur gate dari engine: jumlah tool, jumlah kategori, jumlah file dan baris, dan metrik turunan AST.

5. Baca baris pemeriksaan yang berlabel. Tiap baris diawali `OK` atau `FAIL` dan menyebut klaim yang diuji. Baris `FAIL` juga membawa detail berisi nilai yang diharapkan.

6. Baca baris ringkasan. Bentuknya `checks=N passed=N failed=N`, dengan `N` sebagai jumlah pemeriksaan yang dijalankan gate. Baris berikutnya adalah `RESULT: ALL CLAIMS MATCH`.

7. Periksa exit code. Nol berarti semua klaim cocok. Satu berarti ada pemeriksaan yang gagal.

## Hasil yang diharapkan

Blok terukur muncul lebih dulu. Setiap pemeriksaan mencetak `OK`. Baris ringkasan berbentuk `checks=N passed=N failed=0`, diikuti `RESULT: ALL CLAIMS MATCH`. Proses keluar dengan kode 0.

Nilai `N` persisnya bergantung pada checkout engine. Gate menghitung pemeriksaan yang benar-benar dijalankan, jadi jangan mengharapkan jumlah baris yang tetap. Bacalah bentuk keluarannya, bukan jumlah yang dihafal.

## Troubleshooting

| Gejala | Penyebab | Solusi |
| --- | --- | --- |
| `FATAL: engine source not found` dan exit code 2 | Checkout engine tidak ada di jalur default | Atur `ENGRIX_REPO` ke jalur checkout yang sebenarnya lalu jalankan ulang, atau pindahkan checkout ke jalur default |
| Baris `FAIL` dengan detail | Halaman yang dipublikasikan tidak cocok dengan engine | Baca label dan detailnya, cari halaman yang mengutip klaim itu, lalu perbarui di kedua edisi |
| Traceback `ImportError` dari bootstrap engine | Checkout engine tidak lengkap atau virtualenv-nya tidak ada | Lengkapi checkout atau buat virtualenv, lalu jalankan ulang gate |
| Kegagalan yang terlihat basi, misalnya selisih jumlah | Engine berubah dan halaman tidak ikut | Perbarui halaman yang mengutip dalam commit yang sama dengan perubahan engine, di kedua edisi |

## Lihat juga

- [Standar dokumentasi](../../DOCS-STANDARD.md)
- Keputusan "pintu klaim memutuskan angka" (ADR-0017, edisi Inggris dan Indonesia) — ketika prosa dan ukuran berbeda, gate yang menang
- [Memverifikasi satu klaim](../../tutorials/id/verifikasi-satu-klaim.md)
