# ADR-008 — Empat Permukaan dari Satu Build

**Status:** Diterima

Catatan ini menjelaskan bagaimana empat permukaan UI dikirim dari satu build frontend.

## Masalah

Agent yang hidup di desktop butuh dua UI dengan kebutuhan yang saling bertentangan. Kerja mendalam butuh workspace penuh. Kerja latar belakang butuh jendela pendamping kecil yang tetap tersedia di atas aplikasi lain.

Membangun keduanya sebagai aplikasi terpisah, yaitu web app plus desktop app, berarti logika frontend terduplikasi, perawatan berlipat, dan permukaan yang saling meleset.

## Solusi

Satu build frontend, empat mode. Sebuah store UI-mode memilih permukaan saat runtime.

| Mode | Bentuk |
|---|---|
| Full | Workspace: chat, explorer, artifact canvas, review diff |
| Panel | Panel melayang 380px di atas workspace |
| Bubble | Satu tombol brand dengan dot status hidup |
| Desktop | Jendela Electron frameless, always-on-top, tray dan hotkey global |

Shell Electron sengaja tipis. Ia memuat build yang sama dengan query flag `?ui=desktop`, yang menang atas preferensi tersimpan dan tidak pernah menyimpan dirinya sendiri. Shell itu tidak pernah menggandakan engine: sebuah health check mendeteksi engine yang sudah berjalan lalu menyambung ke sana.

## Konsekuensi

- Fitur yang dibangun sekali (chat streaming, approval file, upload) tersedia di setiap permukaan begitu fitur itu rilis.
- Jendela desktop berperilaku seperti jendela copilot. Ia duduk di atas aplikasi lain, muncul tanpa mencuri fokus, dan dikecualikan dari screen capture, sementara isinya tidak memuat logika bisnis sendiri.
- Kendala yang ditimbulkannya pada deployment: shell desktop butuh engine yang dilayani secara lokal, dan arsitektur satu proses (ADR-001) sudah menjamin itu.
