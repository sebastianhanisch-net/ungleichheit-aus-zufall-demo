"""Ungleichheit aus Zufall – wenn faire Tausche fast alles bei wenigen sammeln
Sebastian Hanisch - Operations Research und Machine Learning

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import uaz_algorithm as A
import uaz_constants as C
import uaz_evaluation as ev
from uaz_layout import dunkles_design, kopf_css
from uaz_pdf_export import build_pdf
from uaz_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from uaz_visualization import build_advantage, build_gini_lines, build_lorenz, build_ranks, build_tax

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Ungleichheit aus Zufall – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner="Handle die Runden durch ...", max_entries=8)
def _analysis(settings):
    return ev.analyse(settings)


@st.cache_data(show_spinner="Vergleiche die drei Regeln ...", max_entries=8)
def _rules(f, n, rounds, seed):
    return ev.compare_rules(f, n, rounds, seed)


@st.cache_data(show_spinner=False)
def _tables():
    return ev.load_tables()


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in uaz_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🪙 Ungleichheit aus Zufall – wenn faire Tausche fast alles bei wenigen sammeln")
st.markdown(
    """
Alle starten mit **gleich viel**, niemand ist klüger oder fleißiger, und in der Grundeinstellung ist jeder **Tausch fair**: eine Münze
entscheidet, wer den Einsatz bekommt. Trotzdem kann am Ende fast das ganze Vermögen bei wenigen liegen. Hier lässt sich ausprobieren, **woran das hängt**
und **was dagegen hilft**. Wer zuerst ohne Fachwörter lesen will, öffnet **💬 In einfachen Worten**. Die Formeln stehen im Expander **📐 Mathematische Formulierung** ganz unten.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/ungleichheit-aus-zufall-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Stellen Sie sich viele Menschen vor, die alle gleich viele Spielmarken haben. Immer wieder werden sie per Los zu Paaren zusammengestellt, und eine Münze entscheidet, wer den Einsatz bekommt. Der Einsatz ist ein fester Anteil dessen, was die **ärmere** Person besitzt. Jedes einzelne Spiel ist fair, und trotzdem gehört nach vielen Runden fast alles wenigen.

