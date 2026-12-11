# LabMedis - Sistem Administrasi Laboratorium Medis

Website berbasis Django untuk mengelola administrasi laboratorium medis: data pasien, permintaan pemeriksaan, input hasil, dan katalog layanan. Dibuat sebagai tugas project individu.

**Teknologi:** Python 3, Django, SQLite, HTML + CSS.

## Cara menjalankan
```
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo     # akun admin/admin123 + data contoh
python manage.py runserver
```
Buka http://127.0.0.1:8000/ lalu masuk dengan `admin` / `admin123`.

## Fitur
- Login dan Logout (django.contrib.auth; semua halaman wajib login)
- Fitur 1: Manajemen pasien (CRUD, pencarian, riwayat pemeriksaan)
- Fitur 2: Pemeriksaan laboratorium (CRUD, input hasil, filter status, cetak hasil)
- Fitur 3: Katalog jenis pemeriksaan (CRUD, nilai rujukan, tarif)
- Fitur 4: Dashboard ringkasan dan antrean
- Database: SQLite (3 tabel berelasi: Pasien, JenisPemeriksaan, Pemeriksaan)

## Screenshot
| Halaman | Gambar |
|---------|--------|
| Login | ![Login](screenshots/01-login.png) |
| Dashboard | ![Dashboard](screenshots/02-dashboard.png) |
| Daftar pasien | ![Pasien](screenshots/03-pasien.png) |
| Form tambah pasien | ![Form pasien](screenshots/04-form-pasien.png) |
| Daftar pemeriksaan | ![Pemeriksaan](screenshots/05-pemeriksaan.png) |
| Detail hasil pemeriksaan | ![Hasil](screenshots/06-hasil.png) |
| Jenis pemeriksaan | ![Jenis](screenshots/07-jenis.png) |

## Struktur folder
```
config/        pengaturan project Django
lab/           aplikasi utama (models, views, forms, templates, static, tests)
screenshots/   gambar halaman website
manage.py
requirements.txt
```

## Akun demo
Setelah `python manage.py seed_demo`: username `admin`, password `admin123`.

## Pengujian
Otomatis: `python manage.py test lab` (17 test: autentikasi, CRUD, validasi, filter, dashboard).

Manual:
| No | Skenario | Langkah | Hasil yang diharapkan |
|----|----------|---------|-----------------------|
| 1 | Akses tanpa login | Buka /pasien/ | Diarahkan ke halaman login |
| 2 | Login salah | Isi password salah | Pesan error, tetap di login |
| 3 | Login benar | admin/admin123 | Masuk ke dashboard |
| 4 | Tambah pasien | Pasien > Tambah pasien > simpan | Muncul di daftar + pesan sukses |
| 5 | No. RM ganda | Tambah pasien dengan No. RM sama | Ditolak dengan pesan error |
| 6 | Ubah pasien | Klik Ubah, ganti nama | Data berubah |
| 7 | Hapus pasien | Klik Hapus > konfirmasi | Data hilang dari daftar |
| 8 | Permintaan pemeriksaan | Pemeriksaan > Permintaan baru | Status Menunggu, tampil di antrean |
| 9 | Selesai tanpa hasil | Set status Selesai, hasil kosong | Ditolak dengan pesan |
| 10 | Input hasil | Isi hasil, status Selesai | Hasil tampil di detail dan dashboard |
| 11 | Filter/cari | Gunakan filter status dan kolom cari | Daftar tersaring |
| 12 | Hapus jenis terpakai | Hapus jenis yang sudah dipakai | Ditolak dengan pesan |
| 13 | Logout | Klik Keluar | Kembali ke login, halaman terkunci |

## Identitas
Nama: ........  |  NIM: ........  |  Kelas: ........
