# Keterbatasan yang Diketahui

Bagian lain repositori ini menjelaskan cara sistem bekerja. Halaman ini menjelaskan di mana sistem rusak. Setiap angka di bawah diukur dari pohon sumber, dan skrip yang menghasilkannya ada di repositori engine supaya angka di sini bisa diturunkan ulang, bukan dipercaya.

Alasan halaman ini terbit sempit. Repositori yang hanya mendokumentasikan keberhasilannya sedang meminta pembaca mempercayai kata penulisnya untuk bagian yang tidak diceritakan. Bagian yang tidak diceritakan biasanya yang paling menarik.

## Bentuk basis kode

| Ukuran | Nilai |
|---|---|
| File Python backend | 335 |
| Baris backend | 124.485 |
| File frontend (`frontend/src`, ts/tsx/css) | 112 |
| Baris frontend | 40.134 |
| File test | 140 |
| Baris test | 37.577 |
| Baris test per 100 baris sumber | 30,2 |
| Modul di atas 400 baris | 105 |
| Modul di atas 800 baris | 37 |
| Fungsi di atas 200 baris | 29 |
| Modul terbesar | `agent/loop.py`, 6.758 baris |
| Fungsi terbesar | `loop.py::_run_agent_openai`, 5.876 baris, mulai baris 523 |

Engine menegakkan batas ukurannya sendiri. `tests/test_repo_shape_gate.py` menetapkan `MAX_MODULE_LINES = 400` dan `MAX_FUNCTION_LINES = 200`, dan `scripts/repo_shape_baseline.json` mencatat keadaan sekarang: 105 modul di atas 400 baris, modul maksimum 6.727 baris saat baseline ditulis, dan fungsi maksimum 5.848 baris.

Gate itu bersifat ratchet. Ia gagal ketika pelanggar baru muncul dan lolos ketika pelanggar lama tumbuh, karena pelanggar lama terdaftar di baseline. Itu pertukaran yang disengaja: memblokir setiap commit sampai 105 modul dipecah akan menghentikan seluruh pekerjaan. Biayanya, utang itu dibekukan, bukan dijadwalkan.

Satu akibatnya sudah tercatat di suite test. `tests/test_scoping_unbound_local.py` ada karena satu kegagalan spesifik: sebuah import lokal di sekitar baris 2221 `loop.py` mengubah status nama tingkat modul menjadi lokal untuk seluruh scope fungsi, dan `UnboundLocalError` yang muncul mematikan setiap turn sampai ditemukan. Fungsi sepanjang 5.876 baris punya sekitar 450 variabel lokal dalam satu scope. Test itu detektor AST umum untuk kelas bug tersebut, dan itu respons yang benar. Kondisi yang memproduksi bug itu adalah ukuran fungsinya.

## Penanganan error

Backend berisi 1.784 klausa `except` dan nol `except:` telanjang. Tidak adanya except telanjang itu nyata dan mekanis: pencarian pola persisnya tidak mengembalikan apa pun.

Dari 1.784 klausa itu, 1.077 diikuti tanpa pemanggilan log dan tanpa re-raise dalam lima baris berikutnya. Angka itu heuristik pada jendela lima baris, jadi ia melebih-lebihkan masalahnya: error yang dicatat sepuluh baris kemudian terhitung senyap. Ia juga meremehkannya, karena satu pemanggilan `logger.debug` memenuhi pemeriksaan sambil menulis sesuatu yang tidak akan pernah dibaca siapa pun.

Penempatannya lebih penting daripada jumlahnya. `loop.py:5448` menangkap exception saat membaca ledger verifikasi lalu menetapkan `_ledger = None`. Gate yang mewajibkan sebuah task terverifikasi sebelum ditutup kemudian membacanya sebagai "tidak ada edit pada task ini" dan tetap terbuka. Bentuk kegagalannya adalah task tertutup tanpa verifikasi dan tanpa catatan mengapa pemeriksaan itu tidak berjalan.

`loop.py:1450` menelan kegagalan penulisan checkpoint. Checkpoint itulah yang membuat turn yang crash bisa dilanjutkan, jadi kehilangannya baru terlihat nanti sebagai turn yang tidak bisa dilanjutkan, tanpa satu baris log yang menghubungkan kedua peristiwa itu.

## Suite test

Suite penuh, diukur dalam satu proses:

| Hasil | Jumlah |
|---|---|
| Lulus | 1.803 |
| Gagal | 25 |
| Dilewati | 13 |
| Kegagalan yang diharapkan | 9 |
| Durasi | 879 detik |

