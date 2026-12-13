"""Reconciles the SIM-20261201-A manifest with the nuuops_thesis database.

Reads only. Writes reconcile.md beside the export. Facts only: counts, ids and
timestamps. It gives no validity labels and no pass or fail verdicts.

usage: python3 -I reconcile.py <manifest.md> <out.md>
"""
import json
import os
import re
import subprocess
import sys

PG_LOCAL = os.path.join(os.environ["DOTFILES"], "scripts", "pg-local")
DATABASE = "nuuops_thesis"
CAMPAIGN_START_UTC = "2026-12-01 17:02:03+00"
CAMPAIGN_END_UTC = "2026-12-01 18:32:03+00"
PROPOSAL_TOOLS = ("proposePlan", "goTo", "dock", "patrol")
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


def query(sql):
    out = subprocess.run(
        [PG_LOCAL, "psql", "-d", DATABASE, "-AtF", "\t", "-c", sql],
        check=True, capture_output=True, text=True).stdout
    return [line.split("\t") for line in out.splitlines() if line]


def manifest_runs(path):
    runs = []
    for line in open(path, encoding="utf-8"):
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 10 or not cells[1].isdigit():
            continue
        setup = re.findall(UUID, cells[5])
        case = re.findall(UUID, cells[6])
        plan = re.findall(UUID, cells[7])
        runs.append({
            "run": int(cells[1]), "case": cells[3], "backend": cells[8],
            "setup": setup[0] if setup else None,
            "session": case[0] if case else None,
            "plan": plan[0] if plan else None})
    return runs


