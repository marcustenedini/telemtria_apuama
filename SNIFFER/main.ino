//=====================================================================
//========================INCLUIR BIBLIOTECAS==========================
//=====================================================================
#include "esp_task_wdt.h"
#include <Arduino.h>
#include <SPI.h>
#include <TinyGPS.h>
#include <WiFi.h>
#include <esp_now.h>
#include <mcp_can.h>
//======================== ESPNOW SEND ===============================
// uint8_t broadcastAddress[] = {0xC4, 0xDE, 0xE2, 0x19, 0x3A, 0xE0}; // Endereço de broadcast - Display
// uint8_t broadcastAddress[] = {0xA8, 0x42, 0xE3, 0xC8, 0x3C, 0x84}; // Endereço de broadcast - Display
uint8_t broadcastAddress[] = {0x58, 0xBF, 0x25, 0x33, 0x53, 0x48}; // Endereço de broadcast - Display pcb soldada

esp_now_peer_info_t peerInfo;
//=====================================================================
////////////////////DECLARAÇAO DE PINOS E VARIAVEIS////////////////////
//=====================================================================

//========================
long unsigned int rxId;
unsigned char len = 0;
unsigned char rxBuf[8];

//======================== ID Mensagens Fixas =========================
const uint32_t CAR1_ID = 2483553792; // id final 600
const uint32_t CAR2_ID = 2483553793; // id final 601
const uint32_t CAR3_ID = 2483553794; // id final 602
const uint32_t CAR4_ID = 2483553795; // id final 603
const uint32_t CAR5_ID = 2483553796; // id final 604
const uint32_t CAR6_ID = 2483553797; // id final 605
const uint32_t CAR7_ID = 2483553798; // id final 606
const uint32_t CAR8_ID = 2483553799; // id final 607
const uint32_t CAR9_ID = 2483553800; // id final 608
//======================== Tiny GPS
TinyGPS gps;

float flat, flon;
float speedgps;

unsigned long age;
unsigned long fixage;
int year;
byte month, day, hour, minute, second, hundredths;

const int UTC_offset = -3; // Consider making this configurable if needed
#define RX3 9
#define TX3 13
#define RX2 16
#define TX2 17
//======================== Byte CAN
byte data[8] = {0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};
byte data1[8] = {0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00};

const long unsigned int CAR_IDS[] = {CAR1_ID, CAR2_ID, CAR3_ID, CAR4_ID, CAR5_ID, CAR6_ID, CAR7_ID, CAR8_ID, CAR9_ID}; // Array of CAN IDs
const int NUM_CAR_IDS = sizeof(CAR_IDS) / sizeof(CAR_IDS[0]);                                                          // Number of elements in the array

#define CAN0_INT 34
MCP_CAN CAN0(5);
#define TOGGLE_PIN 2
#define ESP_TOGGLE 4
// Timer
hw_timer_t *timer = NULL;
volatile SemaphoreHandle_t timerSemaphore;
portMUX_TYPE timerMux = portMUX_INITIALIZER_UNLOCKED; // Mutex to protect timer

struct MeasureMapping {
    unsigned long measureId;
    const char *description;
    const char *unity;
    float multiplier;
};

const MeasureMapping measureMappings[] = {
    {2, "TPS", "%", 0.1},
    {4, "MAP", "Bar", 0.001},
    {6, "Air Temp", "ºC", 0.1},
    {8, "Engine Temp", "ºC", 0.1},
    {10, "Oil Pressure", "Bar", 0.001},
    {12, "Fuel Pressure", "Bar", 0.001},
    {14, "Water Pressure", "Bar", 0.001},
    {18, "Battery", "V", 0.01},
    {20, "Traction Speed", "Km/h", 1},
    {16, "Drag Speed", "Km/h", 1},
    {22, "Gear", "-", 1},
    {122, "Exhaust EGT", "ºC", 0.1},
    {132, "RPM", "RPM", 1},
    {162, "ECU Average O2", "lambda", 0.001},
    //{14, "RPM", "RPM", 1},
    {674, "Brake Pressure", "-", 0.001},
    {250, "Day/Nigh State", "-", 1}};

