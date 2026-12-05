# Roadmap: apa yang sudah jalan dan apa yang direncanakan

Setiap baris menyatakan status hari ini dan bukti di engine. Tidak ada baris yang membawa tanggal pengiriman. Ini basis kode pribadi yang dirawat bertahap, jadi jadwal yang ditulis hanya akan jadi tebakan yang disajikan sebagai komitmen.

## Status saat ini

| Item | Status | Bukti |
|---|---|---|
| Loop agent inti | Sudah | dipakai harian; `backend/src/engrix/agent/loop.py` |
| Registry tool | Sudah | `EXPECTED_REGISTRY_COUNT = 557` di `backend/src/engrix/tools/registry_check.py:81` |
| Memory berlapis | Sudah | `backend/src/engrix/storage/sqlite.py` dan `backend/src/engrix/memory/` |
| Divisi sub-agent | Sudah | 13 kontrak di `backend/src/engrix/subagent/contracts.py:145-187` |
| Empat mode UI | Sudah | `frontend/src/store/uiModeStore.ts:21` |
| Rekaman layar | Sudah | `backend/src/engrix/tools/device/screen_record_tools.py:3-20`, `frontend/src/api/http.ts:328-342` |
| Pemisahan transport | Sudah | `main.py` adalah 515 baris perakitan aplikasi; 53 handler rute di 13 modul domain |
| Gate kontrak pada tool dan rute | Sudah | `registry_check.py`, `check_contracts.py`, `route_module_check.py`, gate klaim docs |
| Overlay desktop | Sudah | `desktop/main.js:152,158`, `backend/src/engrix/tools/desktop/desktop_control_tools.py` |
| Paket portabel | Sudah | `packaging/launcher_entry.py:38-68`, `dist_exe/engrix.exe` |
| Mesin capture | Sebagian | `backend/src/engrix/evaluation/capture.py` merekam apa yang dilihat dan dilakukan agent; analisis di atasnya belum dibangun |
| ML untuk menutup celah informasi | Sebagian | `backend/src/engrix/ml/ml_online.py` dan `backend/src/engrix/ml/route_baseline.py` ada; pengurangan celah belum selesai |
| Overlay desktop lebih dalam | Sebagian | copilot always-on-top sudah jalan; interaksi kaya di dalam aplikasi host belum |
| COM Office sebagai tool | Sudah | `word_edit` di `tools/documents/word_tools.py:728`, `word_create` di `:705`, `excel_edit` di `tools/documents/excel_tools.py:574`, `excel_recalc` di `:600`, `EnsureDispatch("PowerPoint.Application")` di `tools/documents/pptx_tools.py:183-185`, Word/Excel/PowerPoint headless di `tools/documents/health_tools.py:29-31` |
| Arbitrase worktree untuk anak paralel | Belum mulai | `subagent/worktree.py:141` mendefinisikan `create_worktree`, tetapi nol rujukan dari `subagent/runner.py` dan `agent/`; pemakainya hanya `tests/test_worktree_cycle.py` |
| Instrumentasi metrik tool | Belum mulai | akurasi pemilihan, tingkat pemulihan, dan biaya per task baru ide, belum diimplementasi |
| Backup GitHub | Tidak terverifikasi | tidak ditemukan artefak pendukung di engine |

## Posisi perawatan

Basis kode ini 124.485 baris Python backend di 335 file, ditambah 40.134 baris frontend di 112 file. Satu orang merawatnya. Rasio itu batas yang dipatuhi setiap rencana.

| Kondisi | Keadaan |
|---|---|
| Utang ukuran | Dibekukan, tidak dijadwalkan: 105 modul melewati batas 400 baris; yang terbesar 6.758 baris; gate bentuk bersifat ratchet |
| Lapisan keamanan | Sengaja terbuka: API lokal tanpa auth karena server menolak bind selain loopback; guard baca kredensial dicabut dengan sengaja |
| Bug yang diketahui | Diperbaiki saat muncul; [keterbatasan yang diketahui](keterbatasan-yang-diketahui.md) mencatat yang terukur, termasuk tiga klaim yang tidak diimplementasikan kode |

## Benchmark agent

Tidak ada kumpulan task held-out, jadi sistem tidak punya penyebut. Setiap klaim tentang kualitas agent hanya kesan. `backend/src/engrix/scripts/continuity_benchmark.py` bukan harness benchmark: `scripts/continuity_benchmark.py:3-7` mengukur kontinuitas memori antara dua task, bukan keberhasilan task agent.

