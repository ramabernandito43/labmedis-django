from django.contrib.auth import views as auth
from django.urls import path
from . import views as v

urlpatterns = [
    path("login/", auth.LoginView.as_view(template_name="registration/login.html",
                                          redirect_authenticated_user=True), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("", v.DashboardView.as_view(), name="dashboard"),

    path("pasien/", v.PasienList.as_view(), name="pasien_list"),
    path("pasien/tambah/", v.PasienCreate.as_view(), name="pasien_create"),
    path("pasien/<int:pk>/", v.PasienDetail.as_view(), name="pasien_detail"),
    path("pasien/<int:pk>/ubah/", v.PasienUpdate.as_view(), name="pasien_update"),
    path("pasien/<int:pk>/hapus/", v.PasienDelete.as_view(), name="pasien_delete"),

    path("pemeriksaan/", v.PemeriksaanList.as_view(), name="pemeriksaan_list"),
    path("pemeriksaan/tambah/", v.PemeriksaanCreate.as_view(), name="pemeriksaan_create"),
    path("pemeriksaan/<int:pk>/", v.PemeriksaanDetail.as_view(), name="pemeriksaan_detail"),
    path("pemeriksaan/<int:pk>/ubah/", v.PemeriksaanUpdate.as_view(), name="pemeriksaan_update"),
    path("pemeriksaan/<int:pk>/hapus/", v.PemeriksaanDelete.as_view(), name="pemeriksaan_delete"),

    path("jenis/", v.JenisList.as_view(), name="jenis_list"),
    path("jenis/tambah/", v.JenisCreate.as_view(), name="jenis_create"),
    path("jenis/<int:pk>/ubah/", v.JenisUpdate.as_view(), name="jenis_update"),
    path("jenis/<int:pk>/hapus/", v.JenisDelete.as_view(), name="jenis_delete"),
]
