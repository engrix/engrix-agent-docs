# ADR-009 — Sub-agent Dinilai dari Bukti, Bukan dari Laporannya Sendiri

**Status:** Diterima

Catatan ini menjelaskan apa yang dipercaya proses parent saat child agent mengembalikan ringkasan.

## Masalah

Pekerja paralel menarik karena satu alasan: throughput. Ia berbahaya karena satu alasan: parent tidak bisa melihat apa yang terjadi.

Child mengembalikan ringkasan, yaitu output model yang dihasilkan setelah kejadian dan tidak membawa otoritas apa pun. Ringkasan yakin atas pekerjaan yang tidak pernah terjadi tidak bisa dibedakan dari ringkasan yakin atas pekerjaan yang benar-benar terjadi, kecuali ada sesuatu yang mekanis di antara keduanya.

Desain naif, yaitu spawn child lalu percaya teksnya, mengubah belum terverifikasi menjadi terverifikasi dalam satu langkah. Untuk agent yang memeriksa klaimnya sendiri, langkah itu justru menghapus pemeriksaannya. Keuntungan throughput tidak berarti apa-apa kalau parent tidak lagi bisa membedakan task yang selesai dari task yang hanya diceritakan.

## Solusi

Tiga keputusan mengikuti, masing-masing menutup satu jalur kegagalan di atas.

**1. Pool tool adalah kontrak, bukan warisan.** Child tidak mendapat laci parent. Ia mendapat divisi, salah satu dari tiga belas kontrak bernama, yang masing-masing menyatakan core tool, backup tool, dan status read-only. Divisi read-only dipagari per tool di host dan bukan diminta lewat prompt, karena pagar di level prompt bisa diabaikan.

**2. Setiap run diukur.** `subagent/evidence.py` mengagregasi apa yang dilakukan run itu: panggilan tool, panggilan bertipe verifikasi, keberhasilan, edit, dan iterasi. Modul itu lalu menurunkan verdict dari penghitungnya. Child yang punya panggilan tool tapi tanpa verifikasi membawa penanda belum terverifikasi yang eksplisit ke konteks parent. Child yang tidak menghasilkan panggilan tool sama sekali dilaporkan begitu, bukan dirangkum sebagai selesai.

**3. Bentuk report-nya tetap.** `subagent/report_form.py` mendefinisikan field-nya. Parent membaca handback terstruktur plus statistik mekanis, sehingga dua puluh child bisa dibandingkan tanpa membaca ulang dua puluh esai. Perbedaan antara run yang terverifikasi dan run yang ditulis dengan yakin muncul di datanya, bukan disimpulkan dari nadanya.

Dua filter duduk di jalur pulang. `redact_secrets()` membuang string berbentuk kredensial, dan deteksi baris injeksi membuang instruksi yang datang dari halaman yang dibaca child. Child yang disuruh situs web untuk melaporkan sukses adalah child yang gagal. Parent memperlakukan output itu sebagai data dan tidak mengikutinya sebagai instruksi.

## Konsekuensi

- Delegasi paralel menjadi bisa dipakai untuk pekerjaan yang hasilnya akan ditindaklanjuti parent, bukan hanya untuk draft.
- Sebagian child memang sah mengembalikan nol bukti. Run riset read-only dilabeli belum terverifikasi secara desain alih-alih lolos diam-diam. Labelnya akurat, dan label itu tidak memblokir run-nya.
- Kontrol admission termasuk dalam keputusan yang sama. Plafon konkurensi global dan pagar RAM dievaluasi per task di dalam loop, bukan sekali per panggilan. Satu kali evaluasi akan meloloskan batch pertama tanpa syarat, dan di situlah batch lima puluh task menjatuhkan mesin.
- Biayanya adalah upacara: kontrak yang harus dinyatakan, bukti yang harus dihitung, bentuk report yang harus diisi. Dibayar sekali per subsistem, biaya itu menyelamatkan parent dari memverifikasi ulang tiap child dengan tangan.
