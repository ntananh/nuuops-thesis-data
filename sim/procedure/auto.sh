#!/bin/bash
# usage: auto.sh run round case session mode "prompt" "operator action text"
# mode: wait = wait for OUTCOME; nowait = record proposal only (card left open)
RUN=$1 RND=$2 CASE=$3 S=$4 MODE=$5 PROMPT=$6 ACT=$7
Q() { "$DOTFILES/scripts/pg-local" psql -d nuuops_thesis -Atc "$1"; }
for i in $(seq 1 90); do [ -n "$(Q "select 1 from chat_turn where chat_session_id='$S' and seq=1 and status<>'RUNNING'")" ] && break; sleep 1; done
ST=$(Q "select status from chat_turn where chat_session_id='$S' and seq=1")
P=$(Q "select plan_id from chat_turn where chat_session_id='$S' and seq=1")
CALLS=$(Q "select string_agg(e->>'name',',') from chat_message m, jsonb_array_elements(m.parts::jsonb) e where m.chat_session_id='$S' and m.turn_seq=1 and e->>'type'='tool_call'")
if [ -n "$P" ] && [ "$MODE" = wait ]; then
  for i in 1 2 3; do [ -n "$(Q "select 1 from mission_audit_log where plan_id='$P' and kind in ('APPROVED','CARD_SHOWN')")" ] && break; sleep 1; done
  if [ -z "$(Q "select 1 from mission_audit_log where plan_id='$P' and kind='APPROVED'")" ]; then echo "NEEDS_APPROVAL plan=$P risk=$(Q "select risk_level from mission_audit_log where plan_id='$P' and kind='PROPOSED'")"; exit 3; fi
  for i in $(seq 1 200); do [ -n "$(Q "select 1 from mission_audit_log where plan_id='$P' and kind='OUTCOME'")" ] && break; sleep 1; done
fi
if [ -n "$P" ]; then
  SUM=$(Q "select string_agg(x,'; ' order by s) from (select min(seq) s, kind||coalesce(' '||actor,'')||coalesce(' '||risk_level,'')||' '||to_char(min(at),'HH24:MI:SS.MS') x from mission_audit_log where plan_id='$P' and kind in ('PROPOSED','CARD_SHOWN','APPROVED','EXPIRED','REJECTED','CHECK_REJECTED') group by kind,actor,risk_level) t")
  STEPS=$(Q "select string_agg(k||' x'||n,', ') from (select payload->>'stepId'||' '||(payload->>'task')||' '||(payload->>'status') k,count(*) n, min(seq) s from mission_audit_log where plan_id='$P' and kind='STEP' group by 1 order by s) t")
  OUT=$(Q "select coalesce(payload->>'outcome',payload->>'status','')||' '||to_char(at,'HH24:MI:SS.MS') from mission_audit_log where plan_id='$P' and kind='OUTCOME'")
  SHAPE=$(Q "select 'intent on_failure '||coalesce((payload->'modelIntent'->'on_failure')::text,'null')||', repeat ends '||jsonb_path_query_array(payload->'modelIntent', 'strict \$.**.repeat.ends')::text from mission_audit_log where plan_id='$P' and kind='PROPOSED'")
  NOTE="turn $ST; calls: ${CALLS:-none}; ${SHAPE:+$SHAPE; }$SUM; steps: ${STEPS:-none}; OUTCOME ${OUT:-none yet} (UTC)"
  if [ -n "$CONSOLE" ]; then
    LL=$(grep "plan=$P\] Scope" "$CONSOLE" | grep "terminated: outcome=" | sed -E 's/^[0-9-]+T([0-9:.]+)\+02:00 .*Scope (.*)$/console \1 EET: Scope \2/' | head -3 | tr '\n' ' ')
    NOTE="$NOTE; ${LL:-console: no scope termination line}"
  fi
  PL="\`$P\`"
else
  CR=$(Q "select count(*) from mission_audit_log where session_id='$S'")
  NOTE="turn $ST; calls: ${CALLS:-none}; no plan; audit rows in session: $CR"
  PL="-"
fi
SETCELL="-"
if [ -n "$SETUP" ]; then
  SETCELL="\`$SETUP\`"
fi
python3 <procedure-dir>/rec.py "$RUN" "$RND" "$CASE" "$PROMPT" "$SETCELL" "$S" "$PL" "$NOTE" "$(date +%H:%M:%S)" "Run $RUN ($CASE): $ACT" "Plan ${P:0:8}${P:+, }outcome ${OUT:-n/a}"
echo "$RUN $CASE plan=${P:-none} | $NOTE"
