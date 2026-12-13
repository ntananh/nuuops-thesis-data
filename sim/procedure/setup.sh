#!/bin/bash
# usage: setup.sh run session "approve text"
# Waits for the setup plan OUTCOME and logs the setup move to the operator log.
RUN=$1 S=$2 ACT=$3
Q() { "$DOTFILES/scripts/pg-local" psql -d nuuops_thesis -Atc "$1"; }
P=$(Q "select plan_id from chat_turn where chat_session_id='$S' and seq=1")
if [ -z "$P" ]; then
  echo "NO_PLAN session=$S"
  exit 2
fi
for i in $(seq 1 200); do [ -n "$(Q "select 1 from mission_audit_log where plan_id='$P' and kind='OUTCOME'")" ] && break; sleep 1; done
NAV=$(Q "select (payload->>'status')||' '||to_char(at,'HH24:MI:SS.MS') from mission_audit_log where plan_id='$P' and kind='STEP' order by seq desc limit 1")
OUT=$(Q "select coalesce(payload->>'outcome',payload->>'status','')||' '||to_char(at,'HH24:MI:SS.MS') from mission_audit_log where plan_id='$P' and kind='OUTCOME'")
LOG="$OBSIDIAN_VAULT/10-projects/tamk/nuusku/plan/thesis/thesis-evaluation-operator-log.md"
echo "| $(date +%H:%M:%S) | User (via Claude) | Run $RUN setup: new session \`${S}\`, sent \"Go to HallwayMid\"; $ACT | Plan ${P:0:8}, last step $NAV, OUTCOME ${OUT:-none} (UTC) |" >> "$LOG"
echo "setup run=$RUN plan=$P last step $NAV outcome ${OUT:-none}"
