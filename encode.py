# encode.py
import os, sys, argparse, getpass
import numpy as np
from PIL import Image
from crypto import xor_encrypt
from qr_lsb import embed_qr
from spectro import image_to_wav
from text_image import text_to_image

ap = argparse.ArgumentParser()
ap.add_argument("--meme", default="assets/meme.png")
src = ap.add_mutually_exclusive_group()
src.add_argument("--message", default=None, help="message secret (texte)")
src.add_argument("--secret", default=None, help="image secrète (au lieu d'un texte)")
ap.add_argument("--cover-wav", default=None)
ap.add_argument("--out-wav", default="out.wav")
ap.add_argument("--out-png", default="meme_stego.png")
a = ap.parse_args()

# 1. le message secret devient une image binaire (64, 256), pixel du texte = 1
if a.secret:
    g = Image.open(a.secret).convert("L").resize((256, 64))
    M = (np.array(g) < 128).astype(np.uint8)  # pixel sombre = 1
else:
    message = a.message if a.message is not None else input("Message secret : ")
    try:
        M = text_to_image(message)  # pixel du texte = 1
    except ValueError as e:
        sys.exit(f"ERREUR : {e}")

# 1b. copie du message sous forme d'image (texte noir sur fond blanc)
if not a.secret:
    os.makedirs("assets", exist_ok=True)
    Image.fromarray(((1 - M) * 255).astype(np.uint8)).save("assets/secret.png")

password = getpass.getpass("Password: ")

K = os.urandom(32)  # 2. clé neuve
C = xor_encrypt(M, K)  # 3. chiffrement
image_to_wav(C, a.out_wav, cover_wav=a.cover_wav)  # 4. couche 2 (son)
embed_qr(a.meme, K, password, a.out_png)  # 5. couche 1 (image)
print("OK ->", a.out_wav, a.out_png)
