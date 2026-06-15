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
