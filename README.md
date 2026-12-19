# Space type registry

This repository publishes versioned [Spaces type bundles](https://github.com/itzcull/spaces/blob/main/docs/declaration.md#import-types).
For a rule change, publish a new file with a new release number.
[Verify registry](.github/workflows/verify-registry.yml) rejects changes to existing bundles, including deletions and renames.

## Use skill-collection

[Spaces](https://github.com/itzcull/spaces/blob/main/docs/declaration.md#folders) checks the repository layout and skill directory names.
The [Agent Skills specification](https://agentskills.io/specification) permits any additional files or directories inside a skill.
Starting with 2.0.0, [validate-skills.py](validate-skills.py) checks each required `SKILL.md` instead of restricting those files.
It uses [skills-ref](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref) for naming and field rules.

1. Review [skill-collection 2.0.0](bundles/skill-collection/2.0.0.json) at a specific commit.
   Save its exact bytes as `.spaces/types/registry.json` in the skill repository.
2. In `spaces.json`, import `skill-collection` under the alias `registry`.
   Set `url` to the raw file at that commit. Set `release` to `2.0.0`.
   Set `sha256` to the reviewed file's SHA-256 digest.
3. In the root folder type, require `"skills": "registry-skill-collection"`.
   Keep repository-specific rules and exclusions in `spaces.json`.
4. Run the checks below. Commit the declaration and bundle together.

Spaces [checks the local bytes without fetching the URL](https://github.com/itzcull/spaces/blob/main/adrs/ADR-0004-type-registry.md#resolution-and-trust).
The [reusable GitHub Actions workflow](.github/workflows/skill-collection.yml) checks the copy, import, digest and root binding against its own checkout. Do not exclude paths under `skills/` except the optional `skills/.gitkeep` file.
Pin the workflow to the same commit as the bundle. For an upgrade, review the new rules and update both pins together.
Require the caller's `layout / check` status before merge. Protect changes to the caller, `spaces.json`, the local bundle and `CODEOWNERS` with [code owner review](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners).
A passing check confirms the format. Review skill instructions and scripts separately before use.

## Validation limits

The collection job has a 10-minute timeout. The registry limits `spaces.json` to 1 MiB and `skills/` to 1,024 direct entries.
Each `SKILL.md` can contain up to 256 KiB, including up to 16 KiB of YAML frontmatter. Together these files can contain up to 16 MiB.
These are registry limits, not Agent Skills requirements.

## Check a collection locally

Use Python 3.11 or later and a fresh virtual environment. The installer verifies the hashes of the build and runtime dependencies.
From the registry checkout at the pinned commit:

```sh
sh install-validator.sh
registry="$PWD"
cd /path/to/skill-repository
python3 -I "$registry/validate-policy.py" "$(git -C "$registry" rev-parse HEAD)"
spaces check
"$registry/.venv/bin/python" -I "$registry/validate-skills.py"
```
