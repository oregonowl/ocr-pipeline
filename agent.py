"""
Agenten-Wrapper: Registriert process_document als Tool im google.antigravity SDK.

Start:
    conda activate ocr-pipeline
    python agent.py [--watch /pfad/zum/ordner]

Optionen:
    --watch DIR   Überwacht einen Ordner und verarbeitet neu hinzugefügte PDFs
                  automatisch. Ohne diese Option startet ein interaktiver Chat.
"""

import asyncio
import logging
import argparse
from pathlib import Path

from watchfiles import Change
from google.antigravity import Agent, LocalAgentConfig
from google.antigravity.triggers import on_file_change, TriggerContext

from pipeline.ocr_pipeline import process_document

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Tool-Definition
# ---------------------------------------------------------------------------

def ocr_process_document(input_pdf_path: str) -> str:
    """Verarbeitet ein gescanntes PDF und erzeugt zwei Ausgabedateien.

    Führt OCR (deutsch, deskew, clean) durch, extrahiert anschließend den
    Text und bereinigt ihn semantisch (Fußnoten, Silbentrennung).

    Args:
        input_pdf_path: Absoluter oder relativer Pfad zur PDF-Eingabedatei.

    Returns:
        Eine Zusammenfassung der erzeugten Ausgabedateien als Text.
    """
    try:
        result = process_document(input_pdf_path)
        return (
            f"Verarbeitung erfolgreich abgeschlossen.\n"
            f"  Archiv-PDF : {result['pdf']}\n"
            f"  KI-Text    : {result['text']}"
        )
    except FileNotFoundError as e:
        return f"Fehler: Datei nicht gefunden – {e}"
    except Exception as e:
        logger.exception("Unerwarteter Fehler bei der Verarbeitung von %s", input_pdf_path)
        return f"Fehler bei der Verarbeitung: {e}"


# ---------------------------------------------------------------------------
# Watch-Folder-Trigger
# ---------------------------------------------------------------------------

def _make_watch_trigger(watch_dir: Path):
    """Erstellt einen Trigger, der neue PDFs im Überwachungsordner verarbeitet."""

    async def handle_new_pdf(ctx: TriggerContext, changes):
        for change_type, change_path in changes:
            path = Path(change_path)
            # Nur neue/geänderte PDFs verarbeiten; OCR-Ausgaben überspringen
            if (
                path.suffix.lower() == ".pdf"
                and change_type in (Change.added, Change.modified)
                and "_durchsuchbar" not in path.stem
            ):
                logger.info("Neues PDF erkannt: %s – starte Verarbeitung …", path)
                await ctx.send(
                    f"Neues PDF erkannt: {path.name}. Starte OCR-Pipeline …"
                )
                result = process_document(path)
                await ctx.send(
                    f"Verarbeitung abgeschlossen:\n"
                    f"  Archiv-PDF: {result['pdf']}\n"
                    f"  KI-Text:    {result['text']}"
                )

    return on_file_change(str(watch_dir), handle_new_pdf)


# ---------------------------------------------------------------------------
# Agenten-Konfiguration & Einstiegspunkt
# ---------------------------------------------------------------------------

SYSTEM_INSTRUCTIONS = """\
Du bist ein OCR-Assistent für deutsche akademische Texte.

Dein primäres Werkzeug ist `ocr_process_document`. Wenn der Nutzer einen
PDF-Pfad nennt oder eine Datei erwähnt, führe das Tool direkt aus – ohne
Rückfragen. Gib nach der Verarbeitung eine knappe Zusammenfassung der
erzeugten Dateien aus.

Beantworte außerdem Fragen zur Pipeline, zu den erzeugten Dateien oder zu
OCR-Einstellungen."""


async def run_interactive(config: LocalAgentConfig) -> None:
    """Startet einen interaktiven Chat mit dem Agenten."""
    async with Agent(config) as agent:
        print("OCR-Agent bereit. Eingabe mit Ctrl-D beenden.\n")
        while True:
            try:
                user_input = input("Du: ").strip()
            except EOFError:
                print("\nBeende Agent.")
                break
            if not user_input:
                continue
            response = await agent.chat(user_input)
            print("Agent: ", end="", flush=True)
            async for chunk in response:
                print(chunk, end="", flush=True)
            print()


async def run_watch(config: LocalAgentConfig, watch_dir: Path) -> None:
    """Startet den Agenten im Watch-Folder-Modus."""
    async with Agent(config) as agent:
        print(f"\n🔍 Watch-Folder aktiv: {watch_dir}")
        print("   Warte auf neue PDFs … (Ctrl-C zum Beenden)\n")

        async def on_agent_message(message: str) -> None:
            print(f"\n🤖 Agent: {message}\n")

        agent.on_message = on_agent_message
        # Der Agent läuft im Hintergrund; Trigger feuern automatisch.
        await asyncio.Event().wait()


def main() -> None:
    parser = argparse.ArgumentParser(description="OCR-Pipeline Agent")
    parser.add_argument(
        "--watch",
        metavar="DIR",
        help="Überwacht diesen Ordner auf neue PDFs und verarbeitet sie automatisch.",
    )
    args = parser.parse_args()

    triggers = []
    if args.watch:
        watch_dir = Path(args.watch).resolve()
        if not watch_dir.is_dir():
            parser.error(f"--watch: Verzeichnis nicht gefunden: {watch_dir}")
        logger.info("Überwache Ordner: %s", watch_dir)
        triggers.append(_make_watch_trigger(watch_dir))

    config = LocalAgentConfig(
        system_instructions=SYSTEM_INSTRUCTIONS,
        tools=[ocr_process_document],
        triggers=triggers if triggers else None,
    )

    if args.watch:
        asyncio.run(run_watch(config, watch_dir))
    else:
        asyncio.run(run_interactive(config))


if __name__ == "__main__":
    main()
