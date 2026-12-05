# Keterbatasan yang diketahui: cacat terukur di engine

Halaman ini mendefinisikan di mana engine gagal. Angka di sini diukur dari pohon sumber engine dan dicek oleh `scripts/verify_docs_claims.py` di repo docs ini. Engine punya gerbang sendiri di `backend/src/engrix/scripts/` dan `scripts/`, misalnya `tools/registry_check.py` dan `scripts/route_module_check.py`. Daftar di bawah tidak lengkap.

## Konvensi hitung baris

Angka baris berikut dipakai di seluruh halaman ini:

| Ukuran | Nilai | Cara hitung |
|---|---|---|
| Backend | 124.485 baris mentah di 335 file | semua `*.py` di `backend/src/engrix` |
| Backend non-blank | 109.374 baris | baris dengan isi setelah trim |
| Frontend | 40.134 baris mentah di 112 file | `*.ts`, `*.tsx`, `*.css` di `frontend/src` |
| Frontend non-blank | 36.343 baris | baris dengan isi setelah trim |
| Test | 140 file, 37.577 baris | `test_*.py` di `tests/` dan `backend/tests/` |

File test = 140 dan baris test = 37.577 dihitung dari kedua direktori test. Angka 99 file dan 27.362 baris di `measure()` gate hanya mencakup `tests/`; total keduanya yang dipublikasikan di sini.

## Bentuk basis kode

| Ukuran | Nilai |
|---|---|
| Modul di atas 400 baris | 105 |
| Modul di atas 800 baris | 37 |
| Fungsi di atas 200 baris | 29 |
| Modul terbesar | `agent/loop.py`, 6.758 baris |
| Fungsi terbesar | `loop.py::_run_agent_openai`, 5.876 baris, mulai baris 523 |
| `run_agent` | mulai baris 6401 |

Dua entri terakhir bukan kontradiksi. Fungsi terbesar adalah `loop.py::_run_agent_openai` (5.876 baris, dari baris 523). Secara terpisah, `run_agent` mulai di baris 6401. Baseline `scripts/repo_shape_baseline.json` masih mencatat `run_agent:6373`; nomor itu sudah bergeser.

Gate bentuk `tests/test_repo_shape_gate.py` menetapkan `MAX_MODULE_LINES = 400` dan `MAX_FUNCTION_LINES = 200`. Sifatnya ratchet: gagal pada pelanggar baru, lolos saat pelanggar lama tumbuh. Baseline mencatat modul maksimum 6.727 baris dan fungsi maksimum 5.848 baris. `tests/test_scoping_unbound_local.py` ada karena satu import lokal di sekitar baris 2221 `loop.py` mengubah status nama modul menjadi lokal untuk seluruh scope fungsi dan memicu `UnboundLocalError`. Fungsi sepanjang 5.876 baris memuat sekitar 450 lokal dalam satu scope.

## Penanganan error

| Ukuran | Nilai |
|---|---|
| Klausa `except` | 1.784 |
| `except:` telanjang | 0 |
| `except` senyap | 1.077 |

Backend memuat 1.784 klausa `except` dan nol `except:` telanjang. Dari jumlah itu, 1.077 tidak diikuti panggilan log atau re-raise dalam lima baris berikutnya.

Angka senyap heuristik pada jendela lima baris: error yang dicatat sepuluh baris kemudian terhitung senyap, sedangkan satu `logger.debug` memenuhi pemeriksaan.

Dua titik spesifik:

| Lokasi | Perilaku |
|---|---|
| `loop.py:5449` | Menangkap exception saat membaca ledger verifikasi lalu menetapkan `_ledger = None`. Gate verifikasi membacanya sebagai "tidak ada edit" dan task tetap tertutup tanpa catatan. |
| `loop.py:1450` | Menelan kegagalan penulisan checkpoint. Turn yang crash kehilangan titik lanjut tanpa log yang menghubungkan keduanya. |

## Suite test

| Hasil | Jumlah |
|---|---|
| Lulus | 1.803 |
| Gagal | 25 |
| Dilewati | 13 |
| Kegagalan yang diharapkan | 9 |
| Durasi | 879 detik |

Angka itu diukur dalam satu proses. Dijalankan sendiri-sendiri, 19 dari 25 kegagalan tidak muncul lagi:

| Kelompok | Sendiri | Suite penuh |
|---|---|---|
| `tests/test_desktop_batch.py` | lulus 17 dari 17 | gagal 10 |
| `tests/test_tool_battery.py::TestKernelSuite` | lulus 8 dari 8 | gagal 7 |