Der Grund: Wer als ärmere Person einen Anteil verliert und beim nächsten Mal denselben Anteil gewinnt, hat weniger als vorher, weil sich der Gewinn auf einen kleineren Betrag bezieht. Die Demo zeigt das, vergleicht andere Tauschregeln und probiert aus, was eine Abgabe oder ein Vorteil für die ärmere Person daran ändern. Es ist ein Spielzeugmodell und keine Aussage über echte Vermögen.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/ungleichheit-aus-zufall-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert der Tausch", expanded=True):
    st.markdown(
        f"""
* Jede Person beginnt mit **{ev.zahl(C.START, 0)} Einheiten**.
* In jeder **Runde** werden alle zufällig zu Paaren gelost; jedes Paar handelt einmal.
* Der **Einsatz** ist ein fester Anteil **f** des Vermögens der **ärmeren** der beiden Personen. Eine Münze entscheidet, wer ihn bekommt.
* Niemand kann ins Minus geraten, und die Summe aller Vermögen bleibt gleich.

Der **Gini-Koeffizient** fasst die Ungleichheit in einer Zahl zusammen: 0 heißt, alle haben gleich viel; nahe 1 heißt, sehr wenige haben fast alles.
"""
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Tausch**")
    f = st.slider("Einsatzanteil f", *bounds("f_slider"), step=C.F_STEP, key="f_slider",
                  help="Anteil am Vermögen der ärmeren Person, um den gespielt wird.")
    p = st.slider("Gewinnchance der ärmeren Person p", *bounds("p_slider"), step=C.P_STEP, format="%.3f", key="p_slider",
                  help="0,5 ist eine faire Münze. Darüber gewinnt die ärmere Person öfter als die reichere.")
    st.markdown("**Abgabe**")
    chi = st.slider("Abgabe je Runde (%)", *bounds("chi_slider"), step=C.CHI_STEP, format="%.2f", key="chi_slider",
                    help="Dieser Anteil jedes Vermögens wird nach jeder Runde eingezogen und zu gleichen Teilen zurückverteilt.")
    st.markdown("**Gruppe**")
    n = st.slider("Personen", *bounds("n_slider"), step=C.N_STEP, key="n_slider")
    rounds = st.select_slider("Runden", options=list(C.ROUND_OPTIONS), key="rounds_slider")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neuen Zufalls-Seed ziehen", width="stretch", on_click=randomize_seed)

sync_query_params({"f_slider": f, "p_slider": p, "chi_slider": chi, "n_slider": int(n), "rounds_slider": int(rounds), "seed_input": int(seed)})

settings = ev.Settings(float(f), float(p), float(chi), int(n), int(rounds), int(seed))
a = _analysis(settings)
tables = _tables()

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
m1, m2, m3 = st.columns(3)
m1.metric("Gini am Ende", ev.zahl(a.gini), delta="Start: 0,00", delta_color="off")
m2.metric("Anteil der reichsten 1 %", ev.prozent(a.top1), delta="Start: 1 %", delta_color="off")
m3.metric("Weniger als 1 Einheit", ev.prozent(a.poor), delta="Start: 0 %", delta_color="off")
main_kind, main_text = ev.verdict_main(a.gini, a.top1, settings.n, settings.rounds, settings.p, settings.chi)
getattr(st, main_kind)(main_text)

left, right = st.columns(2)
with left:
    st.plotly_chart(build_lorenz(a.marks, a.curves, a.ginis), width="stretch", key="lorenz_chart")
    st.caption("Lorenzkurve: Je weiter sie unter der gestrichelten Linie hängt, desto ungleicher. „▶ Abspielen“ zeigt die Entwicklung.")
with right:
    st.markdown("**Gini über die Runden**")
    st.plotly_chart(build_gini_lines(a.marks, {"yardsale": a.ginis}, C.RULE_NAMES, C.RULE_COLORS, 420), width="stretch", key="gini_chart")
    st.caption("Die Runden-Achse ist logarithmisch.")

verdicts = [("Ergebnis", main_text)]

# --- Experiment 1 ----------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Drei Regeln, gleicher Start")
st.markdown(
    "Derselbe Zufall, drei Arten zu tauschen, jeweils mit fairer Münze und ohne Abgabe: **Anteil vom Ärmeren** (die Regel von oben), "
    "**Topf zufällig teilen** (beide legen alles zusammen und teilen zufällig) und **feste Einheit** (es geht immer um genau eine Einheit; "
    "wer keine mehr hat, verliert nichts)."
)
marks, curves, top = _rules(settings.f, settings.n, settings.rounds, settings.seed)
st.plotly_chart(build_gini_lines(marks, curves, C.RULE_NAMES, C.RULE_COLORS), width="stretch", key="rules_chart")
kind, text = ev.verdict_rules(curves["yardsale"][-1], curves["pot"][-1], curves["unit"][-1], settings.rounds)
getattr(st, kind)(text)
verdicts.append(("Drei Regeln", text))
with st.expander("Gemessen über 10 Zufalls-Seeds (1000 Personen, Median)"):
    rows = ev.rule_rows(tables)
    st.dataframe(
        [{"Regel": C.RULE_NAMES[r["rule"]] + (f" (f = {ev.zahl(r['f'])})" if r["rule"] == "yardsale" else ""),
          **{f"nach {m} Runden": ev.zahl(g) for m, g in zip(r["marks"], r["gini"])},
          "reichste 1 % am Ende": ev.prozent(r["top1"])} for r in rows],
        hide_index=True, width="stretch")

# --- Experiment 2 ----------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Wer wird reich?")
w = ev.who_wins(a)
st.markdown(f"Jeder Punkt ist eine Person: ihr Rang nach {w.early_at} Runden gegen ihren Rang am Ende. Stünde die Reihenfolge früh fest, "
            "lägen alle Punkte auf der Diagonalen.")
st.plotly_chart(build_ranks(a.early, a.wealth, w.early_at), width="stretch", key="rank_chart")
kind, text = ev.verdict_who(w, settings.rounds)
getattr(st, kind)(text)
verdicts.append(("Wer wird reich", text))
with st.expander("Gemessen über 40 Zufalls-Seeds (1000 Personen, 10000 Runden, faire Münze, ohne Abgabe)"):
    st.dataframe(
        [{"f": ev.zahl(r["f"]), "Rangkorrelation Runde 100 – Ende (Median)": ev.zahl(r["corr100"]),
          "Rangkorrelation Runde 1000 – Ende (Median)": ev.zahl(r["corr1000"]),
          "Reichster aus Runde 100 bleibt es": f"{r['stays100']} von {r['runs']}",
          "Reichster aus Runde 1000 bleibt es": f"{r['stays1000']} von {r['runs']}",
          "Späterer Reichster war in Runde 100 unter den oberen 10 %": f"{r['was_top10']} von {r['runs']}"} for r in ev.who_rows(tables)],
        hide_index=True, width="stretch")
    st.caption("Zum Vergleich: Würde man blind raten, träfe „unter den oberen 10 %“ im Mittel 4 von 40 Fällen.")

# --- Experiment 3 ----------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Hilft ein Vorteil für die ärmere Person?")
st.markdown(
    "Gewinnt die ärmere Person öfter, müsste das die Ballung bremsen. Es gibt eine **Schwelle p\\***: erst darüber wächst ein sehr armes "
    "Vermögen im typischen Verlauf auf lange Sicht wieder (Herleitung unten). Sie steigt mit dem Einsatzanteil."
)
kind, text = ev.verdict_advantage(settings.p, settings.f, a.gini, settings.chi)
getattr(st, kind)(text)
verdicts.append(("Vorteil für die ärmere Person", text))
pstar = A.threshold_p(settings.f)
current = (settings.p - pstar, a.gini) if (settings.chi == 0 and settings.f in (0.2, 0.5) and settings.rounds == 5000
                                           and settings.n == 1000) else None
st.plotly_chart(build_advantage(ev.advantage_rows(tables), current), width="stretch", key="advantage_chart")
st.caption("Gespeicherte Messreihe: 1000 Personen, Median über 5 Zufalls-Seeds; durchgezogen nach 5000 Runden, gepunktet nach 20000. "
           "Die senkrechte Linie ist die Schwelle. Ihre Einstellung erscheint als Ring bei 1000 Personen, 5000 Runden, ohne Abgabe und "
           "f = 0,2 oder 0,5, und nur, wenn p höchstens 0,03 unter und 0,06 über der Schwelle liegt.")

# --- Experiment 4 ----------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🔬 Hilft eine kleine Abgabe?")
st.markdown(
    "Nach jeder Runde wird ein kleiner Anteil jedes Vermögens eingezogen und zu gleichen Teilen verteilt. In der Messreihe kommt es vor "
    "allem auf **chi/f²** an: die Abgabe geteilt durch das Quadrat des Einsatzanteils."
)
kind, text = ev.verdict_tax(settings.chi, settings.f, a.gini)
getattr(st, kind)(text)
verdicts.append(("Abgabe", text))
tax = ev.tax_rows(tables)
current = (settings.chi / 100.0 / settings.f ** 2, a.gini) if (settings.chi > 0 and settings.p == 0.5 and settings.rounds == 10000
                                                           and settings.n == 1000) else None
st.plotly_chart(build_tax(tax, (0.05, 0.1, 0.2, 0.4), current), width="stretch", key="tax_chart")
st.caption("Gespeicherte Messreihe: 1000 Personen, 10000 Runden, faire Münze, Median über 3 Zufalls-Seeds. Ihre Einstellung erscheint als Ring "
           "bei 1000 Personen, 10000 Runden, fairer Münze und einer Abgabe im Bereich der Achse.")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.markdown("---")
st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
* **Ein Spielzeugmodell.** Es gibt keine Löhne, keine Arbeit, kein Wachstum, keine Erbschaft, keine Banken. Aus den Zahlen folgt nichts
  über reale Steuersätze oder reale Vermögen.
* **Nur eine Art der Paarbildung** ist gemessen: alle werden je Runde zufällig gepaart, ohne Nachbarschaft oder Netz.
* **Nur drei Regeln verglichen.** Von ihnen ballt sich das Vermögen nur bei der, deren Einsatz sich nach der ärmeren Person richtet;
  mit den beiden anderen blieb der Gini in der Messreihe bei rund 0,5. Andere Regeln können ebenfalls ballen.
* **Die Kernaussagen sind bekannt.** Dass das faire Tauschmodell (englisch „Yard-Sale“) zur Ballung führt und dass sich mit einer
  Umverteilung eine bleibende Verteilung einstellt, ist in der Forschung beschrieben (Quellen unten im letzten Expander).
"""
)
if st.session_state.get("pdf_for") == settings:
    st.download_button("📄 Verdikte als PDF", data=build_pdf(settings, verdicts), file_name="ungleichheit-aus-zufall.pdf",
                       mime="application/pdf", key="pdf_button")
else:
    st.button("📄 PDF erstellen", key="pdf_make", on_click=lambda: st.session_state.update(pdf_for=settings))

# --- Formeln -------------------------------------------------------------------------------------------------------------------------------

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/ungleichheit-aus-zufall-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind $n$ Personen mit Vermögen, gesucht ist, wie sich die Verteilung über viele Runden entwickelt.

| Symbol | Bedeutung |
|---|---|
| $n$ | Zahl der Personen |
| $w_i$ | Vermögen der Person $i$, zu Beginn $w_0 = 10$ |
| $f$ | Einsatzanteil |
| $p$ | Gewinnchance der ärmeren Person |
| $\chi$ | Abgabe je Runde als Anteil |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/ungleichheit-aus-zufall-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Ein Tausch** zwischen $i$ und $j$ mit $w_i \le w_j$: Einsatz $s = f \cdot w_i$. Mit Wahrscheinlichkeit $p$ wird $w_i$ um $s$ größer und
$w_j$ um $s$ kleiner, sonst umgekehrt. Bei $w_i = w_j$ entscheidet eine faire Münze.

**Abgabe** nach der Runde (die Summe bleibt $n w_0$):

$$w_i \leftarrow (1-\chi)\, w_i + \chi\, w_0$$

**Gini-Koeffizient** der aufsteigend sortierten Vermögen $w_{(1)} \le \dots \le w_{(n)}$:

$$G = \frac{\sum_{k=1}^{n} (2k - n - 1)\, w_{(k)}}{n \sum_{k} w_{(k)}}$$

**Schwelle.** Ist eine Person viel ärmer als die anderen, ändert jeder Tausch ihr Vermögen mit dem Faktor $1+f$ (Gewinn) oder $1-f$
(Verlust). Im Mittel bleibt der Logarithmus gleich, wenn

$$p \ln(1+f) + (1-p)\ln(1-f) = 0 \quad\Longrightarrow\quad p^* = \frac{\ln\frac{1}{1-f}}{\ln\frac{1+f}{1-f}}$$

Das ist eine Überlegung für sehr arme Personen, kein Beweis für die ganze Verteilung; die Messreihe oben zeigt, dass sich der Gini nahe
dieser Schwelle ändert.
"""
    )
    st.markdown(
        "**Zum Nachlesen** (gelesen wurden die Kurzfassungen, bei Boghosian u. a. auch der Modellteil): "
        "Börgers und Greengard 2023, [arXiv 2308.01485](https://arxiv.org/abs/2308.01485): im fairen Modell landet fast sicher alles bei einer Person. "
        "Boghosian und Mitautoren 2015, [arXiv 1511.00770](https://arxiv.org/abs/1511.00770): mit Umverteilung stellt sich eine bleibende Verteilung ein; bei kleinen Einsätzen "
        "hängt sie in ihrem Modell nur von Umverteilung je Tausch geteilt durch das Quadrat des Einsatzanteils ab. "
        "Moukarzel 2011, [arXiv 1108.0386](https://arxiv.org/abs/1108.0386): Sinkt der Logarithmus des Vermögens der ärmeren Person im Mittel, "
        "ballt sich das Vermögen, auch wenn ihr mittlerer Ertrag positiv ist. Die Schwelle p* oben ist diese Bedingung für den Einsatzanteil f."
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Dynamische Systeme: Ruhepunkt, Kreislauf, Chaos](https://sebastianhanisch.net/konzepte-dynamische-systeme.html)."
)
