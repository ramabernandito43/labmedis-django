from datetime import date, timedelta
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from lab.models import JenisPemeriksaan, Pasien, Pemeriksaan


class Command(BaseCommand):
    help = "Buat akun admin dan data contoh (username: admin, password: admin123)"

    def handle(self, *a, **kw):
        user, _ = User.objects.get_or_create(username="admin", defaults={"is_staff": True, "is_superuser": True})
        user.set_password("admin123"); user.is_staff = user.is_superuser = True; user.save()
        jenis = [
            ("Hemoglobin", "Hematologi", "g/dL", "12 - 16", 25000),
            ("Leukosit", "Hematologi", "/uL", "4.000 - 11.000", 25000),
            ("Gula Darah Puasa", "Kimia Klinik", "mg/dL", "70 - 100", 30000),
            ("Kolesterol Total", "Kimia Klinik", "mg/dL", "< 200", 45000),
            ("Urin Rutin", "Urinalisis", "", "Negatif", 35000),
        ]
        objs = [JenisPemeriksaan.objects.get_or_create(nama=n, defaults=dict(
            kategori=k, satuan=s, nilai_rujukan=r, harga=h))[0] for n, k, s, r, h in jenis]
        pasien = [
            ("RM-0001", "Siti Rahmawati", date(1990, 4, 12), "P", "081234560001", "Jl. Melati No. 3, Jakarta"),
            ("RM-0002", "Budi Santoso", date(1982, 9, 30), "L", "081234560002", "Jl. Kenanga No. 8, Bekasi"),
            ("RM-0003", "Ayu Lestari", date(2001, 1, 22), "P", "081234560003", "Jl. Anggrek No. 15, Depok"),
        ]
        ps = [Pasien.objects.get_or_create(no_rm=r, defaults=dict(
            nama=n, tanggal_lahir=t, jenis_kelamin=j, telepon=tl, alamat=al))[0] for r, n, t, j, tl, al in pasien]
        if not Pemeriksaan.objects.exists():
            today = date.today()
            Pemeriksaan.objects.create(pasien=ps[0], jenis=objs[0], tanggal=today, status="selesai", hasil="13,2", petugas=user)
            Pemeriksaan.objects.create(pasien=ps[1], jenis=objs[2], tanggal=today, status="diproses", petugas=user)
            Pemeriksaan.objects.create(pasien=ps[2], jenis=objs[3], tanggal=today - timedelta(days=1), status="menunggu", petugas=user)
        self.stdout.write(self.style.SUCCESS("Data contoh siap. Login: admin / admin123"))
