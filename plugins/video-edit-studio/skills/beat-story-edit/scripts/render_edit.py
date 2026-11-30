#!/usr/bin/env python3
"""Render a Beat Story edit from a plan JSON (see references/plan-schema.md).

Usage: python3 render_edit.py plan.json [--no-text] [--preview] [--keep-temp]

Pipeline: beat grid -> one graded clip per segment (cuts on the grid) -> concat
-> brand text cards (PNG, slide-in) -> music (loudnorm -14 LUFS) -> MP4 1080x1920.
Requires: ffmpeg, numpy, Pillow.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "assets", "fonts")
W, H, FPS = 1080, 1920, 30

GRADES = {
    "moody": ("eq=contrast=1.13:brightness=-0.035:saturation=0.80,"
              "colorbalance=rs=-0.06:bs=0.08:rm=-0.03:bm=0.03:rh=0.04:bh=-0.02,"
              "curves=all='0/0.03 0.25/0.17 0.75/0.79 1/0.95',vignette=PI/4.2,noise=alls=5:allf=t"),
    "light": "eq=contrast=1.05:saturation=0.9,colorbalance=rs=-0.03:bs=0.04,curves=all='0/0.02 1/0.96'",
    "warm": ("eq=contrast=1.08:saturation=0.95,colorbalance=rs=0.04:bs=-0.04:rh=0.05:bh=-0.03,"
             "curves=all='0/0.03 1/0.96',vignette=PI/5"),
    "none": "null",
}
BRAND_DEFAULT = {"primary": "#D9F22B", "ink": "#111111", "accent": "#E2251B", "light": "#FFFFFF"}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAILED: {' '.join(cmd[:6])}...\n{r.stderr[-2000:]}")
    return r


def rgba(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def resolve(base, p):
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))


# ---------------------------------------------------------------- timing
def beat_info(plan, base):
    if plan.get("bpm") and plan.get("first_beat") is not None:
        bpm, fb = plan["bpm"], plan["first_beat"]
        beat = 60 / bpm
        k = plan.get("unit_beats") or min((1, 2, 4, 8), key=lambda k: abs(k * beat - 1.6))
        return beat, fb, k
    out = subprocess.run([sys.executable, os.path.join(HERE, "beat_grid.py"),
                          resolve(base, plan["music"])], capture_output=True, text=True)
    if out.returncode:
        sys.exit(out.stderr)
    g = json.loads(out.stdout)
    return g["beat_sec"], g["first_beat"], plan.get("unit_beats") or g["unit_beats"]


def music_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(r.stdout.strip())


# ---------------------------------------------------------------- video
def seg_filters(seg, d, grade):
    w = 4 / FPS
    fx = seg.get("fx", [])
    vf = [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps={FPS}"]
    zc = "x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=%dx%d:fps=%d" % (W, H, FPS)
    if "push" in fx:
        vf.append(f"zoompan=z='1+0.0016*on':{zc}")
    if "punch" in fx:
        vf.append(f"zoompan=z='if(lt(on,9),1.22-0.022*on,1.02)':{zc}")
    vf.append(GRADES.get(grade, GRADES["moody"]))
    if "whip_out" in fx:
        e = f"gte(t,{d - w:.3f})"
        vf.append(f"avgblur=sizeX=70:sizeY=1:enable='{e}',rgbashift=rh=-18:bh=18:enable='{e}'")
    if "whip_in" in fx:
        e = f"lt(t,{w:.3f})"
        vf.append(f"avgblur=sizeX=70:sizeY=1:enable='{e}',rgbashift=rh=18:bh=-18:enable='{e}'")
    if "flash" in fx:
        vf.append("eq=brightness=0.22:enable='lt(t,0.07)'")
    if "dip_in" in fx:
        vf.append("fade=in:st=0:d=0.25")
    if "punch" in fx:
        vf.append("fade=in:st=0:d=0.12")
    if "fade_out" in fx:
        vf.append(f"fade=out:st={max(0, d - 0.6):.3f}:d=0.6")
    return ",".join(vf)


# ---------------------------------------------------------------- text cards
def text_cards(plan, tmp):
    from PIL import Image, ImageDraw, ImageFont
    brand = {**BRAND_DEFAULT, **plan.get("brand", {})}
    P, INK, ACC, LT = (rgba(brand[k]) for k in ("primary", "ink", "accent", "light"))
    heavy = plan.get("font_heavy") or os.path.join(FONTS, "InterDisplay-BlackItalic.otf")
    bold = plan.get("font_bold") or os.path.join(FONTS, "InterDisplay-ExtraBoldItalic.otf")
    shear_k = plan.get("shear", 0.18)

    def shear(im):
        w, h = im.size
        pad = int(h * shear_k)
        return im.transform((w + pad, h), Image.AFFINE, (1, shear_k, -pad, 0, 1, 0), Image.BICUBIC)

    def strip(text, font, size, fg, bg, accent=None, padx=34, pady=22):
        f = ImageFont.truetype(font, size)
        x0, y0, x1, y1 = f.getbbox(text, anchor="ls")
        asc = max(-y0, int(size * 0.98))          # room for stacked Vietnamese marks
        w, h = x1 - x0 + 2 * padx, asc + y1 + 2 * pady
        im = Image.new("RGBA", (w + (16 if accent else 0), h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, w, h], fill=bg)
        if accent:
            d.rectangle([w, 0, w + 16, h], fill=accent)
        d.text((padx - x0, pady + asc), text, font=f, fill=fg, anchor="ls")
        return shear(im)

    def stack(parts, gap=10, indent=60):
        Wd = max(p.width + i * indent for i, p in enumerate(parts))
        Hd = sum(p.height for p in parts) + gap * (len(parts) - 1)
        im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
        y = 0
        for i, p in enumerate(parts):
            im.alpha_composite(p, (i * indent, y))
            y += p.height + gap
        return im

    def logo(text, size):
        f = ImageFont.truetype(heavy, size)
        x0, y0, x1, y1 = f.getbbox(text)
        im = Image.new("RGBA", (x1 + 60, y1 + 60), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((22, 22), text, font=f, fill=ACC, stroke_width=10, stroke_fill=ACC)
        d.text((8, 8), text, font=f, fill=LT, stroke_width=6, stroke_fill=INK)
        return shear(im)

    def tape(label, angle, length=1900, h=96, size=54):
        f = ImageFont.truetype(heavy, size)
        im = Image.new("RGBA", (length, h), P)
        d = ImageDraw.Draw(im)
        unit = f"{label}    "
        uw = d.textlength(unit, font=f)
        x = -30
        while x < length:
            d.text((x, h / 2), unit, font=f, fill=INK, anchor="lm")
            x += uw
        return im.rotate(angle, expand=True, resample=Image.BICUBIC)

    out = []
    for i, t in enumerate(plan.get("texts", [])):
        kind = t.get("type", "stack")
        if kind == "stack":
            lines = t["lines"]
            n_main = t.get("main_lines", max(1, len(lines) - 1))
            size = t.get("size", 80)
            parts = [strip(l.upper(), heavy, size, INK, P, accent=ACC if j == 0 else None)
                     for j, l in enumerate(lines[:n_main])]
            parts += [strip(l.upper(), bold, t.get("sub_size", 40), LT, INK) for l in lines[n_main:]]
            im = stack(parts)
        elif kind == "logo":
            parts = [logo(t["text"], t.get("size", 230))]
            if t.get("sub"):
                parts.append(strip(t["sub"].upper(), heavy, 52, INK, P, accent=ACC))
            im = stack(parts, gap=0, indent=40)
        elif kind == "tape":
            im = tape(t["label"], t.get("angle", 28))
        else:
            sys.exit(f"unknown text type {kind}")
        if im.width > W and kind != "tape":
            print(f"warning: text {i} is {im.width}px wide (> {W}); shorten it or lower size")
        p = os.path.join(tmp, f"text{i}.png")
        im.save(p)
        out.append((t, p, im.size))
    return out


def slide_x(x, a, frm, dur=0.28):
    return f"if(lt(t,{a:.3f}+{dur}),{x}+({frm})*pow(1-(t-{a:.3f})/{dur},3),{x})"


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--no-text", action="store_true")
    ap.add_argument("--preview", action="store_true", help="also write a light *_preview.mp4")
    ap.add_argument("--keep-temp", action="store_true")
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.plan))
    plan = json.load(open(a.plan, encoding="utf-8"))
    music = resolve(base, plan["music"])
    output = resolve(base, plan.get("output", "edit.mp4"))
    if a.no_text:
        output = output.replace(".mp4", "_no_text.mp4")
    tmp = tempfile.mkdtemp(prefix="beatstory_")

    beat, first_beat, k = beat_info(plan, base)
    unit = k * beat
    m_in = plan.get("music_offset", 0.0)
    n = 0
    while first_beat + n * beat < m_in + 0.05:
        n += 1
    lead = max(0.0, first_beat + n * beat - m_in - 2 / FPS)   # cut 2 frames before the beat

    segs = plan["segments"]
    bounds, acc = [0], 0.0
    for s in segs:
        acc += s["units"]
        bounds.append(round((lead + acc * unit) * FPS))
    total = bounds[-1] / FPS
    mdur = music_duration(music) - m_in
    print(f"beat {60 / beat:.2f} BPM, unit = {k} beats = {unit:.3f}s, lead {lead:.3f}s, "
          f"edit {total:.2f}s, music available {mdur:.2f}s")
    if total > mdur + 0.05:
        sys.exit(f"Edit ({total:.2f}s) is longer than the music ({mdur:.2f}s): "
                 f"remove ~{(total - mdur) / unit:.1f} units.")

    # 1. segments
    files = []
    for i, s in enumerate(segs):
        nfr = bounds[i + 1] - bounds[i]
        d = nfr / FPS
        src = resolve(base, s["src"])
        o = os.path.join(tmp, f"s{i:02d}.mp4")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(s.get("in", 0)), "-i", src, "-an",
             "-vf", seg_filters(s, d, s.get("grade", plan.get("grade", "moody"))),
             "-frames:v", str(nfr), "-c:v", "libx264", "-preset", "fast", "-crf", "15",
             "-pix_fmt", "yuv420p", o])
        files.append(o)
        print(f"  seg {i:02d} {os.path.basename(src)} in={s.get('in', 0)} {d:.2f}s {s.get('fx', [])}")
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{x}'\n" for x in files)
    video = os.path.join(tmp, "video.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])

    T = lambda idx: bounds[idx] / FPS

    # 2. text overlays
    inputs, chain, last = [], [], "0:v"
    if not a.no_text:
        for j, (t, png, (tw, th)) in enumerate(text_cards(plan, tmp)):
            sa, sb = t["segs"]
            st = T(sa) + t.get("delay", 0.2 if t.get("type", "stack") != "tape" else 0.0)
            en = min(T(sb + 1), total) - t.get("end_early", 0.05)
            y = t.get("y", 1280)
            if t.get("type") == "tape":
                drift = t.get("drift", 60)
                x = f"{t.get('x', -420)}+(t-{st:.3f})*{drift}"
            else:
                x0 = t.get("x", 60)
                x = slide_x(x0, st, t.get("from", -1300)) if t.get("slide", True) else str(x0)
            inputs += ["-loop", "1", "-i", png]
            chain.append(f"[{last}][{j + 2}:v]overlay=x='{x}':y={y}:eval=frame:"
                         f"enable='between(t,{st:.3f},{en:.3f})'[v{j}]")
            last = f"v{j}"
    if not chain:
        chain.append("[0:v]null[v0]")
        last = "v0"
    fade = max(0.0, total - 1.2)
    chain.append(f"[1:a]atrim=0:{total:.3f},asetpts=N/SR/TB,afade=in:d=0.05,"
                 f"afade=out:st={fade:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5[a]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-ss", f"{m_in:.3f}", "-i", music] + inputs +
        ["-filter_complex", ";".join(chain), "-map", f"[{last}]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
         "-t", f"{total:.3f}", output])
    print(f"-> {output} ({total:.2f}s)")
    if a.preview:
        pv = output.replace(".mp4", "_preview.mp4")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", output, "-c:v", "libx264", "-preset", "slow",
             "-crf", "21", "-maxrate", "10M", "-bufsize", "20M", "-c:a", "copy",
             "-movflags", "+faststart", pv])
        print(f"-> {pv}")
    # segment start times, handy for checking
    print("segment starts:", [round(T(i), 2) for i in range(len(segs))])
    if not a.keep_temp:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
