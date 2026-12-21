"""Randfälle (DEMO-PLAYBOOK §12): kleinste Gruppen, Gleichstände, Grenzen."""

import numpy as np
import pytest

import uaz_algorithm as A
import uaz_constants as C
import uaz_evaluation as ev


def test_odd_group_leaves_one_person_out_each_round():
    w = A.simulate(3, 0.2, 0.5, 0.0, 1, seed=2)[1]
    assert sorted(w.tolist()) == pytest.approx([8.0, 10.0, 12.0])


def test_a_single_person_never_changes():
    assert A.simulate(1, 0.2, 0.5, 0.0, 10, seed=2)[10].tolist() == [C.START]


def test_zero_rounds_return_the_start():
    assert np.all(A.simulate(4, 0.2, 0.5, 0.0, 0, seed=2)[0] == C.START)


def test_equal_wealth_uses_a_fair_coin_whatever_p_says():
    """Bei Gleichstand gibt es keine ärmere Person: das Ergebnis der ersten Runde hängt nicht von p ab."""
    assert np.array_equal(A.simulate(20, 0.2, 0.5, 0.0, 1, seed=9)[1], A.simulate(20, 0.2, 0.7, 0.0, 1, seed=9)[1])


def test_unit_rule_never_takes_from_the_empty_pocket():
    w = A.simulate(20, 0.2, 0.5, 0.0, 2000, seed=1, rule="unit")[2000]
    assert w.min() >= 0 and np.all(w == np.round(w))


def test_unknown_rule():
    with pytest.raises(ValueError):
        A.simulate(4, 0.2, 0.5, 0.0, 1, seed=1, rule="other")


@pytest.mark.parametrize("rounds, early", [(100, 10), (200, 20), (1000, 100), (10000, 100), (1, 1)])
def test_early_round(rounds, early):
    assert ev.early_round(rounds) == early


@pytest.mark.parametrize("rounds", C.ROUND_OPTIONS)
def test_checkpoints_start_end_and_early(rounds):
    marks = ev.checkpoints(rounds)
    assert marks[0] == 0 and marks[-1] == rounds and ev.early_round(rounds) in marks
    assert marks == sorted(set(marks)) and len(marks) <= 40


def test_extreme_settings_of_the_sliders():
    s = ev.Settings(C.F_MAX, C.P_MAX, C.CHI_MAX, C.N_MIN, C.ROUND_OPTIONS[0], C.SEED_MAX)
    a = ev.analyse(s)
    assert ev.finite(a.gini) and 0 <= a.gini <= 1 and 0 <= a.top1 <= 1 and 0 <= a.poor <= 1
    w = ev.who_wins(a)
    assert -1 <= w.correlation <= 1 and 0 <= w.final_richest_early_percentile <= 1
