# Roadmap

Setiap baris menyatakan apa yang ada hari ini dan apa yang belum. Tidak ada baris yang membawa tanggal pengiriman. Ini basis kode pribadi yang dirawat bertahap, jadi jadwal yang ditulis di sini hanya akan jadi tebakan yang disajikan sebagai komitmen.

## Yang sudah berjalan

| Item | Status | Posisinya sekarang |
|---|---|---|
| Loop agent inti, tool, memori | Terkirim | Dipakai harian |
| Sub-agent dengan pool tool terbatas per divisi | Terkirim | Tiga belas divisi, kendali penerimaan, bukti mekanis per run, resume pada anak yang selesai. Divisi read-only dipagari berdasarkan kelas tool, bukan berdasarkan path |
| Empat permukaan UI termasuk copilot desktop | Terkirim | Keempatnya dirender dari satu build. Shell desktop adalah pembungkus Electron tipis dengan always-on-top, hotkey global, tray, dan pengecualian tangkapan layar |
| Rekaman layar (tombol dan tool) | Terkirim | Tombol dalam aplikasi, dipakai merekam demo repositori ini |
| Paket portabel dan repositori cadangan | Terkirim | Launcher `engrix.exe` dan cadangan GitHub |
| Pemecahan transport | Terkirim | `main.py` adalah 515 baris perakitan aplikasi dengan satu rute catch-all. Lima puluh tiga handler rute lainnya ada di 13 modul domain di bawah `transport/routes/` |
| Gate kontrak pada tool dan rute | Terkirim | Paritas registry, kontrak kategori dan sub-domain dengan self-test, snapshot rute, sinkronisasi prompt-mirror, gate klaim docs |
| Mesin capture | Sebagian | `evaluation/capture.py` merekam apa yang dilihat dan dilakukan agent. Analisis di atas rekaman itu belum dibangun |
| ML untuk menutup celah informasi | Sebagian | Pembelajaran online di `ml/` ada. Tujuan pengurangan celah di bawah belum selesai |
| Overlay desktop lebih dalam | Sebagian | Copilot always-on-top terkirim. Interaksi lebih kaya dengan aplikasi host belum |
| COM Office sebagai tool | Belum mulai | Ekspor Excel, CSV, dan PDF tingkat file berjalan hari ini. Mengendalikan aplikasi Office yang hidup adalah pekerjaan terpisah |

## Posisi perawatan

Basis kode ini 124.485 baris Python backend di 335 file, ditambah 40.134 baris frontend di 112 file. Satu orang merawatnya. Rasio itu adalah batasan yang harus dihormati setiap rencana di bawah, dan itulah sebabnya sebagian defect yang diketahui dicatat alih-alih diperbaiki.

Keadaan sekarang jujur soal tiga hal.

Utang ukuran dibekukan, bukan dijadwalkan. Seratus lima modul melewati batas 400 baris yang ditetapkan repositori ini sendiri, dan yang terbesar 6.758 baris. Gate bentuk bersifat ratchet: ia memblokir pelanggar baru dan membiarkan pelanggar lama tumbuh. Memecah semuanya akan menghentikan seluruh pekerjaan lain untuk waktu lama, jadi utangnya dicatat di `scripts/repo_shape_baseline.json` tempat ia bisa dilihat dan diukur.

Sebagian lapisan keamanan terbuka dengan sengaja. API lokal tidak punya autentikasi, karena server menolak bind ke apa pun selain loopback dan pemeriksaannya ditegakkan di konfigurasi, bukan hanya didokumentasikan. Guard baca file kredensial dicabut dengan sengaja, dengan konsekuensinya ditulis di kepala modul. Ini bukan kelalaian. Ini pilihan yang sesuai untuk satu pengguna di satu mesin, dan akan menjadi defect di penerapan multi-pengguna.

Bug yang diketahui ada dan diperbaiki saat muncul. Portofolio yang mengklaim nol bug sedang mengklaim perangkat lunaknya belum pernah dipakai. [Keterbatasan yang diketahui](architecture/known-limitations.md) mencantumkan yang terukur dalam satu putaran audit, termasuk tiga tempat di mana dokumentasi menjelaskan mekanisme yang tidak diimplementasikan kode.

## Benchmark agent

Tidak ada kumpulan task held-out hari ini, jadi sistem tidak punya penyebut. Setiap klaim tentang kualitas agent sekarang hanya kesan. Ini celah terbesar di proyek ini, dan itu hal pertama yang ditangani rencana di bawah.

