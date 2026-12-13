# Validation layers

Status: normative for this repository. Registry: [`validation-layers.json`](validation-layers.json).
Closed schema: [`../schemas/validation-layers.v1.json`](../schemas/validation-layers.v1.json).

A grammar tells an author what may be written. A schema tells a parser what shape
is allowed. Neither tells an operator whether the document **makes sense**. This
contract names the layers that close that gap, and makes each rule executable.

## The seven layers

| Layer | Proves | Typical failure it removes |
| --- | --- | --- |
| **L0** text | the bytes are decodable, BOM-free, control-free text | two parsers disagreeing about the first character |
| **L1** tokens | every identifier matches the one closed pattern | a code that drifts into prose and stops being sortable |
| **L2** fields | the document declares exactly its closed field set | an unknown key carrying an unvalidated meaning |
| **L3** references | every reference resolves inside the repository | a document pointing at a path nobody has |
| **L4** structure | the declared graph is acyclic and every node is reachable | a cycle no plan can order, an orphan nobody runs |
| **L5** coverage | every declared layer carries at least one rule | a layer that exists only in prose |
| **L6** authority | validation never claims authority over an effect | "the check passed, so run it" |

Layers are ordered, declared at most once each, and a language declares only the
layers it can **prove**. A layer it does not declare must carry a stated reason in
`audit.missingLayers`, because silence about a layer is indistinguishable from a
decision that the layer does not matter.

## A rule is a promise with a proof

Every rule declares six fields and nothing else:

```json
{
  "id": "DSL-GRAPH-001",
  "severity": "error",
  "proves": "the dependency graph contains no cycle",
  "remediation": "Break the cycle or introduce an explicit ordering step",
  "checker": "acyclic",
  "fixtures": {
    "accept": {"subject": {"start": "a", "nodes": [{"id": "a", "depends_on": []}]}},
    "reject": {"subject": {"start": "a", "nodes": [{"id": "a", "depends_on": ["b"]},
                                                   {"id": "b", "depends_on": ["a"]}]}}
  }
}
```

* `id` — one stable finding code; the layer is an attribute, never part of the
  name, so a code cannot quietly migrate between layers. The shared schema
  accepts any uppercase `<PREFIX>-<AREA>(-<SUB>)?-<NNN>` identifier (each DSL
  enforces its own prefix).
* `severity` — `critical`, `error`, or `warning`.
* `proves` — one falsifiable sentence. If it cannot be falsified, it is not a rule.
* `remediation` — what an operator must actually do. A finding whose remediation
  cannot be executed is a specification defect: it turns the gate into permanent
  noise, which is exactly how a required check loses its authority.
* `checker` — the function that decides. It must be deterministic: no network, no
  clock, no environment, no iteration over an unsorted collection.
* `fixtures` — inline `accept`/`reject` documents; `accept` must produce **no** finding, `reject` must produce **this**
  rule's code and no other. A rule without a fixture does not exist, and a fixture
  that stops failing is a detected regression, not a silent gap.

## What the checker proves

The registry is validated as a governed document before any rule runs:

1. closed field sets at every level (L2);
2. identity pattern and uniqueness of codes (L1);
3. fixtures that are inline objects and differ from each other, so a rule cannot
   pass by reusing one document for both cases (L3);
4. declared layers are unique, in canonical order, and each carries at least one
   rule (L5);
5. every undeclared layer has a stated reason in `audit.missingLayers`
   (`DSL-COVERAGE-003`).

Then each rule is **executed** against both fixtures. The result is a report, not a
log: `DSL-FIXTURE-001` names the rule, the fixture and the codes that fired.

## Proving the proof

`src/dsl_selftest.py` mutates the registry and requires each mutation to be
rejected: an emptied layer, a reused fixture, a dangling fixture, an unknown
checker, an undeclared field, an out-of-order layer list. A contract that cannot
detect its own corruption is documentation, not a gate.

## What this contract deliberately does not do

* It does not validate domain semantics of a specific language; each DSL owns its
  own grammar and semantics and points at this registry for the shared layers.
* It does not authorize anything. L6 exists to keep that boundary explicit: a
  validated document is data, and an effect still needs an independent process.
* It does not run LLMs. A model may propose a document; the checkers decide.
