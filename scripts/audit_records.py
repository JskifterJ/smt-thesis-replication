# -*- coding: utf-8 -*-
"""Check every trend record's prose against its own frontmatter.

The frontmatter is what the scorer reads; the prose sections are what a reader
checks it against. When they disagree the scores are still right, but the audit
trail - the thing the whole framework rests on - is broken at that cell.

Two comparisons:

  section 5 "Effect on archetypes"  vs  archetype_effect
  section 4 "Stack effect reasoning" vs  stack_effect

Arrow notation in the prose maps to the ordinal scale: ↑↑ = ++, ↑ = +, 0 = 0,
↓ = -, ↓↓ = --. A transition like "0 → ↑" is read as its right-hand side, which
is the state the record is asserting.

Section 4 lists only the layers it wants to explain, so a layer absent from the
prose is not a disagreement; a layer *present* with the wrong sign is.

Run:  python 05_framework/tools/audit_records.py
Exit code 1 if any disagreement is found.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402

ARROW = {"↑↑": 2, "↑": 1, "0": 0, "↓": -1, "↓↓": -2,
         "++": 2, "+": 1, "-": -1, "--": -2, "—": 0}
ORD = {2: "++", 1: "+", 0: "0", -1: "-", -2: "--"}

# prose uses short names; frontmatter uses the catalog's full names
ALIAS = {
    "hyperscaler": "Hyperscaler",
    "neocloud": "Neocloud",
    "orchestrator": "Orchestrator",
    "aggregator": "Aggregator",
    "inference-first": "Inference-first Specialist",
    "inference-first specialist": "Inference-first Specialist",
    "sovereign": "Sovereign / Regulated Cloud",
    "sovereign / regulated cloud": "Sovereign / Regulated Cloud",
    "sovereign/regulated cloud": "Sovereign / Regulated Cloud",
}


def section(text, number):
    m = re.search(r"^## %d\. [^\n]*\n(.*?)(?=^## |\Z)" % number, text, re.S | re.M)
    return m.group(1) if m else ""


def prose_archetypes(text):
    """-> {archetype: ordinal} from section 5 bullets."""
    out = {}
    for line in section(text, 5).splitlines():
        line = line.strip()
        if not line.startswith("-"):
            continue
        body = line.lstrip("-").strip()
        # "Name ↑↑ — reason"  /  "Name 0 → ↑ — reason"  /  "Name ↓ - reason"
        m = re.match(r"\*{0,2}([A-Za-z][A-Za-z /-]*?)\*{0,2}\s+"
                     r"((?:↑↑|↓↓|↑|↓|0|\+\+|--|\+|-)(?:\s*→\s*(?:↑↑|↓↓|↑|↓|0|\+\+|--|\+|-))?)",
                     body)
        if not m:
            continue
        name, mark = m.group(1).strip(), m.group(2).strip()
        if "→" in mark:                       # a transition asserts its endpoint
            mark = mark.split("→")[-1].strip()
        key = ALIAS.get(name.lower())
        if key and mark in ARROW:
            out[key] = ARROW[mark]
    return out


ORDER = ["L-2", "L-1a", "L-1b", "L1", "L2", "L3", "L4", "L5", "L6", "L7"]


def prose_layers(text):
    """-> {layer: ordinal} from section 4.

    Three notations are in use across the records and all three are honoured:
      **L1 ++**       a single layer
      **L1-L2 +**     an inclusive range over the positive-numbered layers.
                      Note L-2 / L-1a / L-1b are single layers whose names
                      contain a hyphen, so a range is only ever L<d>-L<d>.
      Every layer `+` a blanket statement covering the whole stack
    """
    sec = section(text, 4)
    out = {}

    m = re.search(r"Every layer\s*[`\*]*(\+\+|--|\+|-|0)[`\*]*", sec)
    if m:
        for L in ORDER:
            out[L] = ARROW[m.group(1)]

    for m in re.finditer(r"\*\*L(\d)\s*-\s*L(\d)\s*(\+\+|--|\+|-|0)\*\*", sec):
        a, b = int(m.group(1)), int(m.group(2))
        for n in range(min(a, b), max(a, b) + 1):
            out["L%d" % n] = ARROW[m.group(3)]

    for m in re.finditer(r"\*\*(L-2|L-1a|L-1b|L\d)\s*(\+\+|--|\+|-|0)\*\*", sec):
        out[m.group(1)] = ARROW[m.group(2)]
    return out


def main():
    root = score.find_framework_root()
    paths = sorted((root / "trends").glob("*.md"))
    problems = []

    for p in paths:
        text = p.read_text(encoding="utf-8")
        t = score.parse_trend_file(p)
        if t is None:
            problems.append((p.name, "PARSE", "-", "record does not parse"))
            continue

        for a, prose in prose_archetypes(text).items():
            fm = t["archetype_effect"].get(a, 0)
            if fm != prose:
                problems.append((p.name, "archetype", a,
                                 "frontmatter %s, section 5 says %s" % (ORD[fm], ORD[prose])))

        for L, prose in prose_layers(text).items():
            fm = t["stack_effect"].get(L, 0)
            if fm != prose:
                problems.append((p.name, "stack", L,
                                 "frontmatter %s, section 4 says %s" % (ORD[fm], ORD[prose])))

    print("checked %d records" % len(paths))
    if not problems:
        print("no disagreements between frontmatter and prose")
        return 0
    print("%d disagreement(s):\n" % len(problems))
    last = None
    for name, kind, key, msg in problems:
        if name != last:
            print("  %s" % name)
            last = name
        print("      %-10s %-28s %s" % (kind, key, msg))
    return 1


if __name__ == "__main__":
    sys.exit(main())
