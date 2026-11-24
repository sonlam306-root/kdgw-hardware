# platform/ — công cụ dùng chung cho mọi dự án KD-GW

| Công cụ | Việc |
|---|---|
| `make_project.py projects/<ten>` | Kiểm tra `profile.json` khớp danh mục cổng phần cứng → sinh vỏ hộp có nhãn dự án (tự đo và co chữ, báo lỗi nếu nhãn chồng/tràn) → STL + `PORTS.md` |
| `make_ports_pdf.py projects/<ten>` | PDF bảng cổng, thiết bị, mạng/nguồn của dự án |

Thêm `--no-stl` để chỉ kiểm tra nhãn nhanh (không xuất STL, ~2 giây).

## Tạo dự án mới
1. Chép `projects/_mau-du-an-moi/` thành `projects/<ten-du-an>/`.
2. Sửa `profile.json`: `project`, `name`, `lid` (2 dòng chữ nắp), `zones`, mỗi cổng điền `label` (chữ khắc vỏ), `device`, `zone`, `power`, `note`.
3. Chạy `python3 platform/make_project.py projects/<ten-du-an>` → sửa nhãn nếu công cụ báo lỗi.
4. Firmware: dùng firmware lõi chung + nạp `profile.json` của dự án. Dashboard: tên riêng, cùng nền tảng.

Quy tắc: dự án **không** sửa gì trong `hardware/`. Nhãn nên ≤ 6 ký tự cho cổng analog/PWR (khoảng cách cổng 7–10.5 mm).

## Quy ước chữ trên vỏ (vỏ r2)
- **Tất cả chữ in nổi 0.6 mm**: tên dự án trên nắp lõi (`lid`, 1–3 dòng), chữ nắp relay (`relay_lid`),
  tên cổng trên vách (`label` của từng cổng), tên relay trên nắp relay (`label` của RLY1–16).
- Cỡ chữ tự chọn: nắp ≤ 6 mm, vách 1.4–2.4 mm, tên relay tối đa 2.6 mm trong ô 15 mm (tự xuống dòng, mọi kênh cùng cỡ).
  Không vừa thì công cụ báo lỗi → rút gọn tên.
- In: **đáy đặt đáy xuống, nắp đặt ngửa (chữ hướng lên)**, không cần support ở nắp; lớp 0.12 mm cho chữ rõ.
  Muốn chữ khác màu: đổi nhựa ở lớp bắt đầu chữ (nắp: z = 4.0 mm).
