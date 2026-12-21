"""Jede Zahl der README: aus den gespeicherten Messreihen gebildet, und eine Stichprobe der Läufe neu gerechnet."""

import pytest

import uaz_algorithm as A
import uaz_evaluation as ev
import uaz_presets  # noqa: F401  (Importpfad der App)
from tools import uaz_make_tables as M

T = ev.load_tables()


def r2(x):
    """Wie in App und README gerundet (zwei Stellen)."""
    return float(f"{x:.2f}")


def test_stored_rule_runs_are_reproduced():
    for case in T["rules"]:
        fresh = M.rules_case(case["rule"], case["f"], M.RULE_SEEDS[0])
        assert fresh["gini"] == pytest.approx(case["runs"][0]["gini"], abs=1e-9)
        assert fresh["top1"] == pytest.approx(case["runs"][0]["top1"], abs=1e-9)


def test_stored_who_tax_and_advantage_runs_are_reproduced():
    who = M.who_case(0.2, 7)
    stored = T["who"][1]["runs"][6]
    assert who["corr100"] == pytest.approx(stored["corr100"], abs=1e-9) and who["was_top10"] == stored["was_top10"]
    assert M.tax_case(0.25, 0.2, 2)["end"] == pytest.approx(T["tax"][2]["cells"][2]["runs"][1]["end"], abs=1e-9)
    assert M.adv_case(0.2, 0.01, 1)["mid"] == pytest.approx(T["advantage"][0]["rows"][4]["runs"][0]["mid"], abs=1e-9)


def test_table_rules():
    rows = {(r["rule"], r["f"]): r for r in ev.rule_rows(T)}
    expected = {("yardsale", 0.1): ([0.16, 0.42, 0.81, 0.97], 56), ("yardsale", 0.2): ([0.30, 0.66, 0.94, 0.99], 93),
                ("yardsale", 0.5): ([0.60, 0.91, 0.99, 1.00], 100), ("pot", 0.2): ([0.50, 0.50, 0.51, 0.50], 6),
                ("unit", 0.2): ([0.18, 0.42, 0.52, 0.52], 6)}
    for key, (gini, top) in expected.items():
        assert [r2(g) for g in rows[key]["gini"]] == gini, key
        assert round(100 * rows[key]["top1"]) == top, key


def test_table_who_gets_rich():
    a, b = ev.who_rows(T)
    assert (r2(a["corr100"]), r2(a["corr1000"]), a["stays100"], a["stays1000"], a["was_top10"], a["runs"]) == (0.36, 0.73, 0, 4, 8, 40)
    assert (r2(b["corr100"]), r2(b["corr1000"]), b["stays100"], b["stays1000"], b["was_top10"], b["runs"]) == (0.55, 0.88, 1, 3, 22, 40)


def test_table_advantage():
    f02, f05 = ev.advantage_rows(T)
    assert [r2(r["end"]) for r in f02["rows"]] == [1.00, 0.99, 0.99, 0.98, 0.88, 0.74, 0.50]
    assert [r2(r["end"]) for r in f05["rows"]] == [1.00, 1.00, 1.00, 0.99, 0.96, 0.90, 0.73]
    assert [r2(r["mid"]) for r in f02["rows"]] == [0.99, 0.97, 0.96, 0.93, 0.86, 0.74, 0.50]
    assert [r2(r["mid"]) for r in f05["rows"]] == [1.00, 0.99, 0.99, 0.98, 0.96, 0.90, 0.73]
    assert [round(A.threshold_p(f), 3) for f in (0.2, 0.5)] == [0.550, 0.631]


def test_table_tax():
    rows = ev.tax_rows(T)
    table = [[r2(row["cells"][f]) for f in M.TAX_F] for row in rows]
    assert table == [[0.70, 0.71, 0.71, 0.71], [0.61, 0.61, 0.61, 0.61], [0.47, 0.48, 0.48, 0.47], [0.38, 0.38, 0.38, 0.37],
                     [0.30, 0.30, 0.29, 0.27]]
    assert ev.tax_spread(rows[:4], M.TAX_F) < 0.012              # bis chi/f² = 0,5: alle f höchstens 0,012 auseinander
    assert ev.tax_spread(rows, (0.05, 0.1, 0.2)) < 0.007         # f bis 0,2: höchstens 0,007, auch bei chi/f² = 1
    assert ev.tax_spread(rows, M.TAX_F) < 0.027                  # insgesamt
