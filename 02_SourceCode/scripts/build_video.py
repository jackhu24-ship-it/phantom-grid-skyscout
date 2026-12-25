# -*- coding: utf-8 -*-
"""Assemble the 2560x1440 SkyScout demo video from slide frames + SAPI narration.

Prerequisite: build_slides.py has produced 9 frames in SKYSCOUT_MEDIA_TMP/frames.
Output: 05_DemoVideo_1440P/skyscout_demo_1440p.mp4 (H.264/AAC, 30 fps, <=180 s).

Each slide is encoded as its own exact-frame-count clip, then the clips are
concatenated with stream copy and muxed with one padded narration track.  This
avoids the per-file timestamp creep of image-concat demuxing and guarantees the
duration equals sum(round((voice_sec + PAD_SEC) * FPS)) / FPS.
"""
from __future__ import annotations

import json
import os
import subprocess
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTDIR = ROOT / "05_DemoVideo_1440P"
SCRIPT_DIR = Path(__file__).resolve().parent
NARRATION = SCRIPT_DIR / "narration.json"
TMP = Path(os.environ.get("SKYSCOUT_MEDIA_TMP", str(Path(os.environ.get("TEMP", ".")) / "opencode" / "skyscout_media")))
FRAMES = TMP / "frames"
VOICE = TMP / "voice"
CLIPS = TMP / "clips"
FPS = 30
PAD_SEC = 0.85
SAPI_RATE = 2
MAX_SECONDS = 179.0
OUT = OUTDIR / "skyscout_demo_1440p.mp4"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode != 0:
        print("CMD FAILED:", " ".join(str(c) for c in cmd))
        print(r.stdout[-3000:])
        print(r.stderr[-3000:])
        raise SystemExit(r.returncode)
    return r


def synth_wavs(texts):
    VOICE.mkdir(parents=True, exist_ok=True)
    lines = [
        "Add-Type -AssemblyName System.Speech",
        "$ErrorActionPreference = 'Stop'",
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer",
        "$s.SelectVoice('Microsoft Zira Desktop')",
        "$s.Rate = %d" % SAPI_RATE,
    ]
    for i, text in enumerate(texts, 1):
        safe = text.replace("'", "''")
        p = (VOICE / ("voice_%02d.wav" % i)).as_posix()
        lines += [
            "$s.SetOutputToWaveFile('%s')" % p,
            "$s.Speak('%s')" % safe,
            "$s.SetOutputToNull()",
        ]
    lines.append("$s.Dispose()")
    ps1 = TMP / "make_voices.ps1"
    ps1.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)])
    for i in range(1, len(texts) + 1):
        p = VOICE / ("voice_%02d.wav" % i)
        if not p.exists() or p.stat().st_size < 1000:
            raise SystemExit("missing voice %s" % p)


