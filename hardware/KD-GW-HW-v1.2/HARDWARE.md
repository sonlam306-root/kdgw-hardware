# KD-GW-HW-v1.2 — Phần cứng gateway IoT đa năng (BẢN GỐC ĐÃ CHỐT)

Trạng thái: **ĐÃ ĐÓNG BĂNG — 23/11/2026**. Tác giả: Arden (Sơn Lâm), THCS Kim Đồng.

Mọi dự án (NNTM, KimDong IOC, …) dùng **nguyên** phần cứng này. Dự án chỉ được:
- đặt tên cổng và gán thiết bị trong `profile.json`,
- sinh vỏ hộp có nhãn khắc riêng,
- viết firmware profile và dashboard riêng.

Không sửa PCB trong thư mục này. Khi cần sửa phần cứng thì tạo bản mới `KD-GW-HW-v1.3` (thư mục mới), ghi lý do vào `CHANGELOG`,
và các dự án tự chọn khi nào nâng cấp.

## Thành phần
| Hạng mục | Nội dung |
|---|---|
| Mạch chính | 100 × 100 mm, 2 lớp, ESP32 DevKitC **38 chân** (2×19, hàng cách 25.4 mm, ví dụ "DevKit V1 38P CP2102") + W5500 module xanh 2×5 |
| Mạch relay | 8 kênh Songle SRD-05VDC-SL-C, opto PC817, cổng domino NC–COM–NO, nối mạch chính bằng dây bẹ IDC 2×8 |
| Nguồn | 12V 5A, jack 5.5×2.5, cầu chì 5×20 5A, SS54 chống ngược, TVS SMBJ15CA, LM2596S-5 + AMS1117-3.3 |
| Vỏ hộp chung (r2) | Chữ in nổi; nắp in ngửa; kiểu module PLC: lõi 108.8×105.8×40, module relay 86.8×125.8×40 ghép ray đuôi én (tối đa 2 module = 16 relay) |
| Đánh dấu PCB | Chỉ có chữ "Arden" ở mặt dưới, góc mạch; không in tên mạch |

## Cổng chung (xem `ports/kdgw_port_catalog.json`)
- **Mép trước:** AI1–AI6 (analog 0–3.3V), OW (1-Wire), LOAD (cân HX711)
- **Mép trái:** DI1–DI8, DI-F (xung nhanh), RS485 (Modbus), nguồn 3V3/5V/G
- **Mép sau:** PWR1–PWR2 (12V PWM), SERVO, I2C (Qwiic), USB, LAN, 12V, FUSE
- **Mép phải:** cửa dây bẹ → RLY1–8 (module A), RLY9–16 (module B, tuỳ chọn)

## Sơ đồ GPIO
W5500 SCK18 MISO19 MOSI23 CS5 INT13 RST=EN · I2C SDA21 SCL22 · AI 32/33/34/35/36/39 · 1-Wire 4 · HX711 25/26 ·
RS485 RX16 TX17 · PWR1 2 · PWR2 15 · SERVO 14 · DI-F 27 · còi 12 ·
MCP23017 @0x20 (A → relay A, B → DI1–8), @0x21 (A → relay B). Relay mức 1 = BẬT, khởi động luôn TẮT.

## Kiểm chứng
- DRC mạch chính và mạch relay: 0 lỗi điện, 0 pad chưa nối (`pcb-source/*/drc_*.txt`)
- Vỏ hộp STL: kín nước (watertight), không chồng lấn giữa các module
- Cần đo thật trên 5 mạch mẫu: kịch bản T1–T14 (`docs/KD-GW_Kich-ban-kiem-thu_v1.pdf`)

## Thư mục
| Thư mục | Nội dung |
|---|---|
| `gerber/` | Gerber gửi nhà mạch (mạch chính v1.2, mạch relay) |
| `pcb-source/` | KiCad 7 đã đi dây + bộ sinh mạch (Python) |
| `bom/` | Danh sách linh kiện |
| `ports/` | Toạ độ cổng thật trên PCB + danh mục cổng (hợp đồng cho profile dự án) |
| `enclosure-generic/` | Vỏ hộp chung OpenSCAD + STL nhãn chung |
| `docs/` | Hướng dẫn hàn, kịch bản kiểm thử |
| `test-firmware/` | Firmware kiểm thử menu Serial |
| `preview/` | Ảnh mạch, mô phỏng LAN, kiểm tra W5500 |

`MANIFEST.sha256` khoá nội dung: chạy `sha256sum -c MANIFEST.sha256` để chắc bản gốc không bị sửa.
