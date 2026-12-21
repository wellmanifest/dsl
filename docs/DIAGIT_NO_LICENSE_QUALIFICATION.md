# Diagit NO_LICENSE qualification — wellmanifest/dsl

Bounded, read-only qualification of the Diagit finding below. This document
records evidence and disposition only; it changes no license, package metadata,
source or governance policy.

## Finding under qualification

| Field | Value |
| --- | --- |
| Repository | `wellmanifest/dsl` |
| Code | `NO_LICENSE` |
| Diagnostic id | `DIAGIT-META-002` |
| Category / class | `repository-metadata` / `policy` |
| Severity | `SEVERITY_INFO` |
| Retryable | `false` |
| Fingerprint | `2568e5c6773b6e1a7a27fd2baf39b22edc74d48f481f1a9a42f785203ecb045f` |
| Message | Repository has no root license file. |

Origin: PLF-9346 / admitted GitHub issue `wellmanifest/dsl#46`, intake evidence
under `fleet-backlog-20261021`.

## AC-01 — verify on current HEAD

- Frozen base / current HEAD: `98e2be012194840a458ecaa46c2bd6e9b5f9e006`.
- Finding observed HEAD: `a16b81f38667d2920cb49e1285e36d972583e94e`.
- Semantic comparison: `a16b81f` is an ancestor of `98e2be0`
  (`git merge-base --is-ancestor` → yes), 14 commits ahead. No release tag
  describes either commit (`git describe` → no tags), so no version was
  skipped.
- Declared versions at both revisions are identical: file `VERSION`
  = `0.1.0-dev`; `profiles/dsl-manifest.json` `version` = `0.2.0-dev`. The
  repository is still pre-1.0 experimental; the finding is version-independent
  (it depends on the absence of a root license file, not on a version).
- Root metadata inventory at HEAD: no `LICENSE`, `COPYING` or `NOTICE` file
  exists.
- Packaging: the repository has no `pyproject.toml`, `setup.py`, `setup.cfg`
  or other Python distribution manifest, so it is not published to PyPI; the
  "change git dependencies only for PyPI distribution" clause does not apply.

Conclusion: the finding is reproducible at the current HEAD (still no root
license file). Version comparison introduces no new information.

## AC-01 — local / protected CI status

- Local deterministic CI is present: `.github/workflows/ci.yml`,
  `new-project-governance.yml`, `new-project-branch-hygiene.yml`, with the
  required checks declared in `.governance/required-checks.json`
  (`test`, `windows-governance`, `governance / remote lifecycle`,
  `governance / enforce`).
- `.governance/local-ci-publication.json` is absent, so no restricted
  publication profile narrows the default local-OneDev publication route.
- Protected OneDev status could not be observed in this bounded turn without
  obtaining credentials, which is outside this ticket and prohibited here.
  OneDev is therefore recorded as **unobserved (unknown)**, not as passing;
  missing observation is a gap, never successful coverage.

## AC-02 — reconcile against owner profile

- Owner profile is the adopted `wellmanifest/new-project` standard
  `0.20.162` (`.governance/manifest.json` → `standard.version`).
- That profile's `requiredFiles` list does **not** include `LICENSE`
  (`README.md`, `VERSION`, `CHANGELOG.md`, `TODO.md`, `AGENTS.md`,
  `Dockerfile`, `project/TICKETS.md`, `project/new-ticket.sh`,
  `project/readme.sh`). A root `LICENSE` is therefore not a required file for
  this repository, and the governance gate does not enforce one.
- In the upstream default manifest, `LICENSE*` appears only under
  `coordination.workstreams.governance.ownedPaths`; licensing is a governance
  workstream concern, not an integration one. This ticket runs on the
  `integration` workstream and its intent explicitly lists creating a license
  as a non-goal.
- Organization convention: `wellmanifest/new-project` states "Licensed under
  Apache-2.0", and some sibling repositories carry an Apache-2.0 `LICENSE`.
  This is a convention, not a rule bound to `wellmanifest/dsl`; adopting it
  would be a deliberate owner/governance decision, not an automatic change.
- Existing native tickets: no ticket under `project/ticket-*` references
  licensing (searched). There is no native license ticket to link to.

## AC-03 — disposition

Outcome: **CONFIRMED-NO-CHANGE, deferred to the governance workstream.**

- The finding is factually true (no root license file) but is a
  `SEVERITY_INFO` metadata observation. It is not a defect against the
  repository's adopted owner profile, which does not require a license file.
- No license, package metadata or dependency is added or changed by this
  ticket, consistent with the intent non-goals.
- No existing native ticket is linked because none exists. Any future decision
  to adopt a license (for example Apache-2.0) must be raised as its own
  authorized change through the `governance` workstream, which owns `LICENSE*`,
  and must bind its own owner approval. That is outside this ticket's scope.

## Evidence commands

```
git rev-parse HEAD
git merge-base --is-ancestor a16b81f38667d2920cb49e1285e36d972583e94e HEAD
git show a16b81f:VERSION ; git show HEAD:VERSION
ls -la LICENSE* COPYING* NOTICE* pyproject.toml setup.py setup.cfg
rg -n "requiredFiles|LICENSE" .governance/manifest.json
rg -ni "license" profiles/ .governance/ .
```
