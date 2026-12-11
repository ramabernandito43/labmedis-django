from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q, Sum
from django.shortcuts import render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView, TemplateView

from .forms import JenisForm, PasienForm, PemeriksaanForm
from .models import JenisPemeriksaan, Pasien, Pemeriksaan


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "lab/dashboard.html"

    def get_context_data(self, **kw):
        ctx = super().get_context_data(**kw)
        today = timezone.localdate()
        ctx["total_pasien"] = Pasien.objects.count()
        ctx["hari_ini"] = Pemeriksaan.objects.filter(tanggal=today).count()
        per_status = dict(Pemeriksaan.objects.values_list("status").annotate(n=Count("id")))
        ctx["menunggu"] = per_status.get("menunggu", 0)
        ctx["diproses"] = per_status.get("diproses", 0)
        ctx["selesai"] = per_status.get("selesai", 0)
        ctx["pendapatan"] = (Pemeriksaan.objects.filter(status="selesai")
                             .aggregate(t=Sum("jenis__harga"))["t"] or 0)
        ctx["antrean"] = (Pemeriksaan.objects.exclude(status="selesai")
                          .select_related("pasien", "jenis").order_by("tanggal", "id")[:8])
        return ctx


class FlashMixin(LoginRequiredMixin):
    pesan = ""

    def form_valid(self, form):
        resp = super().form_valid(form)
        messages.success(self.request, self.pesan)
        return resp


# ---------- Pasien ----------
class PasienList(LoginRequiredMixin, ListView):
    model = Pasien
    template_name = "lab/pasien_list.html"
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(Q(nama__icontains=q) | Q(no_rm__icontains=q))
        return qs


class PasienDetail(LoginRequiredMixin, DetailView):
    model = Pasien
    template_name = "lab/pasien_detail.html"


class PasienCreate(FlashMixin, CreateView):
    model, form_class = Pasien, PasienForm
    template_name = "lab/form.html"
    success_url = reverse_lazy("pasien_list")
    pesan = "Pasien berhasil ditambahkan."
    extra_context = {"judul": "Tambah pasien", "kembali": reverse_lazy("pasien_list")}


class PasienUpdate(FlashMixin, UpdateView):
    model, form_class = Pasien, PasienForm
    template_name = "lab/form.html"
    success_url = reverse_lazy("pasien_list")
    pesan = "Data pasien diperbarui."
    extra_context = {"judul": "Ubah data pasien", "kembali": reverse_lazy("pasien_list")}


class PasienDelete(LoginRequiredMixin, DeleteView):
    model = Pasien
    template_name = "lab/confirm_delete.html"
    success_url = reverse_lazy("pasien_list")
    extra_context = {"kembali": reverse_lazy("pasien_list"),
                     "peringatan": "Seluruh riwayat pemeriksaan pasien ini ikut terhapus."}

    def form_valid(self, form):
        messages.success(self.request, "Pasien dihapus.")
        return super().form_valid(form)


# ---------- Jenis pemeriksaan ----------
class JenisList(LoginRequiredMixin, ListView):
    model = JenisPemeriksaan
    template_name = "lab/jenis_list.html"


class JenisCreate(FlashMixin, CreateView):
    model, form_class = JenisPemeriksaan, JenisForm
    template_name = "lab/form.html"
    success_url = reverse_lazy("jenis_list")
    pesan = "Jenis pemeriksaan ditambahkan."
    extra_context = {"judul": "Tambah jenis pemeriksaan", "kembali": reverse_lazy("jenis_list")}


class JenisUpdate(FlashMixin, UpdateView):
    model, form_class = JenisPemeriksaan, JenisForm
    template_name = "lab/form.html"
    success_url = reverse_lazy("jenis_list")
    pesan = "Jenis pemeriksaan diperbarui."
    extra_context = {"judul": "Ubah jenis pemeriksaan", "kembali": reverse_lazy("jenis_list")}


class JenisDelete(LoginRequiredMixin, DeleteView):
    model = JenisPemeriksaan
    template_name = "lab/confirm_delete.html"
    success_url = reverse_lazy("jenis_list")
    extra_context = {"kembali": reverse_lazy("jenis_list")}

    def form_valid(self, form):
        from django.db.models import ProtectedError
        try:
            resp = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "Jenis ini masih dipakai pemeriksaan, jadi tidak bisa dihapus.")
            return render(self.request, self.template_name,
                          {"object": self.object, "kembali": self.extra_context["kembali"]})
        messages.success(self.request, "Jenis pemeriksaan dihapus.")
        return resp


# ---------- Pemeriksaan ----------
class PemeriksaanList(LoginRequiredMixin, ListView):
    model = Pemeriksaan
    template_name = "lab/pemeriksaan_list.html"
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset().select_related("pasien", "jenis")
        q = self.request.GET.get("q", "").strip()
        st = self.request.GET.get("status", "")
        if q:
            qs = qs.filter(Q(pasien__nama__icontains=q) | Q(jenis__nama__icontains=q))
        if st:
            qs = qs.filter(status=st)
        return qs

    def get_context_data(self, **kw):
        ctx = super().get_context_data(**kw)
        ctx["status_pilihan"] = Pemeriksaan.STATUS
        return ctx


class PemeriksaanDetail(LoginRequiredMixin, DetailView):
    model = Pemeriksaan
    template_name = "lab/pemeriksaan_detail.html"


class PemeriksaanCreate(FlashMixin, CreateView):
    model, form_class = Pemeriksaan, PemeriksaanForm
    template_name = "lab/form.html"
    success_url = reverse_lazy("pemeriksaan_list")
    pesan = "Permintaan pemeriksaan dibuat."
    extra_context = {"judul": "Permintaan pemeriksaan baru", "kembali": reverse_lazy("pemeriksaan_list")}

    def get_initial(self):
        init = {"tanggal": timezone.localdate()}
        if self.request.GET.get("pasien"):
            init["pasien"] = self.request.GET["pasien"]
        return init

    def form_valid(self, form):
        form.instance.petugas = self.request.user
        return super().form_valid(form)


class PemeriksaanUpdate(FlashMixin, UpdateView):
    model, form_class = Pemeriksaan, PemeriksaanForm
    template_name = "lab/form.html"
    success_url = reverse_lazy("pemeriksaan_list")
    pesan = "Pemeriksaan diperbarui."
    extra_context = {"judul": "Ubah pemeriksaan / input hasil", "kembali": reverse_lazy("pemeriksaan_list")}

    def form_valid(self, form):
        form.instance.petugas = self.request.user
        return super().form_valid(form)


class PemeriksaanDelete(LoginRequiredMixin, DeleteView):
    model = Pemeriksaan
    template_name = "lab/confirm_delete.html"
    success_url = reverse_lazy("pemeriksaan_list")
    extra_context = {"kembali": reverse_lazy("pemeriksaan_list")}

    def form_valid(self, form):
        messages.success(self.request, "Pemeriksaan dihapus.")
        return super().form_valid(form)
