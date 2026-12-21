"""Orakel: eine zweite, bewusst schlichte Fassung (Schleifen, Zufall Wert für Wert) muss dieselben Vermögen liefern,
und der Gini als Doppelsumme über alle Paare denselben Wert."""

import itertools

import numpy as np
import pytest

import uaz_algorithm as A

MASK = (1 << 64) - 1


class Scalar:
    """SplitMix64, Wert für Wert."""

    def __init__(self, seed):
        self.state = seed & MASK

    def next(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def unit(self):
        return (self.next() >> 11) / float(1 << 53)


def slow(n, f, p, chi, rounds, seed, rule):
    z = Scalar(seed)
    w = [10.0] * n
    for _ in range(rounds):
        keys = [z.next() for _ in range(n)]
        order = sorted(range(n), key=lambda i: (keys[i], i))
        draws = [z.unit() for _ in range(n // 2)]
        for j, r in enumerate(draws):
            a, b = order[j], order[n // 2 + j]
            if rule == "yardsale":
                stake = f * min(w[a], w[b])
                p_a = p if w[a] < w[b] else 1.0 - p if w[a] > w[b] else 0.5
                gain = stake if r < p_a else -stake
                w[a], w[b] = w[a] + gain, w[b] - gain
            elif rule == "pot":
                total = w[a] + w[b]
                w[a], w[b] = r * total, total - r * total
            else:
                gain = 1.0 if r < 0.5 else -1.0
                if (gain > 0 and w[b] < 1.0) or (gain < 0 and w[a] < 1.0):
                    gain = 0.0
                w[a], w[b] = w[a] + gain, w[b] - gain
        if chi:
            w = [(1.0 - chi) * x + chi * 10.0 for x in w]
    return np.array(w)


@pytest.mark.parametrize("rule, n, f, p, chi, seed", [
    ("yardsale", 20, 0.2, 0.5, 0.0, 1), ("yardsale", 21, 0.5, 0.63, 0.0, 2), ("yardsale", 30, 0.05, 0.5, 0.004, 999999),
    ("pot", 17, 0.2, 0.5, 0.0, 3), ("unit", 24, 0.2, 0.5, 0.0, 4),
])
def test_vectorised_core_equals_the_loop_version(rule, n, f, p, chi, seed):
    fast = A.simulate(n, f, p, chi, 300, seed, rule)[300]
    assert np.array_equal(fast, slow(n, f, p, chi, 300, seed, rule))


@pytest.mark.parametrize("seed", range(20))
def test_gini_equals_the_mean_absolute_difference(seed):
    z = Scalar(seed)
    n = 2 + z.next() % 12
    w = [float(z.next() % 50) for _ in range(n)]
    if sum(w) == 0:
        w[0] = 1.0
    pairs = sum(abs(a - b) for a, b in itertools.product(w, w))
    assert A.gini(np.array(w)) == pytest.approx(pairs / (2 * n * sum(w)))
