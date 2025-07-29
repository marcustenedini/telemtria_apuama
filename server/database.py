import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS dados
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  velocidade REAL,
                  rpm REAL,
                  temperatura REAL,
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def insert_data(velocidade, rpm, temperatura):
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    # Usar datetime local em vez de UTC do SQLite
    timestamp_local = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("INSERT INTO dados (velocidade, rpm, temperatura, timestamp) VALUES (?, ?, ?, ?)",
              (velocidade, rpm, temperatura, timestamp_local))
    conn.commit()
    conn.close()

def fetch_data(inicio=None, fim=None):
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    
    query = "SELECT * FROM dados"
    if inicio and fim:
        query += f" WHERE timestamp BETWEEN '{inicio}' AND '{fim}'"
    query += " ORDER BY timestamp ASC"
    
    c.execute(query)
    data = c.fetchall()
    conn.close()
    return data

def clear_data():
    conn = sqlite3.connect('telemetria.db')
    c = conn.cursor()
    c.execute("DELETE FROM dados")
    conn.commit()
    conn.close()