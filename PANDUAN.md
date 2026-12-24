# Panduan

## Coba di laptop (SQLite)
    python -m venv venv
    venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
    pip install Django==5.2.* openpyxl
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py impor template_soal.xlsx
    python manage.py runserver
Buka http://127.0.0.1:8000 (admin di /admin/).

## Publish (MySQL)
1. `pip install -r requirements.txt`, buat database MySQL (utf8mb4).
2. Set environment variable (di PythonAnywhere: di file WSGI, sebelum aplikasi dimuat, dan di konsol):
   DEBUG=0, SECRET_KEY (acak, panjang), ALLOWED_HOSTS (domain Anda), DB_NAME, DB_USER, DB_PASSWORD, DB_HOST.
   Untuk email reset kata sandi: EMAIL_HOST, EMAIL_USER, EMAIL_PASSWORD. Tanpa ini email tidak terkirim.
3. `migrate`, `createsuperuser`, `impor file.xlsx`, `collectstatic`.
4. Arahkan URL /static/ ke folder `staticfiles`, aktifkan HTTPS.
5. Isi nama dan email pengelola di `soal/templates/privasi.html`.

Impor menambah/memperbarui soal, tidak menghapus. Hapus lewat /admin/.
Backup database secara rutin.