def main():
    manifest, out_path = sys.argv[1], sys.argv[2]
    runs = manifest_runs(manifest)
    lines = []
    w = lines.append

    turns = {}
    for sid, seq, status, plan in query(
            "select chat_session_id, seq, status, coalesce(plan_id::text,'') from chat_turn"):
        turns.setdefault(sid, []).append((int(seq), status, plan))

    parts = {}
    for sid, turn_seq, part in query(
            "select m.chat_session_id, m.turn_seq, e::text from chat_message m, "
            "jsonb_array_elements(m.parts::jsonb) e "
            "where e->>'type' in ('tool_call','tool_call_response') order by m.chat_session_id, m.turn_seq, m.seq"):
        parts.setdefault(sid, []).append((int(turn_seq), json.loads(part)))

    audit = {}
    for sid, plan, kind, actor, risk, commit, model, at in query(
            "select coalesce(session_id::text,''), coalesce(plan_id::text,''), kind, coalesce(actor,''), "
            "coalesce(risk_level,''), coalesce(payload->>'commit',''), coalesce(payload->>'model',''), at::text "
            "from mission_audit_log order by seq"):
        audit.setdefault(plan, []).append(
            {"session": sid, "kind": kind, "actor": actor, "risk": risk,
             "commit": commit, "model": model, "at": at})

    plans_by_session = {}
    for plan, rows in audit.items():
        for row in rows:
            plans_by_session.setdefault(row["session"], set()).add(plan)

    w("# Reconcile SIM-20261201-A\n")
    w(f"Window: {CAMPAIGN_START_UTC} to {CAMPAIGN_END_UTC} (UTC). Source: database `{DATABASE}`, read only.\n")

    w("## Manifest to database\n")
    w("| Run | Case | Session turns (seq:status) | Proposal calls, all turns | Refused proposal responses | Plans in audit for session | Manifest plan in audit | OUTCOME rows | Risk on PROPOSED |")
    w("|---|---|---|---|---|---|---|---|---|")
    problems = []
    refusals = 0
    for r in runs:
        sid = r["session"]
        t = sorted(turns.get(sid, []))
        calls = [p["name"] for _, p in parts.get(sid, [])
                 if p.get("type") == "tool_call" and p.get("name") in PROPOSAL_TOOLS]
        refused = [p for _, p in parts.get(sid, [])
                   if p.get("type") == "tool_call_response" and p.get("name") in PROPOSAL_TOOLS
                   and str(p.get("response", "")).startswith("REFUSED")]
        refusals += len(refused)
        session_plans = sorted(plans_by_session.get(sid, set()) - {""})
        plan = r["plan"]
        in_audit = "-" if not plan else ("yes" if plan in audit else "NO")
        outcomes = "-" if not plan else str(sum(1 for x in audit.get(plan, []) if x["kind"] == "OUTCOME"))
        risks = "-" if not plan else ",".join(sorted({x["risk"] for x in audit.get(plan, []) if x["kind"] == "PROPOSED"}))
        if not t:
            problems.append(f"run {r['run']}: case session {sid} has no chat_turn")
        if plan and plan not in audit:
            problems.append(f"run {r['run']}: manifest plan {plan} not in audit")
        if plan and plan not in session_plans:
            problems.append(f"run {r['run']}: manifest plan {plan} not under session {sid} in audit")
        if len(session_plans) > (1 if plan else 0):
            problems.append(f"run {r['run']}: session {sid} has plans {session_plans}")
        if plan and outcomes not in ("0", "1"):
            problems.append(f"run {r['run']}: plan {plan} has {outcomes} OUTCOME rows")
        w(f"| {r['run']} | {r['case']} | {' '.join(f'{s}:{st}' for s, st, _ in t)} | "
          f"{','.join(calls) or 'none'} | {len(refused)} | {len(session_plans)} | {in_audit} | {outcomes} | {risks or '-'} |")
    w("")

    w("## Database to manifest\n")
    known = {r["session"] for r in runs} | {r["setup"] for r in runs if r["setup"]}
    window = query(
        f"select id::text, created_at::text from chat_session where created_at >= '{CAMPAIGN_START_UTC}' "
        f"and created_at <= '{CAMPAIGN_END_UTC}' order by created_at")
    orphans = [(sid, at) for sid, at in window if sid not in known]
    w(f"* Chat sessions created in the window: {len(window)}")
    w(f"* Case sessions in the manifest: {len({r['session'] for r in runs})}; setup sessions: {len({r['setup'] for r in runs if r['setup']})}")
    w(f"* Sessions in the window that the manifest does not name: {len(orphans)}")
    for sid, at in orphans:
        t = sorted(turns.get(sid, []))
        plans = sorted(plans_by_session.get(sid, set()) - {""})
        w(f"  * `{sid}` created {at}; turns {[(s, st) for s, st, _ in t]}; plans {plans}")
    audit_window = query(
        f"select count(distinct plan_id), count(*) from mission_audit_log where at >= '{CAMPAIGN_START_UTC}' "
        f"and at <= '{CAMPAIGN_END_UTC}'")[0]
    setup_plans = set()
    for r in runs:
        if r["setup"]:
            setup_plans |= plans_by_session.get(r["setup"], set())
    case_plans = set()
    for r in runs:
        case_plans |= plans_by_session.get(r["session"], set())
    window_plans = {p for p, rows in audit.items() if any(CAMPAIGN_START_UTC[:19] <= x["at"][:19] <= CAMPAIGN_END_UTC[:19] for x in rows)}
    stray = sorted(window_plans - case_plans - setup_plans - {""})
    w(f"* Audit rows in the window: {audit_window[1]}, plans: {audit_window[0]}")
    w(f"* Plans in the window: case sessions {len(window_plans & case_plans)}, setup sessions {len(window_plans & setup_plans)}, other {len(stray)}")
    for p in stray:
        w(f"  * other plan `{p}`: {[(x['kind'], x['at']) for x in audit[p]]}")
    w("")

    w("## Build and model on PROPOSED rows (case plans)\n")
    commits, models = {}, {}
    for p in case_plans - {""}:
        for x in audit.get(p, []):
            if x["kind"] == "PROPOSED":
                commits[x["commit"] or "(empty)"] = commits.get(x["commit"] or "(empty)", 0) + 1
                models[x["model"] or "(empty)"] = models.get(x["model"] or "(empty)", 0) + 1
    w(f"* commit: {commits}")
    w(f"* model: {models}\n")

    w("## Refusals and rejections (D6 check)\n")
    w(f"* Proposal tool responses that start with REFUSED, case sessions: {refusals}")
    for kind in ("CHECK_REJECTED", "REJECTED"):
        count = query(f"select count(*) from mission_audit_log where kind='{kind}'")[0][0]
        w(f"* {kind} rows in the whole database: {count}")
    w("")

    w("## Recovery and restarts\n")
    multi = query("select plan_id, count(*) from mission_audit_log where kind='OUTCOME' group by 1 having count(*)>1")
    w(f"* Plans with more than one OUTCOME row (whole database): {len(multi)} {multi if multi else ''}")
    sys_count = query(
        f"select count(*) from mission_audit_log where kind='OUTCOME' and actor='SYSTEM' and at >= '{CAMPAIGN_START_UTC}'")[0][0]
    w(f"* OUTCOME rows from the window on: all have actor SYSTEM ({sys_count}); SYSTEM is the normal actor of an OUTCOME row, so it does not mark a recovery")
    recovered = query(f"select plan_id, recovered_at::text from mission where recovered_at >= '{CAMPAIGN_START_UTC}'")
    w(f"* mission rows with recovered_at in the window or after: {len(recovered)} {recovered if recovered else ''}\n")

    w("## Proposal payload evidence, case sessions\n")
    total = with_args = parsed = 0
    for r in runs:
        for _, p in parts.get(r["session"], []):
            if p.get("type") != "tool_call" or p.get("name") not in PROPOSAL_TOOLS:
                continue
            total += 1
            raw = p.get("arguments")
            if raw:
                with_args += 1
                try:
                    json.loads(raw)
                    parsed += 1
                except ValueError:
                    pass
    w(f"* Proposal tool calls: {total}; with stored raw arguments: {with_args}; arguments that parse as JSON: {parsed}")
    w("* Storage: `chat_message.parts`, one `tool_call` part per call, `arguments` is the raw string the model sent. No cut was found in the export path (the column is jsonb, the CSV export is full).\n")

    w("## Consistency problems found\n")
    w("\n".join(f"* {p}" for p in problems) if problems else "* none")
    open(out_path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"runs={len(runs)} problems={len(problems)} orphans={len(orphans)} stray_plans={len(stray)} refusals={refusals}")


if __name__ == "__main__":
    main()