Jebakan yang harus dihindari adalah membangun benchmark yang mengukur hal yang salah. Kumpulan task yang ditulis orang yang sama yang menulis engine-nya, memakai task yang sudah terbukti dipecahkan engine, menghasilkan angka yang naik dan tidak berarti apa pun. Rancangannya harus bermusuhan dengan penulisnya sendiri.

| Tahap | Yang dihasilkan | Alasan urutannya di sini |
|---|---|---|
| Bekukan kumpulan task | Lima puluh sampai seratus task dengan hasil yang diharapkan tertulis lebih dulu, disimpan di repositori | Tanpa kumpulan tetap, setiap angka berikutnya tidak bisa dibantah |
| Bangun harness | Satu perintah yang menjalankan kumpulan itu, mencatat lulus atau gagal per task, dan menulis hasil yang bisa dibaca mesin | Benchmark yang butuh manusia menilai setiap run tidak akan dijalankan |
| Tetapkan baseline | Skor jujur pertama, termasuk task yang gagal dikerjakan agent | Baseline yang hanya mencantumkan keberhasilan adalah halaman pemasaran |
| Klasifikasi kegagalan | Setiap kegagalan ditandai penyebabnya: tool salah, retrieval salah, penalaran salah, menyerah, kehabisan waktu | Angkanya saja tidak memberi tahu apa yang harus diperbaiki |
| Iterasi terhadap holdout | Tuning di satu separuh, pelaporan di separuh lain | Tuning di seluruh kumpulan mengubah benchmark menjadi tes hafalan |

Empat sifat yang dibutuhkan kumpulan itu, masing-masing karena satu mode kegagalan tertentu:

- Task dengan jawaban yang bisa diperiksa. Task yang keberhasilannya soal penilaian tidak bisa dinilai skrip, dan benchmark yang butuh juri manusia tidak akan melebar melewati selusin run.
- Task yang mewajibkan tool. Kalau sebuah task bisa dijawab dari bobot model saja, itu mengukur modelnya, bukan agent-nya.
- Task yang sekarang gagal dikerjakan agent. Kumpulan yang sudah dilewati agent tidak mengukur apa pun setelah run pertama.
- Task yang tidak bisa dihafal. Kumpulan itu harus tetap di luar korpus retrieval apa pun yang bisa dicari agent, atau agent akan mengambil jawabannya alih-alih menurunkannya.

Keluaran pertama yang dituju adalah satu angka dengan interval kepercayaan yang dinyatakan, diterbitkan di halaman ini bersama tanggal run dan commit tempat ia diukur. Kalau angkanya rendah, ia diterbitkan pada nilai itu.

## Benchmark tool

Ada tool battery hari ini. `tests/test_tool_battery.py` menguji tool yang bisa jalan tanpa akun eksternal, dan itu satu-satunya pemeriksaan mekanis atas perilaku tool yang ada. Ia mengukur bahwa sebuah tool tidak crash. Ia tidak mengukur apakah tool-nya dipilih dengan benar, atau apakah agent pulih ketika tool gagal.

Tiga metrik belum ada, diurutkan berdasarkan seberapa besar dampaknya pada keputusan.

| Metrik | Yang dijawab | Yang dibutuhkan |
|---|---|---|
| Akurasi pemilihan tool | Diberi satu task, apakah agent memilih tool yang benar pada percobaan pertama | Pemetaan berlabel dari task ke tool yang dimaksud, yang bisa dibawa kumpulan task beku |
| Tingkat pemulihan | Ketika tool gagal, seberapa sering agent menemukan alternatif yang bekerja alih-alih mengulang panggilan yang sama | Klasifikasi kegagalan per panggilan, yang sudah dicatat tapi tidak pernah dinilai |
| Biaya per task berhasil | Berapa panggilan tool dan berapa token yang dihabiskan satu task selesai | Agregasi atas telemetri yang ada, tanpa instrumentasi baru |

Metrik pemulihan yang paling layak dibangun lebih dulu, karena kegagalan yang diukurnya paling sering terjadi dalam praktik. Tool yang error dan tool yang mengembalikan hasil kosong ditangani dengan cara yang sama hari ini, dan keduanya tidak dinilai. Engine menghitung kegagalan dan tidak mengklasifikasikannya, jadi ia tidak bisa membedakan timeout jaringan dari argumen yang salah.

Metrik keempat sengaja dikecualikan. Latensi tool mudah diukur dan sebagian besar mencerminkan layanan eksternalnya alih-alih rancangan tool-nya, jadi ia akan memeringkat tool berdasarkan API mana yang kebetulan dipanggil.

