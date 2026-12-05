# Indeks dokumentasi

Peta ini mencakup arsitektur, ukuran terukur, batasan, dan keputusan Engrix Agent. Setiap dokumen terbit dalam dua edisi, Indonesia dan Inggris, dengan isi yang sama; nomor ADR menunjuk keputusan yang sama di kedua edisi. Standar yang repo ini tegakkan ada di [DOCS-STANDARD.md](DOCS-STANDARD.md).

## Learn

- [Verifikasi satu klaim](tutorials/id/verifikasi-satu-klaim.md) / [English](tutorials/en/verify-a-claim.md) — menelusuri satu angka terpublikasi dari dokumen sampai ke source engine, lalu memastikan gerbang mengukurnya.

## Do

- [Jalankan pintu klaim](how-to/id/jalankan-pintu-klaim.md) / [English](how-to/en/run-the-claim-gate.md) — menjalankan gerbang yang mengukur angka publikasi terhadap checkout engine privat, dan membaca hasilnya.
- [Usulkan ADR](how-to/id/usulkan-adr.md) / [English](how-to/en/propose-an-adr.md) — menulis satu catatan keputusan yang lolos standar repo, di kedua edisi bahasa.

## Look up

- [Antarmuka](reference/id/antarmuka.md) / [English](reference/en/interfaces.md) — port, rute HTTP dan WebSocket, serta empat permukaan antarmuka.
- [Sistem tool](reference/id/sistem-tool.md) / [English](reference/en/tool-system.md) — 557 tool terregistrasi di balik 27 laci, 9 parent sub-domain, dan 17 tool always-on.
- [Keterbatasan yang diketahui](reference/id/keterbatasan-yang-diketahui.md) / [English](reference/en/known-limitations.md) — cacat terukur di engine: ukuran modul, state test, eksposur nyata, dan klaim yang belum diimplementasi.
- [Roadmap](reference/id/roadmap.md) / [English](reference/en/roadmap.md) — apa yang sudah jalan, apa yang masih sebagian, dan apa yang direncanakan.

## Understand

- [Bentuk sistem](explanation/id/bentuk-sistem.md) / [English](explanation/en/system-shape.md) — kenapa satu proses, satu store, dan satu build cukup untuk seluruh sistem.
- [Alur satu turn](explanation/id/alur-satu-turn.md) / [English](explanation/en/turn-flow.md) — apa yang benar-benar terjadi dalam satu iterasi, dari prompt sampai eksekusi tool.
- [Memory berlapis](explanation/id/memory-berlapis.md) / [English](explanation/en/layered-memory.md) — kenapa pemadatan terjadi saat baca dan inti task tetap dipertahankan.
- [Model sub-agent](explanation/id/model-sub-agent.md) / [English](explanation/en/sub-agent-model.md) — kenapa anak dinilai dari jejak mekanis, bukan dari laporannya sendiri.
- [Batas epistemik](explanation/id/batas-epistemik.md) / [English](explanation/en/epistemic-limits.md) — apa yang salah pada agent ini, dan apa yang terukur tentang kesalahan itu.

## Decisions

