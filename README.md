# NuuOps thesis data

Evaluation data for the bachelor's thesis "Human-Approved and Rule-Based Execution of LLM-Proposed Robot Missions, Case Omron LD-90" (Anh Nguyen, Tampere University of Applied Sciences, Software Engineering, December 2026).

The data comes from two campaigns:

* `sim/`: SIM-20261201-A, 100 runs on the simulator profile (cases E01 to E09 and E05-F), the RQ2 fixture test and the replay test.
* `phys/`: PHYS-20261202-A, 15 runs on the Omron LD-90 at FieldLab.

FieldLab, the commissioner, approved the publication of this data. The capture images were taken at night with no people present.

## Map to the thesis

| Thesis section | Files |
|---|---|
| 3.3 Test cases, Appendix D | `sim/rq2-fixtures.json`, `sim/case-plan-ids.txt` |
| 3.5 Data collection | `sim/procedure/`, `phys/thesis-campaign-PHYS-20261202-A-manifest.md` |
| 3.6 Data analysis | `sim/wilson_ci.py`, `sim/pivot_counts.py`, `sim/procedure/measures.py`, `sim/procedure/reconcile.py` |
| 6.1 Test runs overview | `sim/reconcile.md`, `sim/measures.md`, `sim/case-analysis.csv` |
| 6.2 Mission validity and success rate (RQ1) | `sim/case-analysis.csv`, `phys/tables/mission.csv`, `phys/tables/mission_audit_log.csv` |
| 6.3 Invalid outputs stopped before execution (RQ2) | `sim/rq2-README.md`, `sim/rq2-results.csv`, `sim/rq2-labels.csv`, `sim/rq2-repeat.csv` |
| 6.4 Approval frequency and interval (RQ3) | `sim/measures.md`, `phys/tables/mission_audit_log.csv`, `phys/tables/chat_turn.csv` |
| 6.5 Replay reproducibility (RQ4) | `sim/replay/attempt-4/`; `phys/logs/thesis-PHYS-20261202-A-backend.log` for the scope receipt of runs 3, 8 and 13 |
| Appendix E | All files; `sim/metrics/` holds whole-database counts, pilot included, not the thesis cohort |

`phys/captures/` holds the capture archive: 67 JPEG files from the runs and 4 from the pilot, each with a JSON metadata file, in one folder per session.

## Differences from the archived exports

This repository is a cleaned copy of the exports named in Appendix E. The differences are:

* Not included: the two PostgreSQL dumps (`tables/*.csv` hold the same rows), `sim/replay/attempt-4/TEST-com.unfinitas.nuuops.replay.ReplayEvalIT.xml` (the `.txt` report and the replay CSV hold the result; the XML records local system properties), and two demo screenshots that are not run data.
* Local paths are replaced in the files below. The local home folder is `~`, the local user name is `<user>`, and two script paths are `<notes-dir>` and `<procedure-dir>`. For this reason, the scripts in `sim/procedure/` are a record of the procedure and do not run without changes. No other content is changed.
* FieldLab network addresses were already replaced with `<addr>` in the original exports.

`SHA256SUMS.original` in each campaign folder is the checksum list of the archived export. All files that are included and not changed still match it. The changed files had these original SHA-256 values:

```
e1ae7f4aae68d45474e1f3e37a7b7abb5105ae78a8147dea78a5115e170adf34  phys/logs/thesis-PHYS-20261202-A-backend.log
a0085f6e5098bc0cfc7ca9de6b1422f56749b4d4ce9bed85c3d1ba41c559c88f  sim/logs/thesis-SIM-20261201-A-main-backend.log
9bd22bb7d9e1505feda51903e68c959195c5ddf5138eba430a3d60dca680909f  sim/logs/thesis-SIM-20261201-A-e05f-backend.log
a755ee65adb35fa3480d2eb430751862ac4ed112ce19fb94b838720435f318f1  sim/logs/thesis-SIM-20261201-A-e09-backend.log
e455d3fe0a148460c3564a292cf7e3eb593c5232ab9a8506c3a504febf237e31  sim/procedure/auto.sh
55232b0923a8669498b859434a7c0055df765c69627e06c67c19ea1a046c9df8  sim/procedure/rec.py
```

## Verify

```sh
shasum -a 256 -c SHA256SUMS
```

## License

The data in this repository is licensed under CC BY 4.0. See `LICENSE`.
