# Antarmuka: port, rute, dan permukaan

Halaman ini mendefinisikan permukaan yang dimiliki engine: WebSocket, HTTP, empat mode UI, dan pembungkus desktop. Setiap permukaan disertai bukti path engine.

## Transport WebSocket

Endpoint-nya adalah `/ws/{session_id}` di `backend/src/engrix/transport/routes/realtime.py:395`. Sembilan tipe pesan diproses di `realtime.py:449-665`.

| # | Tipe pesan | Baris |
|---|---|---|
| 1 | `chat_message` | `realtime.py:451` |
| 2 | `approve_edit` | `realtime.py:502` |
| 3 | `reject_edit` | `realtime.py:517` |
| 4 | `gate_answer` | `realtime.py:529` |
| 5 | `stop_request` | `realtime.py:542` |
| 6 | `browser_live_start` | `realtime.py:579` |
| 7 | `browser_live_stop` | `realtime.py:621` |
| 8 | `browser_input` | `realtime.py:641` |
| 9 | `ping` | `realtime.py:665` |

## Transport HTTP

| Definisi | Nilai | Sumber |
|---|---|---|
| Handler rute | 53 | decorator `@app`/`@router` di seluruh `backend/src/engrix` |
| Modul domain rute | 13 | `backend/src/engrix/transport/routes/` |
| File perakitan | `main.py` adalah 515 baris | `backend/src/engrix/main.py:470` |
| Rute catch-all SPA | `/{full_path:path}`, terdaftar terakhir | `backend/src/engrix/main.py:470` |
| Mount statis aset | `/assets` | `backend/src/engrix/main.py:468` |
| Mount file | `/files/exports`, `/files/recordings`, `/files/uploads` | `main.py:385-390` |
| Katalog model | `GET /api/models` | `backend/src/engrix/transport/routes/catalog.py:51-53` |

Alamat dan batas:

| Definisi | Nilai | Sumber |
|---|---|---|
| Host default | `127.0.0.1` | `backend/src/engrix/config.py:479` |
| Port default | `8420` | `config.py:484-486` |
| Health check shell desktop | `GET /api/status` | `desktop/main.js:61` |
| Lapisan auth | tidak ada | `config.py:504-509` |

Pesan error startup di `config.py:504-509` berbunyi: "This server has no auth layer; approval/WS endpoints execute irreversible actions." Endpoint approval dan WebSocket menjalankan aksi yang tidak bisa dibatalkan. Guard loopback mencegah server bind ke alamat selain `127.0.0.1`, `localhost`, atau `::1`.

## Empat mode UI

| Mode | Bentuk | Sumber |
|---|---|---|
| `full` | Workspace lengkap: chat, file explorer, kanvas artefak, diff review | `frontend/src/store/uiModeStore.ts:21` |
| `panel` | Panel copilot melayang 380px di atas workspace | `copilot.css:92`, `uiModeStore.ts:21` |
| `bubble` | Satu tombol brand dengan titik status hidup | `uiModeStore.ts:21` |
| `desktop` | Jendela Electron frameless, always-on-top, hotkey global, tray | `desktop/main.js:134-135`, `:152`, `uiModeStore.ts:21` |

Keempat mode dipilih saat runtime dari satu store (`frontend/src/store/uiModeStore.ts:21`). Flag `?ui=` menang atas preferensi tersimpan dan tidak dipersistensi.

Panel dan bubble adalah state visibilitas CSS dari pohon React yang sama, bukan aplikasi terpisah. `CopilotOverlay.tsx:135-150` menambahkan kelas `is-panel` dan menyembunyikan bubble lewat CSS; komponen tidak di-unmount, sehingga state chat dan stream bertahan.

![Agent Engrix bekerja di mode workspace penuh](../../../assets/agent-working.png)

Tangkapan workspace menunjukkan mode `full`: chat, file explorer, kanvas artefak, dan diff review dalam satu pohon React.

![Engrix chat saat awal dibuka](../../../assets/chat-start.png)

Tangkapan chat menunjukkan kondisi awal percakapan sebelum agent menghasilkan turn pertama.

## Pembungkus desktop

| Definisi | Nilai | Sumber |
|---|---|---|
| Product name | `Engrix Copilot` | `desktop/package.json:3` |
| Dimensi jendela | 400×640 | `desktop/main.js:134-135` |
| Frameless | ya | `desktop/main.js:2`, `:167` |
| Always-on-top | `setAlwaysOnTop(true, "floating")` | `desktop/main.js:152` |
| Sumber build | `frontend/dist` yang sama dengan browser | `main.js:465-470` |

Shell desktop memuat build frontend yang identik dengan flag `?ui=desktop` dan menyambung ke instance yang sudah berjalan lewat health check `/api/status`.

## Batas keamanan

Server tidak punya lapisan autentikasi. `backend/src/engrix/config.py:504-509` menyatakan: "This server has no auth layer; approval/WS endpoints execute irreversible actions." Konfigurasi menolak `WEB_HOST` selain loopback, sehingga permukaannya tetap lokal. Endpoint approval dan WebSocket bukan endpoint baca-saja.

## Jangkauan tool

Inventaris tool ada di [sistem tool](sistem-tool.md). Ringkasannya:

| Domain | Permukaan |
|---|---|
| Mesin lokal | terminal sandbox, filesystem, kernel Python persisten, LSP, debugger, test runner |
| Browser | fork Firefox anti-deteksi dan Chrome asli owner lewat CDP dengan pagar profil terlindungi |
| Perangkat | kontrol ADB Android dan kontrol desktop Windows native, UI Automation, pencocokan template piksel |
| Remote | administrasi VPS lewat SSH, shell, PTY persisten, filesystem remote, systemd, port forwarding |
| Komunikasi | bot Telegram plus akun pribadi, Gmail API dan IMAP |
| Riset keamanan | recon, scan, exploit, OSINT, threat intel, reverse engineering biner |
| Git dan GitHub | operasi repo lokal dan administrasi remote |

## Output agent

| Permukaan | Fungsi | Penopang engine |
|---|---|---|
| Panel artefak | dokumen dan halaman HTML yang dipublikasikan agent, dengan komentar ber-anchor dan versi sebelumnya | `publication/` |
| File explorer dan diff review | usulan edit sebagai diff dengan langkah approval | `app/approvals.py` |

Keduanya engine-backed, sehingga perilakunya identik di semua mode UI.

## Deployment

Portable pack membundel source, virtual environment, dan build frontend di balik launcher `engrix.exe`. Engine tetap proses lokal karena butuh akses kamera, ADB, dan kontrol desktop. Layanan pendukung berjalan di Docker Compose.

## Bacaan terkait

- [Sistem tool](sistem-tool.md) — 557 tool di balik 27 kategori yang dijangkau lewat permukaan ini.
- [Bentuk sistem](../../explanation/id/bentuk-sistem.md) — kenapa satu build dipakai empat permukaan.
- [ADR-0008: empat permukaan dari satu build](../../decisions/id/ADR-0008-empat-permukaan-dari-satu-build.md)
- [Keterbatasan yang diketahui](keterbatasan-yang-diketahui.md) — batas keamanan yang melekat pada transport ini.
