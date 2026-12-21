"""PDF-Export: die Datei entsteht und enthält die Zeichen, die die eingebauten Schriften nicht kennen, in Ersatzschreibweise."""

import uaz_evaluation as ev
import uaz_pdf_export as pdf


def test_pdf_bytes():
    data = pdf.build_pdf(ev.Settings(), [("Ergebnis", "Gini „hoch“ – **0,99**")])
    assert data.startswith(b"%PDF") and len(data) > 800


def test_latin1_replacements():
    assert pdf.latin1("„a“ – b → c **d**") == '"a" - b -> c d'


def test_settings_line():
    line = pdf.settings_line(ev.Settings(chi=0.2))
    assert "f = 0,20" in line and "Abgabe 0,2 % je Runde" in line and "1000 Personen" in line and "5000 Runden" in line
