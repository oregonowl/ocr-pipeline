"""
OCR-Pipeline: Duale Verarbeitung von gescannten PDFs.

Erzeugt in einem Durchlauf:
  1. Ein durchsuchbares Archiv-PDF (deskewed, cleaned)
  2. Eine semantisch bereinigte Markdown-/Textdatei für RAG / LLMs
"""

import re
import logging
from pathlib import Path

import ocrmypdf
from pypdf import PdfReader

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Schritt 3: Semantische Bereinigung (exakte Patterns laut PRD)
# ---------------------------------------------------------------------------

_FOOTNOTE_PATTERN = re.compile(
    r'([a-zA-ZäöüßÄÖÜ])(\d+)(?=\s|[.,;:!?]|$)',
    re.MULTILINE,
)
_HYPHEN_PATTERN = re.compile(
    r'([a-zA-ZäöüßÄÖÜ])-\n([a-zA-ZäöüßÄÖÜ])',
    re.MULTILINE,
)


def _clean_text(raw_text: str) -> str:
    """Wendet die semantischen Bereinigungsregeln auf den Rohtext an.

    Schritt 3a: Fußnoten-Korrektur
        „Wissenschaftsfreiheit12" → „Wissenschaftsfreiheit [12]"

    Schritt 3b: Silbentrennungs-Korrektur
        Entfernt Bindestriche am Zeilenende, die Wörter zusammenhalten.
    """
    text = _FOOTNOTE_PATTERN.sub(r'\1 [\2]', raw_text)
    text = _HYPHEN_PATTERN.sub(r'\1\2', text)
    return text


# ---------------------------------------------------------------------------
# Haupt-Pipeline
# ---------------------------------------------------------------------------

def process_document(input_path: str | Path) -> dict[str, Path]:
    """Verarbeitet ein gescanntes PDF und erzeugt zwei Ausgabedateien.

    Dies ist der zentrale Einstiegspunkt der Pipeline und dient gleichzeitig
    als Registrierungspunkt für das google.antigravity SDK.

    Args:
        input_path: Pfad zur einzulesenden PDF-Datei.

    Returns:
        Ein Dict mit den Schlüsseln „pdf" und „text", die auf die
        erzeugten Ausgabedateien zeigen.

    Raises:
        FileNotFoundError: Wenn ``input_path`` nicht existiert.
        ocrmypdf.exceptions.PriorOcrFoundError: Wenn das PDF bereits einen
            OCR-Layer enthält und ``--force-ocr`` nicht übergeben wurde.
    """
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Eingabedatei nicht gefunden: {input_path}")

    stem = input_path.stem
    output_dir = input_path.parent

    # ------------------------------------------------------------------
    # Schritt 1: OCR & Visuelle Aufbereitung via ocrmypdf
    # ------------------------------------------------------------------
    pdf_out = output_dir / f"{stem}_durchsuchbar.pdf"
    logger.info("Starte OCR für: %s → %s", input_path, pdf_out)

    ocrmypdf.ocr(
	input_path,          # 1. Argument: Input (ohne "input_file=")
    	pdf_out,         # 2. Argument: Output (ohne "output_file=")
	# redo_ocr=True,  # Ersetzt bestehenden Text und scannt die ganze Seite neu
	force_ocr=True,  # Erzwingt die komplette Neugenerierung (kompatibel mit deskew/clean!)
	language="deu",
        deskew=True,
        clean=True,
        optimize=1,
        progress_bar=False,
    )
    logger.info("OCR abgeschlossen: %s", pdf_out)

    # ------------------------------------------------------------------
    # Schritt 2: Schnelle Textextraktion via pypdf (kein Re-OCR)
    # ------------------------------------------------------------------
    logger.info("Extrahiere Text aus OCR-Layer …")
    reader = PdfReader(str(pdf_out))
    pages_text = [page.extract_text() or "" for page in reader.pages]
    raw_text = "\n\n".join(pages_text)

    # ------------------------------------------------------------------
    # Schritt 3: Semantische Bereinigung
    # ------------------------------------------------------------------
    logger.info("Bereinige Text (Fußnoten, Silbentrennung) …")
    clean = _clean_text(raw_text)

    # Ausgabe als Markdown-Datei
    text_out = output_dir / f"{stem}_ki_text.md"
    text_out.write_text(clean, encoding="utf-8")
    logger.info("KI-Text gespeichert: %s", text_out)

    return {"pdf": pdf_out, "text": text_out}
