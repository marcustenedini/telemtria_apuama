// #include <Arduino.h>
// #include <BLEDevice.h>
// #include <BLEServer.h>
// #include <BLEUtils.h>
// #include <ESPmDNS.h>
// #include <PubSubClient.h>
// #include <WiFi.h>
// #include <math.h>
// //======================== WiFi
// const char *ssid = "Telemetria Apuama";
// const char *password = "apuama2320";
// const char *mqtt_server = "192.168.226.113";

// //======================== MQTT
// WiFiClient espClient;
// PubSubClient client(espClient);


// //======================== Serial
// const char startDelimiter = '{';
// const char endDelimiter = '}';
// const int bufferSize = 128;
// char buffer[bufferSize];
// bool recording = false;
// String dataString;
// unsigned long lastTime = 0;
// #define RXD2 16
// #define TXD2 17

// //======================== Funcoes

// void reconnect() {
//     while (!client.connected()) {
//         Serial.println("Attempting MQTT connection...");
//         if (client.connect("ESP32Client")) {
//             Serial.println("Connected to MQTT server");
//             client.subscribe("telemetria/box");
//         } else {
//             Serial.print("Failed to connect to MQTT server with error code ");
//             Serial.println(client.state());
//             delay(1000);
//         }
//     }
// }

// void callback(char *topic, byte *payload, unsigned int length) {
//     Serial.print("Message received in topic: ");
//     Serial.println(topic);
//     Serial.print("Message: ");
//     // wait for serial2 be not busy
//     while (Serial2.availableForWrite() < length) {
//         delay(1);
//     }
//     for (int i = 0; i < length; i++) {
//         Serial.print((char)payload[i]);
//         Serial2.print((char)payload[i]);
//     }
//     Serial.println();
//     delay(1500);
//     // Serial2.println();
// }

// #define led 2

// void setup() {
//     //======================== Serial
//     Serial.begin(9600);
//     Serial2.begin(9600, SERIAL_8N1, RXD2, TXD2);
//     Serial.println("Sistema de Telemetria Apuama Racing");
//     pinMode(led, OUTPUT);
//     //======================== Wifi Setup
//     WiFi.begin(ssid, password);
//     digitalWrite(led, LOW);
//     delay(250);
//     digitalWrite(led, HIGH);
//     delay(250);
//     digitalWrite(led, LOW);
//     while (WiFi.status() != WL_CONNECTED) {
//         digitalWrite(led, HIGH);
//         delay(1500);
//         Serial.println("Connecting to WiFi...");
//         digitalWrite(led, LOW);
//     }
//     digitalWrite(led, HIGH);
//     Serial.println("Connected to WiFi");

//     //======================== MQTT
//     client.setServer(mqtt_server, 1883);
//     client.setCallback(callback);
//     while (!client.connected()) {
//         Serial.println("Connecting to MQTT server...");
//         if (client.connect("ESP32Client")) {
//             Serial.println("Connected to MQTT server");
//             client.subscribe("telemetria/box");
//         } else {
//             Serial.print("Failed to connect to MQTT server with error code ");
//             Serial.print(client.state());
//             delay(2000);
//         }
//     }
// }

// void loop() {
//     //======================== Reconecta se desconectar
//     //Serial2.println("Hello");
//     if (!client.connected()) {
//         reconnect();
//     }
    
//     Serial2.println("Recebido"); 
//     delay(500);
//     while (Serial2.available() > 0) {
//             char incomingByte = Serial2.read();
//             if (incomingByte == startDelimiter) {
//                 recording = true;
//                 dataString = startDelimiter;
//             } else if (incomingByte == endDelimiter) {
//                 if (recording) {
//                 recording = false;
//                 dataString += endDelimiter;
//                 // Process the dataString as needed
//                 Serial.println("Received data: " + dataString);
//                 Serial.println("Publish message: ");
//                 Serial.println(dataString);
//                 client.publish("telemetria/carro", dataString.c_str());     
//                 }
//             } else if (recording) {
//                 dataString += incomingByte;
//                 // Optional: limit the size of the dataString to avoid overflow
//                 if (dataString.length() >= bufferSize - 2) { // Consider space for startDelimiter and endDelimiter
//                 dataString = dataString.substring(1);
//                 }
//             }
//         }
// }


#include <Arduino.h>
#include <HardwareSerial.h>

// Configuração do Serial para o LoRa
HardwareSerial LoRaSerial(1); // UART1
#define M0 2
#define M1 4
#define AUX_PIN 5 // Pino AUX conectado ao ESP

const char startDelimiter = '{';
const char endDelimiter = '}';
const int bufferSize = 512; // Aumentado para suportar JSONs maiores do SNIFFER
char buffer[bufferSize];
bool recording = false;
String dataString;

void setup() {
  pinMode(M0, OUTPUT);
  pinMode(M1, OUTPUT);
  pinMode(AUX_PIN, INPUT);
  
  // Configurar para Modo Normal (M0 = LOW, M1 = LOW)
  digitalWrite(M0, LOW);
  digitalWrite(M1, LOW);

  Serial.begin(115200); // Debug
  Serial2.begin(9600);  // Comunicação com SNIFFER principal
  LoRaSerial.begin(9600, SERIAL_8N1, 16, 17); // LoRa: RX=16, TX=17

  Serial.println("LoRa SNIFFER Bridge Iniciado!");
  Serial.println("Configuração dos pinos:");
  Serial.println("  LoRa RX (ESP32): GPIO 16");
  Serial.println("  LoRa TX (ESP32): GPIO 17");
  Serial.println("  M0: GPIO 2 (LOW - Modo Normal)");
  Serial.println("  M1: GPIO 4 (LOW - Modo Normal)");
  Serial.println("  AUX: GPIO 5 (Status do módulo)");
  Serial.println("Iniciando bridge SNIFFER <-> LoRa...");
  Serial.println("---------------------------------------------------");
}

void loop() {
  // Recebe dados do SNIFFER principal via Serial2 e envia via LoRa
  while (Serial2.available() > 0) {
    char incomingByte = Serial2.read();
    
    if (incomingByte == startDelimiter) {
      recording = true;
      dataString = startDelimiter;
    } else if (incomingByte == endDelimiter) {
      if (recording) {
        recording = false;
        dataString += endDelimiter;
        
        // Processa e envia via LoRa se o módulo estiver pronto
        if (digitalRead(AUX_PIN) == HIGH) {
          LoRaSerial.println(dataString);
          LoRaSerial.flush();
          Serial.println("Enviado via LoRa: " + dataString);
        } else {
          Serial.println("LoRa não pronto. Descartando: " + dataString);
        }
        
        dataString = "";
      }
    } else if (recording) {
      dataString += incomingByte;
      // Limita o tamanho para evitar overflow
      if (dataString.length() >= bufferSize - 2) {
        dataString = dataString.substring(1);
      }
    }
  }
  
  // Recebe dados via LoRa e encaminha para Serial (debug)
  while (LoRaSerial.available() > 0) {
    char loraData = LoRaSerial.read();
    Serial.write(loraData);
  }
}