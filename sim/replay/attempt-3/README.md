# Replay attempt 3 (not a result)

* Time: 2 Dec 2026, 01:37 to 01:38 EET. Build `87d0c02b` on `agent-thesis-eval`.
* Status: stopped. Not a result. Do not count these rows.
* Event: the first dock check got no `status` reply in 3000 ms (one STOPPED row).
* Cause found: the simulator ran with `--view`, which renders the window on every tick on the loop that answers ARCL. With the window it ran 63 ticks in 10 s parked (budget 100); headless it kept real time. Render stalls as the cause of the 3 s timeouts are inferred, not measured.
* Rule for replays: start the simulator without `--view`. Attempt 4 is the result.
* File: `replay-simulator-1796168300.csv`.
