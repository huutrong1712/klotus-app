---
name: beat-story-edit
description: Dựng video ngắn dọc 9:16 (TikTok, Reels, Shorts) theo công thức "Beat Story": vlog Day-in-the-life cắt khớp nhịp nhạc, có cao trào hype montage sản phẩm, màu moody cinematic và chữ theo nhận diện thương hiệu. Dùng khi người dùng gửi nhiều clip thô kèm (hoặc không kèm) nhạc và muốn dựng thành clip hoàn chỉnh, ghép thành câu chuyện, cắt theo beat, thêm chữ theo style thương hiệu/dòng xe, đổi nhạc, thêm cảnh sản phẩm, hoặc khi người dùng nói "dựng clip", "edit video", "cắt theo nhạc", "beat sync", "day in the life", "montage xe", "clip giới thiệu sản phẩm", "dựng giống clip mẫu".
---

# Beat Story Edit

Công thức dựng clip ngắn tạo bởi 3 lớp: **người dẫn chuyện**, **sản phẩm là cao trào**, **nhịp cắt khớp beat**. Skill có sẵn script để phân tích footage, dò nhịp nhạc và render ra MP4 1080x1920. Không cần phần mềm dựng.

Yêu cầu môi trường: `ffmpeg`, `python3`, `numpy`, `Pillow`. Font Inter Display (OFL) đã kèm trong `assets/fonts/`.

## Quy trình 6 bước

### Bước 1. Phân tích footage
```bash
python3 scripts/analyze_footage.py <thư_mục_hoặc_file...> --out <workdir>/analysis
```
Mở từng ảnh trong `analysis/sheets/` (1 khung/giây, có timestamp) và gắn nhãn từng clip vào một bảng:

| Nhóm | Ví dụ | Vai trò trong clip |
|---|---|---|
| Người (P) | selfie, đi lại, làm việc, đứng nhìn xa | Dẫn chuyện: mở, thân, kết |
| Sản phẩm cận (S) | bánh xe, tay lái, logo, đèn, bình xăng | Hype montage (cao trào) |
| Sản phẩm toàn (S+) | sân khấu ra mắt, xe toàn thân, lia ngang | Mở và đóng cao trào |
| Bối cảnh (B) | mặt tiền, showroom, sự kiện, đường phố | Đặt bối cảnh, chuyển đoạn |

Với clip đã dựng sẵn (có `scene_cuts`), chọn in-point nằm giữa hai điểm cắt để tránh dính chuyển cảnh cũ. Nếu người dùng nói "lấy cảnh có tôi" thì xác định người xuất hiện nhiều nhất trong nhóm P và hỏi lại nếu không chắc.

### Bước 2. Dò nhịp nhạc
```bash
python3 scripts/beat_grid.py <nhạc.mp3|mp4> --out <workdir>/beat.json
```
Kết quả gồm `unit_sec` (đơn vị cắt ≈1,6s = 2 hoặc 4 beat), `max_units` (số đơn vị tối đa trong bài) và `peak_window` (đoạn nhạc mạnh nhất). Đặt hype montage trùng `peak_window`.

Không có nhạc: hỏi người dùng. Mặc định chọn nhạc trend khoảng 70–75 BPM hoặc 140–150 BPM.

### Bước 3. Dựng câu chuyện (khung chuẩn ~20s = 12,5 đơn vị)

| # | Đoạn | Đơn vị | Shot | Hiệu ứng |
|---|---|---|---|---|
| 1 | Hook: mặt người nhìn camera | 1,5 | P | `punch` + chữ hook |
| 2 | Bối cảnh: mặt tiền, showroom | 2 × 0,5 | B | `push` |
| 3 | Công việc / hành trình | 3–4 × 0,5 | P | cắt thẳng, shot cuối `whip_out` |
| 4 | Mở cao trào: sản phẩm toàn cảnh | 0,5 | S+ | `whip_in`, `push` |
| 5 | Hype montage | 6–8 × 0,25 | S | `flash`, logo + băng dán chéo |
| 6 | Đóng cao trào | 2 × 0,5 | S+ | shot cuối `whip_out` |
| 7 | Khoảng lắng | 1 + 0,5 | P | `whip_in`, shot chậm, ít động |
| 8 | Kết + CTA: mặt người | 2,5–3 | P | `dip_in`, `fade_out` + chữ CTA |

