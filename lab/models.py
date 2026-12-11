from django.conf import settings
from django.db import models
from django.urls import reverse


class Pasien(models.Model):
    JK = [("L", "Laki-laki"), ("P", "Perempuan")]
    no_rm = models.CharField("No. rekam medis", max_length=20, unique=True)
    nama = models.CharField(max_length=120)
    tanggal_lahir = models.DateField()
    jenis_kelamin = models.CharField(max_length=1, choices=JK)
    telepon = models.CharField(max_length=20, blank=True)
    alamat = models.TextField(blank=True)
    dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nama"]
        verbose_name_plural = "pasien"

    def __str__(self):
        return f"{self.no_rm} - {self.nama}"

    def get_absolute_url(self):
        return reverse("pasien_detail", args=[self.pk])


class JenisPemeriksaan(models.Model):
    nama = models.CharField(max_length=100, unique=True)
    kategori = models.CharField(max_length=60, help_text="Contoh: Hematologi, Kimia Klinik, Urinalisis")
    satuan = models.CharField(max_length=30, blank=True)
    nilai_rujukan = models.CharField(max_length=80, blank=True)
    harga = models.PositiveIntegerField(default=0, help_text="Dalam rupiah")

    class Meta:
        ordering = ["kategori", "nama"]
        verbose_name_plural = "jenis pemeriksaan"

    def __str__(self):
        return self.nama


class Pemeriksaan(models.Model):
    STATUS = [("menunggu", "Menunggu"), ("diproses", "Diproses"), ("selesai", "Selesai")]
    pasien = models.ForeignKey(Pasien, on_delete=models.CASCADE, related_name="pemeriksaan")
    jenis = models.ForeignKey(JenisPemeriksaan, on_delete=models.PROTECT, related_name="pemeriksaan")
    tanggal = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS, default="menunggu")
    hasil = models.CharField(max_length=120, blank=True)
    catatan = models.TextField(blank=True)
    petugas = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.SET_NULL)

    class Meta:
        ordering = ["-tanggal", "-id"]
        verbose_name_plural = "pemeriksaan"

    def __str__(self):
        return f"{self.jenis} - {self.pasien.nama}"

    def get_absolute_url(self):
        return reverse("pemeriksaan_detail", args=[self.pk])
