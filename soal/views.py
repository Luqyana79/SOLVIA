from django import forms
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import MataKuliah, Topik, Soal, Progress, Bookmark, HasilQuiz

class Daftar(UserCreationForm):
    first_name = forms.CharField(label='Nama', max_length=100)
    username = forms.EmailField(label='Email')
    setuju = forms.BooleanField(label='Saya setuju data saya diproses sesuai Kebijakan Privasi')
    class Meta:
        model = User
        fields = ['first_name', 'username']
    def clean_username(self):
        e = self.cleaned_data['username'].lower()
        if User.objects.filter(username=e).exists(): raise forms.ValidationError('Email sudah terdaftar.')
        return e
    def save(self, commit=True):
        self.instance.email = self.cleaned_data['username']
        return super().save(commit)

def daftar(r):
    f = Daftar(r.POST or None)
    if f.is_valid():
        login(r, f.save())
        return redirect('matkul')
    return render(r, 'daftar.html', {'form': f})

def beranda(r): return render(r, 'beranda.html', {'daftar': MataKuliah.objects.all()})
def privasi(r): return render(r, 'privasi.html')

def selesai(user):
    return set(Progress.objects.filter(user=user, benar=True).values_list('soal_id', flat=True))

@login_required
def matkul(r): return render(r, 'matkul.html', {'daftar': MataKuliah.objects.all()})

@login_required
def detail_matkul(r, pk):
    m = get_object_or_404(MataKuliah, pk=pk)
    q, t = r.GET.get('q', '').strip(), r.GET.get('tingkat', '')
    soal = Soal.objects.filter(topik__matkul=m).select_related('topik').order_by('topik__id', 'id')
    if q: soal = soal.filter(Q(teks__icontains=q) | Q(topik__nama__icontains=q))
    if t: soal = soal.filter(tingkat=t)
    return render(r, 'detail_matkul.html', {'m': m, 'soal': soal, 'q': q, 't': t, 'selesai': selesai(r.user), 'level': ['Mudah', 'Sedang', 'Sulit']})

@login_required
def detail_soal(r, pk):
    s = get_object_or_404(Soal, pk=pk)
    hint, langkah = s.daftar_hint(), s.daftar_langkah()
    key = f'soal{pk}'
    st = r.session.get(key, {'h': 0, 'l': 0, 'isi': '', 'ok': False})
    if r.method == 'POST':
        aksi = r.POST.get('aksi')
        isi = r.POST.get('jawaban', '').strip()[:200]
        if aksi == 'jawab' and isi:
            st.update(isi=isi, ok=s.benar(isi))
            Progress.objects.create(user=r.user, soal=s, jawaban=isi, benar=st['ok'])
        elif aksi == 'hint' and st['isi']: st['h'] += 1
        elif aksi == 'langkah' and st['isi']: st['l'] += 1
        elif aksi == 'ulang': st = {'h': 0, 'l': 0, 'isi': '', 'ok': False}
        elif aksi == 'tandai':
            b, baru = Bookmark.objects.get_or_create(user=r.user, soal=s)
            if not baru: b.delete()
        r.session[key] = st
        return redirect('soal', pk)
    lain = Soal.objects.filter(topik=s.topik).exclude(pk=pk)
    serupa = sorted(lain, key=lambda x: x.tingkat != s.tingkat)[:3]
    return render(r, 'soal.html', {'s': s, 'st': st, 'hint': hint[:st['h']], 'ada_hint': st['h'] < len(hint),
        'langkah': langkah[:st['l']], 'ada_langkah': st['l'] < len(langkah), 'tampil': st['ok'] or (st['isi'] and st['l'] >= len(langkah)),
        'serupa': serupa, 'tanda': Bookmark.objects.filter(user=r.user, soal=s).exists()})

@login_required
def quiz(r, pk):
    t = get_object_or_404(Topik, pk=pk)
    soal, skor = list(t.soal.all()), None
    if r.method == 'POST' and soal:
        for s in soal:
            s.isi = r.POST.get(f's{s.pk}', '').strip()
            s.ok = s.benar(s.isi)
        skor = sum(s.ok for s in soal)
        HasilQuiz.objects.create(user=r.user, topik=t, skor=skor, total=len(soal))
    return render(r, 'quiz.html', {'t': t, 'soal': soal, 'skor': skor})

@login_required
def progres(r):
    done = selesai(r.user)
    baris = []
    for m in MataKuliah.objects.all():
        ids = set(Soal.objects.filter(topik__matkul=m).values_list('id', flat=True))
        baris.append((m, len(ids & done), len(ids)))
    return render(r, 'progres.html', {'baris': baris, 'riwayat': Progress.objects.filter(user=r.user).select_related('soal')[:20],
        'tanda': Bookmark.objects.filter(user=r.user).select_related('soal'), 'quiz': HasilQuiz.objects.filter(user=r.user).select_related('topik')[:10]})

@login_required
def hapus_akun(r):
    if r.method == 'POST' and not r.user.is_staff:
        if r.user.check_password(r.POST.get('sandi', '')):
            u = r.user
            logout(r); u.delete()
            return redirect('beranda')
        messages.error(r, 'Kata sandi salah, akun tidak dihapus.')
    return redirect('progres')
