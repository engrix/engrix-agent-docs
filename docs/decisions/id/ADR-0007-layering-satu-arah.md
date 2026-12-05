# ADR-0007 — Layering Satu Arah

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Codebase yang tumbuh melenceng ke siklus. UI mengimpor storage, storage mengimpor loop agent, dan semuanya mengimpor segalanya. Setiap fitur baru jadi lebih mahal dari sebelumnya, dan fitur yang kemarin jalan bisa rusak tanpa sebab yang jelas. Reorganisasi struktural perlu memutus di mana file ditaruh dan bagian mana yang benar-benar ditegakkan mesin.

## Opsi yang dipertimbangkan

### Opsi A — Aturan arah sebagai konvensi tim
- plus: murah dan fleksibel, tanpa gate tambahan
- minus: pelanggaran baru hanya tertangkap saat review, dan review bisa terlewat

### Opsi B — Rantai dependensi dideklarasikan, bagian kritis di-gate
- plus: kontrak punya rantai yang jelas dan kegagalan yang pernah terjadi tidak terulang
- minus: deklarasi rantai bisa lebih luas dari yang benar-benar dicek mesin

## Keputusan

Rantai yang dideklarasikan adalah `config → paths → storage → memory → knowledge → formatting → curation → routing → personality → tools → ml → agent → subagent → publication → evaluation → transport → app → bootstrap → main`. Layer atas boleh mengimpor layer bawah, bukan sebaliknya.

Gate yang benar-benar dikirim hanya dua. `scripts/route_module_check.py:39` memegang `_FORBIDDEN = "engrix.main"` dan menggagalkan modul route yang mengimpornya; `scripts/module_binding_check.py` menggagalkan nama tingkat modul yang direferensikan tetapi tidak pernah di-bound. Arah import lintas paket secara umum **tidak** dicek mesin.

Klaim bahwa `agent/` boleh memanggil `memory/` tetapi tidak pernah `storage/` tidak tepat. Modul `agent/` mengimpor fasad `engrix.storage.db` di `agent/loop.py:14`, `models.py:14`, `tokens.py:14`, `streaming.py:16`, `tool_exec.py:15`, `guardrails.py:14`, `_loop_helpers.py:20`, dan `preflight.py:178,258`. Yang benar: tidak ada modul di bawah `agent/` atau `app/` yang mengimpor `engrix.storage.sqlite` langsung. Lapisan `memory/` sendiri melakukannya: ia mengimpor `_cursor` langsung dari `engrix.storage.sqlite`, jadi aturan yang ditanam fasad itu belum berlaku di lapisan yang ditunjuk fasad tersebut. Aturannya adalah jangan pernah mengimpor `engrix.storage.sqlite` langsung; kode baru wajib mengimpor `engrix.memory.*`, dan fasadnya dijadwalkan dihapus (`storage/db.py:1-3`).

## Konsekuensi

### Jadi lebih baik
- Setiap perubahan punya satu layer yang tepat untuk mendarat
- Dua kelas kegagalan yang pernah menggigit codebase sekarang jadi gate
- Batas fasad memberi jalur migrasi yang bisa dibalik untuk kode lama

### Jadi lebih sulit
- Rantai yang dideklarasikan lebih luas dari yang dijaga gate, sehingga back-edge baru masih bergantung pada review
- Fasad yang masih dipakai banyak modul harus dihapus secara bertahap
- Pembaca perlu membedakan aturan yang ditegakkan mesin dari aturan yang hanya dideklarasikan

## Lihat juga

- [ADR-0005 — Dua Engine Storage, Masing-masing untuk yang ia Kuasai](ADR-0005-dua-engine-storage.md)
- [ADR-0003 — Registry Tool yang Eksplisit dan Terverifikasi](ADR-0003-registry-tool-yang-eksplisit.md)
