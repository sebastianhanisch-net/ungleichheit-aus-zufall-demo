"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets."""

START = 10.0                                   # Startvermögen jeder Person

F_MIN, F_MAX, F_STEP, DEFAULT_F = 0.05, 0.5, 0.05, 0.2
P_MIN, P_MAX, P_STEP, DEFAULT_P = 0.5, 0.7, 0.005, 0.5
CHI_MIN, CHI_MAX, CHI_STEP, DEFAULT_CHI = 0.0, 1.0, 0.05, 0.0      # Abgabe je Runde in Prozent
N_MIN, N_MAX, N_STEP, DEFAULT_N = 100, 2000, 100, 1000
ROUND_OPTIONS = (100, 200, 500, 1000, 2000, 5000, 10000)          # Laufzeit am Maximum (n = 2000, 10000 Runden): siehe README
DEFAULT_ROUNDS = 5000
SEED_MAX, DEFAULT_SEED = 999999, 35

EARLY_ROUND = 100                              # „früh" im Experiment „Wer wird reich?"

RULES = ("yardsale", "pot", "unit")
RULE_NAMES = {"yardsale": "Anteil vom Ärmeren", "pot": "Topf zufällig teilen", "unit": "Feste Einheit"}
RULE_COLORS = {"yardsale": "#b8452e", "pot": "#2F6B65", "unit": "#4c78a8"}
F_COLORS = {0.05: "#4c78a8", 0.1: "#2F6B65", 0.2: "#c78a2c", 0.4: "#b8452e", 0.5: "#b8452e"}

PRESETS = {
    "Faire Münze (Standard)": {"f": DEFAULT_F, "p": 0.5, "chi": 0.0, "n": DEFAULT_N, "rounds": DEFAULT_ROUNDS, "seed": DEFAULT_SEED},
    "Hohe Einsätze": {"f": 0.5, "p": 0.5, "chi": 0.0, "n": DEFAULT_N, "rounds": DEFAULT_ROUNDS, "seed": DEFAULT_SEED},
    "Kleine Einsätze": {"f": 0.05, "p": 0.5, "chi": 0.0, "n": DEFAULT_N, "rounds": DEFAULT_ROUNDS, "seed": DEFAULT_SEED},
    "Vorteil für den Ärmeren": {"f": DEFAULT_F, "p": 0.6, "chi": 0.0, "n": DEFAULT_N, "rounds": DEFAULT_ROUNDS, "seed": DEFAULT_SEED},
    "Kleine Abgabe": {"f": DEFAULT_F, "p": 0.5, "chi": 0.2, "n": DEFAULT_N, "rounds": DEFAULT_ROUNDS, "seed": DEFAULT_SEED},
}
PRESET_HELP = {
    "Faire Münze (Standard)": "Einsatz ist ein Fünftel des Vermögens des Ärmeren, beide gewinnen gleich oft, keine Abgabe.",
    "Hohe Einsätze": "Einsatz ist die Hälfte des Vermögens des Ärmeren.",
    "Kleine Einsätze": "Einsatz ist ein Zwanzigstel des Vermögens des Ärmeren: die Ballung dauert länger.",
    "Vorteil für den Ärmeren": "Der Ärmere gewinnt in 60 von 100 Fällen.",
    "Kleine Abgabe": "Je Runde wird 0,2 % jedes Vermögens eingezogen und gleich verteilt.",
}
