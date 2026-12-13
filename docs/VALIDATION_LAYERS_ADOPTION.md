# Adopting the validation-layer contract

This page is for the owner of another DSL who wants the guarantees this repository
now gives itself: a rule that declares what it proves, and a fixture that fails if
the rule stops working. The contract lives in
[`spec/VALIDATION_LAYERS.md`](../spec/VALIDATION_LAYERS.md), its registry in
[`spec/validation-layers.json`](../spec/validation-layers.json), its closed schema
in [`schemas/validation-layers.v1.json`](../schemas/validation-layers.v1.json).

Adoption is copy-free in one sense — you never fork this repository — and explicit
in another: you pin the schema revision and own your own registry.

## 1. Decide which layers you can actually prove

Do not adopt all seven because they exist. Adopt the ones your language can prove
deterministically, and say so:

| Layer | Adopt when | Typical evidence in a text DSL |
| --- | --- | --- |
| L0 text | always | bytes are UTF-8, no BOM, no control characters |
| L1 tokens | you have a closed identifier pattern | rule ids, finding codes, enum names |
| L2 fields | your IR or manifest is a closed document | exact field set, `additionalProperties: false` |
| L3 references | rules point at other rules, files or symbols | `NEXT`, `depends_on`, `$ref`, artifact paths |
| L4 structure | you can name a property of the whole graph | acyclicity, reachability, determinism |
| L5 coverage | your vocabulary is finite | every emitted code has a rule; every layer has a rule |
| L6 authority | your language can be mistaken for a permission | "the check passed" must never mean "run it" |

A layer you cannot prove is not a layer you silently skip: **declare only the ones
you can prove, and state a reason for every layer you left out**:

```json
"audit": {
  "missingLayers": {
    "L4": "this language declares no dependency graph, only flat rules",
    "L6": "the language cannot express an effect, so authority never arises"
  }
}
```

That reason is enforced (`DSL-COVERAGE-003`): a missing layer without one fails the
registry. Silence is indistinguishable from an oversight, which is why this
repository learned it the hard way — the first version of the schema demanded all
seven layers, and the first real adopter had only three provable ones.

## 2. Write one rule, not a framework

Start with the rule whose absence has already cost you a bug. A rule is six fields:

```json
{
  "id": "POLICY-REF-001",
  "severity": "error",
  "proves": "every NEXT target resolves to a declared rule",
  "remediation": "Rename the target or declare the missing rule before publishing",
  "checker": "reference",
  "fixtures": {
    "accept": {"subject": {"next": ["rule-b"]}},
    "reject": {"subject": {"next": ["rule-missing"]}}
  }
}
```

Three things make it real:

1. **`id` and `severity` stay yours.** Adopting registries keep their own uppercase
   finding-code prefix (`CODE-*`, `POLICY-*`, etc.) and may declare
   `"severity": "critical"` for security-critical rules.
2. **`remediation` must be executable by the reader.** A finding whose fix cannot be
   performed is a specification defect: it turns the gate into permanent noise, and
   that is how a required check loses its authority.
3. **`fixtures` are inline data, not paths.** One artefact, one reviewable diff, no
   drift when a fixture file is renamed three tickets later.
4. **`checker` is a pure function** `(root, fixture) -> list[code]`. No network, no
   clock, no environment, no iteration over an unsorted collection.

## 3. Keep the checker boring

The checker decides; it never explains, retries or repairs. In this repository
`src/dsl_layers.py` and `src/dsl_codes.py` are the whole implementation, and both
stay under 500 lines because a checker nobody can read is not a contract.

Two properties are worth copying verbatim:

- **closed registry**: unknown fields, unknown checkers, duplicate codes, reused
  fixtures and out-of-order layers are rejected *before* any rule runs;
- **executed fixtures**: `accept` must produce no finding, `reject` must produce
  exactly that rule's code. A rule without a fixture does not exist.

## 4. Prove the proof, or it is documentation

A contract that cannot detect its own corruption is prose. Add a mutation suite —
this repository keeps it in `src/dsl_layer_selftest.py` — and require every mutation
to be rejected:

| Mutation | Expected |
| --- | --- |
| empty a layer's rules | `DSL-COVERAGE-001` |
| reuse one fixture for accept and reject | `DSL-REF-002` |
| point a rule at a missing fixture | `DSL-REF-001` |
| rename the checker | `DSL-SCHEMA-001` |
| add an undeclared field to a rule | `DSL-FIELDS-001` |
| reorder the layer list | `DSL-COVERAGE-001` |
| duplicate a rule code | `DSL-TOKEN-002` |
| emit a code without a rule | `DSL-COVERAGE-002` |
| keep a debt entry the code no longer owes | `DSL-COVERAGE-002` |

## 5. Close the loop in both directions

A rule for every code is only half of it. Read the codes your modules actually emit
and compare:

```
emitted=36 registered=9 declaredDebt=4 unexpected=0 unresolved=0 unemittedRules=0
```

- `unexpected` non-empty → a code was emitted that no rule documents;
- `unresolved` non-empty → the declared debt is stale and the list has become
  fiction;
- `unemittedRules` non-empty → a rule exists that nothing raises: documentation.

## 6. Wire it as a gate, not a test detail

Running the contract inside a general test harness makes a failure look like a
harness error, and nothing stops the next change from deleting the indirect call.
Two steps and one existing required check are enough:

```yaml
python3 src/dsl_check.py layers --audit
```

If your CI already requires a job that runs this command, the contract is enforced
for every pull request without touching branch protection. Only add a dedicated
required check when you want it named separately in the UI.

## 7. What adoption cost us, honestly

Recorded so the next adopter does not rediscover it:

- **Path ownership first.** A governed finding is useless if no workstream owns the
  path its remediation needs; we hit exactly that with `errors/README.md` and
  `.planfile/*.planfile.yaml`. Declare ownership before you declare rules.
- **Budget the artefacts.** Inline fixtures kept this change inside a small delivery
  class; sixteen fixture files would have been rejected by the same gate that
  demanded them.
- **The first version of a rule is often wrong.** Our reachability rule traversed
  dependencies forward and called a correctly ordered chain unreachable. The
  `accept` fixture caught it in seconds — that is the entire argument for executed
  fixtures.
- **A merge commit needs no invented subject.** If your hooks gate commit messages,
  exempt an in-progress merge (`MERGE_HEAD`) instead of forcing an operator to
  rewrite a generated message.

## 8. What this contract does not give you

It does not validate your domain semantics, it does not authorize any effect (L6
exists to keep that boundary explicit), and it does not call an LLM. A model may
propose a document; the checkers decide.