Enam kegagalan yang muncul kembali bukan bug produk:

| Kelompok | Penyebab |
|---|---|
| `tests/test_ml_pipeline.py` | File `.bak` konfigurasi tertinggal di pohon sumber |
| `tests/test_repo_shape_gate.py` (dua kasus) | Baseline mencatat `run_agent:6373`; fungsi sekarang mulai di 6401 |
| `tests/test_repo_shape_gate.py` (kasus ketiga) | `model-chain-suite.log` di akar repo tidak dideklarasikan |
| `backend/tests/test_muse_re_adoption.py` | Kontrak buffer sebelum penggabungan; produksi sudah menggabungkan delta berurutan |
| `backend/tests/test_ws_turn_buffer_ttl.py` | Penegasan yang sudah usang setelah penggabungan yang sama |

Defect utamanya bukan angka 25, melainkan tidak ada yang menjalankan suite. Tidak ada direktori `.github`, workflow, atau hook. `scripts/test_runner.py` menjalankan `pytest tests/` dan tidak menyertakan `backend/tests/`, sehingga dua dari enam kegagalan yang muncul kembali berada di luar satu-satunya runner.

## Postur keamanan

| Pilihan yang disengaja | Penegakan |
|---|---|
| API lokal tanpa autentikasi | `config.py:504-509` melempar `ValueError` saat `WEB_HOST` bukan loopback; pesannya: "This server has no auth layer; approval/WS endpoints execute irreversible actions." |
| Guard baca kredensial dicabut | isi `.env`, `.pem`, dan file kunci bisa masuk ke hasil tool dan konteks model; pagar tulis tetap ada |

| Paparan nyata | Bukti |
|---|---|
| Halaman web bisa mencapai shell | pertahanannya satu baris prompt di `personality/prompts/core/core_rules.py:638`; `[BEGIN EXTERNAL CONTENT]` muncul tepat satu kali di seluruh backend dan tidak ada kode yang memancarkannya |
| Hasil tool ditambahkan apa adanya | hasil mendapat header `[received ...]`; tidak ada penghalang struktural antara halaman bermusuhan dan penulisan |
| Whitelist sandbox dua drive penuh | `.env:154` menetapkan `SANDBOX_WHITELIST_DIRS=C:\, D:\, ...`; guard terminal memperlakukan entri whitelist seperti sandbox |
| Redaksi secret tidak di jalur utama | `redact_secrets` didefinisikan di `subagent/evidence.py:302` dan dipanggil di delapan titik; `agent/tool_exec.py` tidak memanggilnya |
| Hasil tool tersimpan tanpa redaksi | argumen dan hasil dibatasi 2.400 karakter dan ditulis ke SQLite tanpa redaksi, lalu disajikan hingga 32.000 karakter per panggilan; argumen difilter berdasarkan nama kunci saja |
| Audit log menulis perintah mentah | `tools/terminal/terminal_tools.py` menulis `command={command!r}` di 11 titik ke log berotasi sekitar 60 MB |

## Batas storage dan database

| Batas | Bukti |
|---|---|
| 28 situs `_cursor()` di atas lapisan memory | Rantai lapisan yang dideklarasikan `storage → memory` mengizinkan 124 situs milik lapisan memory. Di luar `storage/` dan `memory/`: `agent/loop.py:342,5853,5897`, `agent/pattern_miner.py:78,130`, `agent/preflight.py:189` (SELECT mentah di `:191`), `agent/_loop_helpers.py:821`, `tools/memory/memory_tools.py:165`, `tools/search/search_tools.py:286`. Sembilan dari 28 adalah blok `with db._cursor()`. Rinciannya: `agent` 7, `tools` 5, `publication` 13, `subagent` 2, `ml` 1. |
| Satu lock in-process men-serialisasi semua pembacaan dan penulisan database | `storage/sqlite.py:898-900`, `:929-930` (`_db_write_lock`; komentar "Lock ini serialisasi SEMUA jalur _cursor()" di `:898-900`) |
| DDL dimiliki minimal empat modul | `memory/telemetry.py:43-73`, `memory/subagent_runs.py:73-81`, `storage/sqlite.py:592+`, plus `memory/turn_checkpoint.py:67` dan `memory/categories.py:74` |
| Klaim memori jangka panjang ditulis model | `storage/sqlite.py:462-489`, tabel `memory_claims` |
| Pencacah skema tidak ada | tanpa `PRAGMA user_version` di source; nilai live-nya 0. `SUMMARY_SCHEMA_VERSION = 2` di `backend/src/engrix/memory/compact_summary.py:61` hanya memberi versi payload ringkasan |
| Store semantik butuh container di produksi | `knowledge.py:281` (`AsyncQdrantClient(url=...)` bila `config.qdrant.url` terisi; fallback path lokal) |

