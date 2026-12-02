# ADR-007 — Layering Satu Arah

**Status:** Diterima

Catatan ini menjelaskan bagaimana paket engine menjaga dependensinya tetap satu arah, dan seberapa besar aturan itu diperiksa mesin.

## Masalah

Codebase yang sudah tumbuh melenceng ke siklus. Kode UI mengimpor storage, storage mengimpor loop agent, dan semuanya mengimpor segalanya. Setiap fitur baru lalu lebih mahal dari sebelumnya, dan fitur yang kemarin jalan rusak tanpa sebab yang jelas.

Peristiwa pemicunya adalah reorganisasi struktural. Pertanyaannya adalah di mana file ditaruh, dan bagaimana struktur hasilnya bisa ditegakkan.

## Solusi

Engine adalah paket dengan satu arah dependensi:

```
config → paths → storage → memory → knowledge → formatting → curation
       → routing → personality → tools → ml → agent → subagent
       → publication → evaluation → transport → app → bootstrap → main
```

Layer atas boleh mengimpor layer bawah, tidak pernah sebaliknya. Kode domain tidak pernah menulis plumbing SQL. Orkestrasi tidak pernah membaca file config langsung. Pemisahan itu adalah kontrak perawatan: satu perbaikan logis mendarat di satu layer.

## Apa yang benar-benar ditegakkan, dan apa yang tidak

Aturan ini punya bagian yang ditegakkan gate dan satu bagian yang tidak ditegakkan gate mana pun. Kedua kelompoknya dicatat di bawah.

Ditegakkan oleh gate:

- Modul route tidak boleh mengimpor `engrix.main`. `scripts/route_module_check.py` menggagalkan build saat aturan itu dilanggar. Gate yang sama juga memverifikasi bahwa aritmatika path `parents[N]` tiap modul route masih menunjuk akar repo yang sebenarnya, yaitu kelas bug yang tidak menghasilkan exception, tidak menghasilkan test merah, dan membuat fitur diam-diam beroperasi di folder yang salah.
- Nama tingkat modul yang direferensikan tapi tidak pernah di-bound menggagalkan `scripts/module_binding_check.py`. Gate itu ada karena sebuah statement `import` pernah mendarat di dalam docstring. Teksnya lembam, `import engrix.main` tetap sukses, semua gate lolos, dan jalur chat melempar `NameError` di turn berikutnya.
- Wiring tool dan kategori dicek terhadap registry hidup (`check_registry_sync.py`, `check_contracts.py`).

Tidak ditegakkan oleh gate:

- Arah import lintas paket secara penuh. Audit dependensi yang memetakan setiap import lintas paket adalah pekerjaan sekali jalan saat migrasi dan bukan bagian dari repo yang dikirim. Audit itu menemukan satu-satunya dua back-edge nyata saat itu, yaitu modul router yang mengimpor dari loop agent, dan keduanya dibubarkan dengan memindahkan router ke layer bawah. Back-edge baru yang diperkenalkan besok akan tertangkap saat review, bukan oleh build yang gagal.

Celah itu dinyatakan di sini alih-alih dibiarkan implisit, supaya pembaca bisa tahu bagian kontrak mana yang akan ditangkap build yang gagal. Gate di atas menutup pelanggaran yang sudah pernah terjadi. Sisanya kontrak saat review dengan sejarah yang terdokumentasi.

## Konsekuensi

- Setiap perubahan punya tepat satu layer yang benar untuk mendarat.
- Dua kelas kegagalan yang sudah pernah menggigit codebase ini sekarang menjadi gate alih-alih kebiasaan.
- Migrasinya sendiri berjalan sebagai sekitar 35 commit berdisiplin (pindah, verifikasi, commit), dengan gate paritas registry hidup sebelum dan sesudah tiap langkah. Prosesnya tanpa downtime dan sepenuhnya bisa dibalik, dan setiap langkah di-push ke remote backup sebelum produksi disentuh.
