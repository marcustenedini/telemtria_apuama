#include <HardwareSerial.h>

// Configuração do Serial para o LoRa
HardwareSerial LoRaSerial(1);  // UART 1

#define M0 2
#define M1 4
#define AUX_PIN 5  // Pino AUX para verificar status do módulo

void setup() {
  // Configurar GPIOs do Módulo LoRa
  pinMode(M0, OUTPUT);
  pinMode(M1, OUTPUT);
  pinMode(AUX_PIN, INPUT);
  
  // Configurar para Modo Normal (M0 = LOW, M1 = LOW)
  digitalWrite(M0, LOW);
  digitalWrite(M1, LOW);
  
  // Inicializar Serial
  Serial.begin(9600);       // UART-USB - REDUZIDO para estabilidade
  LoRaSerial.begin(9600, SERIAL_8N1, 16, 17);  // RX=16, TX=17 para LoRa
  
  // Aguarda estabilização
  delay(1000);
  
  Serial.println("LoRa Receptor -> UART-USB Bridge Iniciado!");
  Serial.println("Configuração dos pinos:");
  Serial.println("  LoRa RX (ESP32): GPIO 16");
  Serial.println("  LoRa TX (ESP32): GPIO 17"); 
  Serial.println("  M0: GPIO 2 (LOW - Modo Normal)");
  Serial.println("  M1: GPIO 4 (LOW - Modo Normal)");
  Serial.println("  AUX: GPIO 5 (Status do módulo)");
  Serial.println("Aguardando dados do LoRa...");
  Serial.println("---------------------------------------------------");
}

void loop() {
  // Verificar se há dados disponíveis do LoRa
  if (LoRaSerial.available()) {
    String mensagem = LoRaSerial.readStringUntil('\n'); // Lê até encontrar uma nova linha
    mensagem.trim(); // Remove espaços em branco e caracteres de nova linha
    
    if (mensagem.length() > 0) {
      // Aguarda USB estar pronto
      while (Serial.availableForWrite() < 64) {
        delay(1);
      }
      
      // Envia os dados recebidos do LoRa via UART-USB para o PC
      Serial.println(mensagem);
      Serial.flush(); // Força envio imediato
      
      // Debug adicional (opcional - pode comentar estas linhas se não precisar)
      // Serial.println("# LoRa->USB: " + mensagem);
    }
  }
  
  // Verifica status do módulo LoRa periodicamente
  static unsigned long lastStatusCheck = 0;
  if (millis() - lastStatusCheck > 30000) { // A cada 30 segundos
    lastStatusCheck = millis();
    
    bool auxStatus = digitalRead(AUX_PIN);
    Serial.println("# Status AUX: " + String(auxStatus ? "HIGH (Pronto)" : "LOW (Ocupado)"));
    Serial.flush();
  }
  
  delay(50); // Delay maior para estabilidade
}
