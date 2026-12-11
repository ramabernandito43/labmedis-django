from datetime import date
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import JenisPemeriksaan, Pasien, Pemeriksaan


class BaseTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("petugas", password="rahasia123")
        self.pasien = Pasien.objects.create(no_rm="RM-1", nama="Andi", tanggal_lahir=date(1995, 5, 5), jenis_kelamin="L")
        self.jenis = JenisPemeriksaan.objects.create(nama="Hemoglobin", kategori="Hematologi", satuan="g/dL", harga=25000)

    def masuk(self):
        self.client.login(username="petugas", password="rahasia123")


class AuthTest(BaseTest):
    def test_halaman_butuh_login(self):
        for name in ["dashboard", "pasien_list", "pemeriksaan_list", "jenis_list"]:
            r = self.client.get(reverse(name))
            self.assertRedirects(r, f"{reverse('login')}?next={reverse(name)}")

    def test_login_berhasil(self):
        r = self.client.post(reverse("login"), {"username": "petugas", "password": "rahasia123"})
        self.assertRedirects(r, reverse("dashboard"))

    def test_login_salah(self):
        r = self.client.post(reverse("login"), {"username": "petugas", "password": "salah"})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout(self):
        self.masuk()
        r = self.client.post(reverse("logout"))
        self.assertRedirects(r, reverse("login"))
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)


class PasienCrudTest(BaseTest):
    def setUp(self):
        super().setUp(); self.masuk()

    def test_create(self):
        r = self.client.post(reverse("pasien_create"), {"no_rm": "RM-2", "nama": "Sari", "tanggal_lahir": "2000-01-01", "jenis_kelamin": "P"})
        self.assertRedirects(r, reverse("pasien_list"))
        self.assertTrue(Pasien.objects.filter(no_rm="RM-2").exists())

    def test_read_dan_cari(self):
        r = self.client.get(reverse("pasien_list"), {"q": "Andi"})
        self.assertContains(r, "Andi")
        self.assertNotContains(self.client.get(reverse("pasien_list"), {"q": "zzz"}), "RM-1")

    def test_update(self):
        self.client.post(reverse("pasien_update", args=[self.pasien.pk]),
                         {"no_rm": "RM-1", "nama": "Andi Baru", "tanggal_lahir": "1995-05-05", "jenis_kelamin": "L"})
        self.pasien.refresh_from_db()
        self.assertEqual(self.pasien.nama, "Andi Baru")

    def test_delete(self):
        self.client.post(reverse("pasien_delete", args=[self.pasien.pk]))
        self.assertFalse(Pasien.objects.exists())

    def test_no_rm_unik(self):
        r = self.client.post(reverse("pasien_create"), {"no_rm": "RM-1", "nama": "X", "tanggal_lahir": "2000-01-01", "jenis_kelamin": "L"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Pasien.objects.count(), 1)


class PemeriksaanTest(BaseTest):
    def setUp(self):
        super().setUp(); self.masuk()

    def buat(self, **kw):
        data = {"pasien": self.pasien.pk, "jenis": self.jenis.pk, "tanggal": "2026-12-11", "status": "menunggu"}
        data.update(kw)
        return self.client.post(reverse("pemeriksaan_create"), data)

    def test_buat_permintaan(self):
        self.assertRedirects(self.buat(), reverse("pemeriksaan_list"))
        self.assertEqual(Pemeriksaan.objects.get().petugas, self.user)

    def test_selesai_wajib_ada_hasil(self):
        r = self.buat(status="selesai")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Pemeriksaan.objects.count(), 0)

    def test_input_hasil(self):
        self.buat()
        p = Pemeriksaan.objects.get()
        self.client.post(reverse("pemeriksaan_update", args=[p.pk]),
                         {"pasien": self.pasien.pk, "jenis": self.jenis.pk, "tanggal": "2026-12-11", "status": "selesai", "hasil": "14,0"})
        p.refresh_from_db()
        self.assertEqual((p.status, p.hasil), ("selesai", "14,0"))
        self.assertContains(self.client.get(p.get_absolute_url()), "14,0")

    def test_filter_status(self):
        self.buat()
        self.assertContains(self.client.get(reverse("pemeriksaan_list"), {"status": "menunggu"}), "Hemoglobin")
        self.assertNotContains(self.client.get(reverse("pemeriksaan_list"), {"status": "selesai"}), "Hemoglobin")

    def test_hapus(self):
        self.buat()
        self.client.post(reverse("pemeriksaan_delete", args=[Pemeriksaan.objects.get().pk]))
        self.assertEqual(Pemeriksaan.objects.count(), 0)


class JenisDanDashboardTest(BaseTest):
    def setUp(self):
        super().setUp(); self.masuk()

    def test_jenis_dipakai_tidak_bisa_dihapus(self):
        Pemeriksaan.objects.create(pasien=self.pasien, jenis=self.jenis, tanggal=date.today())
        self.client.post(reverse("jenis_delete", args=[self.jenis.pk]))
        self.assertTrue(JenisPemeriksaan.objects.exists())

    def test_jenis_crud(self):
        self.client.post(reverse("jenis_create"), {"nama": "Urin", "kategori": "Urinalisis", "harga": 10000})
        j = JenisPemeriksaan.objects.get(nama="Urin")
        self.client.post(reverse("jenis_update", args=[j.pk]), {"nama": "Urin Rutin", "kategori": "Urinalisis", "harga": 12000})
        j.refresh_from_db(); self.assertEqual(j.harga, 12000)
        self.client.post(reverse("jenis_delete", args=[j.pk]))
        self.assertFalse(JenisPemeriksaan.objects.filter(pk=j.pk).exists())

    def test_dashboard(self):
        Pemeriksaan.objects.create(pasien=self.pasien, jenis=self.jenis, tanggal=date.today(), status="selesai", hasil="13")
        r = self.client.get(reverse("dashboard"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["selesai"], 1)
        self.assertEqual(r.context["pendapatan"], 25000)
