# ADR-0008 — Empat Permukaan dari Satu Build

**Status:** Accepted
**Tanggal:** 2026-10-16
**Keputusan oleh:** engrix

## Konteks

Agent yang hidup di desktop butuh dua UI dengan kebutuhan yang saling bertentangan. Kerja mendalam butuh workspace penuh. Kerja latar belakang butuh jendela pendamping kecil yang tetap tersedia di atas aplikasi lain. Membangun keduanya sebagai aplikasi terpisah berarti logika frontend terduplikasi, perawatan berlipat, dan permukaan yang saling meleset.

## Opsi yang dipertimbangkan

### Opsi A — Web app dan desktop app terpisah
- plus: tiap permukaan bisa dirilis dan diubah sendiri-sendiri
- minus: logika frontend terduplikasi dan fitur baru harus diimplementasikan dua kali

### Opsi B — Satu build, empat mode UI
- plus: satu basis kode untuk semua permukaan
- minus: mode harus dikelola sebagai konfigurasi runtime, bukan sebagai aplikasi berbeda

## Keputusan

Satu build React melayani empat mode. `uiModeStore.ts:21` mendefinisikan `"full" | "panel" | "bubble" | "desktop"`. Flag URL di `:25-28` menang atas localStorage dan tidak dipersist, sehingga jendela desktop selalu membuka mode desktop. Atribut `data-ui-mode` di `:48` dipakai sebagai penanda permukaan. Panel compact memakai lebar 380px dari `copilot.css:92`.

Shell Electron sengaja tipis. `desktop/main.js:251` memuat `${BASE_URL}/?ui=desktop`, `:152` memanggil `setAlwaysOnTop`, `:140` `skipTaskbar`, dan `:61` health check `/api/status`. Produknya bernama "Engrix Copilot" di `desktop/package.json:3`. Shell tidak pernah menggandakan engine: health check mendeteksi engine yang sudah berjalan lalu menyambung ke sana.

## Konsekuensi

### Jadi lebih baik
- Fitur seperti chat streaming, approval file, dan upload tersedia di semua permukaan begitu rilis
- Jendela desktop berperilaku seperti copilot dan tidak membawa logika bisnis sendiri
- Mode bubble dan panel tidak menambah pipeline build

### Jadi lebih sulit
- Shell desktop bergantung pada engine yang dilayani secara lokal
- Perubahan store UI mode harus dijaga agar tidak merusak preferensi pengguna di mode non-desktop
- Empat mode berarti empat kombinasi kondisi yang perlu diuji saat fitur baru masuk

## Lihat juga

- [ADR-0001 — Satu Proses Melayani Semua](ADR-0001-satu-proses-melayani-semua.md)
- [ADR-0015 — Dua Edisi Bahasa, Satu Nomor per Keputusan](ADR-0015-tata-letak-publikasi-bilingual.md)
