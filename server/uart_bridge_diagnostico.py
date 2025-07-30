#!/usr/bin/env python3
"""
UART-USB Bridge MELHORADA para diagnóstico de problemas JSON
Analisa problemas de decodificação, velocidade e conexão
"""

import serial
import json
import requests
import time
import sys
from datetime import datetime
import threading
import re

class UARTBridgeAdvanced:
    def __init__(self, port='COM12', baudrate=115200, server_url='http://127.0.0.1:5000/api/data'):
        self.port = port
        self.baudrate = baudrate
        self.server_url = server_url
        self.serial_conn = None
        self.running = False
        
        # Estatísticas para diagnóstico
        self.stats = {
            'total_received': 0,
            'valid_json': 0,
            'invalid_json': 0,
            'server_success': 0,
            'server_errors': 0,
            'partial_messages': 0,
            'empty_messages': 0,
            'debug_messages': 0
        }
        
        # Buffer para mensagens parciais
        self.message_buffer = ""
        
    def connect_serial(self):
        """Conecta à porta serial"""
        try:
            print(f"🔌 Tentando conectar na porta {self.port} com baudrate {self.baudrate}...")
            self.serial_conn = serial.Serial(self.port, self.baudrate, timeout=0.1)
            time.sleep(2)  # Aguarda inicialização da conexão
            print(f"✅ Conectado com sucesso na porta {self.port}")
            return True
            
        except serial.SerialException as e:
            print(f"❌ Erro ao conectar na porta serial: {e}")
            return False
        except Exception as e:
            print(f"❌ Erro inesperado: {e}")
            return False
    
    def analyze_message(self, raw_message):
        """Analisa a mensagem recebida e classifica o tipo"""
        if not raw_message.strip():
            self.stats['empty_messages'] += 1
            return 'empty', None
            
        # Verifica se é mensagem de debug (começa com #)
        if raw_message.startswith('#'):
            self.stats['debug_messages'] += 1
            return 'debug', raw_message
            
        # Verifica se é mensagem de boot/sistema do ESP32
        boot_patterns = [
            r'ets Jul.*',
            r'rst:.*',
            r'configsip:.*',
            r'clk_drv:.*',
            r'mode:.*',
            r'load:.*',
            r'entry.*',
            r'ESP32.*Iniciado.*',
            r'.*dados.*simulados.*',
            r'LoRa.*',
            r'Configuração.*',
            r'Aguardando.*',
            r'-{3,}'  # linhas com traços
        ]
        
        for pattern in boot_patterns:
            if re.match(pattern, raw_message, re.IGNORECASE):
                return 'system', raw_message
        
        # Verifica se parece com JSON (contém { e })
        if '{' in raw_message and '}' in raw_message:
            return 'potential_json', raw_message
        
        # Verifica se é fragmento de JSON
        if '{' in raw_message or '}' in raw_message or 'velocidade' in raw_message or 'rpm' in raw_message:
            self.stats['partial_messages'] += 1
            return 'partial_json', raw_message
            
        return 'unknown', raw_message
    
    def extract_json_from_buffer(self, data):
        """Extrai JSONs completos do buffer, lidando com mensagens fragmentadas"""
        jsons_found = []
        
        # Adiciona dados ao buffer
        self.message_buffer += data
        
        # Procura por JSONs completos no buffer
        while True:
            start = self.message_buffer.find('{')
            if start == -1:
                # Não há início de JSON, limpa buffer até aqui
                self.message_buffer = ""
                break
                
            end = self.message_buffer.find('}', start)
            if end == -1:
                # JSON incompleto, mantém no buffer
                self.message_buffer = self.message_buffer[start:]
                break
            
            # Extrai JSON completo
            json_str = self.message_buffer[start:end+1]
            jsons_found.append(json_str)
            
            # Remove JSON processado do buffer
            self.message_buffer = self.message_buffer[end+1:]
        
        return jsons_found
    
    def send_to_server(self, data):
        """Envia dados para o servidor Flask"""
        try:
            headers = {'Content-Type': 'application/json'}
            
            # Remove o campo 'type' antes de enviar
            send_data = data.copy()
            if 'type' in send_data:
                del send_data['type']
            
            response = requests.post(self.server_url, json=send_data, headers=headers, timeout=5)
            
            if response.status_code == 200:
                self.stats['server_success'] += 1
                
                # Log específico por tipo de dados
                if data.get('type') == 'gps':
                    print(f"✅ GPS enviado: Lat={send_data.get('Lat'):.6f}, Lon={send_data.get('Lon'):.6f}, Speed={send_data.get('Speed'):.2f}")
                elif data.get('type') == 'can':
                    fields = [f"{k}={v}" for k, v in send_data.items() if k != 'type']
                    print(f"✅ CAN enviado: {', '.join(fields[:3])}{'...' if len(fields) > 3 else ''}")
                elif data.get('type') == 'legacy':
                    print(f"✅ Legacy enviado: V={send_data.get('velocidade')}km/h, RPM={send_data.get('rpm')}, T={send_data.get('temperatura')}°C")
                else:
                    print(f"✅ Dados enviados: {send_data}")
                return True
            else:
                self.stats['server_errors'] += 1
                print(f"❌ Erro do servidor: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.stats['server_errors'] += 1
            print(f"❌ Erro de conexão com servidor: {e}")
            return False
        except Exception as e:
            self.stats['server_errors'] += 1
            print(f"❌ Erro inesperado ao enviar dados: {e}")
            return False
    
    def parse_json_data(self, raw_data):
        """Converte string JSON em dicionário com suporte aos JSONs do SNIFFER"""
        try:
            # Limpa a string JSON
            json_str = raw_data.strip()
            
            # Tenta fazer parse
            data = json.loads(json_str)
            
            # Detecta tipo de JSON e valida campos
            if self.is_gps_json(data):
                return self.validate_gps_data(data, json_str)
            elif self.is_can_json(data):
                return self.validate_can_data(data, json_str)
            elif self.is_legacy_json(data):
                return self.validate_legacy_data(data, json_str)
            else:
                print(f"⚠️ Tipo de JSON não reconhecido: {json_str}")
                self.stats['invalid_json'] += 1
                return None
                
        except json.JSONDecodeError as e:
            self.stats['invalid_json'] += 1
            print(f"❌ Erro JSON: {e}")
            print(f"   String problemática: '{raw_data}'")
            print(f"   Tamanho: {len(raw_data)} chars")
            print(f"   Bytes: {[hex(ord(c)) for c in raw_data[:20]]}")
            return None
        except Exception as e:
            print(f"❌ Erro inesperado no parse: {e}")
            return None
    
    def is_gps_json(self, data):
        """Verifica se é um JSON GPS do SNIFFER"""
        gps_fields = ['Lat', 'Lon', 'Speed']
        return all(field in data for field in gps_fields)
    
    def is_can_json(self, data):
        """Verifica se é um JSON CAN do SNIFFER"""
        can_fields = [
            # CAN1 fields
            ['TPS', 'MAP', 'AirTemp', 'EngineTemp'],
            # CAN2 fields (nomes reduzidos)
            ['OP', 'FP', 'WP', 'G'],
            # CAN3 fields
            ['ExhaustO2', 'RPM', 'OilTemp', 'PitLimit']
        ]
        
        # Verifica se os dados correspondem a algum dos conjuntos CAN
        for field_set in can_fields:
            if all(field in data for field in field_set):
                return True
        return False
    
    def is_legacy_json(self, data):
        """Verifica se é um JSON legacy"""
        legacy_fields = ['velocidade', 'rpm', 'temperatura']
        return all(field in data for field in legacy_fields)
    
    def validate_gps_data(self, data, json_str):
        """Valida dados GPS"""
        try:
            lat = float(data['Lat'])
            lon = float(data['Lon'])
            speed = float(data['Speed'])
            
            # Valida faixas realísticas para GPS
            if not (-90 <= lat <= 90):
                print(f"⚠️ Latitude fora da faixa válida: {lat}")
            if not (-180 <= lon <= 180):
                print(f"⚠️ Longitude fora da faixa válida: {lon}")
            if not (0 <= speed <= 500):
                print(f"⚠️ Velocidade GPS fora da faixa válida: {speed}")
            
            self.stats['valid_json'] += 1
            print(f"📍 GPS recebido: Lat={lat:.6f}, Lon={lon:.6f}, Speed={speed:.2f}")
            return {'type': 'gps', 'Lat': lat, 'Lon': lon, 'Speed': speed}
            
        except ValueError as e:
            print(f"❌ Erro na conversão GPS: {e}")
            return None
    
    def validate_can_data(self, data, json_str):
        """Valida dados CAN"""
        try:
            validated_data = {'type': 'can'}
            
            # Valida campos CAN1
            if 'TPS' in data:
                tps = float(data['TPS'])
                if not (0 <= tps <= 100):
                    print(f"⚠️ TPS fora da faixa válida: {tps}")
                validated_data['TPS'] = tps
                
            if 'MAP' in data:
                map_val = float(data['MAP'])
                if not (0 <= map_val <= 5):
                    print(f"⚠️ MAP fora da faixa válida: {map_val}")
                validated_data['MAP'] = map_val
                
            if 'AirTemp' in data:
                air_temp = float(data['AirTemp'])
                if not (-50 <= air_temp <= 100):
                    print(f"⚠️ AirTemp fora da faixa válida: {air_temp}")
                validated_data['AirTemp'] = air_temp
                
            if 'EngineTemp' in data:
                engine_temp = float(data['EngineTemp'])
                if not (0 <= engine_temp <= 150):
                    print(f"⚠️ EngineTemp fora da faixa válida: {engine_temp}")
                validated_data['EngineTemp'] = engine_temp
            
            # Valida campos CAN2 (suporte aos dois formatos)
            if 'OilPressure' in data:
                oil_pressure = float(data['OilPressure'])
                validated_data['OilPressure'] = oil_pressure
            elif 'OP' in data:
                oil_pressure = float(data['OP'])
                validated_data['OilPressure'] = oil_pressure
                
            if 'FuelPressure' in data:
                fuel_pressure = float(data['FuelPressure'])
                validated_data['FuelPressure'] = fuel_pressure
            elif 'FP' in data:
                fuel_pressure = float(data['FP'])
                validated_data['FuelPressure'] = fuel_pressure
                
            if 'WaterPressure' in data:
                water_pressure = float(data['WaterPressure'])
                validated_data['WaterPressure'] = water_pressure
            elif 'WP' in data:
                water_pressure = float(data['WP'])
                validated_data['WaterPressure'] = water_pressure
                
            if 'Gear' in data:
                gear = int(data['Gear'])
                if not (0 <= gear <= 7):
                    print(f"⚠️ Gear fora da faixa válida: {gear}")
                validated_data['Gear'] = gear
            elif 'G' in data:
                gear = int(data['G'])
                if not (0 <= gear <= 7):
                    print(f"⚠️ Gear fora da faixa válida: {gear}")
                validated_data['Gear'] = gear
            
            # Valida campos CAN3
            if 'ExhaustO2' in data:
                exhaust_o2 = float(data['ExhaustO2'])
                validated_data['ExhaustO2'] = exhaust_o2
                
            if 'RPM' in data:
                rpm = int(data['RPM'])
                if not (0 <= rpm <= 10000):
                    print(f"⚠️ RPM fora da faixa válida: {rpm}")
                validated_data['RPM'] = rpm
                
            if 'OilTemp' in data:
                oil_temp = float(data['OilTemp'])
                validated_data['OilTemp'] = oil_temp
                
            if 'PitLimit' in data:
                pit_limit = int(data['PitLimit'])
                validated_data['PitLimit'] = pit_limit
            
            self.stats['valid_json'] += 1
            print(f"🏎️ CAN recebido: {len(validated_data)-1} campos")
            return validated_data
            
        except ValueError as e:
            print(f"❌ Erro na conversão CAN: {e}")
            return None
    
    def validate_legacy_data(self, data, json_str):
        """Valida dados legacy"""
        try:
            velocidade = float(data['velocidade'])
            rpm = float(data['rpm'])
            temperatura = float(data['temperatura'])
            
            # Valida faixas realísticas
            if not (0 <= velocidade <= 300):
                print(f"⚠️ Velocidade fora da faixa válida: {velocidade}")
            if not (0 <= rpm <= 10000):
                print(f"⚠️ RPM fora da faixa válida: {rpm}")
            if not (-50 <= temperatura <= 200):
                print(f"⚠️ Temperatura fora da faixa válida: {temperatura}")
            
            self.stats['valid_json'] += 1
            print(f"📊 Legacy recebido: V={velocidade}, RPM={rpm}, T={temperatura}")
            return {'type': 'legacy', 'velocidade': velocidade, 'rpm': rpm, 'temperatura': temperatura}
            
        except ValueError as e:
            print(f"❌ Erro na conversão legacy: {e}")
            return None
    
    def print_statistics(self):
        """Imprime estatísticas do diagnóstico"""
        print("\n" + "="*60)
        print("📊 ESTATÍSTICAS DE DIAGNÓSTICO")
        print("="*60)
        print(f"📥 Total recebido: {self.stats['total_received']}")
        print(f"✅ JSON válidos: {self.stats['valid_json']}")
        print(f"❌ JSON inválidos: {self.stats['invalid_json']}")
        print(f"🔄 Mensagens parciais: {self.stats['partial_messages']}")
        print(f"📝 Mensagens debug: {self.stats['debug_messages']}")
        print(f"📭 Mensagens vazias: {self.stats['empty_messages']}")
        print(f"🌐 Envios servidor OK: {self.stats['server_success']}")
        print(f"🌐 Erros servidor: {self.stats['server_errors']}")
        
        if self.stats['total_received'] > 0:
            success_rate = (self.stats['valid_json'] / self.stats['total_received']) * 100
            print(f"📈 Taxa de sucesso JSON: {success_rate:.1f}%")
        print("="*60)
    
    def read_serial_data(self):
        """Thread para leitura contínua da porta serial"""
        print("📡 Iniciando leitura da porta serial...")
        
        while self.running:
            try:
                if self.serial_conn and self.serial_conn.in_waiting > 0:
                    # Lê dados disponíveis
                    raw_data = self.serial_conn.read(self.serial_conn.in_waiting).decode('utf-8', errors='ignore')
                    
                    if raw_data:
                        # Processa linha por linha
                        lines = raw_data.replace('\r', '\n').split('\n')
                        
                        for line in lines:
                            if line.strip():
                                self.stats['total_received'] += 1
                                timestamp = datetime.now().strftime("%H:%M:%S")
                                
                                # Analisa o tipo de mensagem
                                msg_type, content = self.analyze_message(line)
                                
                                if msg_type == 'debug':
                                    print(f"[{timestamp}] 🔧 Debug: {content}")
                                elif msg_type == 'system':
                                    print(f"[{timestamp}] 🖥️ Sistema: {content}")
                                elif msg_type == 'potential_json':
                                    print(f"[{timestamp}] 📥 JSON candidato: {content}")
                                    
                                    # Tenta extrair JSONs do buffer
                                    jsons = self.extract_json_from_buffer(content)
                                    
                                    for json_str in jsons:
                                        data = self.parse_json_data(json_str)
                                        if data:
                                            self.send_to_server(data)
                                            
                                elif msg_type == 'partial_json':
                                    print(f"[{timestamp}] 🧩 Fragmento: {content}")
                                    # Adiciona ao buffer para tentar completar depois
                                    self.extract_json_from_buffer(content)
                                else:
                                    print(f"[{timestamp}] ❓ Desconhecido: {content}")
                
                time.sleep(0.01)  # Pequeno delay
                
            except Exception as e:
                print(f"❌ Erro na leitura serial: {e}")
                time.sleep(1)
    
    def start(self):
        """Inicia a ponte UART-USB"""
        print("🚀 Iniciando UART-USB Bridge AVANÇADA para Diagnóstico")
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
        print("   Pressione Ctrl+C para parar e ver estatísticas")
        print("-" * 50)
        
        try:
            # Imprime estatísticas periodicamente
            while self.running:
                time.sleep(30)  # A cada 30 segundos
                self.print_statistics()
                
        except KeyboardInterrupt:
            print("\n🛑 Parando UART-USB Bridge...")
            self.stop()
        
        return True
    
    def stop(self):
        """Para a ponte UART-USB"""
        self.running = False
        if self.serial_conn:
            self.serial_conn.close()
        self.print_statistics()
        print("✅ Bridge parada com sucesso!")

def main():
    """Função principal"""
    print("=" * 60)
    print("  UART-USB Bridge DIAGNÓSTICO - Análise de Problemas")
    print("           Apuama Racing Team")
    print("=" * 60)
    
    # Configurações
    port = 'COM12'
    baudrate = 115200  # CORRIGIDO para coincidir com ESP32
    server_url = 'http://127.0.0.1:5000/api/data'
    
    # Cria e inicia a bridge
    bridge = UARTBridgeAdvanced(port, baudrate, server_url)
    bridge.start()

if __name__ == "__main__":
    main()
