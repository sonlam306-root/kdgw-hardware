/*
  KD-GW v1.2 – Test HX711 (U7) sau khi hàn
  DOUT = GPIO25, SCK = GPIO26 · Thư viện: HX711 (bogde)
  Serial 115200. Lệnh:
    t  : trừ bì (tare) – đặt cân trống rồi gõ t
    c  : hiệu chuẩn – đặt vật đã biết khối lượng, gõ c rồi nhập số gam
    r  : bật/tắt in số thô (raw)
*/
#include <HX711.h>

const int HX_DOUT = 25, HX_SCK = 26;
HX711 scale;
float factor = 1.0;   // số thô trên 1 gam, có sau bước c
bool showRaw = true;

void setup() {
  Serial.begin(115200);
  delay(500);
  scale.begin(HX_DOUT, HX_SCK);   // kênh A, gain 128
  Serial.println("\n== Test HX711 KD-GW ==");
  if (!scale.wait_ready_timeout(2000)) {
    Serial.println("LOI: HX711 khong phan hoi -> kiem tra DVDD 3V3 (chan 16), DOUT/SCK (chan 12/11), han chan 13-15");
  }
  Serial.println("Lenh: t = tare, c = hieu chuan, r = bat/tat so tho");
}

void loop() {
  if (Serial.available()) {
    char k = Serial.read();
    if (k == 't') { scale.tare(20); Serial.println(">> Da tare"); }
    if (k == 'r') showRaw = !showRaw;
    if (k == 'c') {
      Serial.println(">> Nhap khoi luong vat chuan (gam) roi Enter:");
      while (!Serial.available()) delay(10);
      float g = Serial.parseFloat();
      if (g > 0) {
        factor = scale.get_value(20) / g;
        scale.set_scale(factor);
        Serial.printf(">> factor = %.3f (ghi lai so nay vao firmware)\n", factor);
      }
    }
  }

  if (!scale.wait_ready_timeout(500)) { Serial.println("HX711 khong san sang"); return; }

  long raw = scale.read_average(5);
  // Độ dao động: 10 lần đọc liên tiếp
  long mn = LONG_MAX, mx = LONG_MIN;
  for (int i = 0; i < 10; i++) { long v = scale.read(); mn = min(mn, v); mx = max(mx, v); }

  if (showRaw) Serial.printf("raw=%9ld  nhieu(p-p)=%6ld  ", raw, mx - mn);
  Serial.printf("can=%8.1f g\n", scale.get_units(5));

  if (raw == 8388607 || raw == -8388608) Serial.println("  ! Bao hoa: ho mach A+/A- hoac day load cell sai");
  delay(300);
}
