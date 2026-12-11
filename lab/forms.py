from django import forms
from .models import JenisPemeriksaan, Pasien, Pemeriksaan


class DateInput(forms.DateInput):
    input_type = "date"

    def __init__(self, **kw):
        super().__init__(format="%Y-%m-%d", **kw)


class PasienForm(forms.ModelForm):
    class Meta:
        model = Pasien
        fields = ["no_rm", "nama", "tanggal_lahir", "jenis_kelamin", "telepon", "alamat"]
        widgets = {"tanggal_lahir": DateInput(), "alamat": forms.Textarea(attrs={"rows": 3})}


class JenisForm(forms.ModelForm):
    class Meta:
        model = JenisPemeriksaan
        fields = ["nama", "kategori", "satuan", "nilai_rujukan", "harga"]


class PemeriksaanForm(forms.ModelForm):
    class Meta:
        model = Pemeriksaan
        fields = ["pasien", "jenis", "tanggal", "status", "hasil", "catatan"]
        widgets = {"tanggal": DateInput(), "catatan": forms.Textarea(attrs={"rows": 3})}

    def clean(self):
        data = super().clean()
        if data.get("status") == "selesai" and not data.get("hasil"):
            self.add_error("hasil", "Isi hasil pemeriksaan sebelum status diubah menjadi Selesai.")
        return data
