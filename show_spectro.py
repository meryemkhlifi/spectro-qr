import numpy as np, soundfile as sf
import matplotlib.pyplot as plt
from PIL import Image
from spectro import image_to_wav
from crypto import xor_encrypt

img = Image.open("assets/secret.png").convert("L").resize((256, 64))
img = (np.asarray(img) > 128).astype(np.uint8)
K = b"\x01" * 32

image_to_wav(img, "demo_clair.wav")
image_to_wav(xor_encrypt(img, K), "demo_chiffre.wav")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, (f, titre) in zip(
    axes,
    [
        ("demo_clair.wav", "Sans chiffrement : on lit le mot"),
        ("demo_chiffre.wav", "Avec chiffrement : du bruit"),
    ],
):
    x, fs = sf.read(f)
    ax.specgram(x, NFFT=2048, Fs=fs, noverlap=1024)
    ax.set_ylim(1500, 10500)
    ax.set_title(titre)
    ax.set_xlabel("Temps (s)")
    ax.set_ylabel("Fréquence (Hz)")
plt.tight_layout()
plt.savefig("demo_spectrogrammes.png", dpi=150)
print("Image enregistrée : demo_spectrogrammes.png")
