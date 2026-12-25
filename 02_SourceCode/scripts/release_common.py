"""Shared helpers for SkyScout release, static audit and zip audit scripts.

These helpers never print or copy secret values. Promo-code tokens are loaded
from the external temp note outside the repository and only compared in memory.
"""
from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

VERSION = "0.1.0"
ZIP_NAME = f"skyscout_v{VERSION}.zip"
ZIP_PREFIX = f"skyscout_v{VERSION}"

DRAWERS = [
    "01_Specs",
    "02_SourceCode",
    "03_CoverImage_16x9",
    "04_Slides_PDF",
    "05_DemoVideo_1440P",
    "06_LiveApp",
    "07_SubmissionPackage",
    "08_AuditReceipts",
    "09_ChaosReports",
    "10_Releases",
]
PAYLOAD_TOP_FILES = ["README.md", "match_manifest.yaml", "LICENSE", ".gitignore"]
PAYLOAD_DIRS = [d for d in DRAWERS if d != "10_Releases"]

EXCLUDED_DIR_NAMES = {
    "__pycache__",
    ".git",
    ".pytest_cache",
    ".mypy_cache",
    ".venv",
    "venv",
    "node_modules",
}
EXCLUDED_FILE_NAMES = {".DS_Store", "Thumbs.db"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".tmp", ".part"}

RAW_EXTENSIONS = {
    ".zst",
    ".zstd",
    ".jsonl",
    ".parquet",
    ".feather",
    ".sqlite",
    ".sqlite3",
    ".duckdb",
    ".db",
}
ARCHIVE_EXTENSIONS = {".zip", ".7z", ".tar", ".gz", ".bz2", ".xz"}

CJK_RE = re.compile(
    "[\u2e80-\u9fff\uac00-\ud7af\u3040-\u30ff\uf900-\ufaff\uff00-\uffef\u3000-\u303f]"
)
TOKEN_RE = re.compile(r"\b[A-Z0-9]{5}(?:-[A-Z0-9]{5}){4}\b")

PROMO_NOTE_NAME = "cloud9_jetbrains_codes_DO_NOT_COMMIT.txt"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _skipped_dir(path: Path) -> bool:
    return any(part in EXCLUDED_DIR_NAMES for part in path.parts)


def walk_files(base: Path):
    """Yield all non-cache files under base in sorted relative-path order."""
    if not base.exists():
        return
    if base.is_file():
        yield base
        return
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIR_NAMES)
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if name in EXCLUDED_FILE_NAMES or p.suffix.lower() in EXCLUDED_SUFFIXES:
                continue
            yield p


def payload_files(root: Path) -> list[Path]:
    """Files that belong in the release payload (drawers 01-09 + root docs)."""
    files: list[Path] = []
    for name in PAYLOAD_TOP_FILES:
        p = root / name
        if p.is_file():
            files.append(p)
    for d in PAYLOAD_DIRS:
        files.extend(walk_files(root / d))
    return sorted(files, key=lambda p: p.relative_to(root).as_posix())


def all_repo_files(root: Path) -> list[Path]:
    return sorted(walk_files(root), key=lambda p: p.relative_to(root).as_posix())


def promo_note_candidates() -> list[Path]:
    out: list[Path] = []
    temp = os.environ.get("TEMP") or os.environ.get("TMP")
    if temp:
        out.append(Path(temp) / "opencode" / PROMO_NOTE_NAME)
    out.append(Path(r"C:\Users\user\AppData\Local\Temp\opencode") / PROMO_NOTE_NAME)
    seen: list[Path] = []
    for p in out:
        if p not in seen:
            seen.append(p)
    return seen


def find_promo_note() -> Path | None:
    for p in promo_note_candidates():
        if p.is_file():
            return p
    return None


def load_promo_tokens() -> tuple[list[bytes], Path | None]:
    """Load promo-code tokens from the external temp note (never from the repo)."""
    p = find_promo_note()
    if p is None:
        return [], None
    text = p.read_text(encoding="utf-8", errors="replace")
    tokens = sorted(set(TOKEN_RE.findall(text)))
    return [t.encode("ascii") for t in tokens], p


def contains_token(data: bytes, tokens: list[bytes]) -> bool:
    return any(tok in data for tok in tokens)


def is_forbidden_release_path(rel: str) -> str | None:
    """Return a reason if a relative path must not be released, else None."""
    low = rel.lower()
    name = low.rsplit("/", 1)[-1]
    if name in {".env", ".ds_store", "thumbs.db"} or name.startswith(".env."):
        return "secret-like file name"
    if "cloud9_jetbrains_codes" in low or "secret" in name or "credential" in name:
        return "secret-like file name"
    if name.endswith((".key", ".pem")):
        return "secret-like file name"
    if "__pycache__" in rel.replace("\\", "/").split("/"):
        return "cache directory"
    suffix = Path(rel).suffix.lower()
    if suffix in RAW_EXTENSIONS:
        return f"raw-data extension {suffix}"
    if suffix in EXCLUDED_SUFFIXES:
        return f"cache suffix {suffix}"
    if suffix in ARCHIVE_EXTENSIONS:
        return f"archive extension {suffix}"
    return None