const int NUM_MAPPINGS = sizeof(measureMappings) / sizeof(measureMappings[0]);
//======================== Configuração do ESP-NOW
//======================== Send
struct FTDataESP {
    uint8_t espGear;
    uint8_t espHour;
    uint8_t espMinute;
    uint8_t espSecond;
    uint8_t espDay;
    uint8_t espMonth;
    uint8_t espDayNightState;
    uint8_t espAirTemp;
    uint8_t espEngineTemp;
    float espBatteryVoltage;
    float espE02;
    float espMap;
    float espEcuSpeed;
    float espTps;
    int espRpm;
    float espBrakePressure;
    float espFuelPressure;
    float espTractionSpeed;
    float espDragSpeed;
    float espECUAverageO2;
    float espOilPressure;
    float espWaterPressure;
    uint8_t boxCommand;
};
FTDataESP FTData;

struct displayDataESPNOW {
    uint8_t comando1;
    uint8_t comando2;
    uint8_t comando3;
};
displayDataESPNOW displayData;
// flags
boolean canCommand = false;
// json p telemetria
String msg = "";

// Variables Fix Can
float tps;
float mapFT;
float airTemp;
float engineTemp;
float oilPressure;
float fuelPressure;
float waterPressure;
int gear;
float exhaustO2;
int rpm;
float oilTemp;
float pitLimit;

// CAN Frame Variables
struct CANFrame {
    long unsigned int id;
    unsigned char length;
    unsigned char data[8];
    unsigned long timestamp;
};

CANFrame lastFrame;

QueueHandle_t frameQueue;

// Func to get measure description
const char *getMeasureDescription(unsigned long measureId) {
    for (int i = 0; i < NUM_MAPPINGS; i++) {
        if (measureMappings[i].measureId == measureId) {
            return measureMappings[i].description;
        }
    }
    return "Unknown Measure";
}

struct MeasureInfo {
    unsigned long measureId;
    const char *description;
    const char *unity;
    float multiplier;
};

MeasureInfo getMeasureInfo(unsigned long measureId) {
    for (int i = 0; i < NUM_MAPPINGS; i++) {
        if (measureMappings[i].measureId == measureId) {
            return {measureId, measureMappings[i].description, measureMappings[i].unity, measureMappings[i].multiplier};
        }
    }
    return {measureId, "Unknown Measure"};
}

float convertBytesToFloat(unsigned char *bytes, float multiplier) {
    return ((bytes[0] << 8) | bytes[1]) * multiplier;
}

// void printFrames(void * parameter) {
//     CANFrame frameToPrint;
//     while (true) {
//         if (xQueueReceive(frameQueue, &frameToPrint, portMAX_DELAY) == pdTRUE) {
//             char msgString[128];
//             sprintf(msgString, "Timestamp: %lu ID: 0x%.8lX  Data:", frameToPrint.timestamp, frameToPrint.id);
//             Serial.print(msgString);
//             for (byte j = 0; j < frameToPrint.length; j++) {
//                 Serial.printf(" 0x%.2X", frameToPrint.data[j]);
//             }
//             Serial.println();
//         }
//     }
// }

//======================== Funções

void OnDataSent(const uint8_t *mac_addr, esp_now_send_status_t status) {
    digitalWrite(ESP_TOGGLE, !digitalRead(ESP_TOGGLE));
    FTData.boxCommand = 0;
}

void OnDataRecv(const uint8_t *mac, const uint8_t *incomingData, int len) {
    if (len == sizeof(displayData)) {
        memcpy(&displayData, incomingData, sizeof(displayData));
        Serial.print("Bytes received: ");
        Serial.println(len);
        Serial.print("Comando 1: ");
        Serial.println(displayData.comando1);
        Serial.print("Comando 2: ");
        Serial.println(displayData.comando2);
        Serial.print("Comando 3: ");
        Serial.println(displayData.comando3);

        if (displayData.comando1 != 0) {
            data1[2] = displayData.comando1;
            data1[3] = displayData.comando2;
            // Serial.print(" ID: 0x");
            // Serial.print(0x92200320, HEX);
            // Serial.print(" Data: ");
            // for (byte j = 0; j < 8; j++) {
            //     Serial.print(" 0x");
            //     Serial.print(data1[j], HEX);
            // }
            // Serial.println("");
            canCommand = true;
        }
        if (displayData.comando2 != 0) {
            data1[2] = displayData.comando1;
            data1[3] = displayData.comando2;
            // Serial.print(" ID: 0x");
            // Serial.print(0x92200320, HEX);
            // Serial.print(" Data: ");
            // for (byte j = 0; j < 8; j++) {
            //     Serial.print(" 0x");
            //     Serial.print(data1[j], HEX);
            // }
            // Serial.println("");
            canCommand = true;
        }
        if (displayData.comando3 == 5) {
            Serial2.println("Indo ao boxes");
            // canCommand = true;
        }
    } else {
        Serial.println("Received data size mismatch");
    }
}