- [ADR-0001 — Satu Proses Melayani Semua](decisions/id/ADR-0001-satu-proses-melayani-semua.md) / [English](decisions/en/ADR-0001-one-process-architecture.md) — UI dan API dilayani satu proses, satu port, satu versi.
- [ADR-0002 — Sistem Laci untuk Ratusan Tool](decisions/id/ADR-0002-sistem-laci-untuk-tool.md) / [English](decisions/en/ADR-0002-drawer-tool-system.md) — taksonomi laci dengan pemuatan kategori sesuai permintaan model.
- [ADR-0003 — Registry Tool yang Eksplisit dan Terverifikasi](decisions/id/ADR-0003-registry-tool-yang-eksplisit.md) / [English](decisions/en/ADR-0003-explicit-tool-registry.md) — registrasi tool di empat titik tetap, dijaga gerbang paritas.
- [ADR-0004 — Provider Sebagai Konfigurasi, Bukan Kode](decisions/id/ADR-0004-provider-sebagai-konfigurasi.md) / [English](decisions/en/ADR-0004-provider-config-as-yaml.md) — setelan provider, model, dan endpoint hidup di YAML.
- [ADR-0005 — Dua Engine Storage](decisions/id/ADR-0005-dua-engine-storage.md) / [English](decisions/en/ADR-0005-dual-storage.md) — SQLite untuk state terstruktur, Qdrant untuk recall semantik.
- [ADR-0006 — Pemadatan yang Mempertahankan Inti](decisions/id/ADR-0006-pemadatan-yang-mempertahankan-inti.md) / [English](decisions/en/ADR-0006-compression-keeps-the-core.md) — pemadatan terjadi saat baca, bukan saat tulis.
- [ADR-0007 — Layering Satu Arah](decisions/id/ADR-0007-layering-satu-arah.md) / [English](decisions/en/ADR-0007-one-way-layering.md) — arah dependensi yang dideklarasikan, dan batas yang benar-benar ditegakkan gate.
- [ADR-0008 — Empat Permukaan dari Satu Build](decisions/id/ADR-0008-empat-permukaan-dari-satu-build.md) / [English](decisions/en/ADR-0008-four-surfaces-one-build.md) — satu build React disajikan sebagai empat mode antarmuka.
- [ADR-0009 — Anak Mendapat Divisi, Bukan Tool Parent-nya](decisions/id/ADR-0009-kontrak-divisi-sub-agent.md) / [English](decisions/en/ADR-0009-subagent-division-contracts.md) — pool tool anak ditentukan kontrak divisi, bukan warisan parent.
- [ADR-0010 — Setiap Run Diukur](decisions/id/ADR-0010-penghitungan-bukti-sub-agent.md) / [English](decisions/en/ADR-0010-subagent-evidence-counting.md) — penghitung bukti mekanis yang menentukan vonis sebuah run.
- [ADR-0011 — Anak Mengembalikan Bentuk Laporan yang Tetap](decisions/id/ADR-0011-bentuk-laporan-sub-agent.md) / [English](decisions/en/ADR-0011-subagent-report-shape.md) — tujuh kolom, kolom mesin mengungguli isian model.
- [ADR-0012 — Tiga Penanda Menandai Apa yang Tidak Boleh Dipercayai Parent](decisions/id/ADR-0012-penanda-hasil-sub-agent.md) / [English](decisions/en/ADR-0012-subagent-result-markers.md) — tiga penanda hasil, plus batas pagar read-only.
- [ADR-0013 — Kontrol Admisi Sebelum Mesin Mati](decisions/id/ADR-0013-kontrol-admisi-sub-agent.md) / [English](decisions/en/ADR-0013-subagent-admission-control.md) — plafon konkurensi, pagar RAM, dan plafon waktu anak.
- [ADR-0014 — Pindai Kosong Adalah Kegagalan, Bukan Lolos](decisions/id/ADR-0014-pindai-kosong-adalah-kegagalan.md) / [English](decisions/en/ADR-0014-empty-scan-is-a-failure.md) — gerbang yang tidak memindai apa pun harus gagal, bukan lolos.
- [ADR-0015 — Dua Edisi Bahasa, Satu Nomor per Keputusan](decisions/id/ADR-0015-tata-letak-publikasi-bilingual.md) / [English](decisions/en/ADR-0015-bilingual-publication-layout.md) — tata letak repo dan aturan penomoran untuk dua edisi paralel.
- [ADR-0016 — Rekaman Audit Mentah Tidak Disimpan](decisions/id/ADR-0016-rekaman-audit-mentah-tidak-disimpan.md) / [English](decisions/en/ADR-0016-raw-audit-records-are-not-kept.md) — catatan audit mentah tidak disimpan di repo; yang dipublikasikan hanya yang bisa diukur gerbang.
- [ADR-0017 — Pintu Klaim yang Memutuskan Angka](decisions/id/ADR-0017-pintu-klaim-memutuskan-angka.md) / [English](decisions/en/ADR-0017-the-gate-decides-the-numbers.md) — gerbang yang mengukur angka adalah otoritas, dan CI menjalankan separuhnya yang tanpa engine.

## Standar

- [Standar dokumentasi repo](DOCS-STANDARD.md) — satu-satunya sumber aturan: bentuk tiap jenis dokumen, aturan ADR, konvensi nama dan bahasa, dan checklist sebelum commit.
