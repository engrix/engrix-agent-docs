# Apa yang Salah pada Agent Ini

Halaman ini mendaftar cara agent bisa salah dengan percaya diri, dan apa yang benar-benar diukur engine untuk masing-masing cara. Isinya memisahkan pemeriksaan yang ada dari yang belum ada. Daftar kedua lebih panjang.

## Kenapa halaman ini ada

Model bahasa menghasilkan teks yang lancar, terlepas dari ada bukti atau tidak. Jawaban benar dan jawaban karangan disampaikan dengan nada yang sama. Agent tidak punya sensor internal yang melaporkan mana yang baru saja ia hasilkan.

Sifat itu bukan bug yang bisa ditambal sekali. Itu bahan dasar sistemnya. Satu-satunya respons yang berguna adalah mengukur sumbernya dan memberi label pada keluarannya, dan itulah yang dijelaskan bagian-bagian berikut.

## Data training punya tanggal

Bobot model terkunci pada saat training. Dunia terus bergerak. Agent yang menjawab hanya dari bobotnya menjelaskan dunia yang sudah berubah, dan melakukannya dengan keyakinan yang sama seperti pada hari bobot itu dibekukan.

Engine tidak punya mekanisme yang membuat model sadar batas tanggalnya. Yang dimiliki adalah retrieval: `web_search`, `extract_knowledge_base`, dan `search_past_sessions` memasukkan teks terkini ke context window. Itu mengubah apa yang bisa dilihat model. Itu tidak mengubah apa model itu sendiri.

Perbedaan ini penting saat membaca klaim soal kemampuan. Retrieval memperluas bahan yang bisa dinalar model. Retrieval tidak menaikkan batas kemampuan bernalarnya. Model yang salah membaca satu sumber akan salah membaca sepuluh sumber dengan cara yang sama, dan punya sepuluh sumber tidak memperbaiki kesalahan baca itu.

## Sumber kedua bukan pendapat kedua

Engine menggolongkan setiap sumber yang diambil ke salah satu dari empat kelas, di `agent/claim_card.py::build_claim_cards()`:

| Kelas | Diberikan saat | Artinya |
|---|---|---|
| `primary` | Domain berakhiran `.gov`, `.edu`, atau `.go.id` | Penerbit institusional |
| `kb` | Dokumen berasal dari knowledge base lokal | Sudah pernah diambil, bukan sumber independen |
| `secondary` | Domain lain yang bisa diresolusi | Semua sisanya |
| `unknown` | Tidak ada domain yang bisa diresolusi | Provenance tidak diketahui |

Penggolongnya adalah uji akhiran domain. Ia membaca alamat halaman dan tidak membaca apa pun selain itu. Ia tidak membaca halamannya.

Dua halaman dokumentasi di `openai.com` dan `platform.openai.com` adalah dua domain, satu penerbit, dan satu sudut pandang. Penggolong mengembalikan `secondary` untuk keduanya, karena keduanya berakhiran domain biasa. Menghitungnya sebagai independen adalah kesalahan, dan kode saat ini menghitungnya begitu.

## Apa yang diukur engine hari ini

`agent/epistemic.py::_score_agreement()` mengubah kartu yang sudah digolongkan menjadi satu label yang ditampilkan antarmuka sebagai badge. Fungsi itu punya empat kemungkinan hasil dan satu fallback:

| Label | Diberikan saat |
|---|---|
| `undated` | Tidak ada kartu yang membawa tanggal terbit |
| `corroborated` | Dua domain berbeda atau lebih, dan minimal satu kelas diketahui |
| `vendor-echo` | Semua kartu satu domain, atau satu kelas mencakup 80 persen kartu |
| `unverified` | Fallback saat tidak ada kondisi di atas yang terpenuhi |

Label ditempelkan ke keluaran pencarian oleh `attach_epistemic()` dan sampai ke antarmuka lewat `EpistemicScore` di `frontend/src/types/events.ts`.

Saya menjalankan fungsi itu terhadap empat masukan untuk melihat apa yang benar-benar dikembalikannya. Hasil di bawah berasal dari modulnya sendiri, bukan dari membaca kodenya:

| Masukan | Label yang keluar | Alasan yang diberikan |
|---|---|---|
| Dua domain, keduanya bertanggal 2015 | `corroborated` | "2 independent domains discuss the same topic." |
| `openai.com` dan `platform.openai.com` | `corroborated` | "2 independent domains discuss the same topic." |
| Satu domain vendor dan satu blog | `corroborated` | "2 independent domains discuss the same topic." |
| Dua domain, tanpa tanggal | `undated` | "No sources with a detectable publication date." |

## Dua cacat di lapisan skor

Cacat pertama adalah cabang mati. `agent/epistemic.py` mendokumentasikan label `stale` di docstring dan di tabel tampilannya, dan tidak ada satu baris pun yang pernah memberikannya. Rantai `elif` di baris 54 sampai 65 hanya menetapkan `undated`, `corroborated`, `vendor-echo`, atau `unverified`. Kata `stale` hanya muncul di kamus tampilan pada baris 71. Sumber yang terbit tahun 2015 dinilai hanya dari jumlah domain, sehingga dua domain lama mengembalikan `corroborated`.

Cacat kedua adalah uji independensinya. Pemeriksaannya adalah `len(unique_domains) >= 2`, yang menghitung hostname. Hostname bukan penerbit. Vendor yang menerbitkan benchmark-nya sendiri di tiga subdomain menghasilkan tiga domain, satu penerbit, dan label `corroborated`. Label yang justru dibangun untuk ditahan adalah kasus yang tidak bisa dideteksinya.

