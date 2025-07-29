#include <HardwareSerial.h>

// Configuração do Serial para o LoRa
HardwareSerial LoRaSerial(1); // UART1
#define M0 2
#define M1 4
#define AUX_PIN 5 // Pino AUX conectado ao ESP

// Variáveis para gerar dados dinâmicos
float velocidade_base = 80.0;
float rpm_base = 3000.0;
float temperatura_base = 65.0;
int contador = 0;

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

  Serial.println("LoRa Transmissor Iniciado!");
  Serial.println("Configuração dos pinos:");
  Serial.println("  LoRa RX (ESP32): GPIO 16");
  Serial.println("  LoRa TX (ESP32): GPIO 17");
  Serial.println("  M0: GPIO 2 (LOW - Modo Normal)");
  Serial.println("  M1: GPIO 4 (LOW - Modo Normal)");
  Serial.println("  AUX: GPIO 5 (Status do módulo)");
  Serial.println("Iniciando transmissão de dados...");
  Serial.println("---------------------------------------------------");
}

void loop() {
  // Verifica se o AUX está em nível alto (módulo está pronto)
  if (digitalRead(AUX_PIN) == HIGH) {
    contador++;
    
    // Gera dados variáveis mais realísticos
    float velocidade = velocidade_base + random(-20, 30);
    float rpm = rpm_base + random(-500, 800);
    float temperatura = temperatura_base + random(-10, 15);
    
    // Limita os valores em faixas realísticas
    velocidade = constrain(velocidade, 0, 200);
    rpm = constrain(rpm, 800, 8000);
    temperatura = constrain(temperatura, 40, 120);
    
    // Atualiza valores base ocasionalmente para simular mudanças de condição
    if (contador % 10 == 0) {
      velocidade_base += random(-10, 10);
      rpm_base += random(-200, 200);
      temperatura_base += random(-5, 5);
      
      velocidade_base = constrain(velocidade_base, 50, 150);
      rpm_base = constrain(rpm_base, 2000, 6000);
      temperatura_base = constrain(temperatura_base, 50, 90);
    }
    
    // Cria um JSON com os dados dinâmicos
    String jsonData = "{\"velocidade\":" + String((int)velocidade) + 
                      ",\"rpm\":" + String((int)rpm) + 
                      ",\"temperatura\":" + String((int)temperatura) + "}";
    
    // Envia os dados via LoRa
    LoRaSerial.println(jsonData);
    LoRaSerial.flush(); // Força envio imediato
    
    Serial.println("Enviado #" + String(contador) + ": " + jsonData);
    Serial.flush();
    
    delay(3000); // AUMENTADO: Aguarda 3 segundos entre transmissões
  } else {
    Serial.println("AUX está em LOW. Aguardando módulo ficar pronto...");
    delay(1000);
  }
}