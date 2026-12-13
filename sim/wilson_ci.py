"""Wilson score interval for x successes in n trials.

Usage: python3 wilson_ci.py <label> <x> <n> [<label> <x> <n> ...]
Example: python3 wilson_ci.py fidelity 70 90 success 80 100
"""

import math
import sys

# 95 % two-sided, the level stated in section 3.6.
Z = 1.959964
FIELDS_PER_RATE = 3


def wilson(x: int, n: int) -> tuple[float, float]:
    if n <= 0:
        raise ValueError("n must be positive")
    if not 0 <= x <= n:
        raise ValueError("x must be between 0 and n")

    p = x / n
    z2 = Z * Z
    denom = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denom
    half = (Z / denom) * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))

    # Clamp only float noise: Wilson stays inside [0, 1] by construction.
    return max(0.0, centre - half), min(1.0, centre + half)


def main() -> None:
    args = sys.argv[1:]
    if not args or len(args) % FIELDS_PER_RATE != 0:
        sys.exit(__doc__)

    print("label,x,n,rate,low,high")
    for i in range(0, len(args), FIELDS_PER_RATE):
        label, x, n = args[i], int(args[i + 1]), int(args[i + 2])
        low, high = wilson(x, n)
        print(f"{label},{x},{n},{x / n:.4f},{low:.4f},{high:.4f}")


if __name__ == "__main__":
    main()