Rancangannya harus bermusuhan dengan penulisnya sendiri. Kumpulan task yang ditulis orang yang sama yang menulis engine, memakai task yang sudah dipecahkan engine, menghasilkan angka yang naik tanpa makna.

| Tahap | Hasil | Alasan |
|---|---|---|
| Bekukan kumpulan task | task dengan hasil yang dinyatakan, ditulis sebelum run | Tanpa kumpulan tetap, angka berikutnya tidak bisa dibantah |
| Bangun harness | satu perintah yang menjalankan kumpulan dan menulis hasil yang bisa dibaca mesin | Benchmark yang butuh juri manusia tidak akan dijalankan |
| Tetapkan baseline | skor jujur pertama, termasuk kegagalan | Baseline yang hanya mencantumkan keberhasilan adalah halaman promosi |
| Klasifikasi kegagalan | setiap kegagalan diberi tag penyebab | Angka saja tidak mengatakan apa yang harus diperbaiki |
| Iterasi terhadap holdout | tuning di satu separuh, pelaporan di separuh lain | Tuning pada seluruh kumpulan mengubah benchmark jadi tes hafalan |

Sifat yang diwajibkan pada kumpulan task:

- Jawaban yang bisa diperiksa, sehingga skrip bisa menilainya
- Bergantung pada tool, sehingga kumpulan mengukur agent, bukan bobot model
- Task yang saat ini gagal dijalankan agent, sehingga run pertama informatif
- Task di luar korpus Retrieval yang bisa dicari agent, sehingga jawabannya tidak bisa diambil

## Benchmark tool

`tests/test_tool_battery.py` menguji tool yang bisa jalan tanpa akun eksternal. Ia mengukur bahwa tool tidak crash, bukan apakah tool dipilih dengan benar atau apakah agent pulih saat tool gagal.

| Metrik | Status | Yang dibutuhkan |
|---|---|---|
| Akurasi pemilihan tool | Belum diimplementasi | pemetaan berlabel dari task ke tool yang dimaksud |
| Tingkat pemulihan | Belum diimplementasi | klasifikasi kegagalan per panggilan; kegagalan dicatat tapi tidak dinilai |
| Biaya per task berhasil | Belum diimplementasi | agregasi telemetri yang ada |
| Latensi tool | Sengaja dikecualikan | sebagian besar mencerminkan layanan eksternal, bukan rancangan tool |

## Pertanyaan terbuka

Kepercayaan pada sub-agent punya jawaban mekanis untuk kasus satu anak: setiap run membawa penghitung bukti, vonis yang diturunkan dari penghitung itu, redaksi secret, dan filter injeksi. Anak yang melaporkan berhasil dengan nol verifikasi diberi label tidak terbukti. Dua dari tiga penanda yang didokumentasikan belum diimplementasi; [keterbatasan yang diketahui](keterbatasan-yang-diketahui.md) mencatatnya.

Arbitrase antara dua anak yang menyunting berkas yang sama masih terbuka. `subagent/worktree.py` ada tetapi tidak dipasang ke jalur spawn, sehingga anak paralel bisa bertabrakan dan kebijakan merge tetap keputusan manusia.

Peringkat rekomendasi bisa memberi umpan pada dirinya sendiri. Jika model terus diberi apa yang sudah ia pakai, ia tidak pernah menemukan jalan yang lebih baik. Sinyal peringkat apa pun harus membawa kualitas hasil, bukan jumlah pemakaian saja. Jumlah pemakaian dicatat hari ini; pembobotan hasil belum dibangun.

Menyunting di dalam dokumen hidup masih terbuka. Copilot melayang di atas semua aplikasi dan kontrol desktop bisa mengklik serta mengetik di jendela lain, tetapi agent belum bisa menyunting berkas yang sedang dibuka owner lewat kontrol COM.

## Bacaan terkait

- [Sistem tool](sistem-tool.md) — 557 tool di balik 27 kategori.
- [Bentuk sistem](../../explanation/id/bentuk-sistem.md) — kenapa engine dibentuk seperti ini.
- [Keterbatasan yang diketahui](keterbatasan-yang-diketahui.md) — utang yang menjadi masukan rencana ini.
- [ADR-0003 registry tool yang eksplisit](../../decisions/id/ADR-0003-registry-tool-yang-eksplisit.md) — keputusan di balik gate kontrak.
- [Antarmuka](antarmuka.md) — permukaan tempat tool dijalankan.
