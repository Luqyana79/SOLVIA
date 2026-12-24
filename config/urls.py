from django.contrib import admin
from django.urls import path, include
from soal import views as v

urlpatterns = [
    path('admin/', admin.site.urls),
    path('akun/daftar/', v.daftar, name='daftar'),
    path('akun/hapus/', v.hapus_akun, name='hapus_akun'),
    path('akun/', include('django.contrib.auth.urls')),
    path('', v.beranda, name='beranda'),
    path('privasi/', v.privasi, name='privasi'),
    path('matkul/', v.matkul, name='matkul'),
    path('matkul/<int:pk>/', v.detail_matkul, name='detail_matkul'),
    path('soal/<int:pk>/', v.detail_soal, name='soal'),
    path('quiz/<int:pk>/', v.quiz, name='quiz'),
    path('progres/', v.progres, name='progres'),
]
