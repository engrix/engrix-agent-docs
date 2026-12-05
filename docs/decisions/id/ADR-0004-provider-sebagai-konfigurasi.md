# ADR-0004 — Provider Sebagai Konfigurasi, Bukan Kode

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Model provider terus berubah. Endpoint baru, nama model baru, skema auth baru, dan opsi reasoning effort baru datang tanpa pemberitahuan. Kalau provider di-hardcode, setiap perubahan itu jadi perubahan kode: review, redeploy, dan risiko ke seluruh engine hanya untuk mengganti nama endpoint.

## Opsi yang dipertimbangkan

### Opsi A — Provider di kode
- plus: semua setelan terlihat di satu modul dan bisa divalidasi saat compile
- minus: setiap perubahan endpoint atau daftar model menyentuh kode dan memicu redeploy

### Opsi B — Provider di YAML
- plus: perubahan provider jadi penyuntingan file, tanpa perubahan kode
- minus: kesalahan YAML baru terlihat saat registry dimuat, bukan saat build

## Keputusan

Setiap provider adalah file YAML. `models.py:56` menyatakan "SUMBER KEBENARAN: folder yaml/ di root project". `_load_registry()` di `models.py:125-215` memindai `yaml/*.yaml`, melewati file yang diawali garis bawah, dan mengabaikan model dengan `enabled: false`. Ada dua belas file YAML provider aktif.

Registry yang dimuat itu diekspos sekali lewat `GET /api/models` di `transport/routes/catalog.py:51-53`. Frontend tidak membaca file YAML sendiri. Model picker dan jalur request di engine keduanya membaca registry yang sama, sehingga tidak bisa berbeda pendapat.

## Konsekuensi

### Jadi lebih baik
- Menambah atau memensiunkan provider berarti menyunting file YAML
- Opsi per model seperti reasoning effort adalah data, bukan kode UI
- Picker merender apa pun yang dideklarasikan registry

### Jadi lebih sulit
- Perubahan setelan baru tersedia setelah engine memuat ulang registry
- File YAML perlu disiplin nama dan format, karena file dengan awalan garis bawah sengaja dilewati
- Validasi terjadi saat runtime, sehingga kesalahan konfigurasi perlu dibaca dari log engine

## Lihat juga

- [ADR-0001 — Satu Proses Melayani Semua](ADR-0001-satu-proses-melayani-semua.md)
- [ADR-0003 — Registry Tool yang Eksplisit dan Terverifikasi](ADR-0003-registry-tool-yang-eksplisit.md)
