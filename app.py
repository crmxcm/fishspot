from flask import Flask, render_template, request, redirect, url_for, send_file

from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# 📦 Configurare baza de date SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fishing.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 🐟 Modelul pentru o sesiune de pescuit
class FishingSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lake = db.Column(db.String(100), nullable=False)      # text liber (ex: Lacul Paulesti)
    date = db.Column(db.String(20), nullable=False)
    duration = db.Column(db.Integer, nullable=False)      # durata în ore
    stand = db.Column(db.String(100), nullable=False)     # text liber
    rods = db.Column(db.Integer, nullable=False)          # nr. lansete
    bait = db.Column(db.String(100))                      # momeală
    groundbait = db.Column(db.String(100))                # nadă
    fish_weight = db.Column(db.Float)                     # cantitatea de pește prins (kg)

# 🔧 Crează baza de date dacă nu există
with app.app_context():
    db.create_all()

# 🧾 Pagina principală — redirecționează spre lista sesiunilor
@app.route('/')
def home():
    return redirect(url_for('list_sessions'))

# ➕ Adaugă o nouă sesiune
@app.route('/add-session', methods=['GET', 'POST'])
def add_session():
    if request.method == 'POST':
        lake = request.form['lake']
        date = request.form['date']
        duration = int(request.form['duration'])
        stand = request.form['stand']
        rods = int(request.form['rods'])
        bait = request.form['bait']
        groundbait = request.form['groundbait']
        fish_weight = float(request.form['fish_weight'] or 0)

        new_session = FishingSession(
            lake=lake,
            date=date,
            duration=duration,
            stand=stand,
            rods=rods,
            bait=bait,
            groundbait=groundbait,
            fish_weight=fish_weight
        )

        db.session.add(new_session)
        db.session.commit()
        return redirect(url_for('list_sessions'))

    return render_template('add_session.html')

# 📋 Lista tuturor sesiunilor
@app.route('/sessions')
def list_sessions():
    sessions = FishingSession.query.all()
    return render_template('sessions_list.html', sessions=sessions)

# ✏️ Editare sesiune
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_session(id):
    session = FishingSession.query.get_or_404(id)
    if request.method == 'POST':
        session.lake = request.form['lake']
        session.date = request.form['date']
        session.duration = int(request.form['duration'])
        session.stand = request.form['stand']
        session.rods = int(request.form['rods'])
        session.bait = request.form['bait']
        session.groundbait = request.form['groundbait']
        session.fish_weight = float(request.form['fish_weight'] or 0)

        db.session.commit()
        return redirect(url_for('list_sessions'))

    return render_template('edit_session.html', session=session)

# 🗑️ Ștergere sesiune
@app.route('/delete/<int:id>')
def delete_session(id):
    session = FishingSession.query.get_or_404(id)
    db.session.delete(session)
    db.session.commit()
    return redirect(url_for('list_sessions'))
# 📤 Exportă sesiunile în Excel
@app.route('/export')
def export_sessions():
    from openpyxl import Workbook
    from io import BytesIO

    sessions = FishingSession.query.all()

    # Creăm un fișier Excel în memorie
    wb = Workbook()
    ws = wb.active
    ws.title = "Sesiuni pescuit"

    # Antet coloane
    ws.append(["ID", "Lacul", "Data", "Durata (ore)", "Stand", "Lansete", "Momeală", "Nadă", "Pește (kg)"])

    # Date
    for s in sessions:
        ws.append([
            s.id,
            s.lake,
            s.date,
            s.duration,
            s.stand,
            s.rods,
            s.bait or "",
            s.groundbait or "",
            s.fish_weight or 0
        ])

    # Salvăm fișierul în memorie
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name="sesiuni_pescuit.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


if __name__ == '__main__':
    app.run(debug=True)
