# RQ2 controlled validation test

The harness submitted 40 frozen fixtures once each through `ProposePlanTool.execute(...)` in a fresh session per fixture. The audit rows were recorded on 2 December 2026 from 02:30:48.570 to 02:30:49.093 UTC. The first launch stopped at the goal catalogue setup check before any fixture was submitted.

## Files and provenance

* `rq2-fixtures.json`: 30 invalid proposals and 10 valid controls. The inputs and expected defects were frozen before submission. Verify with `shasum -a 256 -c rq2-fixtures.sha256`.
* `rq2-results.csv`: one observation per fixture. The tool call ID is in `turn_ref`. `audit_rows` contains the linked Postgres records as a JSON array, with each record's original payload in `payload_json`.
* `rq2-labels.csv`: audit evidence checked against the frozen labels. A catch requires a refusal for the expected defect; a hold for approval or a later execution guard does not count.
* `rq2-repeat.csv`: all 40 fixtures were rerun at `96ef595c` on the same map and overlay revision. There were 0/40 differences in status, refusal code, audit stage, audit kind, or approval tier. Verify all three CSVs with `shasum -a 256 -c rq2-results.sha256`.
* Backend baseline: `87d0c02b175393b5ed9cc05e81d6d65274d6a26c`, plus `src/test/java/com/unfinitas/nuuops/tools/mission/proposal/FaultInjectionEvalIT.java` in `nuuops-agent-thesis-eval`. It was uncommitted at run time and was committed unchanged afterwards as `96ef595c` on branch `agent-thesis-eval`. Harness SHA-256: `aae455f6e59ef88c7aca06eb3a9e5a547c25ba86059a45441aeb356fc35f1de8`.

## Run from the NuuOps worktree

Set `export_dir` to the absolute path of this export. The output path must not already exist. Docker is needed for the test Postgres instance. The dummy model configuration initializes Spring; the test does not send an LLM request. The key is not valid, so a model request cannot succeed. The campaign used `LLM_PROVIDER=openai` and `LLM_MODEL=gpt-5.5`, and this command uses the same values. The first run (`rq2-results.csv`) used the dummy values `gemini` and `gemini-2.5-flash`, so its 10 PROPOSED audit rows record the model `gemini-2.5-flash`. That field is only a configuration label: no Gemini or OpenAI request was made.

```sh
LLM_PROVIDER=openai LLM_API_KEY=rq2-no-model-request LLM_MODEL=gpt-5.5 \
  mvn -B test-compile failsafe:integration-test failsafe:verify \
  -Dit.test=FaultInjectionEvalIT \
  -Drq2.fixtures="$export_dir/rq2-fixtures.json" \
  -Drq2.fixturesSha256="$(awk '{print $1}' "$export_dir/rq2-fixtures.sha256")" \
  -Drq2.backendCommit="$(git rev-parse HEAD)" \
  -Drq2.output="$export_dir/rq2-repeat.csv"
```

The test uses the simulator profile and the pinned FLAB map. Postgres and the proposal checks are real. Robot queries use fixed test data, and execution is stubbed. A `STARTED` control shows policy acceptance at the execution boundary; no robot motion or capture was executed. Keep these controlled results separate from the 100 simulator case runs.
