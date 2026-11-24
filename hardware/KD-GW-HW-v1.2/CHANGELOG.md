# CHANGELOG phần cứng KD-GW

## Vỏ hộp r2 — 23/11/2026 (PCB không đổi)
- Thống nhất: MỌI chữ trên vỏ là chữ IN NỔI 0.6 mm (tên dự án trên nắp, tên cổng trên vách, tên relay trên nắp relay).
- Chữ trên nắp lõi và nắp relay lấy theo từng dự án (hoặc theo yêu cầu) từ profile.json: `lid`, `relay_lid`.
- Tên 8 kênh relay in nổi trên nắp relay, ngay trên cụm domino của kênh (số kênh + tên thiết bị, tự xuống 1–3 dòng).
- Nắp đổi kết cấu để in ngửa không cần support: bỏ gờ dưới nắp; thêm gờ 1.0 × 2.0 mm trên miệng hộp,
  nắp dày 4.0 mm có rãnh nhận gờ. Nắp relay cài bằng nêm 0.4 mm vào khấc trên gờ.
- Nắp relay xuất riêng cho module A (RLY1–8) và B (RLY9–16).

## v1.2 — 23/11/2026 (đóng băng)
- W5500 J6: pad vuông chuyển sang lỗ GND (chân 2), thêm nhãn chân trên lớp lụa và chữ "W5500: RJ45 quay ra mép sau".
- Vỏ hộp: cửa LAN nâng lên z 11–27 mm (module W5500 cao ~11 mm).
- Vỏ hộp chung: nhãn đo bề rộng thật và tự co chữ; PWR1/PWR2 khắc "P1"/"P2", RS485 khắc "485" (bản trước các nhãn này chồng nhau).

## v1.1
- Sửa sơ đồ chân W5500 theo ảnh mặt sau module thật.
- Relay xoay 270/90, cổng domino đổi thứ tự NC–COM–NO.

## v1.0
- Bản đầu: mạch chính 100×100, mạch relay 8 kênh, vỏ hộp module.

## Việc cần làm cho v1.3 (chỉ khi kiểm thử mạch mẫu phát hiện lỗi)
- Đối chiếu kết quả T1–T14 trên 5 mạch mẫu.
- Đo chiều dài module W5500 (tâm hàng chân → mặt RJ45) để chỉnh cửa LAN chính xác.
