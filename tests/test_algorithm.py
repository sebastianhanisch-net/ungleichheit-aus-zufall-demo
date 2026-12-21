"""Kern an kleinen Fällen, die sich von Hand nachrechnen lassen."""

import math

import numpy as np
import pytest

import uaz_algorithm as A
import uaz_constants as C


def test_one_fair_trade_between_two_equals():
    """Zwei Personen mit je 10, f = 0,2: Einsatz 2, danach hat eine 12 und die andere 8."""
    w = A.simulate(2, 0.2, 0.5, 0.0, 1, seed=1)[1]
    assert sorted(w.tolist()) == pytest.approx([8.0, 12.0])


def test_tax_after_the_trade():
    """Derselbe Tausch mit Abgabe 10 %: aus 8 wird 0,9 * 8 + 1 = 8,2 und aus 12 wird 11,8."""
    w = A.simulate(2, 0.2, 0.5, 0.1, 1, seed=1)[1]
    assert sorted(w.tolist()) == pytest.approx([8.2, 11.8])


def test_marks_return_the_requested_states():
    states = A.simulate(10, 0.2, 0.5, 0.0, 5, seed=3, marks=(0, 2, 5, 99))
    assert sorted(states) == [0, 2, 5]
    assert np.all(states[0] == C.START)
    assert np.array_equal(states[2], A.simulate(10, 0.2, 0.5, 0.0, 2, seed=3)[2])


def test_longer_runs_continue_the_shorter_ones_across_blocks():
    """Die Würfelblöcke (256 Runden) ändern nichts an der Folge."""
    long = A.simulate(50, 0.2, 0.5, 0.0, 600, seed=4, marks=(255, 256, 257))
    for rounds in (255, 256, 257):
        assert np.array_equal(long[rounds], A.simulate(50, 0.2, 0.5, 0.0, rounds, seed=4)[rounds])


@pytest.mark.parametrize("rule", C.RULES)
def test_total_is_conserved_and_nobody_goes_negative(rule):
    w = A.simulate(101, 0.5, 0.6, 0.01, 300, seed=5, rule=rule)[300]
    assert w.sum() == pytest.approx(101 * C.START, rel=1e-9)
    assert w.min() >= 0


def test_gini_hand_values():
    assert A.gini(np.array([5.0, 5.0, 5.0])) == pytest.approx(0.0)
    assert A.gini(np.array([0.0, 0.0, 0.0, 8.0])) == pytest.approx(0.75)     # (n - 1) / n
    assert A.gini(np.array([1.0, 3.0])) == pytest.approx(0.25)
    assert A.gini(np.zeros(3)) == 0.0


def test_top_and_poor_shares():
    w = np.array([0.5] * 99 + [950.5])
    assert A.top_count(100, 0.01) == 1 and A.top_count(1000, 0.01) == 10 and A.top_count(50, 0.01) == 1
    assert A.top_share(w) == pytest.approx(950.5 / 1000.0)
    assert A.share_poor(w) == pytest.approx(0.99)


def test_lorenz_of_equal_and_unequal_wealth():
    x, y = A.lorenz(np.array([2.0, 2.0, 2.0, 2.0]), points=5)
    assert list(x) == pytest.approx([0, 0.25, 0.5, 0.75, 1]) and list(y) == pytest.approx([0, 0.25, 0.5, 0.75, 1])
    _, y = A.lorenz(np.array([0.0, 0.0, 0.0, 4.0]), points=5)
    assert list(y) == pytest.approx([0, 0, 0, 0, 1])


def test_ranks_and_rank_correlation():
    assert A.ranks(np.array([3.0, 1.0, 3.0])).tolist() == [1, 0, 2]           # Gleichstand: kleinere Nummer zuerst
    a = np.array([1.0, 2.0, 3.0, 4.0])
    assert A.rank_correlation(a, a) == pytest.approx(1.0)
    assert A.rank_correlation(a, a[::-1]) == pytest.approx(-1.0)


@pytest.mark.parametrize("f", [0.05, 0.1, 0.2, 0.5])
def test_threshold_balances_the_logarithm(f):
    p = A.threshold_p(f)
    assert p * math.log(1 + f) + (1 - p) * math.log(1 - f) == pytest.approx(0.0, abs=1e-12)
    assert 0.5 < p < 1


def test_threshold_values():
    assert [round(A.threshold_p(f), 3) for f in (0.1, 0.2, 0.5)] == [0.525, 0.55, 0.631]
