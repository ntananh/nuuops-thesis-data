import os, sys
# usage: rec.py run round case prompt setup_session case_session plan notes logtime logaction logresult
V='<notes-dir>/'
a=sys.argv[1:]
run,rnd,case,prompt,setup,sess,plan,notes,lt,la,lr=a
with open(V+'thesis-campaign-SIM-20261201-A-manifest.md','a') as f:
    f.write(f"| {run} | {rnd} | {case} | {prompt} | {setup} | `{sess}` | {plan} | {os.environ.get('BACKEND', 'main')} | {notes} |\n")
with open(V+'thesis-evaluation-operator-log.md','a') as f:
    f.write(f"| {lt} | User (via Claude) | {la} | {lr} |\n")
