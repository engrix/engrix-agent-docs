# ADR-004 — Provider Sebagai Konfigurasi, Bukan Kode

**Status:** Diterima

Catatan ini menjelaskan di mana sebuah model provider didefinisikan, dan apa saja yang boleh disentuh oleh perubahan provider.

## Masalah

Model provider terus berubah. Endpoint baru, nama model baru, skema auth baru, dan opsi reasoning effort baru datang tanpa pemberitahuan. Provider yang di-hardcode membuat setiap perubahan seperti itu menjadi perubahan kode: review, redeploy, dan risiko ke seluruh engine hanya untuk mengganti nama sebuah endpoint.

## Solusi

Setiap provider adalah file YAML. Base URL, alur auth, daftar model, dan kapabilitas per model seluruhnya tinggal di konfigurasi, termasuk opsi reasoning effort yang bersarang.

Engine memuat registry saat startup dan mengekspos hasilnya ke UI lewat satu API. Frontend tidak pernah membaca file konfigurasi itu sendiri, sehingga sumber kebenarannya tepat satu.

## Konsekuensi

- Menambah atau memensiunkan provider berarti menyunting file YAML, tanpa perubahan kode.
- Model picker di UI dan jalur request di engine tidak bisa berbeda pendapat. Keduanya membaca registry yang sama.
- Opsi per model seperti level reasoning effort adalah data, bukan kode UI. Picker merender apa pun yang dideklarasikan YAML.
