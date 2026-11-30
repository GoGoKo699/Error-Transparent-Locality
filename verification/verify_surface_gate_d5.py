"""Verify the inherited exact distance-five rotated-patch gate certificate."""

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import lcm
from pathlib import Path

from verify_surface_gate import site_syndromes, sites, supports


def exact_polynomial_bound(words, entries, expected_constant, bound):
    coefficients = {tuple(indices): Fraction(value) for indices, value in entries}
    assert len(coefficients) == len(entries)
    assert all(len(indices) <= 2 for indices in coefficients)
    assert coefficients[()] == expected_constant
    denominator = lcm(*(value.denominator for value in coefficients.values()))
    numerators = {
        indices: int(value * denominator) for indices, value in coefficients.items()
    }
    for word in words:
        selected = list(sites(word))
        value = numerators[()]
        value += sum(numerators.get((site,), 0) for site in selected)
        value += sum(numerators.get(pair, 0) for pair in combinations(selected, 2))
        assert abs(value) <= bound * denominator


def verify(certificate):
    distance = certificate["d"]
    assert distance == 5
    exclusion, optimum = certificate["exact_certificates"]
    assert exclusion["ell"] == 9 and optimum["ell"] == 11
    syndrome = site_syndromes(distance)
    low_words = set(supports(distance, 9, syndrome))
    high_words = set(supports(distance, 11, syndrome))
    assert len(low_words) == exclusion["words"] == 768
    assert len(high_words) == optimum["words"] == 1705
    exact_polynomial_bound(low_words, exclusion["exact_exclusion_dual"], 1, 0)

    coefficients = {word: Fraction(value) for word, value in optimum["primal_witness"]}
    assert len(coefficients) == len(optimum["primal_witness"])
    assert set(coefficients) <= high_words
    assert max(word.bit_count() for word in coefficients) == 11
    assert all(coefficients.values())
    denominator = lcm(*(value.denominator for value in coefficients.values()))
    zero_moment = 0
    one_moments = [0] * (distance * distance)
    two_moments = defaultdict(int)
    for word, coefficient in coefficients.items():
        weight = int(coefficient * denominator)
        selected = list(sites(word))
        zero_moment += weight
        for site in selected:
            one_moments[site] += weight
        for pair in combinations(selected, 2):
            two_moments[pair] += weight
    assert zero_moment == denominator
    assert not any(one_moments) and not any(two_moments.values())
    coupling = Fraction(optimum["exact_J"])
    assert sum(map(abs, coefficients.values())) == coupling
    exact_polynomial_bound(high_words, optimum["dual_certificate"], coupling, 1)

    return {
        "distance": distance,
        "minimum_interaction_order": optimum["ell"],
        "optimal_normalized_coupling": str(coupling),
        "verified_native_terms": len(coefficients),
        "low_cap_logical_Z_supports": len(low_words),
        "optimal_cap_logical_Z_supports": len(high_words),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "certificate", type=Path, nargs="?",
        default=Path(__file__).with_name("certified_5_11.json"),
    )
    args = parser.parse_args()
    print(json.dumps(verify(json.loads(args.certificate.read_text())), indent=2))


if __name__ == "__main__":
    main()
