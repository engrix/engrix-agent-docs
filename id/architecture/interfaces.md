# Antarmuka dan Jangkauan

Halaman ini membahas empat permukaan UI, jangkauan tool di belakangnya, permukaan tempat agent menulis, dan bagaimana sebuah deployment dikemas.

Keempat permukaan itu adalah satu build yang dirender pada empat ukuran. Hanya pembungkus desktop yang benar-benar kode native.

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

Mode-nya tinggal di satu store (`store/uiModeStore.ts`), yang menulis atribut `data-ui-mode` di root dokumen. CSS membaca atribut itu, jadi berpindah permukaan menyembunyikan app shell tanpa meng-unmount React. State chat dan stream bertahan melewati perpindahan itu, dan pindah dari full ke panel tidak pernah memutus sesi.

Shell desktop adalah layer tipis. Ia memuat build frontend yang identik dengan flag `?ui=desktop` dan menyambung ke instance yang sudah berjalan lewat health check. Ia tidak pernah menduplikasi engine. Flag URL itu menang atas preferensi tersimpan dan tidak pernah ikut dipersistensi, sehingga jendela desktop tidak bisa terbuka lagi sebagai jendela mode browser tanpa sengaja.

## Apa yang bisa dijangkau agent

Inventaris tool (lihat [sistem tool](tool-system.md)) memberi agent akses ke lingkungan berikut:

- Mesin lokal: terminal sandbox, filesystem, kernel Python persisten, tool kode LSP, debugger, test runner.

- Browser: fork Firefox anti-deteksi untuk otomasi dan kerja multi-akun, plus Chrome asli owner lewat CDP dengan pagar profil terlindungi untuk sesi yang sudah login.

- Perangkat: kontrol ADB Android (tap, swipe, type, install, scrcpy) dan kontrol desktop Windows native (lihat, klik, dan ketik di jendela mana pun, UI Automation, pencocokan template piksel).

- Remote: administrasi VPS lewat SSH dengan shell, PTY persisten, filesystem remote, transfer file, systemd, dan port forwarding.

- Komunikasi: manajemen channel bot Telegram plus akses akun pribadi, Gmail API dan IMAP.

- Riset keamanan: pipeline recon, scan, dan exploit, OSINT, threat intel, reverse engineering biner.

- Git dan GitHub: operasi repo lokal dan administrasi remote penuh.

## Permukaan untuk output agent sendiri

Agent bisa menyerahkan pekerjaan dalam bentuk yang dibaca orang, di dua permukaan di luar jendela chat.

Panel artefak menyimpan dokumen dan halaman HTML hidup yang dipublikasikan agent. Owner bisa membukanya, memberi komentar dengan anchor paragraf, dan membaca setiap versi sebelumnya. Agent menulis ke sana lewat tool alih-alih meminta owner menyalin file.

File explorer dan diff review mengubah usulan edit menjadi diff yang bisa direview dengan langkah approval, bukan tulisan senyap.

Kedua permukaan itu didukung engine: `publication/` untuk artefak dan `app/approvals.py` untuk edit. Itulah sebabnya keduanya berperilaku identik di setiap permukaan.

## Deployment

Portable pack membundel source, virtual environment, dan build frontend di balik satu launcher `engrix.exe`. Taruh foldernya di path mana pun lalu klik dua kali.

Engine-nya tetap proses lokal biasa karena butuh akses hardware nyata: kamera, ADB, kontrol desktop. Layanan pendukung berjalan di Docker Compose.
