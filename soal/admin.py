from django.contrib import admin
from .models import MataKuliah, Topik, Soal

admin.site.site_header = 'Kelola Konten'
admin.site.register(MataKuliah, list_display=['nama', 'semester'])
admin.site.register(Topik, list_display=['nama', 'matkul'], list_filter=['matkul'])
admin.site.register(Soal, list_display=['kode', 'topik', 'tingkat'], list_filter=['topik__matkul', 'tingkat'], search_fields=['kode', 'teks'])
