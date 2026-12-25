#!/usr/bin/env python3
"""Build the deterministic SkyScout release payload archive.

Writes 08_AuditReceipts/SHA256SUMS.txt for the release payload (root docs plus
drawers 01-09, excluding 10_Releases and caches) and packages the same files
into 10_Releases/skyscout_v0.1.0.zip under a skyscout_v0.1.0/ prefix.

Usage (from 02_SourceCode):
    python -X utf8 scripts/build_release.py
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_common as rc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SUMS_REL = "08_AuditReceipts/SHA256SUMS.txt"
RELEASE_DIR = ROOT / "10_Releases"
ZIP_PATH = RELEASE_DIR / rc.ZIP_NAME
MAX_BYTES = 100_000_000
FIXED_DATE = (2026, 12, 25, 0, 0, 0)


def main() -> int:
    tokens, _note = rc.load_promo_tokens()
    payload = rc.payload_files(ROOT)
    if not payload:
        print("ERROR: no payload files found")
        return 1

    problems: list[str] = []
    for p in payload:
        rel = p.relative_to(ROOT).as_posix()
        reason = rc.is_forbidden_release_path(rel)
        if reason:
            problems.append(f"{rel}: {reason}")
        if p.stat().st_size >= MAX_BYTES:
            problems.append(f"{rel}: size {p.stat().st_size} >= {MAX_BYTES}")
        if tokens and rc.contains_token(p.read_bytes(), tokens):
            problems.append(f"{rel}: contains a promo-code token")
    if problems:
        print("ERROR: payload rejected:")
        for msg in problems[:20]:
            print("  -", msg)
        return 1

    # 1) SHA256SUMS.txt covers the payload except itself.
    sums_lines = []
    for p in payload:
        rel = p.relative_to(ROOT).as_posix()
        if rel == SUMS_REL:
            continue
        sums_lines.append(f"{rc.sha256_file(p)}  {rel}")
    sums_path = ROOT / SUMS_REL
    sums_path.write_text("\n".join(sums_lines) + "\n", encoding="utf-8", newline="\n")

    # 2) Recompute payload so SHA256SUMS.txt is included in the archive.
    payload = rc.payload_files(ROOT)
    if sums_path not in payload:
        payload = sorted(payload + [sums_path], key=lambda p: p.relative_to(ROOT).as_posix())

    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = ZIP_PATH.with_suffix(".zip.tmp")
    if tmp_path.exists():
        tmp_path.unlink()
    with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in payload:
            rel = p.relative_to(ROOT).as_posix()
            arcname = f"{rc.ZIP_PREFIX}/{rel}"
            zi = zipfile.ZipInfo(arcname, date_time=FIXED_DATE)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 3
            zi.external_attr = (0o100644 & 0xFFFF) << 16
            zf.writestr(zi, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    tmp_path.replace(ZIP_PATH)

    zip_bytes = ZIP_PATH.stat().st_size
    zip_sha = rc.sha256_file(ZIP_PATH)
    with zipfile.ZipFile(ZIP_PATH) as zf:
        bad = zf.testzip()
        names = zf.namelist()
        if bad is not None:
            print(f"ERROR: testzip failed at {bad}")
            return 1
        if len(names) != len(set(names)):
            print("ERROR: duplicate entries in archive")
            return 1
        if len(names) != len(payload):
            print(f"ERROR: archive entries {len(names)} != payload files {len(payload)}")
            return 1
        for p in payload:
            rel = p.relative_to(ROOT).as_posix()
            data = zf.read(f"{rc.ZIP_PREFIX}/{rel}")
            if rc.sha256_bytes(data) != rc.sha256_file(p):
                print(f"ERROR: archive entry mismatch: {rel}")
                return 1

    print("release archive:", ZIP_PATH.relative_to(ROOT).as_posix())
    print("prefix:", rc.ZIP_PREFIX + "/")
    print("entries:", len(payload))
    print("bytes:", zip_bytes)
    print("sha256:", zip_sha)
    print("testzip:", None)
    print("sha256sums:", SUMS_REL, f"({len(sums_lines)} entries)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
