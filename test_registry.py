import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REGISTRY = Path(__file__).resolve().parent
REVISION = "a" * 40


class CollectionPolicy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skills = self.root / "skills"
        self.skills.mkdir()
        bundle = Path("bundles/skill-collection/2.0.0.json")
        data = (REGISTRY / bundle).read_bytes()
        self.local = self.root / ".spaces/types/registry.json"
        self.local.parent.mkdir(parents=True)
        self.local.write_bytes(data)
        self.pin = {
            "url": f"https://raw.githubusercontent.com/itzcull/space-type-registry/{REVISION}/{bundle}",
            "release": "2.0.0",
            "sha256": hashlib.sha256(data).hexdigest(),
            "types": ["skill-collection"],
        }
        self.config = {
            "version": 1,
            "name": "sample",
            "imports": {"registry": self.pin},
            "root": "repo",
            "types": {"repo": {"kind": "folder", "requires": {"skills": "registry-skill-collection"}}},
            "exclude": ["docs", "skills/.gitkeep"],
        }

    def run_check(self, script, *args):
        return subprocess.run(
            [sys.executable, "-I", REGISTRY / script, *args],
            cwd=self.root, capture_output=True, text=True,
        )

    def policy(self):
        (self.root / "spaces.json").write_text(json.dumps(self.config))
        return self.run_check("validate-policy.py", REVISION)

    def test_allows_repository_specific_exclusions(self):
        result = self.policy()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_a_modified_bundle_even_with_an_updated_digest(self):
        data = self.local.read_bytes() + b"\n"
        self.local.write_bytes(data)
        self.pin["sha256"] = hashlib.sha256(data).hexdigest()
        self.assertIn("Local bundle differs", self.policy().stderr)

    def test_requires_the_workflow_revision(self):
        self.pin["url"] = self.pin["url"].replace(REVISION, "main")
        self.assertIn("imports.registry", self.policy().stderr)

    def test_rejects_an_unused_bundle(self):
        self.config["types"]["repo"].pop("requires")
        self.assertIn("root must require skills", self.policy().stderr)

    def test_rejects_hidden_skills(self):
        self.config["exclude"].append("skills/hidden")
        self.assertIn("Do not exclude", self.policy().stderr)

    def test_rejects_an_independent_space_at_the_collection_root(self):
        (self.skills / "spaces.json").write_text("{}")
        self.assertIn("nested space", self.policy().stderr)

    def test_rejects_a_linked_collection(self):
        self.skills.rmdir()
        self.skills.symlink_to(self.root)
        self.assertIn("real skills directory", self.policy().stderr)

    def test_accepts_a_skill_with_additional_files(self):
        directory = self.skills / "sample"
        directory.mkdir()
        (directory / "LICENSE").touch()
        (directory / "SKILL.md").write_text("---\nname: sample\ndescription: Example\n---\nDo this.")
        result = self.run_check("validate-skills.py")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_oversized_instructions_before_parsing(self):
        directory = self.skills / "sample"
        directory.mkdir()
        (directory / "SKILL.md").write_bytes(b"x" * (256 * 1024 + 1))
        result = self.run_check("validate-skills.py")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SKILL.md size limit", result.stderr)

    def test_frontmatter_budget_counts_utf8_bytes(self):
        directory = self.skills / "sample"
        directory.mkdir()
        (directory / "SKILL.md").write_text("---\n# " + "é" * 9000 + "\n---\nDo this.")
        result = self.run_check("validate-skills.py")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Frontmatter exceeds", result.stderr)
