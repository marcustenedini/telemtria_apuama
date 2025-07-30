import sqlite3  
from flask import Flask, render_template, redirect, url_for, request, jsonify
from database import *

def is_gps_data(data):
    """Verifica se os dados são do tipo GPS"""
    gps_fields = ['Lat', 'Lon', 'Speed']
    return all(field in data for field in gps_fields)

def is_can_data(data):
    """Verifica se os dados são do tipo CAN"""
    can_fields = [
        # CAN1 fields
        ['TPS', 'MAP', 'AirTemp', 'EngineTemp'],
        # CAN2 fields (nomes reduzidos)
        ['OP', 'FP', 'WP', 'G'],
        # CAN2 fields (nomes completos)
        ['OilPressure', 'FuelPressure', 'WaterPressure', 'Gear'],
        # CAN3 fields
        ['ExhaustO2', 'RPM', 'OilTemp', 'PitLimit']
    ]
    
    # Verifica se os dados correspondem a algum dos conjuntos CAN
    for field_set in can_fields:
        if all(field in data for field in field_set):
            return True
    return False

def is_legacy_data(data):
    """Verifica se os dados são do tipo legacy"""
    legacy_fields = ['velocidade', 'rpm', 'temperatura']
    return all(field in data for field in legacy_fields)

app = Flask(__name__)
# Inicializa o banco de dados
setup_database()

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
    try:
        data = request.json
        print(f"Dados recebidos: {data}")
        
        # Detecta automaticamente o tipo de dados baseado nos campos presentes
        if is_gps_data(data):
            # Dados GPS do SNIFFER
            insert_gps_data(data['Lat'], data['Lon'], data['Speed'])
            print(f"📍 Dados GPS inseridos: Lat={data['Lat']}, Lon={data['Lon']}, Speed={data['Speed']}")
            
        elif is_can_data(data):
            # Dados CAN do SNIFFER
            insert_can_data(
                tps=data.get('TPS'),
                map_pressure=data.get('MAP'),
                air_temp=data.get('AirTemp'),
                engine_temp=data.get('EngineTemp'),
                oil_pressure=data.get('OilPressure') or data.get('OP'),  # Suporte aos dois formatos
                fuel_pressure=data.get('FuelPressure') or data.get('FP'),
                water_pressure=data.get('WaterPressure') or data.get('WP'),
                gear=data.get('Gear') or data.get('G'),
                exhaust_o2=data.get('ExhaustO2'),
                rpm=data.get('RPM'),
                oil_temp=data.get('OilTemp'),
                pit_limit=data.get('PitLimit')
            )
            print(f"🏎️ Dados CAN inseridos com {len([k for k, v in data.items() if v is not None])} campos")
            
        elif is_legacy_data(data):
            # Dados legacy para compatibilidade
            insert_data(data['velocidade'], data['rpm'], data['temperatura'])
            print(f"📊 Dados legacy inseridos: V={data['velocidade']}, RPM={data['rpm']}, T={data['temperatura']}")
            
        else:
            print(f"❌ Formato de dados não reconhecido: {data}")
            return jsonify({"status": "error", "message": "Formato de dados não reconhecido"}), 400
        
        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        print(f"Erro ao processar dados: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/data", methods=["GET"])
def send_data():
    inicio = request.args.get('inicio')
    fim = request.args.get('fim')
    data = fetch_data(inicio, fim)
    return jsonify(data), 200

@app.route("/api/can_data", methods=["GET"])
def send_can_data():
    """Endpoint para buscar dados CAN"""
    limit = request.args.get('limit', type=int)
    data = fetch_can_data(limit)
    return jsonify(data), 200

@app.route("/api/can_data_consolidated", methods=["GET"])
def send_consolidated_can_data():
    """Endpoint para buscar dados CAN consolidados (mais eficiente para dashboard)"""
    data = fetch_consolidated_can_data()
    print(f"🔍 Dados consolidados: {data}")  # Debug
    if data:
        return jsonify(data), 200  # Retorna objeto diretamente
    else:
        return jsonify({}), 200

@app.route("/api/gps_data", methods=["GET"])
def send_gps_data():
    """Endpoint para buscar dados GPS"""
    limit = request.args.get('limit', type=int)
    data = fetch_gps_data(limit)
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
                         icon="VEL")

@app.route("/grafico/rpm")
def grafico_rpm():
    return render_template("grafico.html", 
                         metrica="rpm", 
                         unidade="RPM",
                         icon="RPM")

@app.route("/grafico/temperatura")
def grafico_temperatura():
    return render_template("grafico.html", 
                         metrica="temperatura", 
                         unidade="°C",
                         icon="TEMP")

# === ROTAS SNIFFER - DADOS CAN BUS ===

@app.route("/grafico/tps")
def grafico_tps():
    return render_template("grafico.html", 
                         metrica="tps", 
                         unidade="%",
                         icon="TPS")

@app.route("/grafico/map")
def grafico_map():
    return render_template("grafico.html", 
                         metrica="map", 
                         unidade="kPa",
                         icon="MAP")

@app.route("/grafico/airtemp")
def grafico_airtemp():
    return render_template("grafico.html", 
                         metrica="airtemp", 
                         unidade="°C",
                         icon="AIR")

@app.route("/grafico/enginetemp")
def grafico_enginetemp():
    return render_template("grafico.html", 
                         metrica="enginetemp", 
                         unidade="°C",
                         icon="ENG")

@app.route("/grafico/oilpressure")
def grafico_oilpressure():
    return render_template("grafico.html", 
                         metrica="oilpressure", 
                         unidade="bar",
                         icon="OIL")

@app.route("/grafico/fuelpressure")
def grafico_fuelpressure():
    return render_template("grafico.html", 
                         metrica="fuelpressure", 
                         unidade="bar",
                         icon="FUEL")

@app.route("/grafico/waterpressure")
def grafico_waterpressure():
    return render_template("grafico.html", 
                         metrica="waterpressure", 
                         unidade="bar",
                         icon="H2O")

@app.route("/grafico/gear")
def grafico_gear():
    return render_template("grafico.html", 
                         metrica="gear", 
                         unidade="",
                         icon="GEAR")

@app.route("/grafico/exhausto2")
def grafico_exhausto2():
    return render_template("grafico.html", 
                         metrica="exhausto2", 
                         unidade="%",
                         icon="O2")

@app.route("/grafico/oiltemp")
def grafico_oiltemp():
    return render_template("grafico.html", 
                         metrica="oiltemp", 
                         unidade="°C",
                         icon="TEMP")

# === ROTAS SNIFFER - DADOS GPS ===

@app.route("/grafico/lat")
def grafico_lat():
    return render_template("grafico.html", 
                         metrica="lat", 
                         unidade="°",
                         icon="LAT")

@app.route("/grafico/lon")
def grafico_lon():
    return render_template("grafico.html", 
                         metrica="lon", 
                         unidade="°",
                         icon="LON")

@app.route("/grafico/speed")
def grafico_speed():
    return render_template("grafico.html", 
                         metrica="speed", 
                         unidade="km/h",
                         icon="SPD")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)