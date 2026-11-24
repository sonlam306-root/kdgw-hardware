/*
  KD-GW v1 – Firmware kiểm thử phần cứng
  Board: ESP32 Dev Module (Arduino-ESP32 core 3.x)
  Thư viện: Adafruit MCP23017 Arduino Library, HX711 (bogde),
            OneWire, DallasTemperature, ESP32Servo
  Serial 115200 – gõ 1 ký tự để chạy bài kiểm tra:
    h: menu   i: quét I2C      e: trạng thái LAN    r: chạy lần lượt 16 relay
    1..8 / 9 / 0: bật-tắt RLY1..8 / tắt hết / bật hết (bo A)
    d: đọc DI1-8 + đếm DI-FAST     a: đọc AI1-6 (mV)    t: DS18B20
    l: HX711                        m: RS485 gửi/nhận    p: PWR1-2 tăng dần
    s: servo quét                   b: còi               x: tắt mọi ngõ ra
*/
#include <Wire.h>
#include <SPI.h>
#include <ETH.h>
#include <Adafruit_MCP23X17.h>
#include <HX711.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <ESP32Servo.h>

// ---- chân theo SPEC KD-GW v1
const int PIN_SDA = 21, PIN_SCL = 22;
const int W_SCK = 18, W_MISO = 19, W_MOSI = 23, W_CS = 5, W_INT = 13;
const int AI_PINS[6] = {32, 33, 34, 35, 36, 39};
const int PIN_OW = 4, HX_DOUT = 25, HX_SCK = 26;
const int RS_RX = 16, RS_TX = 17;
const int PIN_PWR1 = 2, PIN_PWR2 = 15, PIN_SERVO = 14, PIN_DIF = 27, PIN_BUZ = 12;

Adafruit_MCP23X17 mcpA, mcpB;   // 0x20: A = RLY1-8, B = DI1-8 ; 0x21: A = RLY9-16
bool okA = false, okB = false;
HX711 scale;
OneWire ow(PIN_OW);
DallasTemperature ds(&ow);
Servo servo;
volatile uint32_t difCount = 0;
bool ethUp = false;

void IRAM_ATTR difISR() { difCount++; }

void onNet(arduino_event_id_t ev) {
  switch (ev) {
    case ARDUINO_EVENT_ETH_CONNECTED:   Serial.println("[LAN] da cam cap"); break;
    case ARDUINO_EVENT_ETH_GOT_IP:      ethUp = true; Serial.print("[LAN] IP: "); Serial.println(ETH.localIP()); break;
    case ARDUINO_EVENT_ETH_DISCONNECTED: ethUp = false; Serial.println("[LAN] mat ket noi"); break;
    default: break;
  }
}

// MCP xuất 1 = ULN kéo IN xuống = relay ĐÓNG
void relay(int n, bool on) {
  if (n >= 1 && n <= 8 && okA) mcpA.digitalWrite(n - 1, on);
  if (n >= 9 && n <= 16 && okB) mcpB.digitalWrite(n - 9, on);
}
void allRelays(bool on) { for (int i = 1; i <= 16; i++) relay(i, on); }

void menu() {
  Serial.println("\n=== KD-GW v1 test ===  h menu | i I2C | e LAN | r chay relay | 1-8 dao RLY | 9 tat | 0 bat");
  Serial.println("d DI | a AI | t DS18B20 | l HX711 | m RS485 | p PWR | s servo | b coi | x tat het");
}

void setup() {
  Serial.begin(115200);
  delay(300);
  // ngõ ra công suất ở mức an toàn trước tiên
  pinMode(PIN_PWR1, OUTPUT); digitalWrite(PIN_PWR1, LOW);
  pinMode(PIN_PWR2, OUTPUT); digitalWrite(PIN_PWR2, LOW);
  pinMode(PIN_BUZ, OUTPUT); digitalWrite(PIN_BUZ, LOW);

  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  okA = mcpA.begin_I2C(0x20, &Wire);
  okB = mcpB.begin_I2C(0x21, &Wire);
  // OLAT sau reset = 0 nên chuyển OUTPUT không làm relay nháy
  for (int i = 0; i < 8; i++) {
    if (okA) { mcpA.digitalWrite(i, LOW); mcpA.pinMode(i, OUTPUT); mcpA.pinMode(8 + i, INPUT); }
    if (okB) { mcpB.digitalWrite(i, LOW); mcpB.pinMode(i, OUTPUT); }
  }
  Serial.printf("MCP23017 0x20: %s | 0x21: %s\n", okA ? "OK" : "KHONG THAY", okB ? "OK" : "KHONG THAY");

  pinMode(PIN_DIF, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_DIF), difISR, FALLING);
  analogReadResolution(12);
  scale.begin(HX_DOUT, HX_SCK);
  ds.begin();
  Serial2.begin(9600, SERIAL_8N1, RS_RX, RS_TX);

  Network.onEvent(onNet);
  SPI.begin(W_SCK, W_MISO, W_MOSI);
  bool e = ETH.begin(ETH_PHY_W5500, 1, W_CS, W_INT, -1, SPI);
  Serial.printf("W5500 khoi tao: %s\n", e ? "OK" : "LOI");
  menu();
}

