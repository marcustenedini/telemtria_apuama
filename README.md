# Sistema de Telemetria Apuama Racing Team

Sistema de telemetria em tempo real para coleta e visualização de dados do veículo da equipe Apuama Racing Team.

## 📋 Funcionalidades

- **Coleta de Dados**: Sistema ESP32 com módulos LoRa para transmissão/recepção de dados
- **Interface Web**: Dashboard responsivo com tema escuro personalizado  
- **Visualização**: Gráficos em tempo real usando Chart.js
- **Filtros**: Sistema de filtros por quantidade de dados (10, 30, 50, 100, Todos)
- **Banco de Dados**: Armazenamento em SQLite com timestamps locais
- **API REST**: Endpoints para consulta e inserção de dados

## 🚀 Tecnologias

### Hardware
- **ESP32**: Microcontrolador principal
- **Módulos LoRa E32**: Comunicação wireless de longa distância
- **Sensores**: Velocidade, RPM, temperatura

### Software
- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Banco de Dados**: SQLite
- **Gráficos**: Chart.js
- **Comunicação**: UART-USB Bridge

## 🔧 Estrutura do Projeto

```
telemetria/
├── server/                 # Servidor Flask
│   ├── database.py        # Operações de banco de dados
│   ├── teste.py          # Servidor principal
│   ├── uart_bridge.py    # Ponte UART básica
│   ├── uart_bridge_diagnostico.py  # Ponte com diagnósticos
│   └── templates/        # Templates HTML
│       ├── dashboard.html
│       ├── login.html
│       └── grafico.html
├── transmissor_teste/     # Código ESP32 transmissor
│   └── transmissor_teste.ino
├── receptor_teste/        # Código ESP32 receptor  
│   └── receptor_teste.ino
└── wifi/                 # Configurações WiFi
    └── wifi.ino
```

## 📊 Dados Coletados

- **Velocidade**: 0-200 km/h
- **RPM**: 800-8000 rpm  
- **Temperatura**: 40-120°C
- **Timestamp**: Data/hora local de cada leitura

## 🎨 Interface

- **Tema Escuro**: Interface moderna com cores #2c2c2c, #1a1a1a e #FFD700
- **Responsiva**: Adaptável a diferentes tamanhos de tela
- **Tempo Real**: Atualização automática a cada segundo
- **Navegação Intuitiva**: Menu lateral com links para diferentes métricas

## 🔌 Comunicação

### LoRa (Transmissor ↔ Receptor)
- **Frequência**: 433 MHz
- **Baudrate**: 9600 bps
- **Formato**: JSON `{"velocidade":XX,"rpm":XXXX,"temperatura":XX}`

### UART (Receptor ↔ Computador)  
- **Porta**: COM12 (configurável)
- **Baudrate**: 9600 bps
- **Protocolo**: Bridge automática para servidor Flask

## 📈 Estatísticas do Sistema

- **Taxa de Sucesso**: ~90% de dados válidos
- **Frequência**: 1 dado a cada 3 segundos
- **Latência**: < 100ms entre recepção e exibição
- **Armazenamento**: Ilimitado em SQLite local

## 🚀 Como Executar

### 1. Servidor Flask
```bash
cd server
python teste.py
```

### 2. Ponte UART (Terminal separado)
```bash 
cd server
python uart_bridge_diagnostico.py
```

### 3. Acesso Web
- Dashboard: `http://localhost:5000/dashboard`
- Login: `http://localhost:5000/`

## 🛠️ Configuração Hardware

### ESP32 Transmissor
- **M0**: GPIO 2 (LOW - Modo Normal)
- **M1**: GPIO 4 (LOW - Modo Normal)  
- **AUX**: GPIO 5 (Status do módulo)
- **RX**: GPIO 16
- **TX**: GPIO 17

### ESP32 Receptor  
- **M0**: GPIO 2 (LOW - Modo Normal)
- **M1**: GPIO 4 (LOW - Modo Normal)
- **AUX**: GPIO 5 (Status do módulo)
- **RX**: GPIO 16  
- **TX**: GPIO 17

## 🔐 Autenticação

Sistema básico de login:
- **Usuário**: `admin`
- **Senha**: `apuama2024`

## 📱 Recursos da Interface

### Dashboard Principal
- Cards com dados em tempo real
- Indicadores de status (online/offline)  
- Última atualização
- Botão para limpeza do banco

### Gráficos Individuais
- Filtros por quantidade de dados
- Estatísticas (mín, máx, média)
- Zoom e navegação
- Exportação de dados

## 🏁 Apuama Racing Team

Desenvolvido pela equipe Apuama Racing Team da Universidade de Brasília (UnB) para otimização de performance e análise de dados do veículo de competição.

---
**Status**: ✅ Sistema Operacional  
**Versão**: 2.0  
**Última Atualização**: Janeiro 2025
