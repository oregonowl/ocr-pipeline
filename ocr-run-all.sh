#!/bin/bash

# Sicherstellen, dass das Skript abbricht, wenn ein Fehler auftritt
set -e

echo "=== Starte Batch-OCR-Verarbeitung für den Ordner 'eingang' ==="

# Schleife durch alle PDFs im Ordner 'eingang'
for datei in eingang/*.pdf; do
    
    # Überprüfen, ob überhaupt PDFs existieren (verhindert Fehler bei leerem Ordner)
    [ -e "$datei" ] || continue
    
    # Ignoriere Dateien, die bereits das Suffix '_durchsuchbar.pdf' im Namen haben
    if [[ "$datei" != *"_durchsuchbar.pdf" ]]; then
        echo "--------------------------------------------------"
        echo "Verarbeite Datei: $datei"
        echo "--------------------------------------------------"
        
        # Ruft dein bestehendes Skript für die aktuelle Datei auf
        ./ocr-run.sh "$datei"
    else
        echo "Überspringe bereits verarbeitete Datei: $datei"
    fi
done

echo "=================================================="
echo "Fertig! Alle Dokumente wurden verarbeitet."
echo "=================================================="
