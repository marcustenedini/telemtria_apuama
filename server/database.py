import sqlite3
from datetime import datetime, timedelta

def insert_can_data(tps=None, map_pressure=None, air_temp=None, engine_temp=None,
                   oil_pressure=None, fuel_pressure=None, water_pressure=None, gear=None,
                   exhaust_o2=None, rpm=None, oil_temp=None, pit_limit=None):
    """Inserção simples - cada dado CAN cria um registro separado.
    A consolidação é feita no frontend da dashboard."""
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    timestamp_local = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    c.execute("""INSERT INTO dados_can 
                 (tps, map_pressure, air_temp, engine_temp, oil_pressure, fuel_pressure, 
                  water_pressure, gear, exhaust_o2, rpm, oil_temp, pit_limit, timestamp) 
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (tps, map_pressure, air_temp, engine_temp, oil_pressure, fuel_pressure,
               water_pressure, gear, exhaust_o2, rpm, oil_temp, pit_limit, timestamp_local))
    
    conn.commit()
    conn.close()

# Configuração das tabelas
def setup_database():
    conn = sqlite3.connect('telemetria.db')
    conn.row_factory = sqlite3.Row  # Para retornar dicionários
    c = conn.cursor()
    
    # Tabela legacy para compatibilidade
    c.execute('''CREATE TABLE IF NOT EXISTS dados
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  velocidade REAL,
                  rpm REAL,
                  temperatura REAL,
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    
    # Nova tabela para dados CAN do SNIFFER
    c.execute('''CREATE TABLE IF NOT EXISTS dados_can
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  tps REAL,
                  map_pressure REAL,
                  air_temp REAL,
                  engine_temp REAL,
                  oil_pressure REAL,
                  fuel_pressure REAL,
                  water_pressure REAL,
                  gear INTEGER,
                  exhaust_o2 REAL,
                  rpm INTEGER,
                  oil_temp REAL,
                  pit_limit INTEGER,
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    
    # Nova tabela para dados GPS do SNIFFER
    c.execute('''CREATE TABLE IF NOT EXISTS dados_gps
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  latitude REAL,
                  longitude REAL,
                  speed REAL,
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    
    conn.commit()
    conn.close()

# Função legacy para compatibilidade
def insert_data(velocidade, rpm, temperatura):
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    timestamp_local = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("INSERT INTO dados (velocidade, rpm, temperatura, timestamp) VALUES (?, ?, ?, ?)",
              (velocidade, rpm, temperatura, timestamp_local))
    conn.commit()
    conn.close()

# Nova função para inserir dados CAN
def insert_can_data(tps=None, map_pressure=None, air_temp=None, engine_temp=None, 
                   oil_pressure=None, fuel_pressure=None, water_pressure=None, 
                   gear=None, exhaust_o2=None, rpm=None, oil_temp=None, pit_limit=None):
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    timestamp_local = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("""INSERT INTO dados_can 
                 (tps, map_pressure, air_temp, engine_temp, oil_pressure, fuel_pressure, 
                  water_pressure, gear, exhaust_o2, rpm, oil_temp, pit_limit, timestamp) 
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              (tps, map_pressure, air_temp, engine_temp, oil_pressure, fuel_pressure,
               water_pressure, gear, exhaust_o2, rpm, oil_temp, pit_limit, timestamp_local))
    conn.commit()
    conn.close()

# Nova função para inserir dados GPS
def insert_gps_data(latitude, longitude, speed):
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    timestamp_local = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("INSERT INTO dados_gps (latitude, longitude, speed, timestamp) VALUES (?, ?, ?, ?)",
              (latitude, longitude, speed, timestamp_local))
    conn.commit()
    conn.close()

# Função legacy para compatibilidade
def fetch_data(inicio=None, fim=None):
    conn = sqlite3.connect('telemetria.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    query = "SELECT * FROM dados"
    if inicio and fim:
        query += f" WHERE timestamp BETWEEN '{inicio}' AND '{fim}'"
    query += " ORDER BY timestamp ASC"
    
    c.execute(query)
    data = [dict(row) for row in c.fetchall()]
    conn.close()
    return data

# Nova função para buscar dados CAN (mais recentes por campo)
def fetch_can_data(limit=None):
    """Retorna os dados CAN mais recentes. A consolidação é feita no frontend."""
    conn = sqlite3.connect('telemetria.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    query = "SELECT * FROM dados_can ORDER BY timestamp DESC"
    if limit:
        query += f" LIMIT {limit}"
    
    c.execute(query)
    data = [dict(row) for row in c.fetchall()]
    conn.close()
    return data

# Nova função para buscar dados CAN consolidados
def fetch_consolidated_can_data():
    """Retorna um único registro com os valores mais recentes de cada campo CAN."""
    conn = sqlite3.connect('telemetria.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # Para cada campo, busca o valor mais recente (não-nulo)
    consolidated = {}
    fields = ['tps', 'map_pressure', 'air_temp', 'engine_temp', 'oil_pressure', 
              'fuel_pressure', 'water_pressure', 'gear', 'exhaust_o2', 'rpm', 
              'oil_temp', 'pit_limit']
    
    for field in fields:
        c.execute(f"""SELECT {field}, timestamp FROM dados_can 
                     WHERE {field} IS NOT NULL 
                     ORDER BY timestamp DESC LIMIT 1""")
        result = c.fetchone()
        if result:
            consolidated[field] = result[0]
            if 'timestamp' not in consolidated or result[1] > consolidated.get('timestamp', ''):
                consolidated['timestamp'] = result[1]
    
    conn.close()
    return consolidated if consolidated else None

# Nova função para buscar dados GPS
def fetch_gps_data(limit=None):
    conn = sqlite3.connect('telemetria.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    query = "SELECT * FROM dados_gps ORDER BY timestamp DESC"
    if limit:
        query += f" LIMIT {limit}"
    
    c.execute(query)
    data = [dict(row) for row in c.fetchall()]
    conn.close()
    return data

def clear_data():
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    c.execute("DELETE FROM dados")
    c.execute("DELETE FROM dados_can")
    c.execute("DELETE FROM dados_gps")
    conn.commit()
    conn.close()