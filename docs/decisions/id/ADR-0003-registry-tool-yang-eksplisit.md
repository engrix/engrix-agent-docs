# ADR-0003 — Registry Tool yang Eksplisit dan Terverifikasi

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Registrasi berbasis konvensi gagal tanpa suara. Tool yang terdaftar tapi tidak masuk kategori mana pun tetap makan nama di registry, namun tidak pernah muncul di schema aktif. Tidak ada yang crash; agent baru gagal saat sebuah task membutuhkan tool itu, dan kegagalannya tampak seperti kesalahan task.

## Opsi yang dipertimbangkan

### Opsi A — Import paket otomatis
- plus: satu modul baru langsung terdaftar tanpa edit di tempat lain
- minus: satu import yang terlupa membuat tool hilang tanpa pesan error

### Opsi B — Registrasi eksplisit di titik tetap, dicek gate
- plus: kegagalan wiring terlihat sebagai kegagalan build
- minus: empat titik harus disentuh untuk setiap tool baru

## Keputusan

Registrasi dilakukan di empat titik tetap: fungsi dengan docstring di modul tool, nama di `TOOL_CATEGORIES`, pengenalan kategori oleh router, dan import efek samping di `__init__` paket. Import efek samping itu berasal dari `bootstrap/tools_wiring.py:54`.

Gerbang paritasnya hidup di engine, `backend/src/engrix/tools/registry_check.py:8-21`: ghost, missing, always-on, dan duplikat. Gate itu juga memegang satu kontrak jumlah di `registry_check.py:81`, `EXPECTED_REGISTRY_COUNT = 557  # 554 + 3 memory claim tools (PR-2, 2026-12-01)`. Satu pengecualian by-design tercantum di `:65`, `KNOWN_BY_DESIGN = {"open_tool_category"}`.

Registry live berisi 557 tool dalam 27 kategori. Di antaranya 17 always-on, 539 berkategori, dan 55 sub-domain berada di bawah 9 parent; `539 + 17 + 1 = 557` mencakup satu tool by-design. Ada 13 divisi sub-agent. Pool sebuah divisi adalah lookup terbalik dari kategori divisi itu, bukan cerminan tool parent.

Pemisahan tanggung jawab gate perlu ditegaskan. `scripts/check_registry_sync.py:8-9` memeriksa paritas prompt sub-agent: `manifest().divisions_missing == []` dan `render_system()` per divisi (13). Skrip itu **tidak** membandingkan empat lapis registrasi tool. `scripts/check_contracts.py` memeriksa paritas event dan handler transport, juga bukan kategori tool. Jadi tidak ada satu skrip pun yang membandingkan keempat lapis registrasi tool; yang melakukan itu adalah `registry_check.py` di engine.

## Konsekuensi

### Jadi lebih baik
- Pertanyaan "kenapa agent tidak bisa memakai X?" menjadi pertanyaan yang bisa dicek dengan satu perintah
- Ghost dan duplikat terangkat sebelum rilis, bukan saat task gagal
- Jumlah tool punya satu kontrak, bukan beberapa pin yang bisa berbeda

### Jadi lebih sulit
- Tool baru menuntut empat edit, dan kontrak jumlah perlu diubah saat inventaris bertambah
- Pembaca harus membedakan tiga gate yang mirip namanya: registrasi tool, prompt divisi, dan kontrak transport
- Gate hanya menangkap wiring yang terlupa, bukan gate yang mengukur nol

## Lihat juga

- [ADR-0002 — Sistem Laci untuk Ratusan Tool](ADR-0002-sistem-laci-untuk-tool.md)
- [ADR-0014 — Pindai Kosong Adalah Kegagalan, Bukan Lolos](ADR-0014-pindai-kosong-adalah-kegagalan.md)