Quy tắc:
- **Mở và kết bằng mặt người.** Sản phẩm luôn nằm ở giữa, trùng đoạn nhạc mạnh.
- **Ba tốc độ cắt:** kể chuyện 1 đơn vị (≈1,6s), chuyển đoạn 0,5 (≈0,8s), cao trào 0,25 (≈0,4s). Không cắt nhanh hơn 0,25.
- **Tối đa 2–3 hiệu ứng chuyển cảnh** (`whip`), chỉ đặt ở chỗ đổi bối cảnh. Còn lại cắt thẳng.
- **Tổng số đơn vị ≤ `max_units`.** Không lặp nhạc; nếu thiếu nhạc thì rút clip.
- **Tỷ lệ thời lượng:** người 55–65%, sản phẩm 25–35%, bối cảnh ≤ 10%. Nếu người dùng muốn "thêm cảnh sản phẩm" thì cắt phần công việc trước, giữ nguyên hook và CTA.
- Mỗi clip nguồn chỉ dùng tối đa 2 lần, và hai lần phải ở hai đoạn khác nhau.

### Bước 4. Viết plan JSON
Theo `references/plan-schema.md`. File mẫu đầy đủ: `examples/pg1-day-in-life.json`. Plan ghi đường dẫn footage, nhạc, các segment (`src`, `in`, `units`, `fx`, `grade`), chữ (`texts`) và màu thương hiệu (`brand`).

### Bước 5. Chữ theo nhận diện thương hiệu
Lấy màu và kiểu chữ từ chính footage sản phẩm: logo, băng rôn, decal. Ghi vào `brand` (`primary` = màu nền dải chữ, `ink` = chữ, `accent` = điểm nhấn, `light` = chữ trên nền tối).

Chữ chỉ đặt ở 3 điểm:
1. **Hook (0–3s):** "MỘT NGÀY CỦA TÔI" + nơi làm việc, `type: stack`.
2. **Cao trào:** tên sản phẩm `type: logo` (có `sub`) + 1–2 `type: tape` chạy chéo.
3. **CTA (3–4s cuối):** lời mời + địa điểm, `type: stack` với `main_lines: 2`.

Không dùng emoji, không phóng đại. Chỉ thêm hotline hoặc địa chỉ khi người dùng cung cấp, không tự bịa.

Bảng màu đã dùng:
| Thương hiệu | primary | ink | accent |
|---|---|---|---|
| Yamaha PG-1 | `#D9F22B` | `#111111` | `#E2251B` |

### Bước 6. Render và kiểm tra
```bash
python3 scripts/render_edit.py <workdir>/plan.json --preview          # có chữ + bản nhẹ để xem
python3 scripts/render_edit.py <workdir>/plan.json --no-text          # bản sạch để tự thêm chữ/sound
```
Sau khi render, **bắt buộc kiểm tra** bằng contact sheet:
```bash
ffmpeg -i out.mp4 -vf "fps=3,scale=110:-2,tile=16x4" -frames:v 1 check.jpg
```
Cần xem: thứ tự cảnh đúng câu chuyện; không có khung đen hoặc khung dính chuyển cảnh cũ; chữ tiếng Việt đủ dấu (crop phóng to vùng chữ để xem); chữ không che mặt người. Script tự chuẩn hóa âm lượng về -14 LUFS, đỉnh -1,5 dB.

## Giao kết quả cho người dùng
- Gửi bản `_preview.mp4`, kèm đường dẫn bản chất lượng cao và bản không chữ.
- Trình bày timeline dạng bảng: thời gian | cảnh | vai trò.
- Nêu tỷ lệ thời lượng người / sản phẩm.
- **Lưu ý bản quyền nhạc:** nếu nhạc lấy từ video TikTok/Reels, khuyên người dùng tắt âm gốc và chọn lại đúng sound trong thư viện của nền tảng khi đăng. Các điểm cắt vẫn khớp vì cùng tempo.
- Nêu giới hạn footage (ví dụ thiếu cảnh người đứng cạnh sản phẩm) và gợi ý shot cần quay thêm.

## Xử lý tình huống thường gặp
| Yêu cầu | Cách làm |
|---|---|
| Đổi nhạc | Chạy lại bước 2. Nếu `max_units` nhỏ hơn plan thì rút đoạn công việc và khoảng lắng trước, giữ hook, cao trào, CTA |
| Thêm cảnh sản phẩm | Thêm shot 0,25 vào hype montage hoặc 0,5 vào đóng cao trào; bù lại bằng cách rút đoạn công việc |
| Đổi style chữ | Sửa `brand` và nội dung `texts`, render lại |
| Clip dài hơn 30s | Nhân đôi phần thân (công việc, cao trào) chứ không kéo dài từng shot; vẫn mở và kết bằng người |
| Footage ngang 16:9 | Script tự crop giữa; kiểm tra chủ thể có bị mất không, nếu mất thì chọn in-point khác |

Công thức đầy đủ, lý do từng quy tắc và chỉ số kỳ vọng: `references/cong-thuc.md`.
