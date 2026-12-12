"""Finding codes: what the modules emit versus what the contract registers.

A rule whose code nothing emits is documentation, and a code emitted without a
rule is a contract hole. This module compares the two directions by reading the
sources, so the answer cannot drift from the code that produces it.

Nothing here reads the network, the clock or the environment.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

#: Codes are literals in the modules that emit them, so the audit reads the
#: source instead of trusting a hand-maintained list.
EMITTED_PATTERN = re.compile(r"\"(DSL-[A-Z]+(?:-[A-Z]+)?-[0-9]{3})\"")


def emitted_codes(root: Path, relative: str = "src") -> dict[str, list[str]]:
    """Map every emitted code to the modules that emit it."""
    found: dict[str, list[str]] = {}
    for path in sorted((root / relative).glob("*.py")):
        for code in EMITTED_PATTERN.findall(path.read_text(encoding="utf-8")):
            found.setdefault(code, []).append(path.name)
    return found


def registered_codes(registry: dict[str, Any]) -> list[str]:
    codes: list[str] = []
    for layer in registry.get("layers") or []:
        if not isinstance(layer, dict):
            continue
        for rule in layer.get("rules") or []:
            if isinstance(rule, dict) and isinstance(rule.get("id"), str):
                codes.append(rule["id"])
    return codes


def audit_codes(root: Path, registry: dict[str, Any]) -> dict[str, Any]:
    """Compare the codes the contract registers with the codes the code emits.

    Two directions matter. A rule whose code nothing emits is documentation. A
    code emitted by the layer module without a rule is a contract hole; the
    registry may declare such codes as known debt, and any code outside that
    declaration fails the audit.
    """
    emitted = emitted_codes(root)
    registered = registered_codes(registry)
    layer_python = root / "src" / "dsl_layers.py"
    layer_emitted = (
        sorted(code for code, modules in emitted.items() if "dsl_layers.py" in modules)
        if layer_python.is_file()
        else []
    )
    declared = sorted((registry.get("audit") or {}).get("declaredUnregistered") or [])
    unregistered = sorted(set(layer_emitted) - set(registered))
    return {
        "emitted": sorted(emitted),
        "registered": sorted(registered),
        "layerEmitted": layer_emitted,
        "unregistered": unregistered,
        "declaredUnregistered": declared,
        "unexpected": sorted(set(unregistered) - set(declared)),
        "unresolved": sorted(set(declared) - set(unregistered)),
        "unemittedRules": sorted(set(registered) - set(emitted)),
    }


# --------------------------------------------------------------------------- #
# Registry validation: shape (L2), identity (L1), references (L3), coverage (L5)
# --------------------------------------------------------------------------- #


def check_code_coverage(root: Path, fixture: Any) -> list[str]:
    """L5: every emitted code is registered as a rule, or declared as known debt."""
    subject = (fixture or {}).get("subject") if isinstance(fixture, dict) else None
    subject = subject or {}
    emitted = subject.get("emitted") or []
    registered = set(subject.get("registered") or [])
    unregistered = sorted({code for code in emitted if code not in registered})
    return ["DSL-COVERAGE-002"] if unregistered else []