Dijalankan sendiri-sendiri, 19 dari 25 kegagalan tidak muncul kembali. `tests/test_desktop_batch.py` lulus 17 dari 17 saat sendiri dan gagal 10 kali di dalam jalannya suite penuh. `tests/test_tool_battery.py::TestKernelSuite` lulus 8 dari 8 saat sendiri dan gagal 7 kali di dalam suite penuh. Kedua kelompok bergantung pada waktu dinding dan state kernel bersama, jadi jalannya suite penuh mengukur harness-nya sama banyak dengan mengukur kodenya.

Enam yang muncul kembali bukan bug produk:

| Kelompok | Penyebab |
|---|---|
| `tests/test_ml_pipeline.py` | Backup manual `.bak` sebuah file konfigurasi tertinggal di pohon sumber, dan test housekeeping melarang itu |
| `tests/test_repo_shape_gate.py` (dua kasus) | Baseline mencatat `run_agent:6373` dan fungsinya sekarang mulai di 6401. Fungsi yang sama, nomor baris bergeser, baseline tidak diperbarui |
| `tests/test_repo_shape_gate.py` (kasus ketiga) | `model-chain-suite.log` ada di akar repositori dan tidak dideklarasikan |
| `backend/tests/test_muse_re_adoption.py` | Test menegaskan kontrak buffer sebelum penggabungan. Produksi sekarang menggabungkan delta berurutan untuk menghentikan replay storm, sehingga dua event identik menjadi satu |
| `backend/tests/test_ws_turn_buffer_ttl.py` | Penggabung yang sama, penegasan yang sudah usang |

Defect yang sebenarnya bukan angka 25 itu. Defect-nya adalah tidak ada yang menjalankan suite. Repositori ini tidak punya direktori `.github`, tidak punya workflow, tidak punya hook. `scripts/test_runner.py` menjalankan `pytest tests/` dan tidak menyertakan `backend/tests/`, jadi dua dari enam kegagalan yang muncul kembali berada di luar satu-satunya runner yang ada. Suite yang tidak dijalankan siapa pun tidak bisa melaporkan regresi, dan file baseline yang tidak pernah diperbarui mengubah kegagalan nyata menjadi kegagalan yang diharapkan selamanya.

## Postur keamanan

Sistem ini berjalan untuk satu orang di satu mesin, lewat loopback, tanpa permukaan multi-pengguna. Beberapa lapisan memang sengaja terbuka dan bukan defect. Memisahkan itu dari yang benar-benar terbuka adalah pekerjaan yang berguna.

### Pilihan yang disengaja

API HTTP lokal tidak punya autentikasi. Keputusan itu ditegakkan, bukan hanya didokumentasikan: `config.py:503` melempar `ValueError` ketika `WEB_HOST` bukan alamat loopback, dengan alasannya ditulis di pesan error. Server tidak bisa start di antarmuka LAN meskipun setelannya salah ubah.

Guard baca file kredensial dicabut dengan sengaja, dan konsekuensinya ditulis di kepala modul yang mencabutnya: isi `.env`, `.pem`, dan file kunci bisa masuk ke hasil tool, dan karena itu masuk ke konteks model. Pagar tulis atas file yang sama tetap dipertahankan.

### Paparan nyata

Halaman yang diambil dari web bisa mencapai shell. Pertahanannya satu baris prompt di `personality/prompts/core/core_rules.py:638`, yang memberi tahu model bahwa isi di antara penanda `[BEGIN EXTERNAL CONTENT]` adalah data tak tepercaya. Pencarian di seluruh backend untuk string penanda itu mengembalikan tepat satu hasil: baris tersebut. Tidak ada kode yang memancarkan penandanya. Hasil tool diberi header `[received ...]` lalu ditambahkan apa adanya.

Pagar di sekitar penulisan adalah dua drive penuh. `.env:154` menetapkan `SANDBOX_WHITELIST_DIRS=C:\, D:\, ...`, dan guard terminal memperlakukan setiap entri whitelist persis seperti sandbox. Digabung dengan paragraf sebelumnya, jalur dari halaman web yang hostile ke penulisan ireversibel di salah satu drive tidak punya penghalang struktural, hanya instruksi yang diminta dipatuhi model.

