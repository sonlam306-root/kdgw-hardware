# KD-GW — Gateway IoT đa năng (Arden · THCS Kim Đồng)

```
kdgw-hardware/
├── hardware/KD-GW-HW-v1.2/   ← PHẦN CỨNG GỐC, ĐÃ ĐÓNG BĂNG (không sửa; sửa = tạo v1.3)
└── platform/                 ← công cụ chung: kiểm tra profile, sinh vỏ hộp chữ nổi, PDF, ảnh xem trước
```

## Các repo dự án (mỗi dự án 1 repo, gắn repo này làm submodule `kdgw-hardware/`)

| Repo | Dự án | Trạng thái |
|---|---|---|
| `kdgw-nntm` | Nông nghiệp thông minh | profile đã duyệt |
| `kdgw-kimdong-ioc` | KimDong IOC – gateway phòng học | profile đã duyệt |
| `kdgw-project-template` | Mẫu tạo dự án mới (template repo) | mẫu |

Mỗi repo dự án: `profile.json` (hợp đồng duy nhất với phần cứng) · `PORTS.md` · `enclosure/` (vỏ chữ nổi + STL) ·
`docs/` · `firmware/` · `dashboard/`.

## Phiên bản (tag)
- `hw-v1.2-r2`: PCB v1.2 (đóng băng) + vỏ hộp r2 (chữ in nổi, nắp in ngửa).

Không sửa PCB trên nhánh `main` của bản đã đóng băng. Sửa phần cứng → thư mục `hardware/KD-GW-HW-v1.3/` + tag mới.
