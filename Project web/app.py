from flask import Flask, render_template, request, redirect, session
import re
import os
import json

app = Flask(__name__)
# Kunci rahasia untuk mengaktifkan fitur session (keamanan login)
app.secret_key = "kunci_rahasia_unpam_2026"

FILE_USER = "users.txt"
FILE_DATA = "data_mahasiswa.json"

# ==========================================
# 1. FUNGSI PEMBANTU (LOGIKA & VALIDASI)
# ==========================================
def simpan_mahasiswa(daftar_baru):
    with open(FILE_DATA, 'w') as f:
        json.dump(daftar_baru, f, indent=4)

def ambil_mahasiswa():
    if os.path.exists(FILE_DATA):
        with open(FILE_DATA, 'r') as f:
            return json.load(f)
    return []

# ==========================================
# 2. RUTE HALAMAN (ROUTING)
# ==========================================

# A. Halaman Login (Pintu Gerbang Utama)
@app.route('/')
def halaman_login():
    return render_template('login.html')

# B. Proses Validasi Login
@app.route('/login', methods=['POST'])
def proses_login():
    user_in = request.form.get('username')
    pw_in = request.form.get('password')
    
    if os.path.exists(FILE_USER):
        with open(FILE_USER, "r") as f:
            for line in f:
                u, p = line.strip().split(",")
                if u == user_in and p == pw_in:
                    session['user'] = user_in # Catat di sistem kalau user ini sudah lolos login
                    return redirect('/dashboard')
                    
    return """
    <html>
    <head>
        <link rel="stylesheet" href="/static/style.css">
    </head>
    <body>
        <div class="login-container">
            <div class="login-card" style="text-align: center;">
                <h2 style="color: #dc3545; margin-bottom: 20px;">❌ Login Gagal</h2>
                <p style="color: #555555; font-size: 16px; margin-bottom: 25px;">Username atau Password yang kamu masukkan salah.</p>
                <a href="/" class="btn btn-signup" style="text-decoration: none; display: inline-block; width: auto; padding: 10px 25px; background-color: #6c757d;">Coba Lagi</a>
            </div>
        </div>
    </body>
    </html>
    """

# C. Halaman Daftar Akun (Sign Up)
@app.route('/signup', methods=['GET', 'POST'])
def halaman_signup():
    if request.method == 'POST':
        user = request.form.get('username')
        pw = request.form.get('password')
        
        # Validasi Regex: Hanya boleh huruf dan angka
        if not re.match("^[a-zA-Z0-9]+$", user):
            return """
<html>
<head>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <div class="login-container">
        <div class="login-card" style="text-align: center;">
            <h2 style="color: #ffc107; margin-bottom: 20px;">⚠️ Username Ditolak</h2>
            <p style="color: #555555; font-size: 16px; margin-bottom: 25px;">Username tidak boleh mengandung spasi atau simbol! Hanya boleh huruf dan angka.</p>
            <a href="/signup" class="btn btn-signup" style="text-decoration: none; display: inline-block; width: auto; padding: 10px 25px; background-color: #6c757d;">Kembali</a>
        </div>
    </div>
</body>
</html>
"""
            
        if len(pw) < 6:
            return "<h3>Password minimal 6 karakter! <a href='/signup'>Kembali</a></h3>"
            
        # Simpan akun ke users.txt (File I/O)
        with open(FILE_USER, "a") as f:
            f.write(f"{user},{pw}\n")
            
        return """
        <html>
        <head>
            <link rel="stylesheet" href="/static/style.css">
        </head>
        <body>
            <div class="login-container">
                <div class="login-card" style="text-align: center;">
                    <h2 style="color: #198754; margin-bottom: 20px;">🎉 Berhasil!</h2>
                    <p style="color: #555555; font-size: 16px; margin-bottom: 25px;">Akun kamu sudah sukses terdaftar di sistem.</p>
                    <a href="/" class="btn btn-login" style="text-decoration: none; display: inline-block; width: auto; padding: 10px 25px;">Silakan Login</a>
                </div>
            </div>
        </body>
        </html>
        """
        
    return render_template('signup.html')

# D. Halaman Utama Aplikasi (Dashboard Data Mahasiswa + Ditambahkan FITUR PENCARIAN)
@app.route('/dashboard')
def halaman_dashboard():
    # Proteksi Keamanan: Jika belum login, tendang balik ke halaman login
    if 'user' not in session:
        return redirect('/')
        
    data = ambil_mahasiswa()
    
    # --- TAMBAHAN FITUR: LINEAR SEARCH ---
    keyword = request.args.get('cari')  # Mengambil input dari form pencarian NIM
    pesan_cari = ""
    
    if keyword:
        ditemukan = False
        # Algoritma Linear Search: memeriksa data satu per satu
        for m in data:
            if m['nim'] == keyword:
                data = [m]  # Jika ketemu, ganti list data dengan data tunggal yang cocok
                pesan_cari = f"NIM '{keyword}' ditemukan! (Linear Search)"
                ditemukan = True
                break
        if not ditemukan:
            data = []  # Kosongkan tabel jika tidak ketemu
            pesan_cari = f"NIM '{keyword}' tidak ditemukan!"
            
    return render_template('index.html', mahasiswa=data, keyword=keyword, pesan_cari=pesan_cari)

