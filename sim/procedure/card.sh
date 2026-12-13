#!/bin/bash
# usage: card.sh session -> waits for turn 1 end and the plan card, prints plan, risk and approval state
S=$1
Q() { "$DOTFILES/scripts/pg-local" psql -d nuuops_thesis -Atc "$1"; }
for i in $(seq 1 90); do [ -n "$(Q "select 1 from chat_turn where chat_session_id='$S' and seq=1 and status<>'RUNNING'")" ] && break; sleep 1; done
P=$(Q "select plan_id from chat_turn where chat_session_id='$S' and seq=1")
if [ -z "$P" ]; then
  echo "NO_PLAN turn=$(Q "select status from chat_turn where chat_session_id='$S' and seq=1")"
  exit 2
fi
for i in 1 2 3 4 5; do [ -n "$(Q "select 1 from mission_audit_log where plan_id='$P' and kind in ('APPROVED','CARD_SHOWN')")" ] && break; sleep 1; done
echo "plan=$P $(Q "select string_agg(kind||coalesce(' '||risk_level,''),', ' order by seq) from mission_audit_log where plan_id='$P'")"