void i2cScan() {
  int n = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { Serial.printf("  thiet bi I2C: 0x%02X\n", a); n++; }
  }
  Serial.printf("Tong %d thiet bi (mong doi 0x20, 0x21; 0x48 neu cam ADS1115)\n", n);
}

void relayWalk() {
  for (int i = 1; i <= 16; i++) {
    Serial.printf("RLY%d BAT\n", i); relay(i, true); delay(1000);
    relay(i, false); delay(300);
  }
  Serial.println("Xong chay relay");
}

void readDI() {
  if (!okA) { Serial.println("Khong co MCP 0x20"); return; }
  Serial.print("DI1-8 (0 = dang noi GND): ");
  for (int i = 0; i < 8; i++) Serial.printf("%d ", mcpA.digitalRead(8 + i));
  Serial.printf("| DI-FAST dem = %lu\n", (unsigned long)difCount);
}

void readAI() {
  for (int i = 0; i < 6; i++) Serial.printf("AI%d=%4d mV  ", i + 1, analogReadMilliVolts(AI_PINS[i]));
  Serial.println();
}

void readDS() {
  ds.requestTemperatures();
  int n = ds.getDeviceCount();
  Serial.printf("So DS18B20: %d\n", n);
  for (int i = 0; i < n; i++) Serial.printf("  #%d: %.2f C\n", i, ds.getTempCByIndex(i));
}

void readHX() {
  if (scale.wait_ready_timeout(1000)) Serial.printf("HX711 raw = %ld\n", scale.read_average(10));
  else Serial.println("HX711 khong phan hoi");
}

void rs485() {
  while (Serial2.available()) Serial2.read();
  Serial2.print("KDGW-485\n");
  Serial2.flush();
  uint32_t t = millis(); String s;
  while (millis() - t < 1000) { while (Serial2.available()) s += (char)Serial2.read(); }
  Serial.printf("RS485 nhan duoc: '%s'\n", s.c_str());
}

void pwrRamp() {
  ledcAttach(PIN_PWR1, 20000, 8); ledcAttach(PIN_PWR2, 20000, 8);
  for (int d = 0; d <= 255; d += 51) {
    ledcWrite(PIN_PWR1, d); ledcWrite(PIN_PWR2, d);
    Serial.printf("PWR1/PWR2 = %d%%\n", d * 100 / 255); delay(2000);
  }
  ledcWrite(PIN_PWR1, 0); ledcWrite(PIN_PWR2, 0);
  ledcDetach(PIN_PWR1); ledcDetach(PIN_PWR2);
  digitalWrite(PIN_PWR1, LOW); digitalWrite(PIN_PWR2, LOW);
}

void servoSweep() {
  servo.attach(PIN_SERVO, 500, 2400);
  for (int a = 0; a <= 180; a += 45) { servo.write(a); Serial.printf("Servo %d do\n", a); delay(700); }
  servo.write(90); delay(500); servo.detach();
}

void beep() {
  ledcAttach(PIN_BUZ, 2700, 8);
  ledcWrite(PIN_BUZ, 128); delay(400); ledcWrite(PIN_BUZ, 0);
  ledcDetach(PIN_BUZ); digitalWrite(PIN_BUZ, LOW);
  Serial.println("Coi 2.7 kHz 0.4 s");
}

void loop() {
  if (!Serial.available()) return;
  char c = Serial.read();
  switch (c) {
    case 'h': menu(); break;
    case 'i': i2cScan(); break;
    case 'e': Serial.printf("LAN: %s, link %s, IP %s\n", ethUp ? "co IP" : "chua co IP",
                            ETH.linkUp() ? "UP" : "DOWN", ETH.localIP().toString().c_str()); break;
    case 'r': relayWalk(); break;
    case '9': allRelays(false); Serial.println("Tat het relay"); break;
    case '0': allRelays(true); Serial.println("Bat het relay"); break;
    case 'd': readDI(); break;
    case 'a': readAI(); break;
    case 't': readDS(); break;
    case 'l': readHX(); break;
    case 'm': rs485(); break;
    case 'p': pwrRamp(); break;
    case 's': servoSweep(); break;
    case 'b': beep(); break;
    case 'x': allRelays(false); digitalWrite(PIN_PWR1, LOW); digitalWrite(PIN_PWR2, LOW); Serial.println("Tat moi ngo ra"); break;
    default:
      if (c >= '1' && c <= '8') {
        int n = c - '0';
        bool now = okA ? mcpA.digitalRead(n - 1) : false;   // đọc lại GPIO (đang là OUTPUT)
        relay(n, !now); Serial.printf("RLY%d -> %s\n", n, !now ? "BAT" : "TAT");
      }
  }
}
