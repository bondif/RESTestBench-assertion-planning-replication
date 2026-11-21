"""Write or verify SHA-256 checksums for the public replication package."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "release-manifest.json"
EXCLUDED_DIRS = {".git", ".idea", ".pytest_cache", "__pycache__", "benchmark"}


def records() -> list[dict[str, object]]:
    result = []
    for path in sorted(ROOT.rglob("*"), key=lambda p: p.as_posix().casefold()):
        if not path.is_file() or path == MANIFEST:
            continue
        relative = path.relative_to(ROOT)
        if EXCLUDED_DIRS.intersection(relative.parts) or path.suffix == ".pyc":
            continue
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        result.append({
            "path": relative.as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": digest.hexdigest(),
        })
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="rebuild manifest after intentional changes")
    args = parser.parse_args()
    current = records()
    if args.write:
        MANIFEST.write_text(
            json.dumps({"algorithm": "SHA-256", "files": current}, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Wrote {MANIFEST.name} with {len(current)} file checksums.")
        return 0
    if not MANIFEST.is_file():
        parser.error(f"Missing {MANIFEST.name}")
    expected = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if expected.get("algorithm") != "SHA-256" or expected.get("files") != current:
        print("Release verification FAILED: files are missing, changed, or added.")
        return 1
    print(f"Release verification passed: {len(current)} files match SHA-256 manifest.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
