#!/usr/bin/env python3
"""Detect tempo, beat phase and energy curve of a music track (or any video with audio).

Usage: python3 beat_grid.py <music_file> [--out beat.json] [--target-unit 1.6]

Output JSON:
  bpm, beat_sec, first_beat   beat grid: first_beat + n * beat_sec
  unit_beats, unit_sec        "cut unit" = whole beats closest to --target-unit seconds
  duration                    track length (s)
  energy                      RMS dB per 0.5 s
  peak_window                 [start, end] of the loudest ~3 s, place the hype montage there
Requires: ffmpeg, numpy.
"""
import argparse, json, os, subprocess, sys, tempfile, wave
import numpy as np


def load_mono(path, sr=22050):
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vn", "-ac", "1",
                        "-ar", str(sr), tmp], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed: {r.stderr[-500:]}")
    with wave.open(tmp) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
    os.unlink(tmp)
    return x, sr


def onset_env(x, sr, hop=256):
    n = len(x) // hop
    e = np.square(x[: n * hop].reshape(n, hop)).sum(1)
    o = np.r_[0, np.maximum(np.diff(np.log(e + 1)), 0)]
    return o, sr / hop


def grid_score(o, fr, bpm, dur):
    p = 60 / bpm
    best = (-1, 0)
    g = np.arange(0, dur - 0.3, p)
    for ph in np.arange(0, p, 0.005):
        idx = ((g + ph) * fr).astype(int)
        idx = idx[idx < len(o)]
        s = o[idx].mean()
        if s > best[0]:
            best = (s, ph)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("music")
    ap.add_argument("--out")
    ap.add_argument("--target-unit", type=float, default=1.6)
    a = ap.parse_args()

    x, sr = load_mono(a.music)
    dur = len(x) / sr
    o, fr = onset_env(x, sr)

    # coarse tempo: autocorrelation peak in 60-180 BPM
    ac = np.correlate(o, o, "full")[len(o) - 1:]
    lo, hi = int(fr * 60 / 180), int(fr * 60 / 60)
    lag = lo + int(np.argmax(ac[lo:hi]))
    coarse = 60 * fr / lag

    # refine around coarse tempo and its double / half
    best = None
    for c in {coarse, coarse * 2, coarse / 2}:
        if not 55 <= c <= 200:
            continue
        for bpm in np.arange(c - 2, c + 2, 0.02):
            s, ph = grid_score(o, fr, bpm, dur)
            # slight preference for the autocorrelation octave
            s *= 1.0 if abs(c - coarse) < 1e-6 else 0.97
            if best is None or s > best[0]:
                best = (s, bpm, ph)
    _, bpm, ph = best
    beat = 60 / bpm
    k = min((1, 2, 4, 8), key=lambda k: abs(k * beat - a.target_unit))

    win = int(sr * 0.5)
    energy = [round(float(20 * np.log10(np.sqrt(np.mean(x[i:i + win] ** 2)) / 32768 + 1e-9)), 1)
              for i in range(0, len(x) - win + 1, win)]
    span = 6  # 3 s
    sums = [sum(energy[i:i + span]) for i in range(max(1, len(energy) - span + 1))]
    i0 = int(np.argmax(sums))

    res = {
        "file": os.path.abspath(a.music), "duration": round(dur, 3),
        "bpm": round(float(bpm), 2), "beat_sec": round(beat, 4), "first_beat": round(float(ph), 3),
        "unit_beats": k, "unit_sec": round(k * beat, 4),
        "max_units": round((dur - ph) / (k * beat), 2),
        "energy_db_per_0.5s": energy,
        "peak_window": [i0 * 0.5, i0 * 0.5 + span * 0.5],
    }
    js = json.dumps(res, ensure_ascii=False, indent=1)
    js = js.replace(json.dumps(energy, indent=1).replace("\n", "\n "), json.dumps(energy))
    if a.out:
        open(a.out, "w").write(js)
    print(js)


if __name__ == "__main__":
    main()
