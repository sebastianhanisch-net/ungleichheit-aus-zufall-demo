"""Kern der Demo (nur numpy): Tauschrunden unter n Personen und die Maße dazu.

Eine Runde: zufällige Paarbildung (bei ungerader Zahl setzt eine Person aus), jedes Paar handelt einmal nach der Regel,
danach ggf. die Abgabe. Zufallsverbrauch je Runde: n Werte für die Paarbildung, dann n // 2 für die Ausgänge.

Alle Rechenschritte sind elementweise (kein Mittelwert, keine Summe in der Schleife): bei gleichem Zufalls-Seed sind die
Vermögen auf jeder Plattform bitgleich."""

import math

import numpy as np

import uaz_constants as C
from uaz_rng import Stream, to_unit

_BLOCK = 256                                   # so viele Runden werden auf einmal gewürfelt


def simulate(n: int, f: float, p: float, chi: float, rounds: int, seed: int, rule: str = "yardsale", marks=()) -> dict[int, np.ndarray]:
    """Vermögen nach den Runden in `marks` (und nach `rounds`). `chi` ist der Anteil je Runde (0.002 = 0,2 %).

    Regeln: "yardsale" (Einsatz f mal Vermögen des Ärmeren, der Ärmere gewinnt mit Wahrscheinlichkeit p),
    "pot" (beide Vermögen in einen Topf, zufällig geteilt), "unit" (eine Einheit, faire Münze, niemand wird negativ)."""
    if rule not in C.RULES:
        raise ValueError(f"unbekannte Regel {rule!r}")
    wealth = np.full(n, C.START)
    half = n // 2
    wanted = sorted({m for m in marks if 0 <= m <= rounds} | {rounds})
    out: dict[int, np.ndarray] = {0: wealth.copy()} if 0 in wanted else {}
    stream = Stream(seed)
    done = 0
    while done < rounds:
        block = min(_BLOCK, rounds - done)
        values = stream.u64(block * (n + half)).reshape(block, n + half)
        order = np.argsort(values[:, :n], axis=1, kind="stable")
        draws = to_unit(values[:, n:])
        for i in range(block):
            a, b = order[i, :half], order[i, half:2 * half]
            r = draws[i]
            wa, wb = wealth[a], wealth[b]
            if rule == "yardsale":
                stake = f * np.minimum(wa, wb)
                p_a = np.where(wa < wb, p, np.where(wa > wb, 1.0 - p, 0.5))
                gain = np.where(r < p_a, stake, -stake)
                wealth[a], wealth[b] = wa + gain, wb - gain
            elif rule == "pot":
                total = wa + wb
                share = r * total
                wealth[a], wealth[b] = share, total - share
            else:
                gain = np.where(r < 0.5, 1.0, -1.0)
                gain = np.where((gain > 0) & (wb < 1.0), 0.0, gain)
                gain = np.where((gain < 0) & (wa < 1.0), 0.0, gain)
                wealth[a], wealth[b] = wa + gain, wb - gain
            if chi:
                # Die Gesamtmenge bleibt n * START, also ist der Kopfanteil der Abgabe chi * START.
                wealth = (1.0 - chi) * wealth + chi * C.START
            done += 1
            if done in wanted:
                out[done] = wealth.copy()
    return out


def gini(wealth: np.ndarray) -> float:
    """0 = alle gleich, (n - 1) / n = eine Person hat alles."""
    s = np.sort(wealth)
    n = len(s)
    total = float(s.sum())
    if total <= 0:
        return 0.0
    return float(np.dot(2.0 * np.arange(1, n + 1) - n - 1, s) / (n * total))


def top_count(n: int, share: float) -> int:
    """Zahl der Personen, die der obere Anteil `share` meint (mindestens eine)."""
    return max(1, int(n * share + 0.5))


def top_share(wealth: np.ndarray, share: float = 0.01) -> float:
    """Anteil am Gesamtvermögen, den die reichsten `share` der Personen halten."""
    total = float(wealth.sum())
    return float(np.sort(wealth)[-top_count(len(wealth), share):].sum() / total) if total > 0 else 0.0


def share_poor(wealth: np.ndarray, limit: float = C.START / 10) -> float:
    """Anteil der Personen mit weniger als `limit`."""
    return float(np.mean(wealth < limit))


def lorenz(wealth: np.ndarray, points: int = 101) -> tuple[np.ndarray, np.ndarray]:
    """Lorenzkurve an `points` Stellen: (Anteil der Ärmsten, Anteil am Vermögen)."""
    s = np.sort(wealth)
    cum = np.concatenate([[0.0], np.cumsum(s)])
    cum /= cum[-1]
    x = np.linspace(0.0, 1.0, points)
    return x, np.interp(x, np.linspace(0.0, 1.0, len(cum)), cum)


def ranks(values: np.ndarray) -> np.ndarray:
    """Rang 0 = kleinster Wert; bei Gleichstand entscheidet die Personennummer."""
    r = np.empty(len(values), dtype=np.int64)
    r[np.argsort(values, kind="stable")] = np.arange(len(values))
    return r


def rank_correlation(a: np.ndarray, b: np.ndarray) -> float:
    """Korrelation der Ränge (Spearman, Gleichstände nach Personennummer)."""
    return float(np.corrcoef(ranks(a), ranks(b))[0, 1])


def threshold_p(f: float) -> float:
    """Gewinnchance p*, bei der der Logarithmus eines sehr armen Vermögens im Mittel weder wächst noch fällt:
    p ln(1 + f) + (1 - p) ln(1 - f) = 0."""
    return math.log(1.0 / (1.0 - f)) / math.log((1.0 + f) / (1.0 - f))