Redaksi secret ada dan tidak mencakup jalur utama. `redact_secrets` didefinisikan di `subagent/evidence.py:302` dan dipanggil di delapan tempat: transkrip subagent, log broadcast, penyimpanan bukti, konteks resume, `evaluation/capture.py`, `memory/verification.py`, dan `tools/output_caps.py`. `agent/tool_exec.py` tidak memanggilnya. Hasil dan argumen tool dibatasi 2.400 karakter dan ditulis ke SQLite tanpa redaksi, lalu disajikan ke antarmuka hingga 32.000 karakter per panggilan. Argumen disaring berdasarkan nama kunci saja, jadi secret yang dikirim di dalam string `command` atau `content` lolos.

Audit log punya celah yang sama. `tools/terminal/terminal_tools.py` menulis `command={command!r}` di 43 titik pemanggilan ke log berotasi yang menyimpan sekitar 60 MB. Perintah yang membawa bearer token ditulis ke disk apa adanya.

## Klaim yang tidak diimplementasikan kode

Tiga tempat di mana dokumentasi menjelaskan mekanisme yang tidak ada.

| Klaim | Dinyatakan di | Yang dilakukan kode |
|---|---|---|
| Tiga penanda bukti membedakan laporan anak yang tanpa bukti, belum dicek, dan tidak cocok | `subagent/contracts.py:117-119`, dan prompt induk | Hanya `MARKER_NO_EVIDENCE` yang pernah diberikan, di `evidence.py:431`, `report_form.py:86`, dan `runner.py:969`. `MARKER_UNPROVEN` dan `MARKER_CLAIM_MISMATCH` punya nol titik pemberian |
| Anggaran waktu dinding menutup jalan sebelum selesai | `agent/stop_reasons.py:69` mendefinisikan `TIME_CAP`, dan `:184` menjelaskannya | `TIME_CAP` muncul nol kali di `agent/loop.py`. Satu-satunya pemancar ada di `subagent/runner.py`. Loop utama dibatasi jumlah iterasi saja |
| Divisi read-only tidak bisa menulis | Kontrak divisi dan prompt anak | `publish_artifact` dan `deliver_file` adalah tool selalu-aktif dan tidak ada di `WRITE_TOOL_NAMES` pada `tools/divisions.py:292`, jadi anak read-only tetap bisa menerbitkan ke panel dokumen dan mengirim file ke owner |

Yang ketiga paling berkonsekuensi, karena pagar divisi adalah seluruh model keamanan untuk anak paralel. Pagar itu ditegakkan berdasarkan kelas tool, bukan berdasarkan path: anak `coding` menulis di mana saja di dalam whitelist, yaitu kedua drive.

## Apa yang diukur

Pembedaan yang penting saat membaca klaim apa pun di repositori ini:

| Klaim | Diukur | Caranya |
|---|---|---|
| Jumlah tool dan jumlah kategori | Ya | Dibaca dari registry hidup oleh gate docs |
| Jumlah baris, ukuran modul, rentang fungsi | Ya | Penelusuran AST atas pohon sumber |
| Penghitung bukti subagent | Ya | SQL atas tabel bukti, per run |
| Status suite test | Ya, saat diminta | Jalannya suite penuh butuh 879 detik dan tidak ada yang menjadwalkannya |
| Kebenaran tool | Sebagian | `tests/test_tool_battery.py` menguji tool yang bisa jalan tanpa akun eksternal |
| Tingkat keberhasilan task | Tidak | Tidak ada kumpulan task held-out, jadi tidak ada penyebut |
| Akurasi pemilihan tool | Tidak | Router mencatat pilihannya dan tidak ada yang menilainya |
| Pemulihan setelah tool gagal | Tidak | Kegagalan dihitung, tidak diklasifikasi |

## Cara membaca halaman ini

Defect di sini ditemukan dalam satu putaran audit dengan membaca sumber. Itu tidak sama dengan daftar lengkap, dan penulis halaman ini adalah penulis sistem yang dikritiknya, yang merupakan alasan untuk memeriksa klaimnya alih-alih menerimanya.

Setiap angka bisa diturunkan ulang. Skrip pengukuran, baseline bentuk, dan gate docs semuanya ada di repositori, dan gate gagal ketika angka yang diterbitkan berhenti cocok dengan kodenya.

Pekerjaan yang diberi masukan oleh temuan ini ada di [roadmap](../roadmap.md).

## Bacaan terkait

- [Apa yang salah dari agent](epistemic-limits.md) membahas sisi epistemik: apa yang tidak bisa diketahui sistem tentang jawabannya sendiri.
- [Sub-agent](subagents.md) menjelaskan model bukti yang penandanya dikoreksi halaman ini.
- [Alur satu turn](flow.md) menunjukkan di mana hasil tool masuk ke konteks, yaitu jalur yang diikuti bagian paparan.
