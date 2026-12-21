"""Verdikte an von Hand gesetzten Werten: jede Schwelle der Art und jede Zahl im Text."""

import pytest

import uaz_evaluation as ev


def test_number_formats_use_a_decimal_comma():
    assert ev.zahl(0.5) == "0,50" and ev.zahl(1.2345, 3) == "1,234"
    assert ev.prozent(0.927) == "93 %" and ev.prozentzahl(0.2) == "0,2 %" and ev.prozentzahl(1.0) == "1 %"


def test_verdict_main_names_gini_and_rich():
    kind, text = ev.verdict_main(0.99, 0.927, 1000, 5000, 0.5, 0.0)
    assert kind == "warning"
    assert "**0,99**" in text and "die reichsten 10 von 1000 Personen halten 93 %" in text and "Nach 5000 Runden" in text
    assert "obwohl jeder einzelne Tausch fair ist" in text


@pytest.mark.parametrize("p, chi", [(0.6, 0.0), (0.5, 0.1)])
def test_verdict_main_claims_fairness_only_for_the_fair_case(p, chi):
    assert "fair ist" not in ev.verdict_main(0.9, 0.5, 100, 100, p, chi)[1]


@pytest.mark.parametrize("gini, kind", [(0.8, "warning"), (0.79, "info"), (0.45, "info"), (0.44, "success")])
def test_verdict_main_thresholds(gini, kind):
    assert ev.verdict_main(gini, 0.5, 100, 100, 0.5, 0.0)[0] == kind


def test_verdict_rules():
    kind, text = ev.verdict_rules(0.99, 0.5, 0.52, 5000)
    assert kind == "warning" and "Anteil vom Ärmeren 0,99" in text and "teilen 0,50" in text and "Einheit 0,52" in text and "5000 Runden" in text
    kind, text = ev.verdict_rules(0.6, 0.5, 0.52, 100)                       # nicht mehr als 0,1 Abstand
    assert kind == "info" and "liegt vorn, aber noch nicht weit" in text
    kind, text = ev.verdict_rules(0.2, 0.5, 0.18, 100)                       # hinter dem Topf
    assert kind == "info" and "noch nicht vorn" in text


def test_verdict_who():
    text = ev.verdict_who(ev.WhoWins(100, 0.55, False, 0.904), 5000)[1]
    assert "Wer nach 100 Runden vorn lag, ist am Ende nicht mehr der Reichste" in text
    assert "nach 5000 Runden am reichsten" in text and "reicher als 90 %" in text and "**0,55**" in text
    assert "ist auch am Ende der Reichste" in ev.verdict_who(ev.WhoWins(100, 0.55, True, 1.0), 5000)[1]


@pytest.mark.parametrize("p, kind", [(0.5, "warning"), (0.545, "warning"), (0.55, "info"), (0.555, "info"), (0.56, "success")])
def test_verdict_advantage_around_the_threshold(p, kind):
    k, text = ev.verdict_advantage(p, 0.2, 0.7, 0.0)
    assert k == kind and "p* = **0,550**" in text and "f = 0,20" in text and "0,70" in text


def test_verdict_advantage_names_the_advantage_only_if_there_is_one():
    assert "der Vorteil reicht nicht" not in ev.verdict_advantage(0.5, 0.2, 0.9, 0.0)[1]
    assert "der Vorteil reicht nicht" in ev.verdict_advantage(0.52, 0.2, 0.9, 0.0)[1]


def test_verdict_advantage_with_tax_does_not_judge_the_threshold():
    kind, text = ev.verdict_advantage(0.5, 0.2, 0.7, 0.2)
    assert kind == "info" and "ohne Abgabe" in text


def test_verdict_tax():
    assert ev.verdict_tax(0.0, 0.2, 0.99)[0] == "info" and "0,99" in ev.verdict_tax(0.0, 0.2, 0.99)[1]
    kind, text = ev.verdict_tax(0.2, 0.2, 0.71)
    assert kind == "success" and "Abgabe 0,2 % je Runde" in text and "chi/f² = **0,050**" in text and "**0,71**" in text
    assert ev.verdict_tax(0.05, 0.5, 0.9)[0] == "warning"