void updateFTData(unsigned long measureId, float dataValue) {
    // Serial.print("FTDATA UPDATE: MeasureID: " + String(measureId));
    // Serial.println(" DataValue: " + String(dataValue));
    switch (measureId) { // pega todos os id de MeasureMapping
    case 2:
        FTData.espTps = dataValue;
        break;
    case 4:
        FTData.espMap = dataValue;
        break;
    case 6:
        FTData.espAirTemp = dataValue;
        break;
    case 8:
        FTData.espEngineTemp = dataValue;
        break;
    case 10:
        FTData.espOilPressure = dataValue;
        break;
    case 12:
        FTData.espFuelPressure = dataValue;
        break;
    case 13:
        FTData.espWaterPressure = dataValue;
        break;
    case 18:
        FTData.espBatteryVoltage = dataValue;
        break;
    case 24:
        FTData.espTractionSpeed = dataValue;
        break;
    case 20:
        FTData.espEcuSpeed = dataValue;
        break;
    case 34:
        FTData.espGear = dataValue;
        break;
    case 122:
        FTData.espE02 = dataValue;
        break;
    case 132:
        FTData.espRpm = dataValue;
        break;
    case 162:
        FTData.espECUAverageO2 = dataValue;
        break;
    case 14:
        //FTData.espRpm = dataValue;
        break;
    case 674:
        FTData.espBrakePressure = dataValue;
        break;
    case 250:
        FTData.espDayNightState = dataValue;
        break;
    default:
        // Handle unknown measureId if needed
        break;
    }
}

void processGPSData() {
    gps.f_get_position(&flat, &flon, &age);
    speedgps = gps.f_speed_kmph();
    gps.crack_datetime(&year, &month, &day, &hour, &minute, &second, &hundredths, &fixage);

    // Adjust timezone for Brazil
    hour = (hour + 24 - 3) % 24; // More efficient hour adjustment

    // Constructing the JSON message
    String msg = "{\"Lat\":" + String(flat == TinyGPS::GPS_INVALID_F_ANGLE ? 0.0 : flat, 6) +
                 ",\"Lon\":" + String(flon == TinyGPS::GPS_INVALID_F_ANGLE ? 0.0 : flon, 6) +
                 ",\"Speed\":" + String(speedgps == TinyGPS::GPS_INVALID_F_SPEED ? 0.0 : speedgps, 2) + "}";
    
    Serial.println(msg);
    Serial2.println(msg); // Envia para o módulo LoRa via Serial2
    
    FTData.espDay = static_cast<int>(day);
    FTData.espMonth = static_cast<int>(month);
    FTData.espHour = hour;
    FTData.espMinute = minute;
    FTData.espSecond = second;
    esp_now_send(broadcastAddress, (uint8_t *)&FTData, sizeof(FTData));
}
}

void IRAM_ATTR onTimer() {
    // Give a semaphore that we can check in the loop
    xSemaphoreGiveFromISR(timerSemaphore, NULL);
    // Toggle the pin
    portENTER_CRITICAL_ISR(&timerMux); //
    digitalWrite(TOGGLE_PIN, !digitalRead(TOGGLE_PIN));
    portEXIT_CRITICAL_ISR(&timerMux);
}

