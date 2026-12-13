import csv
import sys
from collections import Counter

# Tallies the stored labels in case-analysis.csv for the result figures.
# It applies no rule and changes no label.

SIMULATOR_CASES = ["E01", "E02", "E03", "E04", "E05", "E05-F", "E06", "E07", "E08", "E09"]


def main() -> None:
    with open(sys.argv[1], newline="") as stream:
        rows = list(csv.DictReader(stream))

    print("== Outcome flow (valid, fidelity, execution)")
    flow = Counter((r["valid"], r["request_fidelity"], r["execution"]) for r in rows)
    for key, n in sorted(flow.items()):
        print(" | ".join(key), n)

    print("== Fidelity by case")
    for case in SIMULATOR_CASES:
        fid = Counter(r["request_fidelity"] for r in rows if r["case"] == case)
        print(case, dict(fid))

    print("== Tier by case and plan shape")
    tier = Counter((r["case"], r["plan_shape"], r["tier"]) for r in rows if r["tier"])
    for (case, shape, level), n in sorted(tier.items()):
        print(case, "|", shape, "|", level, n)

    print("== Replay funnel")
    print("eligibility", dict(Counter(r["replay_eligibility"] for r in rows)))
    print("exclusion", dict(Counter(r["replay_exclusion"] for r in rows if r["replay_exclusion"])))
    print("match", dict(Counter(r["replay_match"] for r in rows if r["replay_eligibility"] == "eligible")))


if __name__ == "__main__":
    main()
