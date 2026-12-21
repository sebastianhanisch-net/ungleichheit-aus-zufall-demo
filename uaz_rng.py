"""Zufallsquelle SplitMix64, blockweise (zählerbasiert): gleicher Zufalls-Seed, gleiche Folge auf jeder Plattform.

Der k-te Wert ist mix(seed + k * Gamma); `u64(n)` liefert die nächsten n Werte. Die Tests vergleichen die Folge mit einer
unabhängig geschriebenen Fassung, die Wert für Wert zählt (tests/test_oracle_ungleichheit.py)."""

import numpy as np

GAMMA = np.uint64(0x9E3779B97F4A7C15)
MIX1, MIX2 = np.uint64(0xBF58476D1CE4E5B9), np.uint64(0x94D049BB133111EB)
MASK = (1 << 64) - 1


class Stream:
    def __init__(self, seed: int):
        self.seed = np.uint64(seed & MASK)
        self.used = 0

    def u64(self, n: int) -> np.ndarray:
        k = np.arange(self.used + 1, self.used + n + 1, dtype=np.uint64)
        self.used += n
        with np.errstate(over="ignore"):
            z = self.seed + k * GAMMA
            z = (z ^ (z >> np.uint64(30))) * MIX1
            z = (z ^ (z >> np.uint64(27))) * MIX2
        return z ^ (z >> np.uint64(31))


def to_unit(values: np.ndarray) -> np.ndarray:
    """Gleichverteilt in [0, 1) mit 53 Bit."""
    return (values >> np.uint64(11)).astype(np.float64) / float(1 << 53)
