"""Messreihen der README und der App. Aufruf: `python tools/uaz_make_tables.py` schreibt uaz_tables.json,
`--check` rechnet neu und vergleicht mit der Datei. Jede Reihe speichert die Werte je Zufalls-Seed, die Mediane bildet die App."""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import uaz_algorithm as A  # noqa: E402

PATH = ROOT / "uaz_tables.json"
N = 1000

RULE_CASES = [("yardsale", 0.1), ("yardsale", 0.2), ("yardsale", 0.5), ("pot", 0.2), ("unit", 0.2)]
RULE_MARKS = (10, 100, 1000, 10000)
RULE_SEEDS = tuple(range(1, 11))

WHO_F = (0.1, 0.2)
WHO_SEEDS = tuple(range(1, 41))
WHO_END = 10000

ADV_F = (0.2, 0.5)
ADV_OFFSETS = ("fair", -0.02, -0.01, 0.0, 0.01, 0.02, 0.05)     # p - p*, "fair" = p = 0,5
ADV_SEEDS = tuple(range(1, 6))
ADV_END = 20000
ADV_MID = 5000

TAX_C = (0.05, 0.1, 0.25, 0.5, 1.0)                             # chi / f^2
TAX_F = (0.05, 0.1, 0.2, 0.4)
TAX_SEEDS = (1, 2, 3)
TAX_END = 10000


def rules_case(rule: str, f: float, seed: int) -> dict:
    stand = A.simulate(N, f, 0.5, 0.0, RULE_MARKS[-1], seed, rule, RULE_MARKS)
    return {"gini": [A.gini(stand[t]) for t in RULE_MARKS], "top1": A.top_share(stand[RULE_MARKS[-1]])}


def who_case(f: float, seed: int) -> dict:
    stand = A.simulate(N, f, 0.5, 0.0, WHO_END, seed, "yardsale", (100, 1000))
    end = stand[WHO_END]
    richest = int(end.argmax())
    return {
        "corr100": A.rank_correlation(stand[100], end),
        "corr1000": A.rank_correlation(stand[1000], end),
        "stays100": int(stand[100].argmax()) == richest,
        "stays1000": int(stand[1000].argmax()) == richest,
        "was_top10": bool(A.ranks(stand[100])[richest] >= N - N // 10),
    }


def adv_p(f: float, offset) -> float:
    return 0.5 if offset == "fair" else A.threshold_p(f) + offset


def adv_case(f: float, offset, seed: int) -> dict:
    stand = A.simulate(N, f, adv_p(f, offset), 0.0, ADV_END, seed, "yardsale", (ADV_MID,))
    return {"mid": A.gini(stand[ADV_MID]), "end": A.gini(stand[ADV_END])}


def tax_case(c: float, f: float, seed: int) -> dict:
    stand = A.simulate(N, f, 0.5, c * f * f, TAX_END, seed, "yardsale")
    return {"end": A.gini(stand[TAX_END])}


def compute() -> dict:
    t0 = time.time()

    def note(label):
        print(f"{label}: {time.time() - t0:.0f} s", flush=True)

    out = {"n": N}
    out["rules"] = [{"rule": r, "f": f, "marks": list(RULE_MARKS), "runs": [rules_case(r, f, s) for s in RULE_SEEDS]} for r, f in RULE_CASES]
    note("Regeln")
    out["who"] = [{"f": f, "runs": [who_case(f, s) for s in WHO_SEEDS]} for f in WHO_F]
    note("Wer wird reich")
    out["advantage"] = [{"f": f, "rows": [{"offset": o, "p": adv_p(f, o), "runs": [adv_case(f, o, s) for s in ADV_SEEDS]} for o in ADV_OFFSETS]}
                        for f in ADV_F]
    note("Vorteil")
    out["tax"] = [{"c": c, "cells": [{"f": f, "runs": [tax_case(c, f, s) for s in TAX_SEEDS]} for f in TAX_F]} for c in TAX_C]
    note("Abgabe")
    return out


def differences(a, b, path="") -> list[str]:
    if isinstance(a, dict):
        return [d for k in sorted(set(a) | set(b)) for d in differences(a.get(k), b.get(k), f"{path}/{k}")]
    if isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b):
            return [f"{path}: Länge"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, f"{path}/{i}")]
    if isinstance(a, float):
        return [] if abs(a - b) <= 1e-9 * max(1.0, abs(a)) else [f"{path}: {a} != {b}"]
    return [] if a == b else [f"{path}: {a} != {b}"]


def main() -> None:
    result = json.loads(json.dumps(compute()))
    if "--check" in sys.argv:
        found = differences(result, json.loads(PATH.read_text(encoding="utf-8")))
        print("\n".join(found[:20]))
        print(f"GESAMT: {len(found)} Abweichungen")
        sys.exit(1 if found else 0)
    PATH.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"GESAMT: geschrieben {PATH.name}")


if __name__ == "__main__":
    main()
