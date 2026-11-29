"""Lecture du texte de la plaque (Tesseract via pytesseract)."""
import re
import cv2
import pytesseract

# Sous Windows, décommenter et adapter si Tesseract n'est pas dans le PATH :
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

CONFIG = ("--psm 7 -c tessedit_char_whitelist="
          "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ ")


def pretraiter(plaque):
    """Niveaux de gris, agrandissement, binarisation pour aider l'OCR."""
    gris = cv2.cvtColor(plaque, cv2.COLOR_BGR2GRAY)
    gris = cv2.resize(gris, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    gris = cv2.GaussianBlur(gris, (3, 3), 0)
    _, binaire = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binaire


def lire_plaque(plaque):
    """Retourne le texte de la plaque (majuscules, chiffres/lettres seulement)."""
    texte = pytesseract.image_to_string(pretraiter(plaque), config=CONFIG)
    texte = re.sub(r"[^0-9A-Z ]", "", texte.upper())
    return " ".join(texte.split())
