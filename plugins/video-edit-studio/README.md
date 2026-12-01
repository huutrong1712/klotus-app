# Video Edit Studio

Plugin Claude Code để dựng video ngắn dọc 9:16 cho TikTok, Reels và Shorts.

## Thành phần
| Thành phần | Vai trò |
|---|---|
| Skill `beat-story-edit` | Công thức Beat Story (vlog Day-in-the-life) và quy trình 6 bước; chứa engine dùng chung |
| Skill `showroom-cool-reveal` | Giới thiệu sản phẩm nhịp chậm, màu lạnh sạch, typewriter + wipe, qua đen |
| Skill `red-punch-showcase` | Giới thiệu sản phẩm nhịp nhanh, tông tối màu rực, light leak, blur-in title |
| `scripts/analyze_footage.py` | Đọc metadata, điểm cắt có sẵn, contact sheet từng clip |
| `scripts/beat_grid.py` | Dò BPM, phách đầu, đơn vị cắt, đoạn nhạc mạnh nhất |
| `scripts/render_edit.py` | Render từ plan JSON: cắt theo beat, chỉnh màu, hiệu ứng, chữ thương hiệu, nhạc chuẩn -14 LUFS |
| `examples/pg1-*.json` | Plan mẫu cho cả 3 công thức trên footage Yamaha PG-1 |

## Cài đặt
```
/plugin marketplace add huutrong1712/klotus-app
/plugin install video-edit-studio@klotus-plugins
```
Yêu cầu: `ffmpeg`, `python3`, `pip install numpy pillow`.

## Dùng
Gửi footage và nhạc cho Claude, sau đó yêu cầu: "Dựng clip beat story từ các clip này", hoặc gọi trực tiếp `/video-edit-studio:beat-story-edit`.

Chạy tay:
```bash
S=plugins/video-edit-studio/skills/beat-story-edit/scripts
python3 $S/analyze_footage.py footage/ --out work/analysis
python3 $S/beat_grid.py footage/music.mp4 --out work/beat.json
python3 $S/render_edit.py work/plan.json --preview
```

Font Inter Display © The Inter Project Authors, giấy phép SIL OFL 1.1 (xem `assets/fonts/LICENSE-Inter.txt`).