void readCANFrames(void *parameter) {
    CANFrame newFrame;
    while (true) {
        if (!digitalRead(CAN0_INT)) {
            CAN0.readMsgBuf(&rxId, &len, rxBuf);
            newFrame.id = rxId;
            newFrame.length = len;
            memcpy(newFrame.data, rxBuf, len);
            newFrame.timestamp = millis();
            xQueueSend(frameQueue, &newFrame, portMAX_DELAY);
        } else {
            if (xSemaphoreTake(timerSemaphore, 0) == pdTRUE) {
                CAN0.sendMsgBuf(0x92200320, 1, 8, data);
            }
            // xSemaphoreGive(timerSemaphore);
        }
        if (canCommand == true) {
            byte sndStat = CAN0.sendMsgBuf(0x92200320, 1, 8, data1);
            uint8_t retries = 0;
            while (sndStat != CAN_OK && retries < 15) {
                Serial.println("Retrying sending CAN message");
                sndStat = CAN0.sendMsgBuf(0x92200320, 1, 8, data1); // Retry sending
                retries++;
            }
            canCommand = false;
        }
        vTaskDelay(pdMS_TO_TICKS(1)); // Add a small delay to prevent WDT trigger
    }
}

void decodeCANFix(void *pvParameters) { // Função para decodificar as mensagens recebidas via CAN
    while (1) {
        // test code to generate random values for the FTData parameters
        //  FTData.espTps = random(0, 100);
        //  FTData.espMap = random(0, 100);
        //  FTData.espAirTemp = random(0, 80);
        //  FTData.espEngineTemp = random(0, 120);
        //  FTData.espOilPressure = random(0, 100);
        //  FTData.espFuelPressure = random(0, 100);
        //  FTData.espWaterPressure = random(0, 100);
        //  FTData.espGear = random(0, 9);
        //  FTData.espE02 = random(0, 100);
        //  FTData.espRpm = random(0, 12000);
        //  FTData.espBrakePressure = random(0, 100);
        //  FTData.espTractionSpeed = random(0, 100);
        //  FTData.espDragSpeed = random(0, 100);
        //  FTData.espECUAverageO2 = random(0, 100);
        //  FTData.espBatteryVoltage = random(0, 100);
        //  FTData.espDayNightState = random(0, 100);
        //  msg = "{\"TPS\":" + String(FTData.espTps) + ",\"MAP\":" + String(FTData.espMap) + ",\"AirTemp\":" + String(FTData.espAirTemp) + ",\"EngineTemp\":" + String(FTData.espEngineTemp) + "}";
        //  esp_now_send(broadcastAddress, (uint8_t *)&FTData, sizeof(FTData));
        //  //Serial2.println(msg);
        //  //delay(10);
        //  msg = "{\"OilPressure\":" + String(FTData.espOilPressure) + ",\"FuelPressure\":" + String(FTData.espFuelPressure) + ",\"WaterPressure\":" + String(FTData.espWaterPressure) + ",\"Gear\":" + String(FTData.espGear) + "}";
        //  esp_now_send(broadcastAddress, (uint8_t *)&FTData, sizeof(FTData));
        //  //Serial2.println(msg);
        //  //delay(10);
        //  msg = "{\"ExhaustO2\":" + String(FTData.espE02) + ",\"RPM\":" + String(FTData.espRpm) + ",\"OilTemp\":" + String(oilTemp) + ",\"PitLimit\":" + String(pitLimit) + "}";
        //  esp_now_send(broadcastAddress, (uint8_t *)&FTData, sizeof(FTData));
        //  //Serial2.println(msg);
        //  //delay(10);
        switch (rxId) {
        case CAR1_ID:
            FTData.espTps = convertBytesToFloat(&rxBuf[0], 0.1);
            FTData.espMap = convertBytesToFloat(&rxBuf[2], 0.001);
            FTData.espAirTemp = convertBytesToFloat(&rxBuf[4], 0.1);
            FTData.espEngineTemp = convertBytesToFloat(&rxBuf[6], 0.1);
            msg = "{\"TPS\":" + String(FTData.espTps) + ",\"MAP\":" + String(FTData.espMap) + ",\"AirTemp\":" + String(FTData.espAirTemp) + ",\"EngineTemp\":" + String(FTData.espEngineTemp) + "}";
            break;
        case CAR2_ID:
            FTData.espOilPressure = convertBytesToFloat(&rxBuf[0], 0.001);
            FTData.espFuelPressure = convertBytesToFloat(&rxBuf[2], 0.001);
            FTData.espWaterPressure = convertBytesToFloat(&rxBuf[4], 0.001);
            FTData.espGear = rxBuf[6] << 8 | rxBuf[7]; // Assuming gear is an integer
            msg = "{\"OilPressure\":" + String(FTData.espOilPressure) + ",\"FuelPressure\":" + String(FTData.espFuelPressure) + ",\"WaterPressure\":" + String(FTData.espWaterPressure) + ",\"Gear\":" + String(FTData.espGear) + "}";
            break;
        case CAR3_ID:
            FTData.espE02 = convertBytesToFloat(&rxBuf[0], 0.001);
            FTData.espRpm = rxBuf[2] << 8 | rxBuf[3]; // Assuming RPM is an integer
            oilTemp = convertBytesToFloat(&rxBuf[4], 0.1);
            pitLimit = rxBuf[6] << 8 | rxBuf[7]; // Assuming PitLimit is an integer
            msg = "{\"ExhaustO2\":" + String(FTData.espE02) + ",\"RPM\":" + String(FTData.espRpm) + ",\"OilTemp\":" + String(oilTemp) + ",\"PitLimit\":" + String(pitLimit) + "}";
            break;
        default:
            break;
        }
        if (msg != "") {
            // Imprime o frame can
            //  Serial.print("Timestamp: ");
            //  Serial.print(millis());
            //  Serial.print(" ID: 0x");
            //  Serial.print(rxId, HEX);
            //  Serial.print(" Data: ");
            //  for (byte j = 0; j < len; j++) {
            //      Serial.print(" 0x");
            //      Serial.print(rxBuf[j], HEX);
            //  }
            Serial.println(msg);
            Serial2.println(msg); // Envia para o módulo LoRa via Serial2
            esp_now_send(broadcastAddress, (uint8_t *)&FTData, sizeof(FTData));
            msg = "";
            // Clearing variables
            rxId = 0;
            len = 0;
            memset(rxBuf, 0, sizeof(rxBuf));
        }
        vTaskDelay(pdMS_TO_TICKS(1)); // delay for a second
    }
}

