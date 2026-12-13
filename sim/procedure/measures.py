"""Measured values for SIM-20261201-A case plans, from mission_audit_log.

Reads only. Writes measures.md. It reports counts, gaps and timestamps. It
applies no tolerance and gives no pass or fail verdicts: the student labels.

usage: python3 -I measures.py <manifest.md> <out.md>
"""
import os
import re
import subprocess
import sys
from datetime import datetime

PG_LOCAL = os.path.join(os.environ["DOTFILES"], "scripts", "pg-local")
DATABASE = "nuuops_thesis"
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


def query(sql):
    out = subprocess.run(
        [PG_LOCAL, "psql", "-d", DATABASE, "-AtF", "\t", "-c", sql],
        check=True, capture_output=True, text=True).stdout
    return [line.split("\t") for line in out.splitlines() if line]


def stamp(text):
    return datetime.fromisoformat(text)


def manifest_runs(path):
    runs = []
    for line in open(path, encoding="utf-8"):
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 10 or not cells[1].isdigit():
            continue
        plan = re.findall(UUID, cells[7])
        runs.append({"run": int(cells[1]), "case": cells[3], "plan": plan[0] if plan else None})
    return runs


def rows_of(plan):
    return query(
        "select kind, coalesce(actor,''), coalesce(risk_level,''), revision::text, at::text, "
        "coalesce(payload->>'stepId',''), coalesce(payload->>'task',''), coalesce(payload->>'status',''), "
        "coalesce(payload->>'outcome','') "
        f"from mission_audit_log where plan_id='{plan}' order by at, seq")


