# -*- coding: utf-8 -*-
"""Check every trend record's prose against its own frontmatter.

The frontmatter is what the scorer reads; the prose sections are what a reader
checks it against. When they disagree the scores are still right, but the audit
trail - the thing the whole framework rests on - is broken at that cell.

Two comparisons:

  section 5 "Effect on archetypes"  vs  archetype_effect
  section 4 "Stack effect reasoning" vs  stack_effect
  every non-zero stack effect        has a rationale at all
  A2 secondary coverage ratings      have a written basis
  A3 fit-matrix extremes             are named in the ICP catalog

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


def audit_matrices(root, problems):
    """A2 secondary ratings and A3 fit extremes both encode judgements that
    should be written down somewhere. P and uncovered are largely definitional;
    S is not. An H or L in the fit matrix should correspond to the ICP catalog
    naming that archetype a natural fit or a poor one."""
    import io as _io
    INV = {1.00: "P", 0.50: "S", 0.15: "—"}
    a2 = _io.open(root / "A2_archetypes.md", encoding="utf-8").read()
    cov = score.parse_coverage_matrix(root / "A2_archetypes.md")
    for a in cov:
        for L in score.LAYERS:
            if INV.get(cov[a].get(L, 0.15)) != "S":
                continue
            short = a.split(" /")[0].replace(" Specialist", "")
            # the rationale bullets write the label either as "**X L2 S**" or
            # "**X L2 S:**", depending on whether the colon fell inside the bold
            if not re.search(r"\*\*%s %s S:?\*\*" % (re.escape(short), re.escape(L)), a2):
                problems.append(("A2_archetypes.md", "coverage", "%s %s" % (short, L),
                                 "rated S with no written basis"))

    a3 = _io.open(root / "A3_icps.md", encoding="utf-8").read()
    fit = score.parse_icp_fit_matrix(root / "A3_icps.md")
    NUM = {1.0: "H", 0.6: "M", 0.2: "L"}
    blocks = dict(re.findall(r"### ICP-[A-F] · ([^\n]+)\n(.*?)(?=### ICP-|\n## )", a3, re.S))
    for icp in score.ICPS:
        body = next((v for k, v in blocks.items()
                     if k.split(" (")[0].lower()[:12] in icp.lower()), "")
        for a in fit:
            want = NUM.get(fit[a][icp])
            if want == "M" or not body:
                continue
            short = a.split(" /")[0].replace(" Specialist", "")
            line = re.search(r"\*\*(?:Natural archetypes|Poor fits):\*\*[^\n]*%s"
                             % re.escape(short), body)
            if not line:
                problems.append(("A3_icps.md", "fit", "%s x %s" % (icp[:18], short),
                                 "rated %s but named in neither list" % want))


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

        for L, v in t["stack_effect"].items():
            if v and L not in prose_layers(text):
                problems.append((p.name, "unexplained", L,
                                 "rated %s with no rationale in section 4" % ORD[v]))

        for L, prose in prose_layers(text).items():
            fm = t["stack_effect"].get(L, 0)
            if fm != prose:
                problems.append((p.name, "stack", L,
                                 "frontmatter %s, section 4 says %s" % (ORD[fm], ORD[prose])))

    audit_matrices(root, problems)

    print("checked %d records, plus the coverage and fit matrices" % len(paths))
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
