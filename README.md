# Gestion de Parking par reconnaissance de plaques

Application Python (Tkinter + OpenCV + Tesseract + SQLite).

## Fonctionnement
1. `detection.py` : trouve la plaque dans l'image (OpenCV, contours rectangulaires).
2. `ocr.py` : lit le texte de la plaque (Tesseract).
3. `database.py` : enregistre entrées/sorties, calcule la durée (SQLite, `parking.db`).
4. `gui.py` : interface (image, plaque modifiable, boutons Entrée/Sortie, historique, places libres).
5. `main.py` : point d'entrée.

## Installation
1. Installer Python 3.9+.
2. Installer **Tesseract OCR** (programme séparé) :
   - Windows : https://github.com/UB-Mannheim/tesseract/wiki
     (puis ajuster `tesseract_cmd` dans `ocr.py` si besoin)
   - Linux : `sudo apt install tesseract-ocr`
3. `pip install -r requirements.txt`

## Lancement
    python main.py

## Utilisation
- "Charger une image" ou "Capturer (caméra)" -> la plaque est détectée et lue.
- Corriger le texte si l'OCR s'est trompé, puis "Enregistrer ENTRÉE" ou "SORTIE".
- La capacité du parking est `CAPACITE` dans `database.py` (30 par défaut).