Kedua cacat itu berada di file yang dicatat `docs/RECONSTRUCTED.md` sebagai tingkat keyakinan paling rendah: aslinya hilang dari backup dan dibangun ulang dari titik panggil, dan file itu menyatakannya sendiri di header-nya. Ambang skornya adalah tebakan yang dicatat sebagai tebakan.

## Yang tidak dilakukan engine

Tidak ada komponen di engine yang melakukan pemeriksaan berikut. Masing-masing adalah mode kegagalan nyata yang tidak bisa diungkapkan label saat ini.

| Mode kegagalan | Kenapa label sekarang tidak bisa mengungkapkannya |
|---|---|
| Identitas penerbit | Dua domain milik satu perusahaan tidak terdeteksi. Penggolong membaca akhiran, bukan kepemilikan |
| Kemutakhiran | Usia tidak pernah dibandingkan dengan pertanyaannya. Sumber 2015 benar untuk pertanyaan sejarah dan salah untuk pertanyaan terkini, dan penilai tidak pernah melihat pertanyaannya |
| Jenis dokumen | Siaran pers, paper, benchmark vendor, dan posting forum semuanya tergolong `secondary` |
| Klaim versus opini | Posting blog yang menyatakan sebuah model tercepat dan tabel benchmark yang menunjukkannya diperlakukan sama |
| Kontradiksi | Dua sumber yang bertentangan tidak ditandai. Keduanya masuk hitungan domain, sehingga kontradiksi bisa menaikkan label |
| Kontaminasi data training | Klaim yang berulang karena sumbernya menyalin satu asal tidak dibedakan dari klaim yang diverifikasi berkali-kali secara mandiri |

## Kelas sumber yang seharusnya ada

Klaim soal benchmark dan kemampuan butuh pembagian yang lebih kasar daripada `primary` dan `secondary`. Pembagian yang berguna adalah menurut siapa yang menghasilkan buktinya dan apa yang ia dapat darinya:

| Kelas | Penghasil | Yang harus diasumsikan pembaca |
|---|---|---|
| Vendor | Perusahaan yang menjual modelnya | Ujinya dipilih oleh pihak yang diuji |
| Independen | Lab atau peneliti tanpa kepentingan | Metodenya diterbitkan, hasilnya bisa direproduksi |
| Komunitas | Pengguna yang menjalankan ujinya sendiri | Cakupannya tidak merata, pemilihan bersifat swalapor |
| Turunan | Agregator yang mengutip ketiga kelas di atas | Setiap kesalahan di hulu diwarisi tanpa suara |

Klaim yang hanya hidup di kolom vendor adalah klaim pemasaran. Klaim yang muncul di ketiga kolom dengan angka yang sama adalah pengukuran. Engine saat ini meruntuhkan keempat kolom itu menjadi `secondary`.

## Bias yang bukan berasal dari sumber

Bagian di atas memperlakukan kesalahan sebagai sifat bahan yang dibaca agent. Sebagian besar kesalahan bukan begitu. Model bisa membaca sepuluh sumber yang benar dan tetap menghasilkan jawaban salah, karena kegagalannya terjadi saat ia menimbang sumber-sumber itu.

| Bias | Bentuk kemunculannya | Diukur engine |
|---|---|---|
| Kesepakatan | Model cenderung membenarkan apa yang dinyatakan owner, terutama bila dinyatakan dengan yakin | Tidak |
| Frekuensi | Klaim yang sering berulang di data training lebih wajar dihasilkan daripada kebenaran yang langka, sehingga miskonsepsi populer bertahan melewati retrieval | Tidak |
| Kalibrasi | Menanyakan seberapa yakin model mengembalikan angka yang ia hasilkan, bukan tingkat kesalahan yang terukur | Tidak |
| Konsistensi diri | Mengambil sampel satu model berkali-kali lalu memakai mayoritas mengukur kesepakatan internal, bukan kebenaran | Tidak |
| Penjangkaran | Sumber pertama yang diambil membentuk cara sumber berikutnya dibaca, sehingga urutan retrieval mengubah jawaban | Tidak |
| Seleksi | Pencarian mengembalikan yang berperingkat, bukan yang representatif. Lima hasil adalah sampel peringkat, bukan sampel literatur | Sebagian, lewat hitungan domain |

Tidak satu pun dari ini diperbaiki oleh retrieval yang lebih baik. Retrieval mengubah masukan. Bias-bias ini berada di bagian yang membaca masukan itu.

## Artinya bagi pembaca repositori ini

Badge pada hasil pencarian adalah hitungan domain, bukan putusan kebenaran. Badge itu bisa memberi tahu bahwa beberapa hostname menyebut hal yang sama. Badge itu tidak bisa memberi tahu apakah mereka independen, mutakhir, atau sedang menjelaskan pengukuran alih-alih mengulang klaim.

Ringkasan jujurnya: engine mengukur provenance secara lemah dan tidak mengukur independensi sama sekali. Kesenjangan itu didokumentasikan di sini karena sistem yang menyembunyikan batas epistemiknya sedang membuat klaim yang tidak bisa ia dukung. Pekerjaan ini tercatat di bagian roadmap.

## Bacaan terkait

- [Memori berlapis](memory.md) menjelaskan apa yang disimpan agent antar sesi dan bagaimana kemutakhiran fakta tersimpan dilacak.
- [Sub-agent](subagents.md) menjelaskan penghitung bukti yang memutuskan apakah laporan anak dipercaya.
- [Alur satu turn](flow.md) menunjukkan di mana retrieval masuk ke loop dan di mana badge ditempelkan.
