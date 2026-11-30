#!/usr/bin/env python3
"""Index raw footage: metadata, internal scene cuts and a contact sheet per clip.

Usage: python3 analyze_footage.py <file_or_dir> [...] --out <dir>

Writes <out>/footage.json and <out>/sheets/NN.jpg (1 frame/s, timestamp burned in).
Read the sheets to tag each clip: person (who), product (which), context (place),
and pick in-points. Clip ids (c01, c02...) follow the order printed here.
Requires: ffmpeg/ffprobe.
"""
import argparse, json, os, subprocess

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,width,height,r_frame_rate:stream_side_data=rotation",
                        "-of", "json", path], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    has_audio = any(s.get("codec_type") == "audio" for s in d.get("streams", []))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    w, h = v.get("width", 0), v.get("height", 0)
    if abs(rot) == 90:
        w, h = h, w
    num, den = (v.get("r_frame_rate", "30/1").split("/") + ["1"])[:2]
    return {"duration": round(float(d.get("format", {}).get("duration", 0)), 3),
            "width": w, "height": h, "fps": round(float(num) / float(den or 1), 2),
            "orientation": "vertical" if h > w else "horizontal", "has_audio": has_audio}


def scene_cuts(path, thr=0.2):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-an", "-vf",
                        f"select='gt(scene,{thr})',showinfo", "-vsync", "vfr", "-f", "null", "-"],
                       capture_output=True, text=True)
    out = []
    for line in r.stderr.splitlines():
        if "pts_time:" in line:
            t = float(line.split("pts_time:")[1].split()[0])
            if not out or t - out[-1] > 0.3:
                out.append(round(t, 2))
    return out


def sheet(path, dst, label, dur):
    n = max(1, min(30, int(dur) + 1))
    rows = (n + 9) // 10
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vf",
                    f"fps=1,scale=160:-2,drawtext=text='{label} %{{pts\\:hms}}':x=4:y=4:fontsize=13:"
                    f"fontcolor=yellow:box=1:boxcolor=black@0.6,tile=10x{rows}",
                    "-frames:v", "1", dst], capture_output=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    files = []
    for p in a.inputs:
        if os.path.isdir(p):
            files += sorted(os.path.join(p, f) for f in os.listdir(p)
                            if os.path.splitext(f)[1].lower() in VIDEO_EXT)
        else:
            files.append(p)
    os.makedirs(os.path.join(a.out, "sheets"), exist_ok=True)
    index = []
    for i, f in enumerate(files, 1):
        cid = f"c{i:02d}"
        m = probe(f)
        m.update({"id": cid, "file": os.path.abspath(f), "scene_cuts": scene_cuts(f)})
        sp = os.path.join(a.out, "sheets", f"{cid}.jpg")
        sheet(f, sp, cid, m["duration"])
        m["sheet"] = os.path.abspath(sp)
        index.append(m)
        print(f"{cid} {m['duration']:>6}s {m['width']}x{m['height']} audio={m['has_audio']} "
              f"cuts={m['scene_cuts']} {os.path.basename(f)}")
    json.dump(index, open(os.path.join(a.out, "footage.json"), "w"), ensure_ascii=False, indent=1)
    print(f"\n{len(index)} clips, {sum(m['duration'] for m in index):.1f}s total -> {a.out}/footage.json")


if __name__ == "__main__":
    main()