## Yang baru mendarat

| Perubahan | Artinya |
|---|---|
| Engine berhenti menjadi satu file entri raksasa | `main.py` adalah 515 baris perakitan aplikasi dan satu rute catch-all. Permukaan HTTP-nya 53 handler rute di 13 modul domain |
| Sub-agent menjadi subsistem sungguhan | `subagent/` menyimpan kontrak, bukti, bentuk laporan, artefak, resume, watchdog, dan worktree. Versi awal halaman ini mencantumkan sub-agent sebagai konsep. Baris itu hilang karena pekerjaannya mendarat |
| Gate klaim menjadi gate sungguhan | Gate yang melaporkan PASS sambil mengukur nol lebih buruk daripada tidak ada gate. Gate docs pernah mencetak `ALL CLAIMS MATCH` sementara engine-nya sudah bergerak, karena ia memeriksa bahwa dokumen memuat sebuah string, bukan bahwa string itu masih benar. Versi berikutnya crash sebelum selesai. Kedua defect itu diperbaiki, dan gate sekarang gagal pada pemindaian yang kosong atau tidak terukur |
| Keterbatasan menjadi halaman | Repositori ini menjelaskan cara sistem bekerja dan tidak pernah menjelaskan cara ia gagal. [Keterbatasan yang diketahui](architecture/known-limitations.md) sekarang memuat utang bentuk yang terukur, keadaan suite test, paparan keamanan nyata, dan tiga klaim yang tidak diimplementasikan kode |

## Pertanyaan terbuka

Kepercayaan sub-agent sekarang punya jawaban mekanis untuk kasus satu anak. Setiap run anak membawa penghitung bukti, putusan yang diturunkan dari penghitung itu, redaksi secret, dan penyaringan injeksi. Anak yang melaporkan sukses tanpa verifikasi diberi label belum terbukti alih-alih dipercaya. Dua dari tiga penanda yang didokumentasikan tidak diimplementasikan, yang dicatat di [keterbatasan yang diketahui](architecture/known-limitations.md).

Bagian yang terbuka adalah arbitrase satu tingkat di bawahnya: dua anak menyunting file yang sama. `subagent/worktree.py` ada dan belum disambungkan ke jalur spawn, jadi anak yang berjalan bersamaan masih bisa bertabrakan, dan kebijakan merge untuk suntingan yang berkonflik tetap keputusan manusia. Sampai penyambungan itu mendarat, pekerjaan coding paralel hanya aman ketika setiap anak memiliki file yang berbeda.

Peringkat rekomendasi bisa memakan dirinya sendiri. Tujuannya agent yang lebih terinformasi, yang berarti tahu tool mana yang penting minggu ini dan kesalahan mana yang berulang antar sesi. Ia gagal dengan cara spesifik: kalau model terus diberi apa yang sudah dipakainya, ia tidak akan pernah menemukan jalur yang lebih baik. Sinyal peringkat karena itu harus membawa kualitas hasil, apakah task-nya berhasil, dan bukan jumlah pemakaian saja. Jumlah pemakaian sudah dicatat hari ini. Pembobotan hasilnya belum dibangun.

Jalan di atas aplikasi lain berhenti di jendela. Copilot sudah mengambang di atas setiap aplikasi, dan kendali desktop bisa melihat, mengklik, dan mengetik di dalam jendela lain. Membaca dokumen yang sedang disunting owner dan bertindak di dalamnya adalah langkah berikutnya, tempat kendali COM dan tool kendali desktop bertemu. Hari ini agent bisa menggerakkan jendela aplikasi tapi tidak bisa menyunting file yang terbuka di dalamnya.

Tool Office akan bekerja di dalam dokumen hidup. Word, Excel, dan PowerPoint sebagai tool kelas satu akan memungkinkan agent menyunting spreadsheet yang sudah dibuka owner, alih-alih hanya menghasilkan file. Belum mulai. Ekspor tingkat file menutupi sebagian kebutuhan hari ini dan tidak butuh instalasi Office; kendali COM membutuhkannya.

Suite test engine sendiri tidak dikutip di halaman ini. Jumlah lulusnya berubah setiap commit, jadi angka yang ditulis di sini tidak akan tetap benar. Keadaan suite, termasuk kegagalan yang muncul kembali dan alasan tidak ada yang menjalankannya, ada di [keterbatasan yang diketahui](architecture/known-limitations.md).
