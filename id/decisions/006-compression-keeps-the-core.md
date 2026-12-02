# ADR-006 — Pemadatan yang Mempertahankan Inti (Desain Memory)

**Status:** Diterima

Catatan ini menjelaskan apa yang tetap dipegang agent saat percakapan tumbuh melewati batas yang bisa ditampung model.

## Masalah

Kebutuhan aslinya blak-blakan:

> *"Asisten yang bisa melakukan apa saja, jalan di mana saja, dan tidak pernah kehilangan konteks."*

Chat history sendirian gagal di titik ini. Ia membengkak sampai model kehilangan bagian awal di tengah-tengah, atau terpotong dan agent lupa task-nya sendiri. Lupa juga mengambil setidaknya lima bentuk: lupa fakta, lupa langkah sekarang, lupa apa yang sudah diverifikasi, lupa sesi lalu, dan lupa apa yang dibahas percakapan saudara.

## Solusi

Desainnya memperlakukan tidak pernah lupa sebagai sekumpulan store berlapis, masing-masing memegang satu jenis lupa. Semuanya mengikuti satu prinsip: padatkan agresif, tapi selalu pertahankan intinya.

| Jenis lupa | Store |
|---|---|
| Fakta yang dinyatakan dalam sesi | Ekstraksi fakta mekanis (nol halusinasi, difilter stopword) |
| Di mana saya di task ini | Blok posisi task yang disuntik di setiap turn model |
| Apa yang sudah dicek | State verifikasi dengan kesegaran, sehingga kesimpulan tidak bisa hidup lebih lama dari buktinya |
| Apa yang terjadi di sesi lalu | Indeks episode yang diformat saat dibutuhkan |
| Apa yang dibahas percakapan lain | Indeks topik berisi pointer; konten diambil dari vector store saat perlu |

Output tool panjang di history dipadatkan saat dibaca, bukan dihapus. Layer yang sama yang menambahkan pesan memiliki batas yang diterapkan saat history dibaca untuk model. Tampilan model tetap koheren, sementara database menyimpan rekaman penuh yang masih bisa ditampilkan UI.

Di dalam satu room task, konteks yang dilihat model mengecil seiring chat makin dalam. Inti task-nya tetap ada di depan model.

Store verifikasi adalah bagian yang paling sering dilewatkan desain memory lain. Agent yang mengingat kesimpulan tapi tidak mengingat buktinya akan mengulang kesimpulan basi. Karena itu rekaman apa yang sudah dicek juga diperlakukan sebagai memory, dengan sinyal kebasian alih-alih centang permanen.

## Konsekuensi

- Agent di jam keempat masih membawa kerangka task-nya di depan mata setiap turn.
- Memori hasil halusinasi ditekan secara struktural. Fakta hanya masuk lewat ekstraksi mekanis, tidak pernah lewat model yang merangkum dirinya sendiri dengan bebas.
- Pengalaman lintas sesi menumpuk. Task baru mulai dengan lebih banyak konteks karena ringkasan task lalu hanya berjarak satu retrieval.
- Biaya pemadatan saat-baca adalah dua tampilan atas sesi yang sama: rekaman penuh dan tampilan model yang terpadatkan. Keduanya jujur pada tingkat kesetiaan yang berbeda. Artinya, debugging atas apa yang dilihat model harus membaca tampilan terpadatkan, bukan database.
