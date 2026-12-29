#!/usr/bin/env bash
# ocr-run.sh – Wrapper für die OCR-Pipeline
#
# Verwendung:
#   ./ocr-run.sh /pfad/zu/dokument.pdf
#   ./ocr-run.sh ~/Scans/gutachten.pdf
#
# Der Wrapper aktiviert das conda-Environment automatisch und
# übergibt alle Argumente an run_pipeline.py.


# 1. Conda-Pfad ermitteln und die Umgebung aktivieren
CONDA_PATH=$(conda info --base)
source "$CONDA_PATH/etc/profile.d/conda.sh"

# 2. Jetzt funktioniert das Aktivieren problemlos
conda activate ocr-pipeline

set -euo pipefail

# --- Konfiguration -----------------------------------------------------------
ENV_NAME="ocr-pipeline"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# --- Argument-Prüfung --------------------------------------------------------
if [[ $# -lt 1 ]]; then
    echo "Verwendung: $0 /pfad/zu/dokument.pdf" >&2
    exit 1
fi

# --- conda initialisieren ----------------------------------------------------
# Unterstützt miniforge, miniconda und anaconda an Standardpfaden.
for CONDA_BASE in \
    "$HOME/miniforge3" \
    "$HOME/miniconda3" \
    "$HOME/anaconda3" \
    "/opt/homebrew/Caskroom/miniforge/base" \
    "/opt/conda"; do
    if [[ -f "$CONDA_BASE/etc/profile.d/conda.sh" ]]; then
        # shellcheck source=/dev/null
        source "$CONDA_BASE/etc/profile.d/conda.sh"
        break
    fi
done

if ! command -v conda &>/dev/null; then
    echo "Fehler: conda nicht gefunden. Bitte conda installieren." >&2
    exit 1
fi

# --- Environment aktivieren und Pipeline starten -----------------------------
conda activate "$ENV_NAME"
python "$SCRIPT_DIR/run_pipeline.py" "$@"
