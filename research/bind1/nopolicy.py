"""DIAGNOSTIC ONLY (lane bind1). While one of the given copies is compiled, the gate's two data-table reasons
("numeric array blob", "initialized byte array") are dropped from its text scans (raw and preprocessed). Every
other reason (assembly, byte emission, pragma aux bodies, escaped bytes, line directives) still refuses.
A result obtained with this switch is not acceptance: it only tells whether the data proof would pass."""
from pathlib import Path

TABLES = {"numeric array blob", "initialized byte array"}


def install(gate, copies):
    copies = {Path(p).resolve() for p in copies}
    state = dict(active=False)
    policy, violations, compile_checked = gate.policy, gate.violations, gate.compile_checked

    def compile_(src, *a, **k):
        state["active"] = Path(src).resolve() in copies
        try:
            return compile_checked(src, *a, **k)
        finally:
            state["active"] = False

    def drop(reasons):
        return [r for r in reasons if not (state["active"] and r in TABLES)]

    gate.compile_checked = compile_
    gate.policy = lambda path: drop(policy(path))
    gate.violations = lambda text, inline=(): drop(violations(text, inline))
    return policy
