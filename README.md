# Spaces type registry

This repository publishes versioned [Spaces type bundles](https://github.com/itzcull/spaces/blob/main/docs/declaration.md#import-types).
The root [spaces.json](spaces.json) defines the registry layout. Run `spaces check` here to check it.
For a rule change, add `bundles/<collection>/<major>.<minor>.<patch>.json`.
[Verify registry](.github/workflows/verify-registry.yml) rejects edits, deletions and renames of published bundles.

## Check a skill collection

Our repositories put each skill in `skills/<skill-name>/`.
[Bundle 2.0.0](bundles/skill-collection/2.0.0.json) checks the collection layout and directory names.
The [Agent Skills directory specification](https://agentskills.io/specification#directory-structure) requires a regular `SKILL.md` and permits additional files and directories.

[Spaces folder rules](https://github.com/itzcull/spaces/blob/main/docs/declaration.md#folders) would also constrain sibling files if the bundle required `SKILL.md`.
For example, an extensionless `LICENSE` would fail.
Instead, [the collection policy](validate-policy.py) checks the exact filename and file type.
It does not read skill contents. Review instructions and scripts separately before use.

1. Review a registry commit. Copy `bundles/skill-collection/2.0.0.json` unchanged to `.spaces/types/registry.json`.
2. In `spaces.json`, set `imports.registry.types` to `["skill-collection"]`.
   Set `release` to `2.0.0`, `sha256` to the file's SHA-256 digest and `url` to
   `https://raw.githubusercontent.com/OWNER/REPOSITORY/COMMIT_SHA/bundles/skill-collection/2.0.0.json`.
   Replace the publisher and commit with the reviewed values.
3. In the root folder type, require `"skills": "registry-skill-collection"`.
   Do not exclude paths in `skills/` except the optional `skills/.gitkeep` file.
   Neither the collection nor a skill may be a symbolic link or start a nested space.
4. Commit the bundle and declaration together. Keep the trusted publisher and full commit SHA in a protected workflow, independent of the declaration.

From the consumer root, use a separate checkout of the reviewed registry commit:

```sh
registry=/path/to/registry
python3 -I "$registry/validate-policy.py" "$(git -C "$registry" rev-parse HEAD)" OWNER/REPOSITORY
spaces check
```

In CI, check out both repositories in separate directories without persisting credentials.
Run the policy from the pinned registry checkout with the consumer as the working directory.
Then run the [Spaces action](https://github.com/itzcull/spaces/tree/8ff936995ad603372f5719dcd2eb6b730ec608df#check-in-github-actions) at a full commit SHA with `path` set to the consumer directory.
Require `layout / check` and [code owner review](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) for policy changes.
The [legacy workflow](.github/workflows/skill-collection.yml) still checks content for existing callers. Do not use it for new integrations.

## Registry limits

Use a 10-minute job timeout. The policy allows up to 1 MiB for `spaces.json`, 1,024 direct entries in `skills/`, 256 KiB per `SKILL.md` and 16 MiB for all such files combined.
These are registry limits, not Agent Skills requirements.
