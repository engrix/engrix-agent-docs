# Cara mengusulkan rekaman keputusan

Tambahkan rekaman keputusan yang memenuhi standar repo dan muncul di peta dokumen.

## Prasyarat

- Baca bagian 4 dari [standar dokumentasi](../../DOCS-STANDARD.md).
- Ketahui nomor ADR kosong berikutnya. Daftar rekaman di `docs/decisions/id/` untuk menemukannya.

## Langkah

1. Pilih nomor kosong berikutnya di `docs/decisions/id/`. Nomor memakai empat digit, tidak pernah dipakai ulang, dan rekaman tidak pernah dihapus.

2. Buat file di `docs/decisions/id/`. Namai dengan `ADR-`, lalu nomor empat digit, tanda hubung, dan judul pendek kebab-case, diakhiri `.md`. Rekaman `ADR-0001-satu-proses-melayani-semua.md` yang sudah ada menunjukkan polanya.

3. Isi bagian wajib dengan urutan ini: Status, Tanggal, Keputusan oleh, Konteks, Opsi yang dipertimbangkan, Keputusan, Konsekuensi, dan Lihat juga. Pakai nama bagian persis seperti di standar.

4. Tulis sekurangnya dua opsi di bawah Opsi yang dipertimbangkan. Beri tiap opsi satu plus dan satu minus.

5. Tulis Konsekuensi dengan dua daftar. Beri label "Jadi lebih baik" pada satu daftar dan "Jadi lebih sulit" pada daftar lainnya. Kedua daftar tidak boleh kosong.

6. Simpan satu keputusan per file. Kalau rekaman memuat dua keputusan, pecah menjadi dua file dengan dua nomor yang berbeda.

7. Cerminkan rekaman itu ke `docs/decisions/en/`. Pakai nomor yang sama, tanggal yang sama, nilai status yang sama, dan angka yang identik di kedua edisi. Yang boleh berbeda hanya slug judul.

8. Tambahkan rekaman ke `docs/index.md` di bawah Decisions dengan satu kalimat yang menyatakan apa yang diputuskan.

9. Jalankan pemeriksaan struktural dari root repo:

   ```powershell
   python scripts/check_docs_structure.py
   ```

10. Perbaiki semua temuan sebelum membuka pull request.

## Hasil yang diharapkan

Pemeriksaan struktural lolos tanpa temuan. Rekaman baru muncul di peta di bawah Decisions. Cermin edisi Inggrisnya memakai nomor, tanggal, dan status yang sama.

## Troubleshooting

| Gejala | Penyebab | Solusi |
| --- | --- | --- |
| Pemeriksaan melaporkan bagian yang hilang | Nama bagian tidak cocok dengan standar | Ganti nama bagian itu dengan nama persis dari bagian 4 standar |
| Pemeriksaan melaporkan kedua edisi berbeda | Angka atau tanggal melenceng antaredisi | Bandingkan kedua file field demi field dan samakan di kedua edisi |
| Pemeriksaan melaporkan tautan rusak | Nama file target salah | Perbaiki nama file di tautan lalu jalankan ulang pemeriksaan |

## Lihat juga

- [Standar dokumentasi](../../DOCS-STANDARD.md)
- [ADR-0001: satu proses melayani semuanya](../../decisions/id/ADR-0001-satu-proses-melayani-semua.md)
