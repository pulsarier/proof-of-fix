import argparse
import json
from pathlib import Path

from replay import baseline


def main():
    parser = argparse.ArgumentParser(description="Validate the original revision before looking at the fix.")
    parser.add_argument("folder", type=Path, help="Directory containing case.json and base/probe.py")
    args = parser.parse_args()
    try:
        folder = args.folder.resolve(strict=True)
        if not (folder / "base" / "probe.py").is_file():
            raise ValueError("Expected base/probe.py")
        _, runs, check = baseline(folder)
    except (OSError, KeyError, ValueError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(dict(preflight=check, base=runs), indent=2))
    return int(check["status"] != "ready")


if __name__ == "__main__":
    raise SystemExit(main())
