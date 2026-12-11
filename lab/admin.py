from django.contrib import admin
from .models import JenisPemeriksaan, Pasien, Pemeriksaan

admin.site.register(Pasien)
admin.site.register(JenisPemeriksaan)
admin.site.register(Pemeriksaan)
