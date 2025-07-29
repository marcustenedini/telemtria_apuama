import requests
import json

# Testa o endpoint da API
try:
    response = requests.get('http://127.0.0.1:5000/api/data')
    print(f"Status Code: {response.status_code}")
    data = response.json()
    print(f"Tipo de dados: {type(data)}")
    print(f"Quantidade de registros: {len(data)}")
    
    if len(data) > 0:
        print(f"Primeiro registro: {data[0]}")
        print(f"Último registro: {data[-1]}")
        
        # Verifica a estrutura dos dados
        if len(data[0]) == 5:
            print("Estrutura: [id, velocidade, rpm, temperatura, timestamp]")
        else:
            print(f"Estrutura desconhecida: {len(data[0])} campos")
    else:
        print("Nenhum dado retornado")
        
except Exception as e:
    print(f"Erro ao acessar API: {e}")
