# Roadmap

Setiap baris menyatakan apa yang ada hari ini dan apa yang belum. Tidak ada baris yang membawa tanggal pengiriman.

| Item | Status | Posisinya |
|---|---|---|
| Loop agent inti, tool, memory | Shipped | Dipakai harian di produksi |
| Sub-agent dengan pool tool per divisi | Shipped | Tiga belas divisi, admission control, evidence mekanis per run, resume pada child yang selesai. Divisi read-only dipagari di host |
| Empat permukaan UI termasuk copilot desktop | Shipped | Keempatnya dirender dari satu build. Shell desktop adalah pembungkus Electron tipis dengan always-on-top, hotkey global, tray, dan pengecualian capture |
| Screen recording (tombol dan tool) | Shipped | Tombol in-app, dipakai merekam demo repo ini |
| Portable pack dan repo backup | Shipped | Launcher `engrix.exe` dan backup GitHub |
| Pemisahan transport | Shipped | `main.py` 515 baris berisi perakitan app dengan satu route catch-all. 53 route handler lainnya tinggal di 13 modul domain di bawah `transport/routes/` |
| Gate kontrak pada tool dan route | Shipped | Registry parity, kontrak kategori dan sub-domain dengan self-test, route snapshot, prompt-mirror sync, gate klaim docs |
| Capture engine | Partial | `evaluation/capture.py` merekam apa yang agent lihat dan lakukan. Analisis di atas capture itu belum dibangun |
| ML untuk menutup celah informasi | Partial | Online learning di `ml/` sudah ada. Tujuan pengurangan celah di bawah belum selesai |
| Overlay desktop yang lebih dalam | Partial | Copilot always-on-top sudah dikirim. Interaksi lebih kaya dengan aplikasi host belum |
| COM Office sebagai tool | Belum mulai | Ekspor file Excel, CSV, dan PDF sudah jalan hari ini. Mengendalikan aplikasi Office yang hidup adalah pekerjaan terpisah |

## Yang baru mendarat

| Perubahan | Artinya |
|---|---|
| Engine berhenti menjadi satu file entry raksasa | `main.py` 515 baris berisi perakitan app dan satu route catch-all. Permukaan HTTP-nya 53 route handler di 13 modul domain |
| Sub-agent menjadi subsistem nyata | `subagent/` memuat kontrak, evidence, bentuk report, artefak, resume, watchdog, dan worktree. Versi lama halaman ini mencantumkan sub-agent sebagai konsep. Baris itu hilang karena pekerjaannya sudah mendarat |
| Gate klaim menjadi gate sungguhan | Gate yang melaporkan PASS sambil tidak mengukur apa pun lebih buruk daripada tidak ada gate. Gate docs ini pernah mencetak `ALL CLAIMS MATCH` padahal engine sudah bergerak, karena ia memeriksa bahwa dokumen memuat sebuah string, bukan bahwa string itu masih benar. Versi berikutnya crash sebelum selesai. Kedua cacat itu sudah diperbaiki, dan gate sekarang gagal pada pemindaian yang kosong atau tidak terukur |

Empat hal masih belum dibangun: analisis di atas capture engine, pembobotan hasil di balik tujuan ML, interaksi overlay desktop yang lebih kaya, dan kontrol COM Office. Masing-masing tetap di halaman ini sampai benar-benar dikirim.

## Pertanyaan terbuka

Kepercayaan pada sub-agent sekarang punya jawaban mekanis. Setiap child run membawa penghitung evidence, verdict yang diturunkan dari penghitung itu, redaksi secret, dan penyaringan injeksi, dan child yang melaporkan sukses tanpa verifikasi dilabeli belum terverifikasi alih-alih dipercaya. Bagian yang masih terbuka adalah arbitrase satu tingkat di bawahnya: dua child mengedit file yang sama. `subagent/worktree.py` sudah ada dan belum ter-wire ke jalur spawn, jadi child yang berjalan bersamaan masih bisa bertabrakan, dan kebijakan merge untuk edit yang konflik tetap keputusan manusia. Sampai wiring itu mendarat, kerja coding paralel hanya aman kalau setiap child memegang file yang berbeda.

Ranking rekomendasi bisa memberi umpan ke dirinya sendiri. Tujuannya agent yang lebih terinformasi, yang berarti tahu tool mana yang penting minggu ini dan kesalahan mana yang berulang lintas sesi. Ia gagal dengan cara yang spesifik: kalau model terus diberi apa yang sudah ia pakai, ia tidak pernah menemukan jalur yang lebih baik. Sinyal ranking apa pun karena itu harus membawa kualitas hasil, yaitu apakah task-nya berhasil, dan bukan jumlah pemakaian saja. Jumlah pemakaian sudah dicatat hari ini. Pembobotan hasilnya belum dibangun.

Run di atas aplikasi lain berhenti di batas jendela. Copilot sudah melayang di atas setiap aplikasi, dan kontrol desktop bisa melihat, mengklik, dan mengetik di dalam jendela lain. Membaca dokumen yang sedang owner sunting dan bertindak di dalamnya adalah langkah berikutnya, tempat kontrol COM dan tool desktop-control bertemu. Hari ini agent bisa mengendalikan jendela sebuah aplikasi tapi tidak bisa menyunting file yang terbuka di dalamnya.

Tool Office akan bekerja di dalam dokumen hidup. Word, Excel, dan PowerPoint sebagai tool kelas satu akan membuat agent menyunting spreadsheet yang sudah owner buka, bukan hanya menghasilkan file. Belum mulai. Ekspor tingkat file menutup sebagian kebutuhan hari ini dan tidak butuh instalasi Office, sementara kontrol COM membutuhkannya.

Beberapa bug kecil masih ada di berbagai permukaan. Semuanya dilacak dan diperbaiki saat muncul. Portofolio yang mengklaim nol bug berarti mengklaim perangkat lunaknya belum pernah dipakai.

Test suite engine sendiri tidak dikutip di halaman ini. Jumlah yang lulus milik repo engine dan berubah setiap commit, jadi angka yang ditulis di sini tidak akan tetap benar.
