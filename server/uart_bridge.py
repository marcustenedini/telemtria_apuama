#!/usr/bin/env python3
"""
UART-USB Bridge para Telemetria LoRa
Recebe dados do ESP32 via porta serial e envia para o servidor Flask
"""

import serial
import json
import requests
import time
import sys
from datetime import datetime
import threading

class UARTBridge:
    def __init__(self, port='COM3', baudrate=115200, server_url='http://127.0.0.1:5000/api/data'):
        self.port = port
        self.baudrate = baudrate
        self.server_url = server_url
        self.serial_conn = None
        self.running = False
        
    def find_serial_port(self):
        """Tenta encontrar automaticamente a porta COM do ESP32"""
        import serial.tools.list_ports
        
        print("Procurando dispositivos seriais...")
        ports = serial.tools.list_ports.comports()
        
        for port in ports:
            print(f"Encontrada porta: {port.device} - {port.description}")
            if "USB" in port.description or "Serial" in port.description:
                return port.device
        
        return None
    
    def connect_serial(self):
        """Conecta à porta serial"""
        try:
            # Se não especificou porta, tenta encontrar automaticamente
            if self.port == 'AUTO':
                self.port = self.find_serial_port()
                if not self.port:
                    print("❌ Nenhuma porta serial encontrada automaticamente")
                    return False
            
            print(f"🔌 Tentando conectar na porta {self.port} com baudrate {self.baudrate}...")
            self.serial_conn = serial.Serial(self.port, self.baudrate, timeout=1)
            time.sleep(2)  # Aguarda inicialização da conexão
            print(f"✅ Conectado com sucesso na porta {self.port}")
            return True
            
        except serial.SerialException as e:
            print(f"❌ Erro ao conectar na porta serial: {e}")
            return False
        except Exception as e:
            print(f"❌ Erro inesperado: {e}")
            return False
    
    def send_to_server(self, data):
        """Envia dados para o servidor Flask"""
        try:
            headers = {'Content-Type': 'application/json'}
            response = requests.post(self.server_url, json=data, headers=headers, timeout=5)
            
            if response.status_code == 200:
                print(f"✅ Dados enviados com sucesso: {data}")
                return True
            else:
                print(f"❌ Erro do servidor: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Erro de conexão com servidor: {e}")
            return False
        except Exception as e:
            print(f"❌ Erro inesperado ao enviar dados: {e}")
            return False
    
    def parse_json_data(self, raw_data):
        """Converte string JSON em dicionário"""
        try:
            data = json.loads(raw_data)
            
            # Valida se contém os campos esperados
            required_fields = ['velocidade', 'rpm', 'temperatura']
            for field in required_fields:
                if field not in data:
                    print(f"⚠️ Campo '{field}' não encontrado nos dados")
                    return None
            
            return data
            
        except json.JSONDecodeError as e:
            print(f"❌ Erro ao decodificar JSON: {e}")
            print(f"   Dados recebidos: {raw_data}")
            return None
        except Exception as e:
            print(f"❌ Erro inesperado ao processar dados: {e}")
            return None
    
    def read_serial_data(self):
        """Thread para leitura contínua da porta serial"""
        print("📡 Iniciando leitura da porta serial...")
        
        while self.running:
            try:
                if self.serial_conn and self.serial_conn.in_waiting > 0:
                    # Lê linha da porta serial
                    raw_line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
                    
                    if raw_line:
                        timestamp = datetime.now().strftime("%H:%M:%S")
                        print(f"[{timestamp}] 📥 Recebido: {raw_line}")
                        
                        # Tenta fazer parse dos dados JSON
                        data = self.parse_json_data(raw_line)
                        
                        if data:
                            # Envia para o servidor
                            self.send_to_server(data)
                        else:
                            print(f"⚠️ Dados inválidos ignorados: {raw_line}")
                
                time.sleep(0.01)  # Pequeno delay para não sobrecarregar CPU
                
            except Exception as e:
                print(f"❌ Erro na leitura serial: {e}")
                time.sleep(1)
    
    def start(self):
        """Inicia a ponte UART-USB"""
        print("🚀 Iniciando UART-USB Bridge para Telemetria LoRa")
        print(f"   Porta: {self.port}")
        print(f"   Baudrate: {self.baudrate}")
        print(f"   Servidor: {self.server_url}")
        print("-" * 50)
        
        # Conecta à porta serial
        if not self.connect_serial():
            return False
        
        # Inicia thread de leitura
        self.running = True
        serial_thread = threading.Thread(target=self.read_serial_data)
        serial_thread.daemon = True
        serial_thread.start()
        
        print("✅ Bridge iniciada com sucesso!")
        print("   Pressione Ctrl+C para parar")
        print("-" * 50)
        
        try:
            # Mantém o programa rodando
            while self.running:
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n🛑 Parando UART-USB Bridge...")
            self.stop()
        
        return True
    
    def stop(self):
        """Para a ponte UART-USB"""
        self.running = False
        if self.serial_conn:
            self.serial_conn.close()
        print("✅ Bridge parada com sucesso!")

def main():
    """Função principal"""
    print("=" * 60)
    print("    UART-USB Bridge para Telemetria LoRa")
    print("           Apuama Racing Team")
    print("=" * 60)
    
    # Configurações (você pode alterar conforme necessário)
    port = 'COM12'  # Porta COM12 detectada
    baudrate = 115200
    server_url = 'http://127.0.0.1:5000/api/data'
    
    # Cria e inicia a bridge
    bridge = UARTBridge(port, baudrate, server_url)
    bridge.start()

if __name__ == "__main__":
    main()
