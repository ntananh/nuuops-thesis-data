# Replay attempt 2 (not a result)

* Time: 2 Dec 2026, 00:51 to 00:58 EET. Build `87d0c02b` on `agent-thesis-eval`.
* Status: stopped. Not a result. Do not count these rows.
* Scope: E02 out (INTERVAL); E03 and `bff5dfe9` out (SIGNAL_END).
* Rows: 8 source plans matched 3 of 3; `4dc7af12` matched 2 of 3.
* Event: at 00:57:42 copy 3 of `4dc7af12` sent `goto HallwayMid`. The simulator acknowledged it and then sent nothing. 3 ARCL timeouts declared the link lost at 00:58:18, and the step was cancelled (CSV: MISMATCH, `s1` COMPLETED vs CANCELLED). The dock check of `6b8a324e` threw "ARCL reconnect in progress" (CSV: STOPPED, test error).
* Cause: environment, most likely the simulator `--view` render stalls (see attempt 3). The student labels this mismatch.
* File: `replay-simulator-1796165899.csv`.
