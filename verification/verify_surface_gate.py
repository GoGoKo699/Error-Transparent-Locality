"""Check exact native two-fault transparency certificates on a rotated CSS patch."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import lcm
from pathlib import Path


def x_checks(distance):
    """Yield the X-check supports of the calibration repository's geometry."""
    for x in range(distance - 1):
        for y in range(distance - 1):
            if (x + y) % 2 == 0:
                first = x + distance * y
                yield (first, first + 1, first + distance, first + distance + 1)
    for x in range(1, distance - 1, 2):
        yield (x, x + 1)
    for x in range(0, distance - 1, 2):
        first = x + distance * (distance - 1)
        yield (first, first + 1)


def site_syndromes(distance):
    syndromes = [0] * (distance * distance)
    for index, check in enumerate(x_checks(distance)):
        for site in check:
            syndromes[site] ^= 1 << index
    return syndromes


def sites(word):
    while word:
        bit = word & -word
        yield bit.bit_length() - 1
        word ^= bit


def supports(distance, cap, syndromes):
    """Enumerate logical-Z supports by matching each adjacent-column syndrome."""
    by_column = []
    previous_checks = 0
    for column in range(distance):
        column_options = defaultdict(list)
        column_sites = range(column, distance * distance, distance)
        current_checks = 0
        for site in column_sites:
            current_checks |= syndromes[site]

        # Each column is a logical X and intersects each logical Z oddly.
        for weight in range(1, min(distance, cap - distance + 1) + 1, 2):
            for selected in combinations(column_sites, weight):
                word = 0
                syndrome = 0
                for site in selected:
                    word |= 1 << site
                    syndrome ^= syndromes[site]
                needs = syndrome & previous_checks
                leaves = syndrome & ~previous_checks
                column_options[needs].append((word, leaves, weight))
        by_column.append(column_options)
        previous_checks = current_checks

    def extend(column, incoming, spare, word):
        if column == distance:
            assert incoming == 0
            yield word
            return
        for appended, outgoing, weight in by_column[column][incoming]:
            if weight - 1 <= spare:
                yield from extend(column + 1, outgoing, spare - weight + 1, word | appended)

    yield from extend(0, 0, cap - distance, 0)


class Symmetry:
    """The half-turn and swaps of sites incident to the same X checks."""

    def __init__(self, distance, syndromes):
        self.size = distance * distance
        groups = defaultdict(list)
        for site, syndrome in enumerate(syndromes):
            groups[syndrome].append(site)
        self.pairs = [group for group in groups.values() if len(group) > 1]
        assert all(len(pair) == 2 for pair in self.pairs)
        assert all(a % distance == b % distance for a, b in self.pairs)
        check_supports = {frozenset(check) for check in x_checks(distance)}
        assert all(
            frozenset(self.size - 1 - site for site in check) in check_supports
            for check in check_supports
        )

    def rotate(self, word):
        return int(f"{word:0{self.size}b}"[::-1], 2)

    def swap_normal_form(self, word):
        for low, high in self.pairs:
            if (word >> high) & 1 and not (word >> low) & 1:
                word ^= (1 << low) | (1 << high)
        return word

    def canonical(self, word):
        return min(self.swap_normal_form(word), self.swap_normal_form(self.rotate(word)))

    def orbit(self, word):
        orbit = {word}
        for low, high in self.pairs:
            mask = (1 << low) | (1 << high)
            if ((word >> low) ^ (word >> high)) & 1:
                orbit |= {current ^ mask for current in orbit}
        return orbit | {self.rotate(current) for current in orbit}


def verify(certificate):
    distance = certificate["d"]
    cap = certificate["interaction_order"]
    size = distance * distance
    assert distance == 7 and cap == 13
    syndrome = site_syndromes(distance)
    group = Symmetry(distance, syndrome)
    assert certificate["symmetry_pairs"] == group.pairs

    words = set(supports(distance, cap, syndrome))
    counts = Counter(word.bit_count() for word in words)
    assert sum(counts.values()) == certificate["words_at_cap"]
    assert counts == {7: 296, 9: 2201, 11: 12624, 13: 53139}

    # An odd-overlap logical-X cut omits all five-hit supports at cap 11.
    # The corresponding vanishing quadratic certifies infeasibility.
    logical_x = sum(
        1 << ((2 if y % 4 in (1, 2) else 1) + distance * y)
        for y in range(distance)
    )
    for word in words:
        overlap = (logical_x & word).bit_count()
        assert overlap % 2 == 1
        if word.bit_count() <= cap - 2:
            assert overlap in (1, 3)

    coefficients = {}
    for word, value in certificate["primal_orbits"]:
        assert word == group.canonical(word)
        orbit = group.orbit(word)
        assert orbit <= words and not orbit & coefficients.keys()
        coefficient = Fraction(value) / len(orbit)
        assert coefficient != 0
        coefficients.update(dict.fromkeys(orbit, coefficient))
    assert len(coefficients) == certificate["physical_term_count"]
    assert max(word.bit_count() for word in coefficients) == cap
    denominator = lcm(*(value.denominator for value in coefficients.values()))
    zero_moment = 0
    one_moments = [0] * size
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
    assert sum(map(abs, coefficients.values())) == Fraction(certificate["coupling"])

    dual = {mask: Fraction(value) for mask, value in certificate["dual_orbit_coefficients"]}
    assert len(dual) == len(certificate["dual_orbit_coefficients"])
    assert all(mask.bit_count() <= 2 and mask == group.canonical(mask) for mask in dual)
    assert dual[0] == Fraction(certificate["coupling"])
    denominator = lcm(*(value.denominator for value in dual.values()))
    monomials = {
        mask: int(dual.get(group.canonical(mask), 0) * denominator)
        for degree in (0, 1, 2)
        for indices in combinations(range(size), degree)
        for mask in [sum(1 << site for site in indices)]
    }
    for word in words:
        selected = [1 << site for site in sites(word)]
        value = monomials[0]
        value += sum(monomials[bit] for bit in selected)
        value += sum(monomials[a | b] for a, b in combinations(selected, 2))
        assert abs(value) <= denominator
    return {
        "distance": distance,
        "minimum_interaction_order": cap,
        "optimal_normalized_coupling": str(dual[0]),
        "verified_native_terms": len(coefficients),
        "verified_logical_Z_supports": dict(sorted(counts.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "certificate", type=Path, nargs="?",
        default=Path(__file__).with_name("certified_7_13.json"),
    )
    args = parser.parse_args()
    print(json.dumps(verify(json.loads(args.certificate.read_text())), indent=2))


if __name__ == "__main__":
    main()
