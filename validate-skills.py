"""Check each direct child of skills/ against the Agent Skills specification."""

import os
import re
import sys
from pathlib import Path

from ruamel.yaml import YAML, YAMLError
from skills_ref.validator import validate_metadata


MAX_ENTRIES = 1024
MAX_FILE_BYTES = 256 * 1024
MAX_COLLECTION_BYTES = 16 * 1024 * 1024
MAX_FRONTMATTER_BYTES = 16 * 1024


def skill_files():
    root = Path("skills")
    if root.is_symlink() or not root.is_dir():
        sys.exit("Expected a real skills directory")
    total = 0
    with os.scandir(root) as entries:
        for count, entry in enumerate(entries, start=1):
            if count > MAX_ENTRIES:
                sys.exit("Too many entries in skills/")
            if entry.name == ".gitkeep" and entry.is_file(follow_symlinks=False):
                continue
            path = Path(entry.path) / "SKILL.md"
            if not entry.is_dir(follow_symlinks=False) or path.is_symlink() or not path.is_file():
                sys.exit(f"Expected a regular file at {str(path)!r}")
            size = path.stat().st_size
            if size > MAX_FILE_BYTES:
                sys.exit(f"{str(path)!r} exceeds the SKILL.md size limit")
            total += size
            if total > MAX_COLLECTION_BYTES:
                sys.exit("Combined SKILL.md size exceeds the collection limit")
            yield path


def validate_skill(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|$)", text, re.MULTILINE | re.DOTALL)
    if not match:
        return ["Expected YAML frontmatter between --- lines"]

    if len(match[1].encode("utf-8")) > MAX_FRONTMATTER_BYTES:
        return ["Frontmatter exceeds the size limit"]

    # Preserve YAML types so a list or number cannot pass as a metadata string.
    try:
        fields = YAML(typ="safe").load(match[1])
    except (YAMLError, RecursionError) as error:
        return [f"Invalid YAML: {error}"]
    if not isinstance(fields, dict) or not all(isinstance(k, str) for k in fields):
        return ["Expected a mapping with string keys"]

    errors = validate_metadata(fields, path.parent)
    if not text[match.end():].strip():
        errors.append("Expected Markdown instructions after the frontmatter")
    if isinstance(fields.get("name"), str) and fields["name"] != fields["name"].strip():
        errors.append("The name must not contain surrounding whitespace")
    for key in ("license", "allowed-tools"):
        if key in fields and not isinstance(fields[key], str):
            errors.append(f"{key} must be a string")
    if isinstance(fields.get("compatibility"), str) and not fields["compatibility"].strip():
        errors.append("compatibility must not be empty")
    metadata = fields.get("metadata", {})
    if not isinstance(metadata, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in metadata.items()
    ):
        errors.append("metadata must map strings to strings")
    return errors


if __name__ == "__main__":
    failed = False
    for path in sorted(skill_files()):
        for error in validate_skill(path):
            print(f"{str(path)!r}: {error[:500]!r}", file=sys.stderr)
            failed = True
    sys.exit(failed)
