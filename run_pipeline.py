"""Kommandozeilen-Einstiegspunkt: Verarbeitet ein PDF direkt ohne Agenten."""

import argparse
import logging
import sys
from pathlib import Path

from pipeline.ocr_pipeline import process_document

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Duale OCR-Pipeline: Archiv-PDF + KI-Text aus einem Scan."
    )
    parser.add_argument("input_pdf", help="Pfad zur einzulesenden PDF-Datei.")
    args = parser.parse_args()

    try:
        result = process_document(args.input_pdf)
    except FileNotFoundError as e:
        print(f"Fehler: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"✓ Archiv-PDF : {result['pdf']}")
    print(f"✓ KI-Text    : {result['text']}")


if __name__ == "__main__":
    main()
