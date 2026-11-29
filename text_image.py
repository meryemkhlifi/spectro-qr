"""Convertit un message texte en image binaire 64x256 (1 = pixel allumé = son)."""

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 256, 64
MARGE = 4


def _decouper(draw, texte, font, largeur_max):
    """Coupe le texte en lignes qui tiennent dans la largeur."""
    lignes, courante = [], ""
    for mot in texte.split():
        essai = (courante + " " + mot).strip()
        if draw.textlength(essai, font=font) <= largeur_max:
            courante = essai
        else:
            if courante:
                lignes.append(courante)
            courante = mot
    if courante:
        lignes.append(courante)
    return lignes


def text_to_image(texte, taille_min=14, taille_max=56):
    """Retourne un tableau (64, 256) de 0/1 contenant le texte, centré.

    Choisit la plus grande police qui tient dans l'image.
    Lève ValueError si le message est vide ou trop long.
    """
    texte = " ".join(texte.split())
    if not texte:
        raise ValueError("Le message est vide.")

    sonde = ImageDraw.Draw(Image.new("L", (W, H)))
    for taille in range(taille_max, taille_min - 1, -1):
        font = ImageFont.load_default(size=taille)
        lignes = _decouper(sonde, texte, font, W - 2 * MARGE)
        if any(sonde.textlength(l, font=font) > W - 2 * MARGE for l in lignes):
            continue
        monte, descend = font.getmetrics()
        hauteur_ligne = monte + descend
        if hauteur_ligne * len(lignes) > H - 2:
            continue
        img = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(img)
        y0 = (H - hauteur_ligne * len(lignes)) // 2
        for i, ligne in enumerate(lignes):
            x = (W - d.textlength(ligne, font=font)) / 2
            d.text((x, y0 + i * hauteur_ligne), ligne, fill=255, font=font)
        return (np.asarray(img) > 128).astype(np.uint8)

    raise ValueError("Message trop long : maximum environ 70 caractères.")
