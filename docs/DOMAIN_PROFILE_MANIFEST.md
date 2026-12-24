# Shared domain profile manifest

`examples/manifests/domain-profile.manifest.json` is one synthetic
`wellmanifest.dsl/manifest/v1` declaration for a domain profile. Use it as the
starting point for a new adopter, and to check that validators agree.

To use it, copy the manifest as `dsl-manifest.json` and
`domain-profile.source.json` as `profile.json`. Then replace the identity, source,
artifact digests and `standardsLock` entry, and run:

```bash
python3 src/dsl_check.py validate --root /path/to/your/repository
```

## Which validators accept it

| Validator | Checks | Where it runs |
| --- | --- | --- |
| `src/dsl_check.py` | whole manifest and artifact digests | locally and in CI |
| `schemas/dsl-manifest.schema.json` | shape | locally and in CI |
| `wellmanifest/ssot`, `validate_standards_lock` | the `standardsLock` block only | locally |
| `wellmanifest/pcb`, `_check_dsl_manifest` | artifact digests and shape | locally |

`examples/manifests/downstream-validators.json` pins the revision and digest of the
two downstream validators. The test reads them from neighbouring checkouts. It is
skipped where these checkouts are missing, as in CI. A changed downstream validator
needs a new pin.

Acceptance grants no authority. The tests refuse a manifest that adds an unknown
`grants` field, declares effects without an authority schema, or gives a model
authority.

## State of published manifests on 2026-12-24

`dsl_check.py validate` at `9392dcaf` was run on the published `main` of the 22 other
Wellmanifest repositories that contain a `dsl-manifest.json`.

- **Accepted (6):** `auth-lifecycle`, `env-dsl`, `oql`, `policy-dsl`, `project-ssot`, `ssot`.
- **Only outdated digests (2):** `priority`, `uriprocess`.
- **Other findings (14):** `deployment`, `gui`, `hostguard`, `new-project`, `nohardcode`,
  `pcb`, `portal`, `registry`, `saas-lifecycle`, `sch`, `scope`, `secrets`, `semver`,
  `webpage`.

This repository's own `profiles/dsl-manifest.json` had two outdated digests. Each
repository owns its manifest, so these findings are not corrected here.
