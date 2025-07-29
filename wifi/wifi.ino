#include <WiFi.h>
#include <HTTPClient.h>

// Configurações do Wi-Fi (ponto de acesso)
const char* ssid = "ESP32_Telemetry";
const char* password = "123456789";

// Endereço do servidor Flask
const char* serverUrl = "http://172.29.75.212:5000/api/data"; // IP do servidor atualizado

void setup() {
  // Inicializa a comunicação serial
  Serial.begin(115200);

  // Configura o ESP32 como um ponto de acesso (AP)
  WiFi.softAP(ssid, password);

  // Obtém o endereço IP do AP
  IPAddress IP = WiFi.softAPIP();
  
  // Exibe o endereço IP no monitor serial
  Serial.print("Endereço IP do AP: ");
  Serial.println(IP);
}

void loop() {
  // Simula dados de telemetria (substitua por dados reais do LoRa)
  float velocidade = random(0, 200);       // Velocidade entre 0 e 200 km/h
  float rpm = random(0, 8000);            // RPM entre 0 e 8000
  float temperatura = random(0, 120);     // Temperatura entre 0 e 120 °C

  // Cria um JSON com os dados
  String jsonData = "{\"velocidade\":" + String(velocidade) + 
                    ",\"rpm\":" + String(rpm) + 
                    ",\"temperatura\":" + String(temperatura) + "}";

  // Envia os dados via HTTP POST
  HTTPClient http;

  // Inicia a conexão com o servidor
  http.begin(serverUrl);
  http.addHeader("Content-Type", "application/json"); // Define o cabeçalho como JSON

  // Envia a requisição POST com os dados
  int httpResponseCode = http.POST(jsonData);

  // Verifica o código de resposta
  if (httpResponseCode > 0) {
    String response = http.getString(); // Resposta do servidor
    Serial.print("Resposta do servidor: ");
    Serial.println(response);
  } else {
    Serial.print("Erro no envio: ");
    Serial.println(httpResponseCode);
  }

  // Finaliza a conexão
  http.end();

  // Aguarda 1 segundo antes de enviar novos dados
  delay(1000);
}