"""PDF-Export (fpdf2): Einstellungen und die Verdikte. Erst auf Klick erzeugt."""

from fpdf import FPDF

import uaz_evaluation as ev

# Die eingebauten PDF-Schriften kennen nur Latin-1: Zeichen außerhalb werden durch Ersatzschreibweisen ersetzt.
_REPLACE = {"→": "->", "≥": ">=", "≤": "<=", "−": "-", "–": "-", "—": "-", "‑": "-", "„": '"', "“": '"', "”": '"', "‚": "'", "‘": "'",
            "’": "'", "…": "...", "≈": "~"}


def latin1(text: str) -> str:
    for a, b in _REPLACE.items():
        text = text.replace(a, b)
    text = text.replace("**", "")
    return text.encode("latin-1", errors="replace").decode("latin-1")


def settings_line(s: ev.Settings) -> str:
    return (f"Einstellungen: f = {ev.zahl(s.f)}, p = {ev.zahl(s.p, 3)}, Abgabe {ev.prozentzahl(s.chi)} je Runde, "
            f"{s.n} Personen, {s.rounds} Runden, Zufalls-Seed {s.seed}.")


def build_pdf(s: ev.Settings, verdicts: list[tuple[str, str]]) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 9, latin1("Ungleichheit aus Zufall"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 5, latin1(settings_line(s)), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    for title, text in verdicts:
        pdf.set_font("Helvetica", "B", 10)
        pdf.multi_cell(0, 5.5, latin1(title), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.multi_cell(0, 4.8, latin1(text), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1.5)
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(0, 4, latin1("Spielzeugmodell, keine Aussage über reale Vermögen. Sebastian Hanisch - Operations Research und Machine Learning."),
                   new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
