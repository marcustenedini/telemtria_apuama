import sqlite3
from datetime import datetime

conn = sqlite3.connect('telemetria.db')
c = conn.cursor()

# Verifica se a tabela existe
c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='dados'")
table_exists = c.fetchone()

if table_exists:
    print("✅ Tabela 'dados' existe no banco")
    
    # Conta total de registros
    c.execute('SELECT COUNT(*) FROM dados')
    total = c.fetchone()[0]
    print(f"📊 Total de registros: {total}")
    
    if total > 0:
        # Mostra estrutura da tabela primeiro
        c.execute('PRAGMA table_info(dados)')
        columns = c.fetchall()
        print(f"\n🔧 Estrutura da tabela:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # Mostra os últimos 5 registros
        c.execute('SELECT * FROM dados ORDER BY timestamp DESC LIMIT 5')
        print(f"\n🕐 Últimos 5 registros:")
        for row in c.fetchall():
            print(f"Row: {row}")
        # Verifica registros recentes (últimos 5 minutos)
        c.execute("SELECT COUNT(*) FROM dados WHERE timestamp >= datetime('now', '-5 minutes')")
        recentes = c.fetchone()[0]
        print(f"\n⏰ Registros dos últimos 5 minutos: {recentes}")
    else:
        print("❌ Tabela existe mas está vazia")
else:
    print("❌ Tabela 'dados' não existe no banco")

conn.close()
