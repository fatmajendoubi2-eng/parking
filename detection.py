"""Détection de la plaque d'immatriculation dans une image (OpenCV)."""
import cv2


def detecter_plaque(img):
    """Cherche une zone rectangulaire qui ressemble à une plaque.

    Retourne (image_recadrée, (x, y, w, h)) ou (None, None) si rien trouvé.
    """
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gris = cv2.bilateralFilter(gris, 11, 17, 17)      # enlève le bruit, garde les bords
    bords = cv2.Canny(gris, 30, 200)

    contours, _ = cv2.findContours(bords, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:30]

    aire_img = img.shape[0] * img.shape[1]
    for c in contours:
        perimetre = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.018 * perimetre, True)
        if len(approx) != 4:                           # une plaque = 4 coins
            continue
        x, y, w, h = cv2.boundingRect(approx)
        ratio = w / h
        # plaque = rectangle large (ratio 2 à 6) et pas minuscule
        if 2.0 <= ratio <= 6.0 and w * h > 0.005 * aire_img and w > 60:
            return img[y:y + h, x:x + w], (x, y, w, h)
    return None, None
