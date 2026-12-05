# Kebijakan keamanan

## Ruang lingkup repo ini

Repo `engrix/engrix-agent-docs` mempublikasikan dokumentasi dan satu skrip verifikasi, `scripts/verify_docs_claims.py`. Skrip itu membaca source engine secara lokal, mengukur fakta, lalu membandingkannya dengan angka di halaman. Skrip bersifat read-only terhadap engine dan hanya mencetak hasil serta keluar dengan kode tertentu.

Tidak ada layanan produksi di sini. Tidak ada kode engine yang bisa dieksekusi di repo ini. Karena itu, kebijakan ini berbicara tentang kebocoran informasi dan integritas dokumentasi, bukan tentang patch server.

## Cara melaporkan

Gunakan dua jalur ini:

1. Private vulnerability reporting untuk repo `engrix/engrix-agent-docs` di GitHub.
2. Email ke `engrix@users.noreply.github.com`.

Jangan buka issue publik untuk menempelkan kredensial, detail privat, atau bukti kerentanan.

Mesin Engrix Agent berada di repo privat `engrix/engrix-agent` dan **tidak** tercakup oleh proses disclosure repo ini. Masalah keamanan pada mesin dilaporkan ke owner yang sama lewat email di atas, atau lewat kanal sendiri dari repo privat itu bila tersedia. Tidak ada kanal publik lain yang diumumkan untuk proyek ini.

## Yang termasuk

- Kredensial, token, kunci, atau secret yang tidak sengaja masuk ke halaman atau file repo ini.
- Detail internal mesin privat yang tidak sengaja dipublikasikan di sini.
- Perubahan pada `scripts/verify_docs_claims.py` yang membuat check gagal mendeteksi ketidaksesuaian nyata, misalnya check yang dilemahkan, dihapus, atau dibuat selalu lolos.
- Perubahan berbahaya pada gate atau dokumentasi: menyisipkan instruksi yang menyesatkan, mempublikasikan angka palsu, atau memasukkan kode yang dieksekusi saat kontributor menjalankan skrip.

## Yang tidak termasuk

- Kerentanan pada mesin privat yang dilaporkan lewat repo publik ini. Laporkan langsung ke owner.
- Keluhan gaya penulisan, pilihan kata, atau typo. Itu perubahan dokumentasi biasa.
- Perbedaan pendapat tentang desain arsitektur yang sudah didokumentasikan.
- Laporan yang hanya berisi "ada masalah" tanpa menunjukkan bagian yang bisa dicek.

## Yang tidak dilaporkan

Jangan kirim laporan keamanan untuk hal di bawah ini:

- Angka yang berubah karena engine diperbarui dan halaman belum disesuaikan. Itu kerjaan `scripts/verify_docs_claims.py`, bukan insiden keamanan.
- Halaman yang tidak bisa dibuka karena link salah. Buka issue biasa.
- Pertanyaan cara menjalankan gate. Lihat `.github/CONTRIBUTING.md`.
- Permintaan agar source engine privat dipublikasikan. Source itu sengaja tidak ada di sini.

## Ekspektasi respons

Repo ini dirawat oleh satu orang. Tidak ada SLA berjam-jam dan tidak ada janji yang tidak bisa ditepati. Yang bisa diharapkan:

- Owner mengonfirmasi penerimaan laporan begitu sempat membacanya.
- Owner menilai apakah laporan masuk ruang lingkup di atas, lalu meminta detail tambahan bila perlu.
- Untuk temuan yang terbukti, owner memperbaiki repo ini dan menghapus data yang sensitif dari riwayat yang bisa diakses publik.
- Untuk laporan yang bukan insiden keamanan, owner memberi penjelasan singkat dan arah yang tepat.

## Disclosure

Jangan membuka detail ke publik sebelum owner memberi tahu bahwa perbaikan sudah dilakukan atau bahwa laporan ditutup. Bila laporan ternyata bukan keamanan, owner bisa mengarahkan pembahasan ke issue publik.

## Aturan untuk kontributor

Jangan menambahkan detail internal baru tentang mesin privat ke halaman yang dipublikasikan. Ini mencakup endpoint, alamat internal, konfigurasi privat, kredensial, dan data pribadi. Fakta yang sudah dipublikasikan di repo ini memang sengaja dibuka — itu isi produk — tetapi itu bukan izin untuk menambah yang belum ada.
