#!/usr/bin/env python3

import argparse
import json
from pathlib import Path


LOCK_KEYS = ("compatible_printers", "compatible_printers_condition")


def iter_filament_jsons(root: Path):
    for path in root.rglob("*.json"):
        if "filament" in path.parts:
            yield path


def unlock_filaments(root: Path, check_only: bool) -> int:
    touched = 0
    for path in sorted(iter_filament_jsons(root)):
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        removed = False
        for key in LOCK_KEYS:
            if key in data:
                data.pop(key)
                removed = True
        if removed:
            touched += 1
            if not check_only:
                path.write_text(
                    json.dumps(data, indent=4, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
    return touched


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Remove printer-compatibility keys from filament presets."
    )
    parser.add_argument(
        "profiles_root",
        nargs="?",
        default=Path(__file__).resolve().parents[1] / "resources" / "profiles",
        type=Path,
        help="Path to the OrcaSlicer resources/profiles directory.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report how many filament presets still contain printer locks without rewriting files.",
    )
    args = parser.parse_args()

    touched = unlock_filaments(args.profiles_root, args.check)
    mode = "would update" if args.check else "updated"
    print(f"{mode} {touched} filament preset files under {args.profiles_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