# E. Proses Tambah Data Mahasiswa
@app.route('/tambah', methods=['POST'])
def proses_tambah():
    if 'user' not in session:
        return redirect('/')
        
    nim = request.form.get('nim')
    nama = request.form.get('nama')
    jurusan = request.form.get('jurusan')
    email = request.form.get('email')
    telp = request.form.get('telp')
    
    # Validasi Regex Email sederhana
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return """
        <html>
        <head>
            <link rel="stylesheet" href="/static/style.css">
        </head>
        <body>
            <div class="login-container">
                <div class="login-card" style="text-align: center;">
                    <h2 style="color: #dc3545; margin-bottom: 20px;">⚠️ Format Salah</h2>
                    <p style="color: #555555; font-size: 16px; margin-bottom: 25px;">Format email yang kamu masukkan tidak valid. Pastikan menggunakan tanda <strong>@</strong> dan <strong>.com</strong></p>
                    <a href="/dashboard" class="btn btn-signup" style="text-decoration: none; display: inline-block; width: auto; padding: 10px 25px; background-color: #6c757d;">Kembali</a>
                </div>
            </div>
        </body>
        </html>
        """
        
    data_lama = ambil_mahasiswa()
    mahasiswa_baru = {
        "nim": nim,
        "nama": nama,
        "jurusan": jurusan,
        "email": email,
        "telp": telp
    }
    data_lama.append(mahasiswa_baru)
    
    # BUBBLE SORT: Mengurutkan otomatis berdasarkan NIM setiap kali data bertambah
    n = len(data_lama)
    for i in range(n):
        for j in range(0, n-i-1):
            if data_lama[j]['nim'] > data_lama[j+1]['nim']:
                data_lama[j], data_lama[j+1] = data_lama[j+1], data_lama[j]
                
    simpan_mahasiswa(data_lama)
    return redirect('/dashboard')

# --- TAMBAHAN FITUR: HAPUS DATA ---
@app.route('/hapus/<nim>')
def proses_hapus(nim):
    if 'user' not in session:
        return redirect('/')
        
    data = ambil_mahasiswa()
    for i in range(len(data)):
        if data[i]['nim'] == nim:
            data.pop(i)  # Hapus data dari list berdasarkan posisinya
            break
            
    simpan_mahasiswa(data)
    return redirect('/dashboard')

# --- TAMBAHAN FITUR: EDIT / UPDATE DATA ---
@app.route('/edit', methods=['POST'])
def proses_edit():
    if 'user' not in session:
        return redirect('/')
        
    nim = request.form.get('nim')  # Target NIM kunci data yang mau diubah
    nama_baru = request.form.get('nama')
    jurusan_baru = request.form.get('jurusan')
    email_baru = request.form.get('email')
    telp_baru = request.form.get('telp')
    
    data = ambil_mahasiswa()
    ditemukan = False
    
    for m in data:
        if m['nim'] == nim:
            m['nama'] = nama_baru
            m['jurusan'] = jurusan_baru
            m['email'] = email_baru
            m['telp'] = telp_baru
            ditemukan = True
            break
            
    if not ditemukan:
        return f"""
        <html>
        <head><link rel="stylesheet" href="/static/style.css"></head>
        <body>
            <div class="login-container">
                <div class="login-card" style="text-align: center;">
                    <h2 style="color: #dc3545; margin-bottom: 20px;">⚠️ Gagal Update</h2>
                    <p style="color: #555555; font-size: 16px;">NIM target '{nim}' tidak ditemukan di sistem.</p>
                    <a href="/dashboard" class="btn btn-signup" style="text-decoration: none; display: inline-block; width: auto; padding: 10px 25px; background-color: #6c757d; margin-top:15px;">Kembali</a>
                </div>
            </div>
        </body>
        </html>
        """
        
    # Urutkan ulang dengan Bubble Sort setelah data diedit (opsional, menjaga kerapian)
    n = len(data)
    for i in range(n):
        for j in range(0, n-i-1):
            if data[j]['nim'] > data[j+1]['nim']:
                data[j], data[j+1] = data[j+1], data[j]

    simpan_mahasiswa(data)
    return redirect('/dashboard')

# F. Fitur Ekspor ke CSV (.Excel)
@app.route('/ekspor')
def proses_ekspor():
    if 'user' not in session:
        return redirect('/')
        
    data = ambil_mahasiswa()
    with open("ekspor_mahasiswa.csv", "w") as f:
        f.write("NIM,Nama,Jurusan,Email,NoTelp\n")
        for m in data:
            f.write(f"{m['nim']},{m['nama']},{m['jurusan']},{m['email']},{m['telp']}\n")
            
    return """
    <html>
    <head>
        <link rel="stylesheet" href="/static/style.css">
    </head>
    <body>
        <div class="login-container">
            <div class="login-card" style="text-align: center; max-width: 450px;">
                <h2 style="color: #198754; margin-bottom: 20px;">📊 Ekspor Berhasil!</h2>
                <p style="color: #555555; font-size: 15px; line-height: 1.5; margin-bottom: 25px;">
                    Data mahasiswa telah berhasil disimpan ke dalam file <br>
                    <strong style="color: #212529; background: #e9ecef; padding: 2px 6px; border-radius: 4px;">ekspor_mahasiswa.csv</strong>
                </p>
                <a href="/dashboard" class="btn btn-login" style="text-decoration: none; display: inline-block; width: auto; padding: 10px 25px;">Kembali ke Dashboard</a>
            </div>
        </div>
    </body>
    </html>
    """

# G. Fitur Logout (Keluar Sistem)
@app.route('/logout')
def proses_logout():
    session.pop('user', None) # Hapus status login
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)