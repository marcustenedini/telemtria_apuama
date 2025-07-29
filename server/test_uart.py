#!/usr/bin/env python3
"""
Script auxiliar para testar a conexão UART e listar portas disponíveis
"""

import serial.tools.list_ports
import serial
import time

def list_serial_ports():
    """Lista todas as portas seriais disponíveis"""
    print("📋 Portas seriais disponíveis:")
    print("-" * 40)
    
    ports = serial.tools.list_ports.comports()
    
    if not ports:
        print("❌ Nenhuma porta serial encontrada")
        return []
    
    available_ports = []
    for i, port in enumerate(ports):
        print(f"{i+1}. {port.device}")
        print(f"   Descrição: {port.description}")
        print(f"   Fabricante: {port.manufacturer}")
        print(f"   VID:PID: {port.vid}:{port.pid}")
        print("-" * 40)
        available_ports.append(port.device)
    
    return available_ports

def test_serial_connection(port, baudrate=115200):
    """Testa conexão com uma porta serial específica"""
    try:
        print(f"🔍 Testando conexão com {port} @ {baudrate} baud...")
        
        ser = serial.Serial(port, baudrate, timeout=2)
        time.sleep(2)  # Aguarda estabilizar
        
        print(f"✅ Conexão estabelecida com {port}")
        print("📡 Aguardando dados (pressione Ctrl+C para parar)...")
        
        try:
            while True:
                if ser.in_waiting > 0:
                    data = ser.readline().decode('utf-8', errors='ignore').strip()
                    if data:
                        timestamp = time.strftime("%H:%M:%S")
                        print(f"[{timestamp}] 📥 {data}")
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n🛑 Teste interrompido pelo usuário")
        
        ser.close()
        print("✅ Conexão fechada")
        return True
        
    except serial.SerialException as e:
        print(f"❌ Erro na conexão serial: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return False

def main():
    print("=" * 50)
    print("    Teste de Conexão UART-USB")
    print("=" * 50)
    
    # Lista portas disponíveis
    ports = list_serial_ports()
    
    if not ports:
        return
    
    # Pergunta qual porta testar
    try:
        print("\n🔧 Escolha uma porta para testar:")
        choice = input("Digite o número da porta (ou 'q' para sair): ").strip()
        
        if choice.lower() == 'q':
            print("👋 Saindo...")
            return
        
        port_index = int(choice) - 1
        if 0 <= port_index < len(ports):
            selected_port = ports[port_index]
            test_serial_connection(selected_port)
        else:
            print("❌ Número inválido!")
            
    except ValueError:
        print("❌ Entrada inválida!")
    except KeyboardInterrupt:
        print("\n👋 Saindo...")

if __name__ == "__main__":
    main()