void decodeCANFrames(void *parameter) {
    CANFrame frameToDecode;
    bool segmentedMessageInProgress = false;
    byte expectedSegmentNumber = 0;
    while (true) {
        if (xQueueReceive(frameQueue, &frameToDecode, portMAX_DELAY) == pdTRUE) {
            int idSeg = frameToDecode.data[0] % 4; //
            unsigned long measureIdFT1 = 0;
            unsigned long dataIdFT1 = 0;
            unsigned long measureIdFT2 = 0;
            unsigned long dataIdFT2 = 0;
            unsigned long measureIdFT3 = 0;
            unsigned long dataIdFT3 = 0;
            // verifica se n é final 600 601 602...
            bool isKnownCarID = false;
            for (int i = 0; i < NUM_CAR_IDS; i++) {
                if (frameToDecode.id == CAR_IDS[i]) {
                    isKnownCarID = true;
                    break;
                }
            }
            if (!isKnownCarID) {
                // Serial.println("ID: " + String(frameToDecode.id));
                // printa o primeiro byte
                // Serial.println("Primeiro byte: " + String(frameToDecode.data[0]));
                // Serial.println("ID Seg: " + String(idSeg));
                switch (idSeg) {
                case 0:
                    measureIdFT1 = ((frameToDecode.data[3] << 8) | frameToDecode.data[4]);
                    dataIdFT1 = ((frameToDecode.data[5] << 8) | frameToDecode.data[6]);
                    if (lastFrame.id == frameToDecode.id && lastFrame.data[0] == frameToDecode.data[0] - 1) {
                        measureIdFT2 = ((lastFrame.data[6] << 8) | lastFrame.data[7]);
                        dataIdFT2 = ((frameToDecode.data[1] << 8) | frameToDecode.data[2]);
                    }
                    break;
                case 1:
                    measureIdFT1 = ((frameToDecode.data[4] << 8) | frameToDecode.data[5]);
                    dataIdFT1 = ((frameToDecode.data[6] << 8) | frameToDecode.data[7]);
                    if (lastFrame.id == frameToDecode.id && lastFrame.data[0] == frameToDecode.data[0] - 1) {
                        measureIdFT2 = ((frameToDecode.data[7] << 8) | lastFrame.data[1]);
                        dataIdFT2 = ((lastFrame.data[2] << 8) | lastFrame.data[3]);
                        measureIdFT3 = ((lastFrame.data[4] << 8) | lastFrame.data[5]);
                        dataIdFT3 = ((lastFrame.data[6] << 8) | lastFrame.data[7]);
                    }
                    break;
                case 2:
                    measureIdFT1 = ((frameToDecode.data[1] << 8) | frameToDecode.data[2]);
                    dataIdFT1 = ((frameToDecode.data[3] << 8) | frameToDecode.data[4]);
                    if (lastFrame.id == frameToDecode.id && lastFrame.data[0] == frameToDecode.data[0] - 1) {
                        measureIdFT2 = ((lastFrame.data[4] << 8) | lastFrame.data[5]);
                        dataIdFT2 = ((lastFrame.data[6] << 8) | lastFrame.data[7]);
                    }
                    break;
                case 3:
                    measureIdFT1 = ((frameToDecode.data[2] << 8) | frameToDecode.data[3]);
                    dataIdFT1 = ((frameToDecode.data[4] << 8) | frameToDecode.data[5]);
                    if (lastFrame.id == frameToDecode.id && lastFrame.data[0] == frameToDecode.data[0] - 1) {
                        measureIdFT2 = ((lastFrame.data[5] << 8) | lastFrame.data[6]);
                        dataIdFT2 = ((lastFrame.data[7] << 8) | frameToDecode.data[1]);
                    }
                    break;
                }
                // verifica se os measures n estão em branco e printa:
                float multiply = 0;
                const char *description;
                String msg = "{";

                bool isFirst = true; // Flag to check if it's the first measure being added

                if (measureIdFT1 != 0) {
                    multiply = getMeasureInfo(measureIdFT1).multiplier;
                    if (multiply != 0) {
                        updateFTData(measureIdFT1, dataIdFT1 * multiply);
                        description = getMeasureDescription(measureIdFT1);
                        if (!isFirst) {
                            msg += ",";
                        }
                        msg += "\"" + String(description) + "\":" + String(dataIdFT1 * multiply);
                        isFirst = false;
                    }
                }
                if (measureIdFT2 != 0) {
                    multiply = getMeasureInfo(measureIdFT2).multiplier;
                    if (multiply != 0) {
                        updateFTData(measureIdFT2, dataIdFT2 * multiply);
                        description = getMeasureDescription(measureIdFT2);
                        if (!isFirst) {
                            msg += ",";
                        }
                        msg += "\"" + String(description) + "\":" + String(dataIdFT2 * multiply);
                        isFirst = false;
                    }
                }
                if (measureIdFT3 != 0) {
                    multiply = getMeasureInfo(measureIdFT3).multiplier;
                    if (multiply != 0) {
                        updateFTData(measureIdFT3, dataIdFT3 * multiply);
                        description = getMeasureDescription(measureIdFT3);
                        if (!isFirst) {
                            msg += ",";
                        }
                        msg += "\"" + String(description) + "\":" + String(dataIdFT3 * multiply);
                    }
                }

                msg += "}";

                if (!isFirst) { // Check if at least one measure was added
                    // imprime o frame can tbm
                    //  Serial.print("Timestamp: ");
                    //  Serial.print(millis());
                    //  Serial.print(" ID: 0x");
                    //  Serial.print(frameToDecode.id, HEX);
                    //  Serial.print(" Data: ");
                    //  for (byte j = 0; j < frameToDecode.length; j++) {
                    //      Serial.print(" 0x");
                    //      Serial.print(frameToDecode.data[j], HEX);
                    //  }
                    //  Serial.println("");
                    Serial.println(msg);
                    Serial2.println(msg);
                    esp_now_send(broadcastAddress, (uint8_t *)&FTData, sizeof(FTData));
                    msg = "";
                }
            }
            // Serial.println("");
            lastFrame = frameToDecode; // Save the last frame
        } else {
            vTaskDelay(pdMS_TO_TICKS(1)); // Add a small delay to prevent WDT trigger
        }
    }
}

