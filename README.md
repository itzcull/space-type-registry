# Space type registry

This repository publishes versioned [Spaces type bundles](https://github.com/itzcull/spaces/blob/main/docs/declaration.md#import-types).
Keep published files unchanged. For a rule change, publish a new file with a new release number.

## Use skill-collection

1. Review [skill-collection 1.0.0](bundles/skill-collection/1.0.0.json) at a specific commit.
   Save its exact bytes as `.spaces/types/registry.json` in the skill repository.
2. In `spaces.json`, import `skill-collection` under the alias `registry`.
   Set `url` to the raw file at that commit. Set `release` to `1.0.0`.
   Set `sha256` to the reviewed file's SHA-256 digest.
3. In the root folder type, require `"skills": "registry-skill-collection"`.
   Keep repository-specific rules and exclusions in `spaces.json`.
4. Run `spaces config validate` and `spaces check --recursive`. Commit both files.

Spaces [checks the local bytes without fetching the URL](https://github.com/itzcull/spaces/blob/main/adrs/ADR-0004-type-registry.md#resolution-and-trust).
The [reusable GitHub Actions workflow](.github/workflows/skill-collection.yml) also checks the copy against the registry digest.
Pin the workflow to the same commit as the bundle. For an upgrade, review the new rules and update both pins together.