def assemble():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    texts = json.loads(NARRATION.read_text(encoding="utf-8"))
    n = len(texts)
    for i in range(1, n + 1):
        f = FRAMES / ("slide_%02d.png" % i)
        if not f.exists():
            raise SystemExit("missing frame: %s (run build_slides.py first)" % f)
    synth_wavs(texts)

    wavs = []
    params0 = None
    for i in range(1, n + 1):
        p = VOICE / ("voice_%02d.wav" % i)
        with wave.open(str(p), "rb") as w:
            prm = w.getparams()
            data = w.readframes(w.getnframes())
        if params0 is None:
            params0 = prm
        assert (prm.nchannels, prm.sampwidth, prm.framerate) == (params0.nchannels, params0.sampwidth, params0.framerate), prm
        wavs.append((prm, data))

    nch, sw, sr = params0.nchannels, params0.sampwidth, params0.framerate
    frame_bytes = nch * sw
    full_audio = bytearray()
    durations, nframes_list = [], []
    for i, (prm, data) in enumerate(wavs):
        audio_sec = prm.nframes / prm.framerate
        total_sec = audio_sec + PAD_SEC
        nframes_video = max(1, round(total_sec * FPS))
        dur = nframes_video / FPS
        durations.append(dur)
        nframes_list.append(nframes_video)
        target_samples = round(dur * sr)
        pad_samples = max(0, target_samples - prm.nframes)
        full_audio += data
        full_audio += b"\x00" * (pad_samples * frame_bytes)
        print("slide %d: voice=%.2fs total=%.2fs (%d frames)" % (i + 1, audio_sec, dur, nframes_video), flush=True)

    total = sum(durations)
    print("planned total %.3fs (max %.1fs)" % (total, MAX_SECONDS), flush=True)
    if total > MAX_SECONDS:
        raise SystemExit("video would exceed limit: %.2f s > %.1f s" % (total, MAX_SECONDS))

    narr_wav = TMP / "narration.wav"
    with wave.open(str(narr_wav), "wb") as w:
        w.setnchannels(nch)
        w.setsampwidth(sw)
        w.setframerate(sr)
        w.writeframes(bytes(full_audio))

    clip_paths = []
    for i, nf in enumerate(nframes_list, 1):
        frame = FRAMES / ("slide_%02d.png" % i)
        clip = CLIPS / ("clip_%02d.mp4" % i)
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-framerate", str(FPS), "-i", str(frame),
            "-vf", "scale=2560:1440:flags=lanczos,format=yuv420p",
            "-frames:v", str(nf), "-r", str(FPS),
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-tune", "stillimage", "-g", "60", "-pix_fmt", "yuv420p",
            str(clip),
        ]
        run(cmd)
        clip_paths.append(clip)
        print("encoded clip %d (%d frames, %d bytes)" % (i, nf, clip.stat().st_size), flush=True)

    concat = TMP / "clips.txt"
    with concat.open("w", encoding="utf-8") as f:
        for p in clip_paths:
            f.write("file '%s'\n" % p.as_posix())
    video_only = TMP / "video_only.mp4"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat), "-c", "copy", str(video_only)])

    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-i", str(video_only), "-i", str(narr_wav),
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
         "-shortest", "-movflags", "+faststart", str(OUT)])

    p = run(["ffprobe", "-v", "error", "-count_frames", "-print_format", "json",
             "-show_format", "-show_streams", str(OUT)])
    info = json.loads(p.stdout)
    fmt = info["format"]
    print("ffprobe duration:", fmt.get("duration"), "size:", fmt.get("size"), "bit_rate:", fmt.get("bit_rate"))
    v = a = None
    for st in info["streams"]:
        print("stream:", st["codec_type"], st["codec_name"], st.get("width"), st.get("height"),
              st.get("r_frame_rate"), st.get("sample_rate"), st.get("channels"),
              "dur=" + str(st.get("duration")), "frames=" + str(st.get("nb_read_frames")))
        if st["codec_type"] == "video":
            v = st
        else:
            a = st
    assert v and a, "missing stream"
    assert (v["width"], v["height"]) == (2560, 1440), (v["width"], v["height"])
    assert v["r_frame_rate"] == "30/1", v["r_frame_rate"]
    assert v["codec_name"] == "h264" and a["codec_name"] == "aac", (v["codec_name"], a["codec_name"])
    got_frames = int(v["nb_read_frames"])
    if got_frames != sum(nframes_list):
        raise SystemExit("frame mismatch: got %d expected %d" % (got_frames, sum(nframes_list)))
    dur = float(fmt["duration"])
    if dur > 180.0:
        raise SystemExit("final duration exceeds 180 s: %.3f" % dur)
    assert OUT.stat().st_size < 100 * 1024 * 1024, "video over 100 MB"
    print("duration table:", [round(d, 3) for d in durations])
    print("OK frames=%d duration=%.3fs size=%d" % (got_frames, dur, OUT.stat().st_size))


if __name__ == "__main__":
    assemble()
