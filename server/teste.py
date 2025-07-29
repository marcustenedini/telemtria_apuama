import sqlite3  
from flask import Flask, render_template, redirect, url_for, request, jsonify
from database import init_db, insert_data, fetch_data, clear_data  # Importe a nova função

app = Flask(__name__)
# Inicializa o banco de dados
init_db()

# Rotas da aplicação
@app.route("/")
def homepage():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    # Qualquer login e senha são permitidos por enquanto
    return redirect(url_for("dashboard"))

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/api/data", methods=["POST"])
def receive_data():
    data = request.json
    insert_data(data['velocidade'], data['rpm'], data['temperatura'])
    return jsonify({"status": "success"}), 200

@app.route("/api/data", methods=["GET"])
def send_data():
    inicio = request.args.get('inicio')
    fim = request.args.get('fim')
    data = fetch_data(inicio, fim)
    return jsonify(data), 200

@app.route("/api/tempos", methods=["GET"])
def get_tempos():
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    c.execute("SELECT DISTINCT timestamp FROM dados ORDER BY timestamp ASC")
    tempos = [row[0] for row in c.fetchall()]
    conn.close()
    return jsonify(tempos), 200

@app.route("/plotagem")
def plotagem():
    return render_template("plotagem_estatica.html")

@app.route("/api/clear", methods=["POST"])
def clear_database():
    clear_data()
    return jsonify({"status": "success", "message": "Dados do banco de dados limpos"}), 200

@app.route("/grafico/velocidade")
def grafico_velocidade():
    return render_template("grafico.html", 
                         metrica="velocidade", 
                         unidade="km/h",
                         icon="🚗")

@app.route("/grafico/rpm")
def grafico_rpm():
    return render_template("grafico.html", 
                         metrica="rpm", 
                         unidade="RPM",
                         icon="⚙️")

@app.route("/grafico/temperatura")
def grafico_temperatura():
    return render_template("grafico.html", 
                         metrica="temperatura", 
                         unidade="°C",
                         icon="🌡️")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)