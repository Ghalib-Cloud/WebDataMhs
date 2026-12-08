from flask import Flask, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_
from functools import wraps
#from waitress import serve

app = Flask(__name__)
app.secret_key = 'admin_datamhs_2026'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dbsMhs.db'

ADMIN_USERNAME = "admin_mhs"
ADMIN_PASSWORD = "admhs321"

db = SQLAlchemy(app)

class Mhs(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nim = db.Column(db.String(6))
    nama = db.Column(db.String(100))
    prodi = db.Column(db.String(50))
    sem = db.Column(db.String(2))
    email = db.Column(db.String(50))
    
def login_req(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            return redirect('/')
        return render_template('login.html', error='Wrong Username or Password')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/')
@login_req
def index():
    key = request.args.get('key')
    if key:
        dt = Mhs.query.filter(
            or_(
                Mhs.nim.contains(key),
                Mhs.nama.contains(key),
                Mhs.prodi.contains(key)
            )
        ).all()
    else:
        dt = Mhs.query.all()
    return render_template('index.html', data=dt, key=key)

@app.route('/tambah', methods=['POST'])
@login_req
def tambah():
    nim = request.form['nim']
    nama = request.form['nama']
    prodi = request.form['prodi']
    sem = request.form['sem']
    email = request.form['email']
    mahasiswa = Mhs(
        nim=nim,
        nama=nama,
        prodi=prodi,
        sem=sem,
        email=email
    )  
    db.session.add(mahasiswa)
    db.session.commit()
    return redirect('/')

@app.route('/delete/<int:id>')
@login_req
def hapus(id):
    mahasiswa = Mhs.query.get_or_404(id)
    db.session.delete(mahasiswa)
    db.session.commit()
    return redirect('/')

@app.route('/edit/<int:id>')
@login_req
def edit(id):
    mahasiswa = Mhs.query.get_or_404(id)
    return render_template('edit.html', mhs=mahasiswa)

@app.route('/update/<int:id>', methods=['POST'])
@login_req
def update(id):
    mahasiswa = Mhs.query.get_or_404(id)
    mahasiswa.nim = request.form['nim']
    mahasiswa.nama = request.form['nama']
    mahasiswa.prodi = request.form['prodi']
    mahasiswa.sem = request.form['sem']
    mahasiswa.email = request.form['email']
    db.session.commit()
    return redirect('/')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=False, port=5000)
    #serve(app, host='0.0.0.0', port=8080)
    