from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from openpyxl import load_workbook
from soal.models import MataKuliah, Topik, Soal

WAJIB = ['kode', 'mata_kuliah', 'semester', 'topik', 'tingkat', 'soal', 'jawaban', 'langkah1']

class Command(BaseCommand):
    help = 'Impor soal dari Excel: python manage.py impor file.xlsx'
    def add_arguments(self, p): p.add_argument('file')

    @transaction.atomic
    def handle(self, *a, file, **k):
        wb = load_workbook(file, data_only=True)
        if 'Soal' not in wb.sheetnames: raise CommandError('Sheet "Soal" tidak ditemukan.')
        rows = wb['Soal'].iter_rows(values_only=True)
        head = [str(h or '').strip().lower() for h in next(rows)]
        if hilang := [c for c in WAJIB if c not in head]: raise CommandError(f'Kolom hilang: {", ".join(hilang)}')
        salah, kode, n = [], set(), 0
        for no, row in enumerate(rows, 2):
            d = {h: '' if v is None else str(v).strip() for h, v in zip(head, row)}
            if not any(d.values()): continue
            try:
                if kosong := [c for c in WAJIB if not d.get(c)]: raise ValueError(f'kosong: {", ".join(kosong)}')
                if d['kode'] in kode: raise ValueError('kode dobel')
                kode.add(d['kode'])
                if hasattr(row[head.index('jawaban')], 'year'): raise ValueError('jawaban terbaca sebagai tanggal; format sel sebagai Teks')
                tingkat = d['tingkat'].capitalize()
                if tingkat not in ('Mudah', 'Sedang', 'Sulit'): raise ValueError('tingkat harus Mudah/Sedang/Sulit')
                m, _ = MataKuliah.objects.update_or_create(nama=d['mata_kuliah'], defaults={'semester': int(float(d['semester']))})
                t, _ = Topik.objects.get_or_create(matkul=m, nama=d['topik'])
                if d.get('ringkasan_materi'):
                    t.ringkasan = d['ringkasan_materi']; t.save()
                gabung = lambda awalan: '\n'.join(d[h].replace('\n', ' ') for h in head if h.startswith(awalan) and d[h])
                s = Soal.objects.filter(kode=d['kode']).first() or Soal(kode=d['kode'])
                s.topik, s.tingkat, s.teks, s.jawaban = t, tingkat, d['soal'], d['jawaban']
                s.hint, s.pembahasan = gabung('hint'), gabung('langkah')
                s.toleransi = float((d.get('toleransi') or '0.005').replace(',', '.'))
                s.full_clean(); s.save(); n += 1
            except Exception as e:
                salah.append(f'Baris {no}: {e}')
        if salah: raise CommandError('Tidak ada yang disimpan. Perbaiki:\n' + '\n'.join(salah))
        self.stdout.write(f'Berhasil mengimpor {n} soal.')
