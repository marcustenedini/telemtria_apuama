#include <HardwareSerial.h>

// Configuração do Serial para o LoRa
HardwareSerial LoRaSerial(1); // UART1
#define M0 2
#define M1 4
#define AUX_PIN 5 // Pino AUX conectado ao ESP

// Variáveis para simular dados do SNIFFER
int caso_envio = 0; // Alterna entre os tipos de JSON
unsigned long lastSend = 0;
const unsigned long sendInterval = 2000; // Envio a cada 2 segundos

void setup() {
  pinMode(M0, OUTPUT);
  pinMode(M1, OUTPUT);
  pinMode(AUX_PIN, INPUT);
  
  // Configurar para Modo Normal (M0 = LOW, M1 = LOW)
  digitalWrite(M0, LOW);
  digitalWrite(M1, LOW);

  // Inicializa as portas seriais
  Serial.begin(115200); // Debug
  LoRaSerial.begin(9600, SERIAL_8N1, 16, 17); // Configura UART1: RX=16, TX=17

  Serial.println("LoRa Transmissor SNIFFER Simulator Iniciado!");
  Serial.println("Configuração dos pinos:");
  Serial.println("  LoRa RX (ESP32): GPIO 16");
  Serial.println("  LoRa TX (ESP32): GPIO 17");
  Serial.println("  M0: GPIO 2 (LOW - Modo Normal)");
  Serial.println("  M1: GPIO 4 (LOW - Modo Normal)");
  Serial.println("  AUX: GPIO 5 (Status do módulo)");
  Serial.println("Simulando dados do SNIFFER CAN + GPS...");
  Serial.println("---------------------------------------------------");
}

void loop() {
  // Verifica se é hora de enviar dados
  if (millis() - lastSend >= sendInterval && digitalRead(AUX_PIN) == HIGH) {
    lastSend = millis();
    
    String jsonMessage = "";
    
    // Alterna entre os 4 tipos de JSON do SNIFFER
    switch (caso_envio) {
      case 0: // JSON CAN1: TPS, MAP, AirTemp, EngineTemp
        {
          float tps = random(0, 1000) / 10.0; // 0.0 - 100.0%
          float map = random(500, 2000) / 1000.0; // 0.5 - 2.0 Bar
          float airTemp = random(150, 450) / 10.0; // 15.0 - 45.0°C
          float engineTemp = random(600, 1200) / 10.0; // 60.0 - 120.0°C
          
          jsonMessage = "{\"TPS\":" + String(tps, 1) + 
                       ",\"MAP\":" + String(map, 3) + 
                       ",\"AirTemp\":" + String(airTemp, 1) + 
                       ",\"EngineTemp\":" + String(engineTemp, 1) + "}";
        }
        break;
        
      case 1: // JSON CAN2: OP, FP, WP, G (nomes reduzidos)
        {
          float oilPressure = random(1000, 5000) / 1000.0; // 1.0 - 5.0 Bar
          float fuelPressure = random(2000, 4000) / 1000.0; // 2.0 - 4.0 Bar
          float waterPressure = random(1500, 3500) / 1000.0; // 1.5 - 3.5 Bar
          int gear = random(1, 7); // Marchas 1-6
          
          jsonMessage = "{\"OP\":" + String(oilPressure, 3) + 
                       ",\"FP\":" + String(fuelPressure, 3) + 
                       ",\"WP\":" + String(waterPressure, 3) + 
                       ",\"G\":" + String(gear) + "}";
        }
        break;
        
      case 2: // JSON CAN3: ExhaustO2, RPM, OilTemp, PitLimit
        {
          float exhaustO2 = random(700, 1200) / 1000.0; // 0.7 - 1.2 lambda
          int rpm = random(1000, 8000); // 1000 - 8000 RPM
          float oilTemp = random(700, 1300) / 10.0; // 70.0 - 130.0°C
          int pitLimit = random(60, 100); // 60 - 100
          
          jsonMessage = "{\"ExhaustO2\":" + String(exhaustO2, 3) + 
                       ",\"RPM\":" + String(rpm) + 
                       ",\"OilTemp\":" + String(oilTemp, 1) + 
                       ",\"PitLimit\":" + String(pitLimit) + "}";
        }
        break;
        
      case 3: // JSON GPS: Lat, Lon, Speed
        {
          // Coordenadas simuladas próximas a Brasília
          float lat = -15.7797 + random(-1000, 1000) / 100000.0;
          float lon = -47.9297 + random(-1000, 1000) / 100000.0;
          float speed = random(0, 1500) / 10.0; // 0.0 - 150.0 km/h
          
          jsonMessage = "{\"Lat\":" + String(lat, 6) + 
                       ",\"Lon\":" + String(lon, 6) + 
                       ",\"Speed\":" + String(speed, 2) + "}";
        }
        break;
    }
    
    // Envia via LoRa
    LoRaSerial.println(jsonMessage);
    LoRaSerial.flush();
    
    // Debug no Serial Monitor
    Serial.print("Caso " + String(caso_envio) + " enviado: ");
    Serial.println(jsonMessage);
    
    // Avança para o próximo tipo de JSON
    caso_envio = (caso_envio + 1) % 4;
  }
  
  delay(100); // Pequeno delay para não sobrecarregar o loop
}