# ADR-0014 — Pindai Kosong Adalah Kegagalan, Bukan Lolos

**Status:** Accepted
**Tanggal:** 2026-11-04
**Keputusan oleh:** engrix

## Konteks

Dua gate di repo ini sempat berbulan-bulan melaporkan sukses sambil memindai nol file. Yang satu punya flag quiet ganda yang menekan baris ringkasan yang sedang ia parsing. Yang lain punya pola path yang tidak pernah cocok dengan tata letak repo. Keduanya keluar dengan exit code sukses, dan tidak ada yang menyadari bahwa tidak ada yang diperiksa.

Tanpa temuan dan tidak memindai apa pun terlihat identik kalau satu-satunya output adalah exit code. Ini bukan masalah registrasi tool; ini masalah cara gate menyatakan dirinya berhasil.

## Opsi yang dipertimbangkan

### Opsi A — Gate gagal hanya saat ada temuan
- plus: implementasi paling sederhana dan gate jarang mengganggu
- minus: pemindaian yang salah arah selalu terlihat hijau

### Opsi B — Gate gagal saat tidak memindai apa pun
- plus: kegagalan konfigurasi terangkat segera
- minus: gate perlu membedakan antara "tidak ada masalah" dan "tidak ada yang diperiksa"

## Keputusan

Gerbang yang tidak memindai apa pun harus gagal. Kedua gate yang terdampak kini memperlakukan pemindaian kosong sebagai kegagalan. Aturannya ditulis sebagai known issue dengan perintah verifikasinya sendiri, supaya pembaca bisa membuktikan gate benar-benar melihat sesuatu.

Keputusan ini berdiri sendiri dan terpisah dari [ADR-0003](ADR-0003-registry-tool-yang-eksplisit.md). ADR-0003 mengatur paritas registrasi tool; ADR ini mengatur syarat minimum agar sebuah gate boleh dibilang berjalan.

## Konsekuensi

### Jadi lebih baik
- Gate yang salah arah tidak lagi bisa hijau secara diam-diam
- Exit code kembali bermakna sebagai penanda bahwa pemeriksaan benar-benar terjadi
- Aturan ini bisa dipakai ulang untuk gate lain di luar dua kasus awal

### Jadi lebih sulit
- Gate perlu menulis jumlah item yang dipindai ke dalam keluaran atau log
- Konfigurasi path yang berubah sah bisa memicu kegagalan sampai polanya diperbarui
- Pembaca perlu membedakan kegagalan karena temuan dari kegagalan karena nol pemindaian

## Lihat juga

- [ADR-0003 — Registry Tool yang Eksplisit dan Terverifikasi](ADR-0003-registry-tool-yang-eksplisit.md)
- [ADR-0017 — Pintu Klaim yang Memutuskan Angka](ADR-0017-pintu-klaim-memutuskan-angka.md)