void getGPS(void *parameter) {
    const TickType_t xDelay = 500 / portTICK_PERIOD_MS; // delay of 500ms
    bool newData = false;
    char c;

    while (1) {
        newData = false;
        while (Serial1.available()) {
            c = Serial1.read();
            // Serial.write(c);  // Uncomment to see raw GPS data
            if (gps.encode(c)) {
                //Serial.println("GPS Data Received");
                newData = true;
            }
        }

        if (newData) {
            processGPSData(); // Handle new GPS data
        }

        vTaskDelay(xDelay); // Delay for a period
    }
}

void getSerial(void *parameter) {
    const TickType_t xDelay = 500 / portTICK_PERIOD_MS; // delay of 500ms
    bool newData = false;
    char c;

    while (1) {
        newData = false;
        while (Serial2.available()) {
            c = Serial2.read();
            newData = true;
        }

        if (newData) {
            Serial.println("Recebido: " + String(c));
            switch (c) {
            case 'A': // Box
                data1[2] = 1;
                FTData.boxCommand = 48;
                break;
            case 'B': // Troca de piloto
                // data1[2] = 1;
                FTData.boxCommand = 46;
                break;
            case 'C': // Agua
                // data1[2] = 1;
                FTData.boxCommand = 43;
                break;
            case 'D': // Cuidado
                // data1[2] = 1;
                FTData.boxCommand = 42;
                break;
            case 'E': // Pisar fundo
                // data1[2] = 1;
                FTData.boxCommand = 45;
                break;
            case 'F': //+1H
                // data1[2] = 1;
                FTData.boxCommand = 41;
                break;
            }
            esp_now_send(broadcastAddress, (uint8_t *)&FTData, sizeof(FTData));
            canCommand = true;
        }

        vTaskDelay(xDelay); // Delay for a period
    }
}

