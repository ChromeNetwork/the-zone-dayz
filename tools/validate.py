"""Check that every JSON and XML file under a folder parses."""
import json
import pathlib
import sys
import xml.etree.ElementTree as ET


def validate_tree(root: pathlib.Path) -> list[str]:
    root = pathlib.Path(root)
    errors = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        suffix = path.suffix.lower()
        try:
            if suffix == ".json":
                with open(path, encoding="utf-8-sig") as f:
                    json.load(f)
            elif suffix == ".xml":
                ET.parse(path)
        except (ValueError, ET.ParseError) as e:
            errors.append(f"{rel}: {e}")
    return errors


if __name__ == "__main__":
    errs = validate_tree(pathlib.Path(sys.argv[1]))
    for e in errs:
        print(e)
    print("OK" if not errs else f"{len(errs)} error(s)")
    sys.exit(1 if errs else 0)