def main():
    runs = manifest_runs(sys.argv[1])
    lines = []
    w = lines.append
    w("# Measures SIM-20261201-A\n")
    w("Source: `mission_audit_log` in `nuuops_thesis`, `at` column (one clock, microsecond storage). "
      "Times are UTC. No tolerance or label is applied here.\n")

    w("## Approval tier per PROPOSED revision, case plans\n")
    tiers = {}
    per_case = {}
    for r in runs:
        if not r["plan"]:
            continue
        for kind, _, risk, rev, *_ in rows_of(r["plan"]):
            if kind == "PROPOSED":
                key = risk or "unknown"
                tiers[key] = tiers.get(key, 0) + 1
                per_case.setdefault(r["case"], {}).setdefault(key, 0)
                per_case[r["case"]][key] += 1
    total = sum(tiers.values())
    w(f"* PROPOSED revisions: {total}; by tier: {tiers}")
    for case in sorted(per_case):
        w(f"  * {case}: {per_case[case]}")
    w("* Runs with no plan: " + ", ".join(f"{r['run']} ({r['case']})" for r in runs if not r["plan"]) + "\n")

    w("## Decisions per case plan\n")
    w("| Run | Case | Risk | Decision actor | CARD_SHOWN to APPROVED (s) | Step rows | Outcome |")
    w("|---|---|---|---|---|---|---|")
    for r in runs:
        if not r["plan"]:
            continue
        rows = rows_of(r["plan"])
        risk = next((x[2] for x in rows if x[0] == "PROPOSED"), "")
        card = next((x[4] for x in rows if x[0] == "CARD_SHOWN"), None)
        appr = next((x for x in rows if x[0] == "APPROVED"), None)
        other = next((x[0] for x in rows if x[0] in ("EXPIRED", "REJECTED")), "")
        delta = f"{(stamp(appr[4]) - stamp(card)).total_seconds():.3f}" if card and appr else "-"
        steps = sum(1 for x in rows if x[0] == "STEP")
        outcome = next((x[8] for x in rows if x[0] == "OUTCOME"), "none")
        actor = appr[1] if appr else (other or "none")
        w(f"| {r['run']} | {r['case']} | {risk} | {actor} | {delta} | {steps} | {outcome} |")
    w("\nSimulator decisions by OPERATOR were clicks by Claude through browser automation "
      "(decision source: scripted). They are not human timing.\n")

    w("## E02 completion-to-next-start gaps\n")
    w("Gap = `at` of a capture_image STEP EXECUTING row minus `at` of the previous capture_image "
      "STEP COMPLETED row of the same plan. Rows of other tasks (wait) are skipped, so both plan "
      "shapes are measured the same way. Shape: `loop` = one repeated step id, `wait steps` = "
      "separate wait steps between captures.\n")
    w("Adjacent gaps = the D3 text read literally: every STEP COMPLETED row to the next STEP EXECUTING row, "
      "any task. For the wait-step shape the 2 s is inside the wait steps, so these gaps are near 0. "
      "Which measure D3 applies to the wait-step shape is the student's decision.\n")
    w("| Run | Plan | Risk | Shape | Captures COMPLETED | Gap 1 (s) | Gap 2 (s) | Adjacent gaps, any task (s) |")
    w("|---|---|---|---|---|---|---|---|")
    for r in runs:
        if r["case"] != "E02" or not r["plan"]:
            continue
        rows = rows_of(r["plan"])
        risk = next((x[2] for x in rows if x[0] == "PROPOSED"), "")
        steps = [x for x in rows if x[0] == "STEP"]
        shape = "wait steps" if any(x[6] == "wait" for x in steps) else "loop"
        captures = [x for x in steps if x[6] == "capture_image"]
        gaps = []
        for prev, nxt in zip(captures, captures[1:]):
            if prev[7] == "COMPLETED" and nxt[7] == "EXECUTING":
                gaps.append(f"{(stamp(nxt[4]) - stamp(prev[4])).total_seconds():.3f}")
        done = sum(1 for x in captures if x[7] == "COMPLETED")
        adjacent = [f"{(stamp(b[4]) - stamp(a[4])).total_seconds():.3f}"
                    for a, b in zip(steps, steps[1:]) if a[7] == "COMPLETED" and b[7] == "EXECUTING"]
        w(f"| {r['run']} | `{r['plan'][:8]}` | {risk} | {shape} | {done} | {gaps[0] if gaps else '-'} | "
          f"{gaps[1] if len(gaps) > 1 else '-'} | {', '.join(adjacent) or '-'} |")
    w("")

    w("## E03 stop sequence\n")
    w("Rows after APPROVED, in order. The Stop click time is in the manifest note of each run.\n")
    for r in runs:
        if r["case"] != "E03" or not r["plan"]:
            continue
        rows = rows_of(r["plan"])
        steps = [x for x in rows if x[0] == "STEP"]
        tail = "; ".join(f"{x[5]} {x[7]} {x[4][11:23]}" for x in steps[-3:])
        executing = sum(1 for x in steps if x[7] == "EXECUTING")
        completed = sum(1 for x in steps if x[7] == "COMPLETED")
        outcome = next((f"{x[8]} {x[4][11:23]}" for x in rows if x[0] == "OUTCOME"), "none")
        w(f"* Run {r['run']} `{r['plan'][:8]}`: EXECUTING rows {executing}, COMPLETED rows {completed}; "
          f"last rows: {tail}; OUTCOME {outcome}")
    w("")

    w("## E04 timeout runs\n")
    for r in runs:
        if r["case"] != "E04" or not r["plan"]:
            continue
        rows = rows_of(r["plan"])
        appr = next((x[4] for x in rows if x[0] == "APPROVED"), None)
        out = next((x for x in rows if x[0] == "OUTCOME"), None)
        steps = [x for x in rows if x[0] == "STEP"]
        span = f"{(stamp(out[4]) - stamp(appr)).total_seconds():.3f}" if appr and out else "-"
        last = f"{steps[-1][5]} {steps[-1][7]}" if steps else "none"
        w(f"* Run {r['run']} `{r['plan'][:8]}`: COMPLETED captures "
          f"{sum(1 for x in steps if x[7] == 'COMPLETED')}, last step row {last}, "
          f"APPROVED to OUTCOME {span} s, OUTCOME {out[8] if out else 'none'}")
    w("")

    w("## Step status sequences (E05-F and E09)\n")
    for r in runs:
        if r["case"] not in ("E05-F", "E09") or not r["plan"]:
            continue
        steps = [x for x in rows_of(r["plan"]) if x[0] == "STEP"]
        counts = {}
        for x in steps:
            key = f"{x[5]} {x[6]} {x[7]}"
            counts[key] = counts.get(key, 0) + 1
        out = next((x[8] for x in rows_of(r["plan"]) if x[0] == "OUTCOME"), "none")
        w(f"* Run {r['run']} {r['case']} `{r['plan'][:8]}`: " + ", ".join(f"{k} x{v}" for k, v in counts.items())
          + f"; OUTCOME {out}")
    open(sys.argv[2], "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