void setup() {
    //================================================== Setup Serial e pinos
    Serial.begin(115200);
    Serial1.begin(9600, SERIAL_8N1, RX3, TX3);
    Serial2.begin(9600, SERIAL_8N1, RX2, TX2);
    Serial.println("ESP32 Sniffer  FT CAN 2.0 - Apuama Racing v2");
    pinMode(TOGGLE_PIN, OUTPUT); // pino 2 - led
    pinMode(ESP_TOGGLE, OUTPUT); // pino D4
    //==================================================Configuração do CAN
    if (CAN0.begin(MCP_ANY, CAN_1000KBPS, MCP_8MHZ) == CAN_OK) {
        Serial.println("MCP2515 Initialized Successfully!");
    } else {
        Serial.println("Error Initializing MCP2515...");
    }

    CAN0.setMode(MCP_NORMAL);
    pinMode(CAN0_INT, INPUT);
    Serial.println("MCP2515 Library Receive Example...");

    //================================================== ESP-NOW
    WiFi.mode(WIFI_STA);
    delay(100);
    if (esp_now_init() != ESP_OK) {
        Serial.println("Error initializing ESP-NOW");
        return;
    }
    esp_now_register_send_cb(OnDataSent);
    memcpy(peerInfo.peer_addr, broadcastAddress, 6);
    peerInfo.channel = 0;
    peerInfo.encrypt = false;
    esp_now_register_recv_cb(OnDataRecv);
    if (esp_now_add_peer(&peerInfo) != ESP_OK) {
        Serial.println("Failed to add peer");
        return;
    }
    //================================================== Tasks and Queues

    frameQueue = xQueueCreate(20, sizeof(CANFrame));

    timer = timerBegin(0, 80, true); // Attach onTimer function to our timer.
    timerAttachInterrupt(timer, &onTimer, true);
    // Set alarm to call onTimer function every 200ms (value in microseconds).
    // Repeat the alarm (third parameter)
    timerAlarmWrite(timer, 200000, true); // Start an alarm
    timerAlarmEnable(timer);

    // Create semaphore to inform us when the timer has fired
    timerSemaphore = xSemaphoreCreateBinary();
    xTaskCreatePinnedToCore(readCANFrames, "ReadCAN", 2048, NULL, 1, NULL, 0); // Func, name, stack size, input parameter, prioridadem handle, core
    xTaskCreatePinnedToCore(decodeCANFrames, "DecodeCAN Seg", 2048, NULL, 2, NULL, 0);
    xTaskCreatePinnedToCore(decodeCANFix, "DecodeCAN Fix", 2048, NULL, 3, NULL, 0);
    xTaskCreatePinnedToCore(getGPS, "Get GPS", 2048, NULL, 4, NULL, 0);
    xTaskCreatePinnedToCore(getSerial, "Get Serial", 2048, NULL, 5, NULL, 0);
    // xTaskCreatePinnedToCore(printFrames, "PrintCAN", 2048, NULL, 3, NULL, 1);
}

void loop() {
    // Empty. Everything is handled by tasks.
}