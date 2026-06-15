"""Tests für die semantische Bereinigungsfunktion der OCR-Pipeline."""

import pytest
from pipeline.ocr_pipeline import _clean_text


class TestFootnoteCorrection:
    """Schritt 3a: Fußnoten direkt an Buchstaben werden abgetrennt."""

    def test_footnote_at_word_end_before_space(self):
        assert _clean_text("Wissenschaftsfreiheit12 ist") == "Wissenschaftsfreiheit [12] ist"

    def test_footnote_at_word_end_before_period(self):
        assert _clean_text("Freiheit3.") == "Freiheit [3]."

    def test_footnote_at_word_end_before_comma(self):
        assert _clean_text("Begriff7,") == "Begriff [7],"

    def test_footnote_at_end_of_string(self):
        assert _clean_text("Abschluss99") == "Abschluss [99]"

    def test_no_change_for_standalone_number(self):
        # Zahl steht allein – kein Buchstabe direkt davor
        assert _clean_text("12 Seiten") == "12 Seiten"

    def test_umlaut_before_footnote(self):
        assert _clean_text("Überprüfung5 der") == "Überprüfung [5] der"


class TestHyphenCorrection:
    """Schritt 3b: Silbentrennungen am Zeilenende werden zusammengefügt."""

    def test_simple_hyphen(self):
        assert _clean_text("Wissen-\nschaft") == "Wissenschaft"

    def test_umlaut_hyphen(self):
        assert _clean_text("Völker-\nrecht") == "Völkerrecht"

    def test_no_change_for_dash_without_newline(self):
        # Bindestrich ohne Zeilenumbruch bleibt unverändert
        assert _clean_text("Bundes-Staat") == "Bundes-Staat"


class TestCombined:
    """Beide Regeln greifen gemeinsam."""

    def test_footnote_and_hyphen(self):
        text = "Wissen-\nschaftsfreiheit12 steht."
        expected = "Wissenschaftsfreiheit [12] steht."
        assert _clean_text(text) == expected
