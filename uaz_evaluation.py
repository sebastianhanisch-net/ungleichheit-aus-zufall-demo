"""Kennzahlen, Verdikt-Texte (reine Funktionen) und die Auswertung der gespeicherten Messreihen."""

import json
import math
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import numpy as np

import uaz_algorithm as A
import uaz_constants as C

TABLES_PATH = Path(__file__).resolve().parent / "uaz_tables.json"


def zahl(x: float, digits: int = 2) -> str:
    """Zahl mit Dezimalkomma."""
    return f"{x:.{digits}f}".replace(".", ",")


def prozent(share: float, digits: int = 0) -> str:
    return f"{zahl(100 * share, digits)} %"


def prozentzahl(percent: float) -> str:
    """Eine Zahl, die schon in Prozent ist, ohne überflüssige Nullen (0,2 %, 0,05 %, 1 %)."""
    return f"{percent:g} %".replace(".", ",")


@dataclass(frozen=True)
class Settings:
    f: float = C.DEFAULT_F
    p: float = C.DEFAULT_P
    chi: float = C.DEFAULT_CHI     # Abgabe je Runde in Prozent
    n: int = C.DEFAULT_N
    rounds: int = C.DEFAULT_ROUNDS
    seed: int = C.DEFAULT_SEED


def early_round(rounds: int) -> int:
    """Der „frühe" Zeitpunkt: Runde 100, bei kurzen Läufen ein Zehntel der Runden."""
    return min(C.EARLY_ROUND, max(1, rounds // 10))


def checkpoints(rounds: int) -> list[int]:
    """Runden, an denen der Verlauf festgehalten wird: 0, dann in gleichen Schritten auf der logarithmischen Achse."""
    marks = {0, rounds, early_round(rounds)}
    k = 0
    while (t := int(10 ** (k / 8) + 0.5)) < rounds:
        marks.add(t)
        k += 1
    return sorted(marks)


@dataclass(frozen=True)
class Analysis:
    settings: Settings
    marks: tuple[int, ...]
    ginis: tuple[float, ...]
    curves: tuple[tuple[float, ...], ...]   # Lorenzkurve je Zeitpunkt
    wealth: np.ndarray                      # Vermögen am Ende
    early: np.ndarray                       # Vermögen zum frühen Zeitpunkt
    gini: float
    top1: float
    poor: float


def analyse(s: Settings) -> Analysis:
    marks = checkpoints(s.rounds)
    states = A.simulate(s.n, s.f, s.p, s.chi / 100.0, s.rounds, s.seed, "yardsale", marks)
    wealth = states[s.rounds]
    return Analysis(
        s, tuple(marks), tuple(A.gini(states[m]) for m in marks), tuple(tuple(A.lorenz(states[m])[1]) for m in marks),
        wealth, states[early_round(s.rounds)], A.gini(wealth), A.top_share(wealth), A.share_poor(wealth))


def compare_rules(f: float, n: int, rounds: int, seed: int) -> tuple[list[int], dict[str, list[float]], dict[str, float]]:
    """Die drei Regeln mit demselben Zufalls-Seed, fair und ohne Abgabe: (Zeitpunkte, Gini-Verläufe, Anteil der reichsten 1 % am Ende)."""
    marks = checkpoints(rounds)
    curves, top = {}, {}
    for rule in C.RULES:
        states = A.simulate(n, f, 0.5, 0.0, rounds, seed, rule, marks)
        curves[rule] = [A.gini(states[m]) for m in marks]
        top[rule] = A.top_share(states[rounds])
    return marks, curves, top


@dataclass(frozen=True)
class WhoWins:
    early_at: int
    correlation: float
    early_richest_still: bool
    final_richest_early_percentile: float    # Anteil der Personen, die zum frühen Zeitpunkt ärmer waren als der spätere Reichste


def who_wins(a: Analysis) -> WhoWins:
    richest = int(a.wealth.argmax())
    n = len(a.wealth)
    return WhoWins(early_round(a.settings.rounds), A.rank_correlation(a.early, a.wealth), int(a.early.argmax()) == richest,
                   float(A.ranks(a.early)[richest]) / (n - 1))


# --- Verdikte -------------------------------------------------------------------------------------------------------------------------

def verdict_main(gini: float, top1: float, n: int, rounds: int, p: float, chi: float) -> tuple[str, str]:
    rich = A.top_count(n, 0.01)
    head = f"Nach {rounds} Runden liegt der Gini bei **{zahl(gini)}**; die reichsten {rich} von {n} Personen halten {prozent(top1)} des Vermögens."
    if gini >= 0.8:
        kind = "warning"
        if p == 0.5 and chi == 0:
            head += " Und das, obwohl jeder einzelne Tausch fair ist."
    elif gini >= 0.45:
        kind = "info"
    else:
        kind = "success"
    return kind, head


def verdict_rules(yardsale: float, pot: float, unit: float, rounds: int) -> tuple[str, str]:
    values = (f"Anteil vom Ärmeren {zahl(yardsale)}, Topf zufällig teilen {zahl(pot)}, feste Einheit {zahl(unit)}")
    text = f"Gini nach {rounds} Runden, gleicher Start, faire Münze, keine Abgabe: {values}."
    if yardsale > max(pot, unit) + 0.1:
        return "warning", text + " Von diesen drei Regeln ballt sich das Vermögen hier am stärksten, wenn sich der Einsatz nach der ärmeren Person richtet."
    if yardsale >= max(pot, unit):
        return "info", text + " Die Regel mit dem Anteil vom Ärmeren liegt vorn, aber noch nicht weit."
    return "info", text + " Nach so wenigen Runden liegt die Regel mit dem Anteil vom Ärmeren noch nicht vorn: die Ballung braucht Zeit."


def verdict_who(w: WhoWins, rounds: int) -> tuple[str, str]:
    stays = ("ist auch am Ende der Reichste" if w.early_richest_still else "ist am Ende nicht mehr der Reichste")
    text = (f"Wer nach {w.early_at} Runden vorn lag, {stays}. Die Person, die nach {rounds} Runden am reichsten ist, war damals reicher als "
            f"{prozent(w.final_richest_early_percentile)} der anderen. Rangkorrelation zwischen beiden Zeitpunkten: **{zahl(w.correlation)}**.")
    return "info", text


def verdict_advantage(p: float, f: float, gini: float, chi: float) -> tuple[str, str]:
    pstar = A.threshold_p(f)
    head = f"Schwelle für f = {zahl(f)}: p* = **{zahl(pstar, 3)}**. Eingestellt ist p = {zahl(p, 3)}; Gini am Ende {zahl(gini)}."
    if chi > 0:
        return "info", head + " Die Schwelle gilt für den Fall ohne Abgabe. Mit Abgabe liegt der Gini niedriger als ohne; wie viel, hängt vor allem von chi/f² ab."
    if p < pstar - 0.005:
        short = ", der Vorteil reicht nicht" if p > 0.5 else ""
        return "warning", head + f" p liegt unter der Schwelle: ein sehr armes Vermögen schrumpft im typischen Verlauf weiter{short}."
    if p <= pstar + 0.005:
        return "info", head + " p liegt an der Schwelle: nach endlich vielen Runden ist dort nichts entschieden."
    return "success", head + " p liegt über der Schwelle: ein sehr armes Vermögen wächst im typischen Verlauf auf lange Sicht wieder."


def verdict_tax(chi: float, f: float, gini: float) -> tuple[str, str]:
    if chi <= 0:
        return "info", f"Ohne Abgabe: Gini am Ende {zahl(gini)}. Stellen Sie links eine Abgabe je Runde ein."
    ratio = chi / 100.0 / (f * f)
    text = (f"Abgabe {prozentzahl(chi)} je Runde bei Einsatzanteil f = {zahl(f)}, das ist chi/f² = **{zahl(ratio, 3)}**. Gini am Ende: **{zahl(gini)}**.")
    return ("success" if gini < 0.8 else "warning"), text


# --- Gespeicherte Messreihen -----------------------------------------------------------------------------------------------------------

def load_tables() -> dict:
    return json.loads(TABLES_PATH.read_text(encoding="utf-8"))


def rule_rows(tables: dict) -> list[dict]:
    """Je Regel und f: Median des Gini an den Zeitpunkten und Median des Anteils der reichsten 1 %."""
    rows = []
    for case in tables["rules"]:
        runs = case["runs"]
        rows.append({"rule": case["rule"], "f": case["f"], "marks": case["marks"],
                     "gini": [median(r["gini"][i] for r in runs) for i in range(len(case["marks"]))],
                     "top1": median(r["top1"] for r in runs)})
    return rows


def who_rows(tables: dict) -> list[dict]:
    rows = []
    for case in tables["who"]:
        runs = case["runs"]
        rows.append({"f": case["f"], "runs": len(runs), "corr100": median(r["corr100"] for r in runs), "corr1000": median(r["corr1000"] for r in runs),
                     "stays100": sum(r["stays100"] for r in runs), "stays1000": sum(r["stays1000"] for r in runs),
                     "was_top10": sum(r["was_top10"] for r in runs)})
    return rows


def advantage_rows(tables: dict) -> list[dict]:
    return [{"f": case["f"], "rows": [{"offset": row["offset"], "p": row["p"], "mid": median(r["mid"] for r in row["runs"]),
                                       "end": median(r["end"] for r in row["runs"])} for row in case["rows"]]}
            for case in tables["advantage"]]


def tax_rows(tables: dict) -> list[dict]:
    return [{"c": line["c"], "cells": {cell["f"]: median(r["end"] for r in cell["runs"]) for cell in line["cells"]}} for line in tables["tax"]]


def tax_spread(rows: list[dict], fs) -> float:
    """Größte Spannweite des Gini zwischen den Einsatzanteilen `fs` bei gleichem chi/f²."""
    return max(max(row["cells"][f] for f in fs) - min(row["cells"][f] for f in fs) for row in rows)


def finite(x: float) -> bool:
    return not (math.isnan(x) or math.isinf(x))