`_cursor()` dari lapisan storage sebenarnya memegang lock yang sama, jadi "SQL mentah" di sini berarti pemanggilan langsung dari modul di luar `storage/`, bukan akses tanpa lock.

## Batas runtime

| Batas | Bukti |
|---|---|
| Model tidak pernah diganti otomatis | `agent/models.py:316-320`; fallback filter konten lintas-provider sudah dicabut |
| API key kosong itu FATAL | `agent/loop.py:589-610`, `StopReason.API_KEY_MISSING` |
| Tanpa lapisan auth | `config.py:504-509`; endpoint approval dan WebSocket menjalankan aksi yang tidak bisa dibatalkan |
| Batch tool dibatasi 32 | `_BATCH_EXEC_CAP = 32` di `agent/loop.py:187` |

## Klaim yang tidak diimplementasikan kode

| Klaim | Yang dilakukan kode |
|---|---|
| Tiga penanda bukti membedakan laporan tanpa bukti, belum dicek, dan tidak cocok | Hanya `MARKER_NO_EVIDENCE` yang diberikan (`evidence.py:431`, `report_form.py:86`, `runner.py:969`). `MARKER_UNPROVEN` dan `MARKER_CLAIM_MISMATCH` nol titik pemberian. |
| Anggaran waktu dinding menutup jalan sebelum selesai | `TIME_CAP` nol kali di `agent/loop.py`. Pemancarnya ada di `subagent/watchdog.py:39,116,157`, `subagent/report_form.py:423`, `agent/stop_reasons.py:69`, dan `subagent/contracts.py:71,125`. |
| Divisi read-only tidak bisa menulis | `publish_artifact` dan `deliver_file` adalah tool always-on dan tidak ada di `WRITE_TOOL_NAMES` pada `tools/divisions.py:292`, jadi anak read-only tetap bisa menerbitkan dan mengirim file. |

Pagar divisi adalah model keamanan untuk anak paralel. Penegakannya berdasarkan kelas tool, bukan path: anak `coding` menulis di mana saja dalam whitelist dua drive.

## Konvensi hitung detail

Angka mentah dan non-blank di halaman ini memakai definisi berikut: baris mentah adalah hasil `splitlines()` pada tiap file sumber; baris non-blank adalah baris yang masih punya isi setelah di-trim. Angka senyap memakai jendela lima baris: error yang dicatat sepuluh baris kemudian terhitung senyap, sedangkan satu `logger.debug` memenuhi pemeriksaan.

## Apa yang diukur

| Klaim | Diukur | Caranya |
|---|---|---|
| Jumlah tool dan kategori | Ya | registry hidup, kontrak di `registry_check.py:81` |
| Jumlah baris, ukuran modul, rentang fungsi | Ya | penelusuran AST atas pohon sumber |
| Penghitung bukti subagent | Ya | SQL atas tabel bukti per run |
| Status suite test | Ya, saat diminta | suite penuh butuh 879 detik dan tidak dijadwalkan |
| Kebenaran tool | Sebagian | `tests/test_tool_battery.py` menguji tool tanpa akun eksternal |
| Tingkat keberhasilan task | Tidak | tidak ada kumpulan task held-out |
| Akurasi pemilihan tool | Tidak | router mencatat pilihan, tidak ada yang menilai |
| Pemulihan setelah tool gagal | Tidak | kegagalan dihitung, tidak diklasifikasi |

## Bacaan terkait

- [Batas epistemik](../../explanation/id/batas-epistemik.md) — sisi epistemik: apa yang tidak bisa diketahui sistem tentang jawabannya sendiri.
- [Model sub-agent](../../explanation/id/model-sub-agent.md) — penanda bukti yang dikoreksi halaman ini.
- [Alur satu turn](../../explanation/id/alur-satu-turn.md) — jalur masuknya hasil tool ke konteks.
- [Sistem tool: 557 tool di balik 27 laci](sistem-tool.md) — angka yang dipakai halaman ini.
- [Roadmap](roadmap.md) — pekerjaan yang diberi masukan oleh temuan ini.
