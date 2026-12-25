# SkyScout Demo Video Notes

**File:** `skyscout_demo_1440p.mp4`
**Resolution:** 2560 x 1440 (2K QHD, 16:9)
**Frame rate:** 30 fps
**Duration:** 161.433 s (under the 180 s Devpost limit)
**Video:** H.264 (`libx264`, CRF 17, `yuv420p`, `stillimage` tune)
**Audio:** AAC stereo 44.1 kHz, 192 kb/s, SAPI voice "Microsoft Zira Desktop" at rate +2
**Size:** 27,566,591 bytes
**SHA-256:** `6511f89f1e8d6fe0d081b7f9480816dd5db7097890277ed8fe2a3853e97ee65a`
**YouTube status:** **PUBLIC** - https://youtu.be/rwZr7ELeLiQ
**Builder:** `02_SourceCode/scripts/build_slides.py` (frames) + `02_SourceCode/scripts/build_video.py` (voice, exact-frame clips, concat and mux)

---

## Structure (9 slides, 161.43 s)

| Slide | Topic | Voice (s) | Segment (s) | Frames @30 |
| :-: | :--- | :-: | :-: | :-: |
| 1 | SkyScout opener: scope, 4,017 rounds, 126,344 casts, 82 series | 16.20 | 17.067 | 512 |
| 2 | Problem: raw feeds are rich, coaching needs shape | 14.79 | 15.633 | 469 |
| 3 | One cockpit, five tabs | 12.69 | 13.533 |406 |
| 4 | Pipeline: active game, rounds, 7 QA gates, bundle | 15.83 | 16.667 | 500 |
| 5 | Utility Atlas: cast origin, facing, metrics, Dark Cover read | 23.82 | 24.667 | 740 |
| 6 | Operator Profiler: buy-phase ledger, marceline read, distance bins | 17.37 | 18.200 | 546 |
| 7 | Comp Ledger and Scouting Brief with C9 Lotus read | 18.76 | 19.600 | 588 |
| 8 | Evidence: counts, QA gates and data boundaries | 17.46 | 18.300 | 549 |
| 9 | Limits, next steps, closing line | 16.93 | 17.767 | 533 |
| | **Total** | **153.85** | **161.433** | **4,843** |

Each slide gets a 0.85 s silent pad after its narration. Segments are encoded with an exact frame count, concatenated with stream copy, then muxed with one padded narration track.

---

## Narration script

Full text lives in `02_SourceCode/scripts/narration.json` (English, no CJK). Summary:

1. Introduces SkyScout and the five deliverables from one offline pipeline.
2. Explains the feed vs coaching gap and the aggregate-only promise.
3. Tours the five dashboard tabs and the `file://` offline behavior.
4. Walks through active-game resolution, round registration, cast qualification and the seven QA gates.
5. Reads the Utility Atlas: 12x12 cast origin, 8-way facing, five metrics, sample gate, Dark Cover on Lotus Attack.
6. Reads Operator Profiler: marceline's 59 OP rounds, 55/35 K/D, ~25 m median kill distance, 36% at 30 m+.
7. Reads Comp Ledger and Scouting Brief, including Cloud9 GC's Lotus Attack 53-23 baseline and Markdown export.
8. Reports the evidence: all 82 series 5 Hz, 16 abandoned rounds dropped, 109 abilities mapped, no raw rows; notes QA is internal and Antigravity acceptance is pending.
9. Lists limits, JetBrains activation, independent verification, YouTube/Devpost steps and closes with "See the origin, coach the round."

---

## Verification performed by maker

| Check | Result |
| :--- | :--- |
| `ffprobe` container duration | `161.433333 s` |
| Video stream | `h264`, `2560x1440`, `30/1` fps, `161.433333 s`, 4,843 decoded frames |
| Audio stream | `aac`, 44.1 kHz, 2 channels, `161.433333 s` |
| Exact frame count assertion | Expected sum of segment frames 4,843; decoded frames 4,843 |
| Midpoint frames vs source slide frames | 9/9 extracted at segment midpoints; mean absolute RGB difference 0.91-1.13 per channel (compression only), confirming slide/time alignment |
| Audio presence | `volumedetect`: mean -23.4 dB, max -5.3 dB; inter-slide silence gaps around 1.5 s |
| File size limit | 27.6 MB, far below 100 MB |
| Source frames | 2560x1440 generated from aggregate bundle + dashboard screenshots; no raw GRID rows |

A 3x3 contact sheet of decoded mid-frames is kept only in the temp working area and was visually reviewed; the PDF slide notes contain the same slide copy.

---

## Rebuild

```powershell
cd 02_SourceCode
python -X utf8 scripts\build_slides.py
python -X utf8 scripts\build_video.py
```

`build_video.py` sets `SAPI_RATE = 2`, `PAD_SEC = 0.85`, `MAX_SECONDS = 179.0`, and raises if the final container exceeds 180 s, a stream is missing, dimensions/fps are wrong, or decoded frame count differs from the planned sum.

## Known limitations

- Voice is Windows SAPI Zira, not a studio or premium neural voice. Pronunciation of some proper nouns is approximate.
- Video is a narrated slide deck, not a screen-capture of live interaction. The actual clickable dashboard is the working project delivered in `02_SourceCode/web/` and shown in the screenshots.
- YouTube published at https://youtu.be/rwZr7ELeLiQ and recorded in `README.md`, `match_manifest.yaml`, `07_SubmissionPackage/DEVPOST_FIELDS.md` and `07_SubmissionPackage/SUBMISSION_CHECKLIST.md`.
- Independent playback and A/V sync review remains pending Antigravity.
