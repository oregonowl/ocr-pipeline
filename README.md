# OCR-Pipeline

Automatisierte duale Verarbeitung gescannter PDFs für deutsche akademische Texte.  
Aus einem einzigen Scan-PDF entsteht in einem Durchlauf:

| Ausgabe | Dateiname | Zweck |
|---|---|---|
| **Archiv-PDF** | `[name]_durchsuchbar.pdf` | Begradigt, bereinigt, durchsuchbar (PDF/A) |
| **KI-Text** | `[name]_ki_text.md` | Semantisch bereinigtes Markdown für RAG / LLMs |

---

## Voraussetzungen

### 1 · System-Pakete

**macOS (Homebrew)**
```bash
brew install tesseract tesseract-lang ghostscript unpaper
```

**Ubuntu / Debian**
```bash
sudo apt install tesseract-ocr tesseract-ocr-deu ghostscript unpaper
```

### 2 · Python-Umgebung mit conda

```bash
# Environment anlegen
conda create -n ocr-pipeline python=3.11 -y
conda activate ocr-pipeline

# Abhängigkeiten installieren (zwei Varianten – eine reicht)
pip install -r requirements.txt          # exakte Versionen (reproduzierbar)
# oder:
pip install -e ".[dev]"                  # über pyproject.toml (flexibler)
```

### 3 · API-Key (nur für den Agenten-Modus)

```bash
# In ~/.zshrc oder ~/.bashrc eintragen:
export GEMINI_API_KEY="dein-key-von-https://aistudio.google.com/app/api-keys"
```

---

## Nutzung

### A · Direkter CLI-Aufruf via Wrapper-Skript (empfohlen)

```bash
chmod +x ocr-run.sh          # einmalig
./ocr-run.sh dokument.pdf
```

Das Skript aktiviert das conda-Environment automatisch – kein manuelles `conda activate` nötig.

### B · Manueller Aufruf

```bash
conda activate ocr-pipeline
python run_pipeline.py dokument.pdf
```

### C · Interaktiver Agent-Chat

```bash
conda activate ocr-pipeline
python agent.py
```

```
Du: Verarbeite /Users/.../gutachten.pdf
Agent: Verarbeitung erfolgreich abgeschlossen.
  Archiv-PDF : gutachten_durchsuchbar.pdf
  KI-Text    : gutachten_ki_text.md
```

### D · Watch-Folder-Modus

```bash
conda activate ocr-pipeline
python agent.py --watch ./eingang
```

Jede neu in `eingang/` abgelegte PDF wird automatisch erkannt und verarbeitet.

---

## Projektstruktur

```
ocr-pipeline/
├── pipeline/
│   ├── __init__.py
│   └── ocr_pipeline.py     # Kern-Logik: process_document()
├── tests/
│   ├── test_pipeline.py    # Pytest-Unit-Tests (Regex-Bereinigung)
│   └── smoke_test_agent.py # Smoke-Test AGY-SDK-Verbindung
├── eingang/                # Watch-Folder (wird ignoriert von git)
├── agent.py                # AGY-SDK-Wrapper + Watch-Folder-Trigger
├── run_pipeline.py         # CLI-Einstiegspunkt (ohne Agent)
├── ocr-run.sh              # Shell-Wrapper (conda + run_pipeline.py)
├── pyproject.toml          # Paket-Metadaten & Abhängigkeiten
├── requirements.txt        # Eingefrorene Abhängigkeiten
└── PRD.md                  # Product Requirements Document
```

---

## Tests ausführen

```bash
conda activate ocr-pipeline
python -m pytest tests/ -v
```

---

## Pipeline-Schritte (Kurzübersicht)

1. **OCR** via `ocrmypdf` – Sprache Deutsch, Deskew, Clean, Optimize  
2. **Textextraktion** via `pypdf` – liest den OCR-Layer, kein Re-OCR  
3. **Semantische Bereinigung** via Regex  
   - Fußnotenziffern abtrennen: `Freiheit12` → `Freiheit [12]`  
   - Silbentrennung zusammenfügen: `Wis-\nsen` → `Wissen`
