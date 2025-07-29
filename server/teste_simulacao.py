#!/usr/bin/env python3
"""
Simulador de dados para teste do sistema de telemetria
Apuama Racing Team
"""

import requests
import json
import time
import random

def gerar_dados_simulados():
    """Gera dados simulados de telemetria"""
    return {
        "velocidade": random.randint(50, 200),
        "rpm": random.randint(2000, 8000),
        "temperatura": random.randint(40, 120)
    }

def testar_conexao_servidor():
    """Testa a conexão com o servidor"""
    try:
        response = requests.get("http://127.0.0.1:5000/api/data")
        if response.status_code == 200:
            print("✅ Servidor está respondendo!")
            return True
        else:
            print(f"❌ Servidor retornou código: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro ao conectar com servidor: {e}")
        return False

def enviar_dados_teste():
    """Envia dados de teste para o servidor"""
    if not testar_conexao_servidor():
        return
    
    print("\n🚀 Iniciando simulação de dados...")
    print("Pressione Ctrl+C para parar\n")
    
    contador = 0
    try:
        while True:
            contador += 1
            dados = gerar_dados_simulados()
            
            try:
                response = requests.post(
                    "http://127.0.0.1:5000/api/data",
                    json=dados,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    print(f"✅ [{contador:03d}] Enviado: {json.dumps(dados)}")
                else:
                    print(f"❌ [{contador:03d}] Erro {response.status_code}: {dados}")
                    
            except Exception as e:
                print(f"❌ [{contador:03d}] Erro de conexão: {e}")
            
            time.sleep(2)  # Envia a cada 2 segundos
            
    except KeyboardInterrupt:
        print(f"\n\n📊 Simulação finalizada!")
        print(f"   Total de dados enviados: {contador}")

if __name__ == "__main__":
    print("=" * 60)
    print("  SIMULADOR DE DADOS - Apuama Racing Team")
    print("=" * 60)
    enviar_dados_teste()
