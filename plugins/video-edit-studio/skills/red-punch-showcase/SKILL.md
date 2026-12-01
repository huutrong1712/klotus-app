---
name: red-punch-showcase
description: Công thức dựng và chỉnh màu "Red Punch Showcase" cho video giới thiệu sản phẩm nhịp nhanh, tông tối (low-key), màu sản phẩm rực, chuyển cảnh light leak (lóe sáng cam) và dip-to-black, tiêu đề hiện ra từ blur kèm quầng sáng xanh (kiểu khói), shot ~1,8s theo 2 beat. Dùng khi người dùng muốn clip "mạnh, rực, tối", "màu đỏ nổi", "light leak", "giống clip Jeep Sahara đỏ", hoặc clip giới thiệu sản phẩm có màu sơn nổi bật cần làm nổi màu.
---

# Red Punch Showcase

Phân tích từ clip mẫu: Jeep Wrangler Sahara đỏ, 24s nội dung, 65,7 BPM (shot 2 beat ≈1,83s).

Engine dùng chung với skill `beat-story-edit`: `../beat-story-edit/scripts/`. Plan mẫu áp lên footage PG-1: `../beat-story-edit/examples/pg1-red-punch-showcase.json`.

## 1. Công thức chỉnh màu

| Thông số đo trên clip mẫu | Giá trị | Ý nghĩa |
|---|---|---|
| Điểm đen (p1 / p5) | 0,00 / 0,01 | Đen đặc |
| Trung vị độ sáng | 0,15 | Tối (low-key), thấp hơn clip thường khoảng 0,7 stop |
| Điểm trắng (p95 / p99) | 0,69 / 0,85 | Vùng sáng bị nén, không có trắng chói, nên màu sơn đậm hơn |
| Độ tương phản | 0,20 | Vừa phải, vì toàn cảnh đều tối |
| Độ bão hòa | 0,42 (p90 0,92) | Rất cao, tập trung vào màu sản phẩm (68% điểm ảnh rực nằm ở dải đỏ) |
| Cân bằng vùng sáng | Gần trung tính | Không ám vàng, không ám xanh |
| Vignette | Không (góc/tâm 1,15) | |

**Preset trong engine:** `"grade": "red_punch"`
```
curves=all='0/0 0.12/0.03 0.35/0.2 0.6/0.46 0.85/0.76 1/0.9',
eq=saturation=1.3, huesaturation=colors=r:saturation=0.25:strength=1,
colorbalance=rh=-0.02:bh=0.01, cas=0.5
```
Nếu sản phẩm không phải màu đỏ, đổi `colors=r` thành màu chủ đạo: `g` xanh lá, `c` xanh ngọc, `b` xanh dương, `y` vàng.

**Chỉnh tay trong CapCut** (điểm bắt đầu):
| Mục | Giá trị |
|---|---|
| Độ sáng | -15 |
| Tương phản | +20 |
| Vùng sáng | -20 |
| Bóng đổ | -20 |
| Độ bão hòa | +25 |
| HSL màu chủ đạo của sản phẩm: độ bão hòa | +25 |
| Làm sắc nét | +25 |
| Nhiệt độ, vignette | 0 |

## 2. Công thức dựng

**Nhịp:** nhanh, dứt khoát. Đơn vị cắt = 2 beat (~1,8s ở 66 BPM). Mỗi shot 1 đơn vị; shot mở đầu và kết dài hơn.

| # | Đoạn | Độ dài | Nội dung | Hiệu ứng |
|---|---|---|---|---|
| 1 | Hero | 1,3 đơn vị (~2,4s) | Xe toàn thân hoặc sân khấu | `push_slow`; tiêu đề blur-in có quầng xanh |
| 2 | Mặt xe | 0,5 đơn vị | Đèn pha, mặt trước | `leak_in` (lóe sáng cam), `push_slow` |
| 3–11 | Chi tiết | 1 đơn vị mỗi shot | 3/4 trước → logo/thân → nội thất → ghế → (qua đen) → console → vô lăng → chi tiết → bánh xe | Xen kẽ `slide_left`, `slide_right`, `push_slow`; 2–3 lần `dip_out` + `dip_in_fast` |
| 12 | Kết | 1,7 đơn vị | Đuôi xe hoặc toàn cảnh | `leak_in`, `fade_out`; chữ địa điểm |

Quy tắc:
- **Light leak chỉ dùng 2 lần:** sau tiêu đề và trước shot kết. Đây là điểm nhấn của phong cách, dùng nhiều sẽ rẻ.
- **Qua đen 2–3 lần,** đặt ở chỗ chuyển giữa ngoại thất và nội thất.
- **Shot có màu sơn chiếm diện tích lớn,** để grade đẩy được màu.
- **Shot nội thất để tối,** chỉ giữ chi tiết kim loại hoặc chỉ khâu nổi.

## 3. Chữ
| Vị trí | Kiểu | Thông số plan |
|---|---|---|
| Shot 1 | Tên hãng + mẫu xe, chữ trắng đậm, hiện từ blur, có quầng sáng xanh | `type: title`, `style: heavy`, `anim: blur`, `glow: #3FA9FF`, `blur_sec: 0.7` |
| Shot 1 | Tên phiên bản, đỏ đậm nghiêng, canh phải, trễ 0,35s | `style: heavy_italic`, `color: #E2251B`, `align: right`, `delay: 0.35` |
| Shot cuối | Địa điểm, chữ trắng đậm, blur-in | `style: heavy`, `size: 54`, `anim: blur` |

Đặt chữ ở vùng nền trống (sàn, tường), không chồng lên logo hoặc màn hình trong cảnh.

## 4. Nhạc
Chọn nhạc 60–70 BPM, hoặc 120–140 BPM để cắt theo nửa nhịp. Nhạc cần có bass nặng và nhịp rõ (phonk, trap, EDM chậm).

## 5. Shot cần quay
Quay tay chắc hoặc gimbal, chuyển động ngắn 2–3s mỗi shot, phơi sáng thấp hơn bình thường để giữ màu sơn.
1. Toàn thân xe hoặc sân khấu.
2. 8–10 shot chi tiết, mỗi shot ≥3s.
3. 1 shot kết dài ≥4s.
