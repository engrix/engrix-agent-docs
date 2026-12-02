# ADR-003 — Registry Tool yang Eksplisit dan Terverifikasi

**Status:** Diterima

Catatan ini menjelaskan bagaimana sebuah tool didaftarkan, dan bagaimana build menyadari saat satu titik registrasi terlewat.

## Masalah

Registrasi tool berbasis konvensi gagal tanpa suara. Lima insiden terpisah membuat satu kategori tool hilang dari jangkauan agent karena satu import paket terlupa. Tidak ada yang crash. Tool-nya berhenti ada bagi model.

Hilang tanpa suara sulit disadari. Agent baru gagal saat sebuah task membutuhkan tool yang hilang itu, dan kegagalannya tampak seperti kesalahan task alih-alih kesalahan registrasi.

## Solusi

Registrasi bersifat eksplisit di empat titik tetap, dan checker paritas yang berjalan memakai registry hidup mengubah kontraknya menjadi test.

1. Modul tool mendefinisikan fungsi dengan docstring yang dibaca model.
2. Definisi kategori mencantumkan nama tool-nya.
3. Router mengenal kategorinya.
4. `__init__` paket mengimpor modul itu untuk registrasi efek samping.

Checker paritas (`scripts/check_registry_sync.py`) membandingkan keempat lapis terhadap registry hidup saat runtime. Ia melaporkan ghost (didefinisikan tapi tidak pernah ter-register), tool hilang, tool tanpa kategori, dan duplikat.

`scripts/check_contracts.py` memperluas disiplin yang sama ke literal kategori, subdomain, dan set always-on. Modul itu juga membawa self-test yang membuktikan gate-nya bisa gagal.

## Konsekuensi

- Pertanyaan "kenapa agent tidak bisa memakai X?" menjadi pertanyaan yang bisa dicek dengan satu perintah, bukan penelusuran import manual.
- Lima kegagalan historis itu tidak bisa terulang diam-diam. Semuanya akan menyalakan cek paritas begitu terjadi.
- Tool baru menuntut empat titik disentuh. Itu menambah pekerjaan per tool, tetapi menggantikan sesi debugging berulang yang masing-masing lebih mahal daripada empat edit itu.

## Bagian yang butuh waktu lebih lama untuk dipelajari

Protokol empat titik menangkap titik wiring yang terlupa. Ia tidak menangkap gate yang mengukur nol.

Dua gate di repo ini sempat berbulan-bulan melaporkan sukses sambil memindai nol file. Yang satu punya flag quiet ganda yang menekan baris ringkasan yang sedang ia parsing. Yang lain punya pola path yang tidak pernah cocok dengan tata letak repo.

Pelajaran itu berlaku di luar proyek ini: tidak ada temuan dan tidak memindai apa pun terlihat identik kalau satu-satunya output adalah exit code. Kedua gate sekarang memperlakukan pemindaian kosong sebagai kegagalan, dan aturannya ditulis sebagai known issue dengan perintah verifikasinya sendiri.
