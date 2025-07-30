#!/usr/bin/env python3
"""
Simulador do Transmissor LoRa
Simula os dados que o transmissor_teste.ino envia
"""

import requests
import json
import time
import random

# Dados base para simulação
tps_base = 50.0
map_base = 1.0
air_temp_base = 25.0
engine_temp_base = 85.0
oil_pressure_base = 4.0
fuel_pressure_base = 3.0
water_pressure_base = 2.0
gear_base = 3
exhaust_o2_base = 0.9
rpm_base = 4000
oil_temp_base = 90.0
pit_limit_base = 80

# Dados GPS (Brasília)
lat_base = -15.7801
lon_base = -47.9292
gps_speed_base = 65.0

def gerar_dados_can1():
    """Simula Case 0: CAN1 - TPS, MAP, AirTemp, EngineTemp"""
    return {
        "TPS": round(tps_base + random.uniform(-10, 20), 1),
        "MAP": round(map_base + random.uniform(-0.3, 0.5), 3),
        "AirTemp": round(air_temp_base + random.uniform(-5, 15), 1),
        "EngineTemp": round(engine_temp_base + random.uniform(-10, 20), 1)
    }

def gerar_dados_can2():
    """Simula Case 1: CAN2 - Pressões e marcha com nomes completos"""
    return {
        "OilPressure": round(oil_pressure_base + random.uniform(-1.0, 1.5), 2),
        "FuelPressure": round(fuel_pressure_base + random.uniform(-0.5, 1.0), 2),
        "WaterPressure": round(water_pressure_base + random.uniform(-0.5, 1.0), 2),
        "Gear": random.randint(1, 6)
    }

def gerar_dados_can3():
    """Simula Case 2: CAN3 - Performance com nomes completos"""
    return {
        "ExhaustO2": round(exhaust_o2_base + random.uniform(-0.1, 0.1), 3),
        "RPM": rpm_base + random.randint(-1000, 2000),
        "OilTemp": round(oil_temp_base + random.uniform(-10, 20), 1),
        "PitLimit": pit_limit_base + random.randint(-10, 20)
    }

def gerar_dados_gps():
    """Simula Case 3: GPS - Coordenadas e velocidade"""
    return {
        "Lat": round(lat_base + random.uniform(-0.001, 0.001), 6),
        "Lon": round(lon_base + random.uniform(-0.001, 0.001), 6),
        "Speed": round(gps_speed_base + random.uniform(-20, 30), 2)
    }

def enviar_dados(data, tipo):
    """Envia dados para o servidor"""
    try:
        response = requests.post('http://127.0.0.1:5000/api/data', json=data, timeout=5)
        if response.status_code == 200:
            print(f"✅ {tipo}: {data}")
        else:
            print(f"❌ Erro {tipo}: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro de conexão {tipo}: {e}")

def main():
    print("🚀 Simulador do Transmissor LoRa Iniciado!")
    print("Enviando dados conforme transmissor_teste.ino...")
    print("Pressione Ctrl+C para parar\n")
    
    contador = 0
    tipo_json = 0  # 0=CAN1, 1=CAN2, 2=CAN3, 3=GPS
    
    try:
        while True:
            contador += 1
            
            # Alterna entre os tipos como no transmissor
            if tipo_json == 0:
                dados = gerar_dados_can1()
                enviar_dados(dados, "CAN1-Engine")
            elif tipo_json == 1:
                dados = gerar_dados_can2()
                enviar_dados(dados, "CAN2-Fluids")
            elif tipo_json == 2:
                dados = gerar_dados_can3()
                enviar_dados(dados, "CAN3-Performance")
            else:  # tipo_json == 3
                dados = gerar_dados_gps()
                enviar_dados(dados, "GPS-Location")
            
            # Próximo tipo
            tipo_json = (tipo_json + 1) % 4
            
            # Aguarda 2 segundos como no transmissor
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n🛑 Simulação interrompida pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")

if __name__ == "__main__":
    main()
