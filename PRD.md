# PRD: Duale OCR- und KI-Text-Pipeline

## 1. Projektziel
Automatisierte Verarbeitung von eingescannten PDFs (primär deutsche akademische Texte mit Fußnoten). Das System erzeugt aus einem initialen Scan in einem einzigen Durchlauf zwei optimierte Ausgabeformate:
1. **Archiv-PDF (Mensch-fokussiert):** Ein begradigtes, gesäubertes und durchsuchbares PDF/A unter Beibehaltung des visuellen Layouts.
2. **KI-Text (Maschinen-fokussiert):** Eine bereinigte Markdown-/Text-Datei, in der OCR-Artefakte und an Wörter angehängte Fußnotenziffern für RAG (Retrieval-Augmented Generation) und LLMs semantisch korrekt formatiert sind.

## 2. Tech-Stack & Abhängigkeiten
* **Sprache:** Python 3
* **System-Pakete (Host):** `tesseract-ocr`, `tesseract-ocr-deu`, `ghostscript`, `unpaper` (für die OCR-Bereinigung).
* **Python-Bibliotheken:** 
  * `ocrmypdf` (für den OCR-Layer)
  * `pypdf` (für die schnelle Textextraktion ohne Re-OCR)

## 3. Workflow & Spezifikationen

Das Hauptskript implementiert eine sequentielle Pipeline mit folgenden Schritten:

### Schritt 1: OCR & Visuelle Aufbereitung
* **Engine:** `ocrmypdf`
* **Parameter:** `language='deu'`, `deskew=True` (Schieflagenkorrektur), `clean=True` (Entfernen von Scan-Rändern), `optimize=1`.
* **Output:** Speichert das Dokument als `[dateiname]_durchsuchbar.pdf`.

### Schritt 2: Schnelle Textextraktion
* **Engine:** `pypdf`
* **Logik:** Liest den Text direkt aus dem in Schritt 1 erzeugten PDF-Layer aus. Es darf an dieser Stelle **keine** erneute Bilderkennung stattfinden.

### Schritt 3: Semantische Bereinigung (Regex)
Der extrahierte Rohtext wird zwingend durch folgende Filter geschickt:
1. **Fußnoten-Korrektur:** Ziffern, die direkt an Buchstaben kleben, werden abgetrennt und in Klammern gesetzt.
   * *Pattern:* `r'([a-zA-ZäöüßÄÖÜ])(\d+)(?=\s|[.,;:!?]|$)'`
   * *Replacement:* `r'\1 [\2]'`
   * *Beispiel:* "Wissenschaftsfreiheit12" -> "Wissenschaftsfreiheit [12]"
2. **Silbentrennungs-Korrektur:** Entfernt Zeilenumbrüche innerhalb von Wörtern.
   * *Pattern:* `r'([a-zA-ZäöüßÄÖÜ])-\n([a-zA-ZäöüßÄÖÜ])'`
   * *Replacement:* `r'\1\2'`

### 4. Agenten-Integration (Schnittstelle)
* Die Logik wird in einer sauberen Python-Funktion (z.B. `process_document(input_path)`) gekapselt.
* Diese Funktion dient als Registrierungspunkt für das `google.antigravity` SDK, damit ein autonomer Agent das Tool auf Zuruf oder bei Dateiänderungen in einem Überwachungsordner (Watch-Folder) auslösen kann.
