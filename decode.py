# decode.py
import sys, argparse, getpass
import numpy as np
from PIL import Image
from crypto import xor_encrypt
from qr_lsb import extract_key
from spectro import wav_to_image

ap = argparse.ArgumentParser()
ap.add_argument("--png", default="meme_stego.png")
ap.add_argument("--wav", default="out.wav")
ap.add_argument("--out", default="secret_decoded.png")
ap.add_argument("--scale", type=int, default=4, help="agrandissement de l'image finale")
a = ap.parse_args()
password = getpass.getpass("Password: ")

try:
    K = extract_key(a.png, password)  # 1. clé depuis le PNG
except ValueError as e:
    sys.exit(f"FAILED: {e}")
except FileNotFoundError as e:
    sys.exit(f"FAILED: fichier introuvable ({e.filename})")

try:
    C = wav_to_image(a.wav)  # 2. image chiffrée depuis le WAV
except (FileNotFoundError, RuntimeError):
    sys.exit(f"FAILED: impossible de lire {a.wav}")

M = xor_encrypt(C, K)  # 3. déchiffrement
img = Image.fromarray(((1 - M) * 255).astype(np.uint8))  # 4. texte noir sur fond blanc
if a.scale > 1:
    img = img.resize((256 * a.scale, 64 * a.scale), Image.NEAREST)
img.save(a.out)
print("Saved", a.out)
