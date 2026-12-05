# Sistem tool: 557 tool di balik 27 laci

Halaman ini mendefinisikan ukuran registry tool, daftar kategori, dan aturan pemuatan kategori. Setiap angka di sini ditelusuri ke file di engine privat.

## Kontrak jumlah

| Fakta | Nilai | Sumber |
|---|---|---|
| Tool terdaftar | 557 | `backend/src/engrix/tools/registry_check.py:81` |
| Konstanta kontrak | `EXPECTED_REGISTRY_COUNT = 557` | `registry_check.py:81` |
| Kategori | 27 | `backend/src/engrix/tools/tool_categories.py:70` |
| Always-on | 17 | `tool_categories.py:1025` |
| Sub-domain | 55 | `tool_categories.py:621`, tersebar di 9 parent |
| Terkategori | 539 | registry hidup |
| Meta-tool | 1 (`open_tool_category`) | `registry_check.py:65` |

Aritmetika tutup persis: `539 + 17 + 1 = 557`.

Pemisahan tanggung jawab gate:

| Gate | Lokasi | Yang diperiksa |
|---|---|---|
| `registry_check.py` | engine, `backend/src/engrix/tools/registry_check.py:8-21` | ghost, missing, always-on, duplikat, dan kontrak jumlah di `:81` |
| `KNOWN_BY_DESIGN` | engine, `registry_check.py:65` | `{"open_tool_category"}` — pengecualian meta-tool |
| `scripts/verify_docs_claims.py` | repo docs ini | mencerminkan angka engine di atas; bukan sumber angka |

## Daftar 27 kategori

Diambil dari `TOOL_CATEGORIES` di `tool_categories.py:70`.

| # | Kategori | # | Kategori | # | Kategori |
|---|---|---|---|---|---|
| 1 | `browser` | 10 | `documents` | 19 | `subagent` |
| 2 | `browser_undetected` | 11 | `email_api` | 20 | `telegram_bot` |
| 3 | `code_search` | 12 | `email_imap` | 21 | `telethon` |
| 4 | `data_export` | 13 | `filesystem` | 22 | `terminal` |
| 5 | `debugger` | 14 | `git` | 23 | `test_runner` |
| 6 | `design` | 15 | `github` | 24 | `vision` |
| 7 | `desktop_control` | 16 | `kernel` | 25 | `vps` |
| 8 | `device_control` | 17 | `lsp` | 26 | `memory` |
| 9 | `docker` | 18 | `ops` | 27 | `security` |

Urutan di tabel dibaca per kolom. Daftar lengkapnya: `browser`, `browser_undetected`, `code_search`, `data_export`, `debugger`, `design`, `desktop_control`, `device_control`, `docker`, `documents`, `email_api`, `email_imap`, `filesystem`, `git`, `github`, `kernel`, `lsp`, `memory`, `ops`, `security`, `subagent`, `telegram_bot`, `telethon`, `terminal`, `test_runner`, `vision`, `vps`.

## Ukuran tiap kategori

Ukuran diambil dari himpunan `tools` di registry hidup.

| Kategori | Tool | Kategori | Tool | Kategori | Tool |
|---|---|---|---|---|---|
| `github` | 83 | `docker` | 51 | `vps` | 48 |
| `browser` | 39 | `security` | 37 | `design` | 33 |
| `documents` | 33 | `telethon` | 28 | `device_control` | 26 |
| `telegram_bot` | 21 | `desktop_control` | 20 | `email_api` | 17 |
| `email_imap` | 15 | `vision` | 10 | `data_export` | 9 |
| `browser_undetected` | 8 | `git` | 11 | `filesystem` | 7 |
| `kernel` | 6 | `lsp` | 7 | `terminal` | 7 |
| `subagent` | 6 | `test_runner` | 4 | `code_search` | 2 |
| `debugger` | 3 | `memory` | 3 | `ops` | 5 |

Catatan angka: komentar lama di `tool_categories.py:41` menulis `debugger (6)`; registry hidup menulis 3. Angka yang dipakai halaman ini adalah 3.

## Sub-domain

Sembilan parent sub-domain dengan ukuran langsungnya, dari `SUBDOMAINS` di `tool_categories.py:621`.

| Parent | Ukuran | Parent | Ukuran | Parent | Ukuran |
|---|---|---|---|---|---|
| `github` | 12 | `docker` | 8 | `vps` | 7 |
| `security` | 6 | `desktop_control` | 6 | `browser` | 5 |
| `design` | 5 | `device_control` | 3 | `telethon` | 3 |

Total 55 sub-domain. Ringkasannya: `github` (12), `docker` (8), `vps` (7), `security` (6), `desktop_control` (6), `browser` (5), `design` (5), `device_control` (3), `telethon` (3).

## Aturan pemuatan

| Aturan | Definisi | Sumber |
|---|---|---|
| Inventaris tetap | Tiap request membawa nama kategori, jumlah tool, dan contoh trigger. Schema penuh tidak ikut. | `tool_categories.py:1126-1129` |
| Routing eksplisit | Model menyebut kategori lewat `open_tool_category`, bukan pencarian kemiripan | `tool_categories.py:5-7` |
| Hot | Deskripsi penuh hanya untuk kategori yang dipakai dalam 3 task terakhir dan yang sudah terbuka | `tool_categories.py:1225-1227` |
| Cold | Kategori dingin menyimpan nama + contoh trigger; deskripsi penuh disuntik saat kategori aktif lagi | `tool_categories.py:1225-1227`, `:1232-1237` |
| Keluarga `code_workspace` | Satu panggilan membuka 5 laci sekaligus: `terminal`, `filesystem`, `kernel`, `lsp`, `code_search` | `tool_categories.py:598-599`, `:1005` |

Definisi cold: kategori yang tidak dipakai lebih dari 3 task kehilangan deskripsi penuh dari menu statis (`tool_categories.py:1132-1134`).

## Protokol registrasi

`registry_check.py` di engine menegakkan empat pemeriksaan struktural: ghost, missing, drift always-on, dan duplikat (`registry_check.py:8-21`). Pengecualian tunggal ada di `KNOWN_BY_DESIGN` (`:65`). Kontrak jumlah ada di satu konstanta (`:81`). Lima insiden terlupa import package mendorong gate ini (`ADR-0003`). Setiap penambahan mengikuti protokol empat titik: himpunan kategori, nama registry, literal router, dan import sampingan `__init__` package (`ADR-0003`).

Rincian keputusan ada di [ADR-0003 registry tool yang eksplisit](../../decisions/id/ADR-0003-registry-tool-yang-eksplisit.md).

## Bacaan terkait

- [Bentuk sistem](../../explanation/id/bentuk-sistem.md) — kenapa katalog ringkas dipakai, bukan schema penuh per request.
- [Antarmuka](antarmuka.md) — permukaan tempat tool dijalankan.
- [Keterbatasan yang diketahui](keterbatasan-yang-diketahui.md) — batas yang terukur pada registry dan jangkauan tool.
