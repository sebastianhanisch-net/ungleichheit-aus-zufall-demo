"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import numpy as np
import plotly.graph_objects as go

import uaz_algorithm as A
import uaz_constants as C

_EQUAL = "rgba(130,130,130,0.8)"


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=380):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_lorenz(marks, curves, ginis):
    """Lorenzkurve am Ende; „Abspielen" zeigt im Browser die Entwicklung Runde für Runde."""
    x = list(np.linspace(0.0, 100.0, len(curves[0])))
    def trace(i):
        return go.Scatter(x=x, y=[100 * v for v in curves[i]], mode="lines", line=dict(color=C.RULE_COLORS["yardsale"], width=3),
                          fill="tozeroy", fillcolor="rgba(184,69,46,0.15)", name="Vermögen",
                          hovertemplate="die ärmsten %{x:.0f} % halten %{y:.1f} %<extra></extra>")
    def title(i):
        return f"Nach Runde {marks[i]}: Gini {ginis[i]:.2f}".replace(".", ",")
    last = len(marks) - 1
    fig = go.Figure(
        data=[go.Scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color=_EQUAL, dash="dash"), name="alle gleich", hoverinfo="skip"), trace(last)],
        frames=[go.Frame(data=[trace(i)], traces=[1], name=str(m), layout=dict(title=dict(text=title(i)))) for i, m in enumerate(marks)])
    step_args = {"mode": "immediate", "frame": {"duration": 0, "redraw": True}, "transition": {"duration": 0}}
    fig.update_layout(
        title=dict(text=title(last), font=dict(size=14), x=0.0),
        updatemenus=[dict(type="buttons", direction="left", x=0.02, y=0.98, xanchor="left", yanchor="top", showactive=False, buttons=[
            dict(label="▶ Abspielen", method="animate",
                 args=[None, {"frame": {"duration": 250, "redraw": True}, "fromcurrent": False, "transition": {"duration": 0}}])])],
        sliders=[dict(active=last, currentvalue=dict(prefix="Runde "), pad=dict(t=45),
                      steps=[dict(method="animate", label=str(m), args=[[str(m)], step_args]) for m in marks])])
    fig.update_xaxes(title_text="Anteil der Personen, ärmste zuerst (%)", range=[0, 100])
    fig.update_yaxes(title_text="Anteil am Vermögen (%)", range=[0, 100])
    fig = _base(fig, 470)
    fig.update_layout(showlegend=False, margin=dict(l=10, r=10, t=40, b=10))
    return fig


def build_gini_lines(marks, series: dict[str, list[float]], names: dict[str, str], colors: dict[str, str], height=380):
    """Gini über die Runden (logarithmische Achse; Runde 0 steht nicht darauf)."""
    fig = go.Figure()
    start = 1 if marks and marks[0] == 0 else 0
    for key, values in series.items():
        fig.add_trace(go.Scatter(x=list(marks[start:]), y=list(values[start:]), mode="lines", line=dict(color=colors[key], width=3), name=names[key],
                                 hovertemplate="Runde %{x}: Gini %{y:.2f}<extra></extra>"))
    fig.update_xaxes(title_text="Runde", type="log")
    fig.update_yaxes(title_text="Gini", range=[0, 1.02])
    return _base(fig, height)


def build_ranks(early: np.ndarray, end: np.ndarray, early_at: int):
    """Rang zum frühen Zeitpunkt gegen Rang am Ende (100 = am reichsten); der spätere Reichste ist hervorgehoben."""
    n = len(end)
    x, y = 100 * A.ranks(early) / (n - 1), 100 * A.ranks(end) / (n - 1)
    richest = int(end.argmax())
    fig = go.Figure()
    fig.add_trace(go.Scattergl(x=x, y=y, mode="markers", marker=dict(size=4, color="rgba(76,120,168,0.45)"), name="Personen",
                               hovertemplate="früh %{x:.0f}, Ende %{y:.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[x[richest]], y=[y[richest]], mode="markers", marker=dict(size=14, color=C.RULE_COLORS["yardsale"], symbol="star"),
                             name="am Ende am reichsten", hovertemplate="früh %{x:.0f}<extra></extra>"))
    fig.update_xaxes(title_text=f"Rang nach Runde {early_at} (100 = am reichsten)", range=[-2, 102])
    fig.update_yaxes(title_text="Rang am Ende", range=[-2, 102])
    return _base(fig, 420)


def build_advantage(rows: list[dict], current: tuple[float, float] | None):
    """Gini gegen den Abstand der Gewinnchance zur Schwelle (gespeicherte Messreihe); `current` = (p - p*, Gini) der Einstellung."""
    fig = go.Figure()
    for case in rows:
        points = [r for r in case["rows"] if r["offset"] != "fair"]
        for key, dash, rounds in (("mid", "solid", 5000), ("end", "dot", 20000)):
            fig.add_trace(go.Scatter(x=[r["offset"] for r in points], y=[r[key] for r in points], mode="lines+markers",
                                     line=dict(color=C.F_COLORS[case["f"]], width=3, dash=dash),
                                     name=f"f = {case['f']}".replace(".", ",") + f", {rounds} Runden",
                                     hovertemplate="p − p* = %{x:.3f}: Gini %{y:.2f}<extra></extra>"))
    if current is not None and -0.03 <= current[0] <= 0.06:
        fig.add_trace(go.Scatter(x=[current[0]], y=[current[1]], mode="markers", marker=dict(size=15, color="rgba(0,0,0,0)", line=dict(width=3, color="#777777")),
                                 name="Ihre Einstellung", hovertemplate="p − p* = %{x:.3f}: Gini %{y:.2f}<extra></extra>"))
    fig.add_vline(x=0.0, line_dash="dash", line_color=_EQUAL)
    fig.update_xaxes(title_text="Gewinnchance des Ärmeren minus Schwelle p*", range=[-0.03, 0.06])
    fig.update_yaxes(title_text="Gini", range=[0, 1.02])
    return _base(fig)


def build_tax(rows: list[dict], fs, current: tuple[float, float] | None):
    """Gini gegen chi/f² (gespeicherte Messreihe), je Einsatzanteil eine Linie."""
    fig = go.Figure()
    for f in fs:
        fig.add_trace(go.Scatter(x=[r["c"] for r in rows], y=[r["cells"][f] for r in rows], mode="lines+markers",
                                 line=dict(color=C.F_COLORS[f], width=2), name=f"f = {f}".replace(".", ","),
                                 hovertemplate="chi/f² = %{x}: Gini %{y:.2f}<extra></extra>"))
    if current is not None and 0.04 <= current[0] <= 1.2:
        fig.add_trace(go.Scatter(x=[current[0]], y=[current[1]], mode="markers", marker=dict(size=15, color="rgba(0,0,0,0)", line=dict(width=3, color="#777777")),
                                 name="Ihre Einstellung", hovertemplate="chi/f² = %{x:.3f}: Gini %{y:.2f}<extra></extra>"))
    fig.update_xaxes(title_text="Abgabe je Runde geteilt durch f²", type="log", tickvals=[r["c"] for r in rows],
                     ticktext=[f"{r['c']:g}".replace(".", ",") for r in rows])
    fig.update_yaxes(title_text="Gini nach 10000 Runden", range=[0, 1.02])
    return _base(fig)
