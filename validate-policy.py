"""Check the collection's policy against the trusted registry checkout."""

import hashlib
import json
import sys
from pathlib import Path

BUNDLE = Path("bundles/skill-collection/2.0.0.json")


def verify_bundle(revision: str) -> dict:
    published = (Path(__file__).resolve().parent / BUNDLE).read_bytes()
    expected = {
        "types": ["skill-collection"],
        "release": BUNDLE.stem,
        "sha256": hashlib.sha256(published).hexdigest(),
        "url": f"https://raw.githubusercontent.com/itzcull/space-type-registry/{revision}/{BUNDLE}",
    }
    local = Path(".spaces/types/registry.json")
    if local.resolve() != Path.cwd() / local or not local.is_file():
        sys.exit("Expected a regular .spaces/types/registry.json without symbolic links")
    if local.stat().st_size != len(published) or local.read_bytes() != published:
        sys.exit("Local bundle differs from the pinned registry release")

    return expected


def check_policy(revision: str) -> None:
    expected = verify_bundle(revision)
    declaration = Path("spaces.json")
    if declaration.is_symlink() or not declaration.is_file():
        sys.exit("Expected a regular spaces.json")
    if declaration.stat().st_size > 1024 * 1024:
        sys.exit("spaces.json exceeds 1 MiB")
    try:
        config = json.loads(declaration.read_text(encoding="utf-8"))
    except (ValueError, OSError) as error:
        sys.exit(f"Cannot read spaces.json: {error}")
    if config.get("imports", {}).get("registry") != expected:
        sys.exit("Pin imports.registry to the workflow's skill-collection release")
    root = config["types"][config["root"]]
    if root.get("requires", {}).get("skills") != "registry-skill-collection":
        sys.exit("The root must require skills as registry-skill-collection")
    for excluded in config.get("exclude", []):
        path = Path(excluded)
        if path.parts[:1] == ("skills",) and excluded != "skills/.gitkeep":
            sys.exit("Do not exclude skills or its contents")

    skills = Path("skills")
    if skills.is_symlink() or not skills.is_dir():
        sys.exit("Expected a real skills directory")
    if (skills / "spaces.json").exists():
        sys.exit("The collection cannot be a nested space")
    if (skills / ".gitkeep").is_dir():
        sys.exit("skills/.gitkeep cannot be a directory")


if __name__ == "__main__":
    try:
        check_policy(sys.argv[1])
    except (KeyError, TypeError, AttributeError):
        sys.exit("Invalid declaration. Run spaces config validate.")
