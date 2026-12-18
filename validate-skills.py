"""Check each direct child of skills/ against the Agent Skills specification."""

import re
import sys
from pathlib import Path

from ruamel.yaml import YAML, YAMLError
from skills_ref.validator import validate_metadata


def validate_skill(directory: Path) -> list[str]:
    path = directory / "SKILL.md"
    if directory.is_symlink() or path.is_symlink() or not path.is_file():
        return ["Expected a regular SKILL.md in the skill directory"]

    text = path.read_text(encoding="utf-8")
    match = re.match(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|$)", text, re.MULTILINE | re.DOTALL)
    if not match:
        return ["Expected YAML frontmatter between --- lines"]

    # Preserve YAML types so a list or number cannot pass as a metadata string.
    try:
        fields = YAML(typ="safe").load(match[1])
    except YAMLError as error:
        return [f"Invalid YAML: {error}"]
    if not isinstance(fields, dict) or not all(isinstance(k, str) for k in fields):
        return ["Expected a mapping with string keys"]

    errors = validate_metadata(fields, directory)
    if not text[match.end():].strip():
        errors.append("Expected Markdown instructions after the frontmatter")
    if isinstance(fields.get("name"), str) and fields["name"] != fields["name"].strip():
        errors.append("The name must not contain surrounding whitespace")
    for key in ("license", "allowed-tools"):
        if key in fields and not isinstance(fields[key], str):
            errors.append(f"{key} must be a string")
    if "compatibility" in fields and not str(fields["compatibility"]).strip():
        errors.append("compatibility must not be empty")
    metadata = fields.get("metadata", {})
    if not isinstance(metadata, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in metadata.items()
    ):
        errors.append("metadata must map strings to strings")
    return errors


if __name__ == "__main__":
    failed = False
    for directory in sorted(Path("skills").iterdir()):
        if directory.is_dir() or directory.is_symlink():
            for error in validate_skill(directory):
                print(f"{directory}/SKILL.md: {error}", file=sys.stderr)
                failed = True
    sys.exit(failed)
