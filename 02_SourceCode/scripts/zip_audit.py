#!/usr/bin/env python3
"""Audit the SkyScout release archive against the on-disk payload.

Usage (from 02_SourceCode):
    python -X utf8 scripts/zip_audit.py ..\\10_Releases\\skyscout_v0.1.0.zip

Checks: testzip, entry prefix, exact payload set, entry SHA-256/size equality
with disk, SHA256SUMS.txt coverage, forbidden raw-data/cache/secret paths, file
size limit and promo-code strings loaded from the external temp note.
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_common as rc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MAX_BYTES = 100_000_000
SUMS_REL = "08_AuditReceipts/SHA256SUMS.txt"


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit SkyScout release archive")
    parser.add_argument("zip_path", nargs="?", default=str(ROOT / "10_Releases" / rc.ZIP_NAME))
    args = parser.parse_args()
    zip_path = Path(args.zip_path)
    if not zip_path.is_absolute():
        zip_path = (Path.cwd() / zip_path).resolve()

    failures: list[str] = []
    lines: list[str] = []

    def check(ok: bool, name: str, detail: str = "") -> None:
        suffix = f" - {detail}" if detail else ""
        lines.append(f"[{'OK' if ok else 'FAIL'}] {name}{suffix}")
        if not ok:
            failures.append(name)

    if not zip_path.is_file():
        print(f"[FAIL] archive not found: {zip_path}")
        return 1

    prefix = zip_path.stem + "/"
    zip_bytes = zip_path.stat().st_size
    zip_sha = rc.sha256_file(zip_path)
    lines.append(f"[INFO] archive: {zip_path.name} ({zip_bytes:,} B, sha256 {zip_sha})")

    tokens, _note = rc.load_promo_tokens()
    disk_files = {p.relative_to(ROOT).as_posix(): p for p in rc.payload_files(ROOT)}

    with zipfile.ZipFile(zip_path) as zf:
        bad = zf.testzip()
        check(bad is None, "testzip=None", "CRC check clean" if bad is None else f"first bad entry: {bad}")
        infos = [zi for zi in zf.infolist() if not zi.is_dir()]
        names = [zi.filename for zi in infos]
        duplicates = sorted({n for n in names if names.count(n) > 1})
        check(len(duplicates) == 0, "unique entries", f"{len(names)} entries, 0 duplicates" if not duplicates else f"duplicates: {', '.join(duplicates[:5])}")

        bad_prefix: list[str] = []
        bad_paths: list[str] = []
        entry_map: dict[str, zipfile.ZipInfo] = {}
        for zi in infos:
            n = zi.filename
            if not n.startswith(prefix):
                bad_prefix.append(n)
                continue
            rel = n[len(prefix):]
            if rel.startswith("/") or "\\" in rel or ".." in rel.split("/") or rel == "":
                bad_paths.append(n)
                continue
            entry_map[rel] = zi
        check(not bad_prefix, f"all entries under prefix {prefix}", "0 entries outside prefix" if not bad_prefix else f"{', '.join(bad_prefix[:5])}")
        check(not bad_paths, "no unsafe entry paths", "0 path traversal or backslash entries" if not bad_paths else f"{', '.join(bad_paths[:5])}")

        missing = sorted(set(disk_files) - set(entry_map))
        extra = sorted(set(entry_map) - set(disk_files))
        check(
            not missing and not extra,
            "archive entries equal on-disk payload",
            f"{len(entry_map)} entries = {len(disk_files)} payload files (missing=0, extra=0)"
            if not missing and not extra
            else f"missing={missing[:5]}, extra={extra[:5]}",
        )

        forbidden: list[str] = []
        oversize: list[str] = []
        token_hits: list[str] = []
        hash_mismatch: list[str] = []
        size_mismatch: list[str] = []
        entry_hashes: dict[str, str] = {}
        for rel in sorted(entry_map):
            reason = rc.is_forbidden_release_path(rel)
            if reason:
                forbidden.append(f"{rel} ({reason})")
            data = zf.read(entry_map[rel])
            if len(data) >= MAX_BYTES:
                oversize.append(f"{rel} ({len(data):,} B)")
            if tokens and rc.contains_token(data, tokens):
                token_hits.append(rel)
            digest = rc.sha256_bytes(data)
            entry_hashes[rel] = digest
            disk = disk_files.get(rel)
            if disk is not None:
                if disk.stat().st_size != len(data):
                    size_mismatch.append(rel)
                elif rc.sha256_file(disk) != digest:
                    hash_mismatch.append(rel)

        check(not forbidden, "no raw-data, cache or secret-like entries", "0 forbidden paths" if not forbidden else f"{'; '.join(forbidden[:5])}")
        check(not oversize, "no entry >= 100 MB", f"largest entry below {MAX_BYTES:,} B; 0 oversized" if not oversize else f"{'; '.join(oversize[:5])}")
        if tokens:
            check(not token_hits, "promo-code strings absent from archive entries", f"{len(tokens)} external tokens checked; 0 matches" if not token_hits else f"matches: {', '.join(token_hits[:5])}")
        else:
            lines.append("[SKIP] promo-code entry scan skipped - external temp note not found")
        check(
            not size_mismatch and not hash_mismatch,
            "entry size and SHA-256 match on-disk files",
            f"{len(entry_map) - len(size_mismatch) - len(hash_mismatch)}/{len(entry_map)} entries matched"
            if not size_mismatch and not hash_mismatch
            else f"size_mismatch={size_mismatch[:5]}, hash_mismatch={hash_mismatch[:5]}",
        )

        sums_data = zf.read(f"{prefix}{SUMS_REL}").decode("utf-8") if SUMS_REL in entry_map else ""
        sums_entries: dict[str, str] = {}
        bad_lines: list[str] = []
        for line in sums_data.splitlines():
            if not line.strip():
                continue
            parts = line.split("  ", 1)
            if len(parts) != 2 or len(parts[0]) != 64:
                bad_lines.append(line[:60])
                continue
            sums_entries[parts[1]] = parts[0]
        expected_sum_names = set(disk_files) - {SUMS_REL}
        sums_set_ok = set(sums_entries) == expected_sum_names and not bad_lines
        sums_hash_ok = sums_set_ok and all(
            sums_entries[rel] == entry_hashes.get(rel) for rel in expected_sum_names
        )
        check(
            sums_hash_ok,
            "SHA256SUMS.txt matches archive entries",
            f"{len(sums_entries)} entries verified" if sums_hash_ok else f"entries={len(sums_entries)} expected={len(expected_sum_names)} bad_lines={len(bad_lines)}",
        )

    lines.append(f"[INFO] archive sha256: {zip_sha}")
    if failures:
        lines.append(f"ZIP AUDIT FAIL ({len(failures)} failing checks)")
    else:
        lines.append("ZIP AUDIT OK (maker-side archive audit; formal acceptance pending Antigravity)")
    print("\n".join(lines))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
