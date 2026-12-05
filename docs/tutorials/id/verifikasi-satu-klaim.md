# Memverifikasi satu klaim

Dalam tutorial ini kita memverifikasi satu angka yang dipublikasikan dengan tangan, lalu mengonfirmasinya dengan gate. Kita memakai jumlah tool terdaftar sebagai satu-satunya skenario. Kita berakhir pada satu hasil: kedua angka cocok dan gate melaporkan keberhasilan.

## Skenario

Halaman referensi mempublikasikan jumlah tool terdaftar. Engine mematok jumlah yang diharapkan di satu konstanta. Kita membaca keduanya, menjalankan gate, lalu membandingkannya. Kita tidak mengubah apa pun.

## Langkah

### Langkah 1

Kita membuka [referensi sistem tool](../../reference/id/sistem-tool.md). Kita menemukan jumlah tool terdaftar di paragraf pembuka dan di baris aritmetika. Kita mencatat angka itu.

### Langkah 2

Kita membuka file engine `backend/src/engrix/tools/registry_check.py`. Kita menemukan konstanta `EXPECTED_REGISTRY_COUNT`. Komentar di atasnya mencatat jejak nilai pin sebelumnya. Kita mencatat bahwa konstanta itu adalah kontrak yang dipatok, bukan ukuran langsung. Nilainya berubah hanya kalau seseorang menyunting file itu.

### Langkah 3

Kita menjalankan gate dari root repo:

```powershell
python scripts/verify_docs_claims.py
```

Kita mencari label di keluaran yang melaporkan jumlah tool terdaftar. Gate menurunkan nilai itu dari registry hidup. Gate tidak membaca konstanta dan tidak membaca halaman.

### Langkah 4

Kita membandingkan angka dari Langkah 1 dengan nilai terukur dari Langkah 3. Dalam skenario ini keduanya sama. Konstanta yang dipatok di Langkah 2 cocok dengan keduanya.

### Langkah 5

Kita membaca baris terakhir keluaran gate. Baris itu bertuliskan `RESULT: ALL CLAIMS MATCH`. Kita memeriksa exit code dan melihat nol.

## Hasil yang diharapkan

Jumlah yang dipublikasikan dan jumlah terukur cocok. Setiap pemeriksaan mencetak `OK`. Gate mencetak `RESULT: ALL CLAIMS MATCH` dan keluar dengan kode 0.

## Yang tidak dibuktikan tutorial ini

Gate memeriksa angka-angka yang dikenalinya. Angka yang tidak dicek gate adalah angka yang tidak diverifikasi siapa pun. Sebelum mempublikasikan angka seperti itu, kita menambahkan pemeriksaan untuknya di `scripts/verify_docs_claims.py` atau kita menghapus klaimnya.

Konstanta yang dipatok juga bukan bukti. Ia adalah kontrak yang disunting manusia. Gate yang menurunkan nilai itu lagi dari source.

## Lihat juga

- [Cara menjalankan pintu klaim](../../how-to/id/jalankan-pintu-klaim.md)
- Keputusan "pintu klaim memutuskan angka" (ADR-0017, edisi Inggris dan Indonesia) — ketika prosa dan ukuran berbeda, gate yang menang
