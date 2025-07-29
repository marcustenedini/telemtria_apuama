/*
  Teste ESP32 - Gerador de Dados Realísticos via UART-USB
  Este código simula dados de telemetria mais realísticos com variações graduais
  Para testar a comunicação com o PC sem usar LoRa
*/

// Variáveis para simular dados mais realísticos
float velocidade_atual = 50.0;
float rpm_atual = 2000.0;
float temperatura_atual = 60.0;

// Contadores para diferentes padrões de teste
int contador = 0;
bool modo_aceleracao = true;

void setup() {
  // Inicializar Serial para comunicação UART-USB
  Serial.begin(115200);
  
  // Aguarda um pouco para estabilizar a conexão serial
  delay(2000);
  
  Serial.println("ESP32 Teste UART - Gerador de Dados Realísticos Iniciado!");
  Serial.println("Simulando comportamento de veículo em movimento...");
  Serial.println("---------------------------------------------------");
}

void simularDadosRealisticos() {
  // Simula aceleração e desaceleração
  if (modo_aceleracao) {
    velocidade_atual += random(-2, 8);  // Aceleração com variação
    rpm_atual += random(-100, 300);
    temperatura_atual += random(-1, 3);
    
    if (velocidade_atual > 180) {
      modo_aceleracao = false;
    }
  } else {
    velocidade_atual += random(-8, 2);  // Desaceleração
    rpm_atual += random(-300, 100);
    temperatura_atual += random(-2, 1);
    
    if (velocidade_atual < 30) {
      modo_aceleracao = true;
    }
  }
  
  // Limita os valores dentro de faixas realísticas
  velocidade_atual = constrain(velocidade_atual, 0, 200);
  rpm_atual = constrain(rpm_atual, 800, 8000);
  temperatura_atual = constrain(temperatura_atual, 40, 110);
}

void gerarDadosEspeciais() {
  // A cada 10 ciclos, gera alguns dados especiais para teste
  switch (contador % 10) {
    case 0:
      // Dados normais
      break;
    case 5:
      // Simula pico de temperatura
      temperatura_atual = random(95, 105);
      break;
    case 8:
      // Simula RPM alto
      rpm_atual = random(6500, 7500);
      break;
  }
}

void loop() {
  contador++;
  
  // Simula dados mais realísticos na maior parte do tempo
  if (contador % 3 == 0) {
    simularDadosRealisticos();
  } else {
    // Algumas vezes usa dados completamente aleatórios
    velocidade_atual = random(0, 200);
    rpm_atual = random(800, 8000);
    temperatura_atual = random(40, 110);
  }
  
  // Gera dados especiais ocasionalmente
  gerarDadosEspeciais();
  
  // Cria um JSON com os dados simulados (arredonda para inteiros)
  String jsonData = "{\"velocidade\":" + String((int)velocidade_atual) + 
                    ",\"rpm\":" + String((int)rpm_atual) + 
                    ",\"temperatura\":" + String((int)temperatura_atual) + "}";
  
  // Envia os dados via UART-USB
  Serial.println(jsonData);
  
  // Informações de debug ocasionais
  if (contador % 20 == 0) {
    Serial.println("# Debug: " + String(contador) + " pacotes enviados, modo: " + 
                   (modo_aceleracao ? "aceleração" : "desaceleração"));
  }
  
  // Varia o intervalo de envio para simular condições reais
  int intervalo = random(800, 2200);  // Entre 0.8 e 2.2 segundos
  delay(intervalo);
}
