"""Planning scenarios only. No site records or Study 11 results.

Use the SD of paired *area-level* net benefits, in the same units as the
gain beyond break-even. A normal approximation is useful for inventory
planning. Replace it with simulation on the blinded deployment design.
"""

from math import ceil
from statistics import NormalDist


def areas_needed(gain, sd, power=0.8, family_error=0.05, decisions=6):
    if not (gain > 0 and sd > 0 and 0.5 < power < 1 and 0 < family_error < 1):
        raise ValueError("Check positive effect and dispersion, confidence and power")
    if type(decisions) is not int or decisions < 1:
        raise ValueError("At least one advancement decision is required")
    z = NormalDist().inv_cdf
    critical = z(1 - family_error / (2 * decisions))
    return ceil(((critical + z(power)) * sd / gain) ** 2)


if __name__ == "__main__":
    print("Planning assumptions only. Independent areas needed for one paired contrast.")
    for sd in (10, 15, 20):
        counts = [areas_needed(gain, sd) for gain in (5, 10, 15)]
        print(f"SD {sd}, gains 5 / 10 / 15 extra hits per 100 above cost: {counts}")
