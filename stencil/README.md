# Khuôn dán thiếc (stencil) IN 3D — KD-GW v1.2

| Mạch | Tấm khuôn | Khay giữ mạch | Lỗ khuôn | Hàn tay |
|---|---|---|---|---|
| Mạch chính 100 × 100 | `main/kdgw_main_stencil.stl` (136 × 136 × 0.3 mm + gờ 2 mm) | `main/kdgw_main_khay.stl` | 293 (87 linh kiện) | J7 JST-SH (bước 1 mm, vách < 0.45 mm) |
| Mạch relay 75 × 100 | `relay/kdgw_relay_stencil.stl` (111 × 136 × 0.3 mm + gờ 2 mm) | `relay/kdgw_relay_khay.stl` | 142 (67 linh kiện) | — |

## In
- **Tấm khuôn:** PETG (dẻo, ít cong) hoặc PLA; đầu 0.4 mm; **lớp đầu 0.1 mm, lớp 0.1 mm** (3 lớp); không support; mặt bàn in phẳng (kính/PEI).
  Mặt dính bàn in (mặt bóng) là mặt **áp vào mạch**.
- **Khay:** PLA, lớp 0.2 mm, 20% infill, không support.
- In thử trước 1 khuôn: soi lỗ SOIC (pad 0.6 mm). Lỗ bị bít/nhỏ → tăng `COMP` trong `platform/make_stencil.py` (mặc định nới 0.05 mm mỗi bên) rồi sinh lại.

## Quét kem
1. Đặt mạch trần vào hốc khay (mặt linh kiện dán lên trên), mạch phải nằm phẳng mặt khay.
2. Úp tấm khuôn lên, **4 lỗ góc lồng vào 4 chốt** của khay; soi qua lỗ thấy pad nằm giữa lỗ.
3. Ấn giữ khuôn, cho kem hàn dọc mép trên, dùng thẻ nhựa/thẻ cào nghiêng 45° quét 1 lần dứt khoát.
4. Nhấc khuôn **thẳng đứng** lên. Lau khuôn bằng cồn sau mỗi 2–3 lần quét.
5. Đặt linh kiện → sấy/khò. Linh kiện cắm (domino, socket, relay…) và J7 hàn tay sau.

Sinh lại cho mạch khác: `/usr/bin/python3 platform/make_stencil.py <file.kicad_pcb> <thư mục ra> <tên> "<chữ trên gờ>"`
