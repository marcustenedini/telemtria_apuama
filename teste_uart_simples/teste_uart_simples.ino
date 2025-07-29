/*
  Teste ESP32 - Gerador de Dados Aleatórios via UART-USB
  Este código gera dados de telemetria simulados e os envia via Serial (UART-USB)
  Para testar a comunicação com o PC sem usar LoRa
*/

void setup() {
  // Inicializar Serial para comunicação UART-USB
  Serial.begin(115200);
  
  // Aguarda um pouco para estabilizar a conexão serial
  delay(2000);
  
  Serial.println("ESP32 Teste UART - Gerador de Dados Aleatórios Iniciado!");
  Serial.println("Enviando dados de telemetria simulados...");
}

void loop() {
  // Gera dados aleatórios de telemetria
  float velocidade = random(0, 200);       // Velocidade entre 0 e 200 km/h
  float rpm = random(0, 8000);            // RPM entre 0 e 8000
  float temperatura = random(20, 120);     // Temperatura entre 20 e 120 °C
  
  // Cria um JSON com os dados simulados
  String jsonData = "{\"velocidade\":" + String(velocidade) + 
                    ",\"rpm\":" + String(rpm) + 
                    ",\"temperatura\":" + String(temperatura) + "}";
  
  // Envia os dados via UART-USB
  Serial.println(jsonData);
  
  // Aguarda 2 segundos antes de enviar novos dados
  delay(2000);
}
