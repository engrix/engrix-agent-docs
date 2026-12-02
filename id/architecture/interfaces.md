# Antarmuka dan Jangkauan

Ada empat permukaan UI. Semuanya satu build yang dirender pada empat ukuran, dan hanya pembungkus desktop yang benar-benar kode native.

## Satu build, empat rendering

| Mode | Bentuk |
|---|---|
| **Full** | Workspace lengkap: chat, file explorer, kanvas artefak, diff review |
| **Panel** | Panel copilot melayang 380px di atas workspace |
| **Bubble** | Satu tombol brand dengan titik status hidup |
| **Desktop** | Jendela Electron frameless (400×640), always-on-top di atas aplikasi lain, hotkey global, ikon tray, dikecualikan dari screen capture |

```
satu build (frontend/dist)
    │
    ├─ full   workspace   ← browser, route default
    ├─ panel  380px       ← route sama, flag ui-mode
    ├─ bubble tombol      ← route sama, flag ui-mode
    └─ jendela desktop    ← shell Electron memuat dist dengan ?ui=desktop
                             (frameless · always-on-top · hotkey global · tray)
```

Mode-nya tinggal di satu store (`store/uiModeStore.ts`), yang menulis atribut `data-ui-mode` di root dokumen. CSS membaca atribut itu, jadi berpindah permukaan menyembunyikan app shell tanpa meng-unmount React. State chat dan stream selamat melewati perpindahan; pindah dari full ke panel tidak pernah memutus sesi.

Shell desktop adalah layer tipis. Ia memuat build frontend yang identik dengan flag `?ui=desktop`, tidak pernah menduplikasi engine, dan menyambung ke instance yang sudah berjalan lewat health check. Flag URL itu sengaja menang atas preferensi tersimpan dan tidak pernah ikut dipersistensi, jadi jendela desktop tidak bisa tanpa sengaja terbuka lagi sebagai jendela mode browser.

## Apa yang bisa dijangkau agent

Inventaris tool (lihat [sistem tool](tool-system.md)) memberi agent jangkauan nyata lintas lingkungan:

- **Mesin lokal**: terminal sandbox, filesystem, kernel Python persisten, tool kode semantik LSP, debugger, test runner
- **Browser**: dua engine. Fork Firefox anti-deteksi untuk otomasi dan kerja multi-akun, plus Chrome asli owner lewat CDP saat task butuh sesi login yang sebenarnya, dengan pagar profil terlindungi
- **Perangkat**: kontrol penuh ADB Android (tap, swipe, type, install, scrcpy) dan kontrol desktop Windows native (lihat, klik, dan ketik di jendela mana pun, UI Automation, pencocokan template piksel)
- **Remote**: administrasi VPS berbasis SSH dengan shell, PTY persisten, filesystem remote, transfer file, systemd, dan port forwarding
- **Komunikasi**: manajemen channel bot Telegram plus akses akun pribadi, Gmail API dan IMAP
- **Riset keamanan**: pipeline recon, scan, dan exploit, OSINT, threat intel, reverse engineering biner
- **Git dan GitHub**: operasi repo lokal dan administrasi remote penuh

## Permukaan untuk output agent sendiri

UI bukan cuma jendela chat. Dua permukaan ada supaya agent bisa menyerahkan pekerjaan dalam bentuk yang benar-benar dibaca orang.

**Panel artefak** menyimpan dokumen dan halaman HTML hidup yang dipublikasikan agent. Owner bisa membukanya, memberi komentar dengan anchor paragraf, dan membaca setiap versi sebelumnya. Agent menulis ke sana lewat tool, bukan dengan meminta owner menyalin file.

**File explorer dan diff review** mengubah setiap usulan edit menjadi diff yang bisa direview dengan langkah approval, bukan tulisan senyap.

Keduanya didukung engine (`publication/` untuk artefak, `app/approvals.py` untuk edit), dan itulah sebabnya keduanya bekerja identik di setiap permukaan.

## Deployment

Portable pack membundel source, virtual environment, dan build frontend di balik satu launcher `engrix.exe`. Taruh foldernya di path mana pun lalu klik dua kali.

Engine-nya tetap proses lokal biasa karena butuh akses hardware nyata: kamera, ADB, kontrol desktop. Layanan pendukung jalan di Docker Compose.
