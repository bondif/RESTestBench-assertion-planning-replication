"""Create or verify SHA-256 checksums for the frozen RESTestBench artifact."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "results" / "restestbench-confirmatory"
MANIFEST = ARTIFACT / "artifact-manifest.json"


def file_record(path: Path) -> dict[str, object]:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return {
        "path": path.relative_to(ARTIFACT).as_posix(),
        "size_bytes": path.stat().st_size,
        "sha256": digest.hexdigest(),
    }


def current_records() -> list[dict[str, object]]:
    excluded_dirs = {".pytest_cache", "__pycache__", ".git"}
    paths = [
        path for path in ARTIFACT.rglob("*")
        if path.is_file()
        and path != MANIFEST
        and not excluded_dirs.intersection(path.relative_to(ARTIFACT).parts)
        and path.suffix != ".pyc"
    ]
    # Path ordering is case-sensitive on POSIX but commonly case-insensitive
    # on Windows; sort normalized relative strings for portable manifests.
    paths.sort(key=lambda path: (path.relative_to(ARTIFACT).as_posix().casefold(), path.relative_to(ARTIFACT).as_posix()))
    return [file_record(path) for path in paths]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="fail if files differ from the saved manifest")
    args = parser.parse_args()
    if not ARTIFACT.is_dir():
        parser.error(f"artifact directory not found: {ARTIFACT}")

    records = current_records()
    if args.verify:
        if not MANIFEST.is_file():
            parser.error(f"manifest not found: {MANIFEST}")
        saved = json.loads(MANIFEST.read_text(encoding="utf-8"))
        saved_records = saved.get("files", [])
        saved_by_path = {record["path"]: record for record in saved_records}
        current_by_path = {record["path"]: record for record in records}
        if saved_by_path != current_by_path or len(saved_by_path) != len(saved_records):
            print("Artifact verification FAILED: missing, changed, or added files detected.")
            return 1
        print(f"Artifact verification passed: {len(records)} files match SHA-256 manifest.")
        return 0

    payload = {
        "algorithm": "SHA-256",
        "scope": "all files in this result package except this manifest",
        "files": records,
    }
    MANIFEST.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST} with {len(records)} file checksums.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
