from django.conf import settings
from django.db import models
from .util import cocok

USER = settings.AUTH_USER_MODEL

class MataKuliah(models.Model):
    nama = models.CharField(max_length=100, unique=True)
    semester = models.PositiveSmallIntegerField()
    class Meta:
        ordering = ['semester', 'nama']
        verbose_name_plural = 'mata kuliah'
    def __str__(self): return self.nama

class Topik(models.Model):
    matkul = models.ForeignKey(MataKuliah, models.CASCADE, related_name='topik')
    nama = models.CharField(max_length=100)
    ringkasan = models.TextField('ringkasan materi', blank=True)
    class Meta:
        unique_together = ['matkul', 'nama']
        verbose_name_plural = 'topik'
    def __str__(self): return f'{self.matkul} - {self.nama}'

class Soal(models.Model):
    kode = models.CharField(max_length=30, unique=True)
    topik = models.ForeignKey(Topik, models.CASCADE, related_name='soal')
    tingkat = models.CharField(max_length=6, choices=[(x, x) for x in ('Mudah', 'Sedang', 'Sulit')])
    teks = models.TextField('soal')
    jawaban = models.CharField(max_length=200)
    toleransi = models.FloatField(default=0.005, help_text='Selisih yang diterima untuk jawaban angka')
    hint = models.TextField(blank=True, help_text='Satu hint per baris')
    pembahasan = models.TextField(help_text='Satu langkah per baris')
    class Meta:
        ordering = ['id']
        verbose_name_plural = 'soal'
    def __str__(self): return f'{self.kode}: {self.teks[:50]}'
    def benar(self, isi): return cocok(isi, self.jawaban, self.toleransi)
    def daftar_hint(self): return [x for x in self.hint.splitlines() if x.strip()]
    def daftar_langkah(self): return [x for x in self.pembahasan.splitlines() if x.strip()]

class Progress(models.Model):
    user = models.ForeignKey(USER, models.CASCADE)
    soal = models.ForeignKey(Soal, models.CASCADE)
    jawaban = models.CharField(max_length=200)
    benar = models.BooleanField()
    waktu = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-waktu']

class Bookmark(models.Model):
    user = models.ForeignKey(USER, models.CASCADE)
    soal = models.ForeignKey(Soal, models.CASCADE)
    class Meta: unique_together = ['user', 'soal']

class HasilQuiz(models.Model):
    user = models.ForeignKey(USER, models.CASCADE)
    topik = models.ForeignKey(Topik, models.CASCADE)
    skor = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    waktu = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-waktu']
