# ADR-0009 — Anak Mendapat Divisi, Bukan Tool Parent-nya

**Status:** Accepted
**Tanggal:** 2026-11-04
**Keputusan oleh:** engrix

## Konteks

Pekerja paralel menarik karena throughput, tetapi berbahaya karena parent tidak bisa melihat apa yang terjadi. Child tidak boleh sekadar mewarisi laci tool parent: pool yang terlalu luas membuat anak menyentuh tool sensitif, dan alias yang tidak resolve membuat kontrak jadi janji palsu. Desain naif, yaitu memberi anak semua tool parent, mengubah pekerjaan yang belum terverifikasi menjadi seolah-olah terverifikasi.

## Opsi yang dipertimbangkan

### Opsi A — Anak mewarisi tool parent
- plus: tidak ada kontrak tambahan yang perlu ditulis
- minus: anak bisa memakai tool sensitif dan pool tidak bisa dibatasi per jenis pekerjaan

### Opsi B — Anak menerima kontrak divisi
- plus: tool dibatasi menurut pekerjaan dan bisa diaudit
- minus: kontrak harus didefinisikan dan dijaga tetap sinkron dengan registry

## Keputusan

Pool tool anak adalah kontrak divisi, bukan cermin parent. `contracts.py:145` mendefinisikan `DIVISIONS` dengan 13 kunci: coding, analysis, qc, research, browser, documents, data, ops, devices, github, email, telegram, dan design. Dataclass `Division` di `:131-140` memuat `core_tools`, `backup_tools`, dan `read_only`. `SECURITY_MAIN_ONLY` di `:296-301` tidak pernah diberikan ke anak, dan `SPAWNABLE_DIVISIONS` membatasi divisi yang boleh menerima spawn.

Pool anak adalah reverse lookup kategori divisi, bukan salinan parent, sebagaimana dinyatakan di `subagent/runner.py:2245-2251`. Jembatan alias ada di `tools/divisions.py:59-160`; nama yang tidak resolve ditolak oleh `division_gate()` di `:263-281`. Divisi read-only dipagari per tool di host, bukan sekadar diminta lewat prompt.

## Konsekuensi

### Jadi lebih baik
- Anak hanya melihat tool yang relevan dengan divisinya
- Tool sensitif tidak bisa masuk pool anak lewat pewarisan
- Alias yang usang terangkat sebagai kegagalan, bukan tool yang diam-diam tidak ada

### Jadi lebih sulit
- Setiap divisi perlu kontrak yang dipelihara bersama registry
- Nama tool yang berubah harus diikuti oleh jembatan alias
- Kontrak yang terlalu sempit bisa membuat anak gagal mengambil tool cadangan yang sebenarnya dibutuhkan

## Lihat juga

- [ADR-0010 — Setiap Run Diukur](ADR-0010-penghitungan-bukti-sub-agent.md)
- [ADR-0012 — Tiga Penanda Menandai Apa yang Tidak Boleh Dipercayai Parent](ADR-0012-penanda-hasil-sub-agent.md)
