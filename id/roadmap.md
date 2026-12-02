# Roadmap

Tiap item menyatakan apa yang ada hari ini dan apa yang belum. Tidak ada di halaman ini yang diberi tanggal sebagai janji.

| Item | Status | Posisinya |
|---|---|---|
| Loop agent inti, tool, memory | **Shipped** | Dipakai harian di produksi |
| Sub-agent dengan pool tool per divisi | **Shipped** | Tiga belas divisi, admission control, evidence mekanis per run, resume pada child yang selesai. Divisi read-only dipagari di host |
| Empat permukaan UI termasuk copilot desktop | **Shipped** | Keempatnya dirender dari satu build; shell desktop adalah pembungkus Electron tipis dengan always-on-top, hotkey global, tray, dan pengecualian capture |
| Screen recording (tombol dan tool) | **Shipped** | Tombol in-app, dipakai merekam demo repo ini |
| Portable pack dan repo backup | **Shipped** | Launcher `engrix.exe`; backup GitHub |
| Pemisahan transport | **Shipped** | `main.py` 515 baris berisi perakitan app dengan satu route catch-all; 53 route handler lainnya tinggal di 13 modul domain di bawah `transport/routes/` |
| Gate kontrak pada tool dan route | **Shipped** | Registry parity, kontrak kategori dan sub-domain dengan self-test, route snapshot, prompt-mirror sync, gate klaim docs |
| Capture engine | **Partial** | `evaluation/capture.py` merekam apa yang agent lihat dan lakukan; analisis di atas capture itu belum dibangun |
| ML untuk menutup celah informasi | **Partial** | Online learning di `ml/` ada; tujuan pengurangan celah di bawah belum selesai |
| Overlay desktop yang lebih dalam | **Partial** | Copilot always-on-top sudah jalan; interaksi lebih kaya dengan aplikasi host belum |
| COM Office sebagai tool | **Belum mulai** | Export file Excel, CSV, dan PDF sudah jalan hari ini; mengendalikan aplikasi Office yang hidup terpisah |

## Yang baru mendarat

| Perubahan | Artinya |
|---|---|
| Engine berhenti jadi satu file entry raksasa | `main.py` 515 baris berisi perakitan app dan satu route catch-all. Permukaan HTTP-nya 53 route handler di 13 modul domain |
| Sub-agent jadi subsistem nyata | `subagent/` memuat kontrak, evidence, bentuk report, artefak, resume, watchdog, dan worktree. Baris roadmap lama yang menyebut sub-agent "konsep, belum mulai" sudah hilang karena kerjanya mendarat |
| Gate klaim jadi gate sungguhan | Gate yang melaporkan PASS sambil tidak mengukur apa pun lebih buruk daripada tidak ada gate. Gate docs ini pernah mencetak `ALL CLAIMS MATCH` padahal engine sudah bergerak, karena ia memeriksa bahwa dokumen memuat sebuah string, bukan bahwa string itu masih benar. Versi berikutnya crash sebelum selesai. Kedua cacat itu sudah diperbaiki, dan sekarang ia gagal berisik pada pemindaian yang kosong atau tidak terukur |

**Yang belum dibangun:** analisis di atas capture engine, interaksi overlay desktop yang lebih kaya, dan kontrol COM Office. Masing-masing tetap di halaman ini sampai benar-benar dikirim.

## Pertanyaan terbuka

**Apakah output sub-agent bisa dipercaya?** Ini dulu pertanyaan terbuka; sekarang jawabannya mekanis, bukan prosedural. Setiap child run membawa penghitung evidence, verdict yang diturunkan dari penghitung itu, redaksi secret, dan penyaringan injeksi, dan child yang melaporkan sukses tanpa verifikasi dilabeli unverified alih-alih dipercaya. Yang masih terbuka adalah arbitrase satu tingkat di bawahnya: dua child mengedit file yang sama. Modul worktree ada (`subagent/worktree.py`) tapi belum ter-wire ke jalur spawn, jadi child yang berjalan bersamaan masih bisa bertabrakan, dan kebijakan merge untuk edit yang konflik adalah keputusan manusia, bukan sesuatu yang pantas ditebak engine.

**Bagaimana kalau rekomendasi berbasis frekuensi menciptakan feedback loop?** Tujuannya bukan agent yang lebih pintar, tapi agent yang lebih terinformasi: tool mana yang benar-benar penting minggu ini, kesalahan mana yang berulang lintas sesi. Ia bisa gagal dengan cara yang spesifik. Kalau model terus diberi apa yang sudah ia pakai, ia tidak pernah menemukan jalur yang lebih baik, jadi sinyal ranking apa pun harus memasukkan kualitas hasil (apakah task-nya berhasil), bukan cuma jumlah pemakaian.

**Sejauh mana "berjalan di atas aplikasi lain" bisa dibawa?** Copilot sudah melayang di atas aplikasi. Membaca dokumen yang sedang owner edit dan bertindak di dalamnya adalah titik temu kontrol COM dan tool desktop-control. Keduanya dirancang bersama, bukan ditempel belakangan.

**Kenapa tool untuk Office, bukan layer integrasi lain?** Word, Excel, dan PowerPoint sebagai tool kelas satu akan membuat agent bekerja di dalam dokumen hidup, mengedit spreadsheet yang sudah owner buka, bukan cuma menghasilkan file. Belum mulai. Export tingkat file menutup sebagian kebutuhannya hari ini.

**Kenapa bug yang diketahui ditulis?** Beberapa bug kecil masih ada di berbagai permukaan. Semuanya dilacak dan diperbaiki terus-menerus. Portofolio yang mengklaim nol bug berarti mengklaim nol pemakaian.
