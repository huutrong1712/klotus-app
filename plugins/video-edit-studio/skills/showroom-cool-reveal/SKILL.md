---
name: showroom-cool-reveal
description: Công thức dựng và chỉnh màu "Showroom Cool Reveal" cho video giới thiệu sản phẩm (xe máy, ô tô, sản phẩm trưng bày) không có người: nhịp chậm sang trọng, shot chi tiết dài ~3s có chuyển động máy chậm, chuyển cảnh dip-to-black, tiêu đề gõ chữ (typewriter) + tên mẫu xe wipe màu đỏ, màu sạch lạnh tương phản cao. Dùng khi người dùng muốn clip kiểu "showroom reveal", "giới thiệu xe sang", "màu lạnh sạch", "giống clip Jeep Rubicon trắng", hoặc dựng clip chỉ có cảnh sản phẩm theo phong cách cao cấp, tối giản.
---

# Showroom Cool Reveal

Phân tích từ clip mẫu: Jeep Wrangler Rubicon trắng trong showroom, 38s nội dung, 102 BPM.

Engine dùng chung với skill `beat-story-edit`: `../beat-story-edit/scripts/` (analyze_footage.py, beat_grid.py, render_edit.py). Plan mẫu áp lên footage PG-1: `../beat-story-edit/examples/pg1-showroom-cool-reveal.json`.

## 1. Công thức chỉnh màu

| Thông số đo trên clip mẫu | Giá trị | Ý nghĩa |
|---|---|---|
| Điểm đen (p1 / p5 độ sáng) | 0,00 / 0,01 | Đen đặc hoàn toàn, không "đen xám" |
| Trung vị độ sáng | 0,23 | Tông tổng thể hơi tối, do nội thất đen |
| Điểm trắng (p99) | 0,99 | Trắng sáng sạch, gần chạm đỉnh nhưng không cháy |
| Độ tương phản (độ lệch chuẩn) | 0,285 | Cao |
| Độ bão hòa (vùng đủ sáng) | 0,155 | Thấp; màu chủ đạo duy nhất là chữ đỏ RUBICON và đèn hậu |
| Cân bằng màu vùng trung tính | Xanh lam hơn đỏ +0,04 | Trung tính ngả lạnh nhẹ |
| Cân bằng màu vùng sáng | +0,02 | Trắng gần trung tính, chỉ hơi lạnh |
| Vignette | Không (góc/tâm 0,94) | Hình sạch, không tối viền |

**Preset trong engine:** `"grade": "clean_cool"`
```
curves=all='0/0 0.10/0.025 0.30/0.235 0.55/0.565 0.80/0.88 0.90/0.97 1/1',
colorbalance=rs=-0.03:bs=0.04:rm=-0.09:gm=-0.01:bm=0.08:rh=-0.07:gh=-0.01:bh=0.04,
eq=saturation=0.72, cas=0.45
```

**Chỉnh tay trong CapCut** (mục Điều chỉnh; đây là điểm bắt đầu, tinh chỉnh theo footage):
| Mục | Giá trị |
|---|---|
| Tương phản | +25 |
| Vùng sáng | +15 |
| Bóng đổ | -25 |
| Độ bão hòa | -25 |
| Nhiệt độ | -12 |
| Làm sắc nét | +20 |
| HSL cam / vàng: độ bão hòa | -20 (bớt ánh vàng của đèn, gỗ) |
| Vignette, hạt nhiễu | 0 |

## 2. Công thức dựng

**Nhịp:** chậm, sang trọng. Mỗi shot chi tiết 3–3,5s, tức khoảng 6 beat ở 100 BPM. Trong plan dùng `"unit_beats": 2` và `"units": 3` cho mỗi shot chi tiết. Không có người, không cắt nhanh.

| # | Đoạn | Độ dài | Nội dung | Hiệu ứng |
|---|---|---|---|---|
| 1 | Hero toàn cảnh | 1,5 đơn vị (~1,8s) | Xe toàn thân 3/4 trong showroom | `slide_right` + tiêu đề hãng gõ từng chữ, kết bằng `flash_out` (chớp trắng) |
| 2 | Hero cận | 2 đơn vị (~2,3s) | Mặt trước xe | `flash_in`, `push_slow`; tên mẫu xe màu đỏ wipe từ phải kèm vạch tốc độ; `dip_out` |
| 3–10 | Chi tiết | 3 đơn vị mỗi shot | Logo, thân, gương → vô lăng, console, taplo → đèn hậu (bật sáng) → ghế | `dip_in_fast` + `dip_out` (qua đen 0,17s); xen kẽ `slide_left`, `slide_right`, `push_slow` |
| 11 | Hero kết | 4–5 đơn vị | Toàn cảnh xe (đuôi mở, góc sau) | `pull_slow`, `fade_out`; chữ địa điểm gõ từng chữ |

Quy tắc:
- **Thứ tự cảnh xen kẽ ngoại thất và nội thất,** để người xem "đi một vòng quanh xe".
- **Mỗi shot đều có chuyển động máy chậm:** slider ngang hoặc đẩy vào. Không dùng shot đứng yên.
- **Chuyển cảnh chỉ dùng 2 loại:** chớp trắng (1 lần, sau tiêu đề) và qua đen (giữa các shot chi tiết). Không dùng whip, không dùng light leak.
- **Shot đèn:** bật đèn hậu hoặc đèn pha để có điểm màu duy nhất trên nền lạnh.

## 3. Chữ
| Vị trí | Kiểu | Thông số plan |
|---|---|---|
| Shot 1 | Tên hãng, chữ thanh rộng, giãn chữ, gõ từng ký tự | `type: title`, `style: wide`, `tracking: 0.32`, `anim: type`, `char_sec: 0.08`, `y: 250` |
| Shot 2 | Tên hãng giữ nguyên + tên mẫu xe đỏ đậm nghiêng, wipe từ phải, có vạch tốc độ | dòng 2: `style: heavy_italic`, `color: #E2251B`, `anim: wipe`, `align: right` |
| Shot cuối | Địa điểm hoặc lời mời, chữ thanh rộng, gõ từng ký tự | `style: wide`, `size: 44`, `anim: type` |

## 4. Nhạc
Chọn nhạc 95–110 BPM, không lời hoặc ít lời, có bass sâu và nhịp đều (cinematic, deep house, phonk chậm). Engine tự khớp điểm cắt theo beat.

## 5. Shot cần quay
Quay bằng gimbal hoặc slider, chuyển động chậm, 4K 30/60fps, phơi sáng giữ cho trắng không cháy.
1. Toàn thân xe 3/4 trước, lia ngang chậm.
2. Mặt trước cận.
3. 6–8 shot chi tiết, mỗi shot ≥5s: logo, decal, gương, bánh, đèn (bật), vô lăng, đồng hồ, yên/ghế.
4. Toàn cảnh góc sau để kết.
