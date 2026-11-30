# Plan JSON (render_edit.py)

Đường dẫn tương đối được tính từ thư mục chứa file plan.

```jsonc
{
  "music": "footage/music.mp4",   // mp3/m4a/wav hoặc video có tiếng
  "music_offset": 0,              // giây bắt đầu lấy nhạc trong bài
  "bpm": null,                    // tùy chọn; bỏ trống để tự dò
  "first_beat": null,             // tùy chọn; đi cùng bpm
  "unit_beats": null,             // tùy chọn; số beat mỗi đơn vị cắt (mặc định ≈1,6s)
  "output": "out/edit.mp4",
  "grade": "moody",               // moody | light | warm | none (mặc định cho mọi segment)
  "brand": {"primary": "#D9F22B", "ink": "#111111", "accent": "#E2251B", "light": "#FFFFFF"},
  "font_heavy": null,             // tùy chọn: đường dẫn font tiêu đề (mặc định Inter Display Black Italic)
  "font_bold": null,              // tùy chọn: font dòng phụ
  "shear": 0.18,                  // độ nghiêng khối chữ (0 = thẳng)
  "segments": [ ... ],
  "texts": [ ... ]
}
```

## segments[]
| Trường | Ý nghĩa |
|---|---|
| `src` | File nguồn |
| `in` | Giây bắt đầu trong file nguồn |
| `units` | Độ dài tính bằng đơn vị cắt: 0,25 / 0,5 / 1 / 1,5 / 2 / 3 |
| `fx` | Danh sách: `punch` (phóng to nhanh khi mở), `push` (zoom chậm), `whip_out` / `whip_in` (whip blur + tách màu RGB, đặt theo cặp ở hai shot liền nhau), `flash` (chớp sáng 2 khung đầu), `dip_in` (hiện dần từ đen), `fade_out` (tối dần cuối clip) |
| `grade` | Ghi đè grade cho riêng segment. Dùng `light` cho footage đã chỉnh màu hoặc đã có vignette |
| `role` | Ghi chú tùy ý (hook, context, work, product, hype, breath, cta); không ảnh hưởng render |

Lưu ý: clip nguồn phải còn đủ thời lượng từ `in` (độ dài ≈ `units` × `unit_sec`). Nếu thiếu, ffmpeg sẽ ra segment ngắn hơn và lệch nhịp.

## texts[]
Chung: `segs: [a, b]` hiện từ đầu segment a đến hết segment b (chỉ số từ 0); `y` là tọa độ dọc (khung 1080x1920); `delay` là giây trễ so với đầu segment a (mặc định 0,2, tape mặc định 0); `end_early` là số giây tắt sớm.

| type | Trường riêng | Mô tả |
|---|---|---|
| `stack` | `lines`, `main_lines` (mặc định = số dòng − 1), `size`, `sub_size`, `x`, `from`, `slide` | Các dòng chính trên dải màu `primary` (dòng đầu có vạch `accent`), các dòng phụ chữ `light` trên nền `ink`. Tự chuyển thành chữ in hoa. Trượt vào từ trái (`from: -1300`) |
| `logo` | `text`, `sub`, `size` | Tên sản phẩm cỡ lớn, chữ trắng viền đen, bóng `accent`; `sub` là dải nhỏ bên dưới |
| `tape` | `label`, `angle`, `x`, `drift` | Băng dán chạy chéo màn hình, chữ lặp lại; `drift` là tốc độ trôi (px/s, âm = sang trái) |

Kiểm tra độ rộng: script cảnh báo nếu khối chữ rộng hơn 1080px. Khi đó rút gọn chữ hoặc giảm `size`.
