# Spectro-QR

**Two files. Three elements. One secret.**

Spectro-QR hides a secret message across two ordinary-looking files, so that neither file alone reveals it:

- an **image** (`meme_stego.png`) that carries a hidden key, stored as a QR code;
- a **sound** (`out.wav`) that carries the encrypted message, stored as a spectrogram.

The message can only be recovered with the image, the sound **and** the password.

> University prototype. Not a secure messaging tool: see [Limits](#limits).

## How it works

### Encoding

```mermaid
flowchart LR
    KEY["Key (32 random bytes)"] --> QR["QR code"]
    QR --> LSB["LSB + permutation (password)"]
    LSB --> PNG["meme_stego.png"]

    MSG["Secret image (64x256)"] --> ENC["Encryption (ChaCha20 + XOR)"]
    KEY --> ENC
    ENC --> SPEC["Spectrogram"]
    SPEC --> WAV["out.wav"]
```

1. A fresh 32-byte key `K` is generated for every message.
2. The secret image is resized to 64 x 256 pixels and thresholded to black and white (dark pixel = 1).
3. It is encrypted by XOR with a ChaCha20 keystream derived from `K` with HKDF-SHA256 (`crypto.py`).
4. The encrypted image becomes a sound (`spectro.py`): each of the 64 rows is a sine wave between 2 and 10 kHz, and each of the 256 columns lasts 50 ms, for a 12.8 s file at 44.1 kHz. An optional background sound can be mixed in.
5. `K` is turned into a QR code (error correction level H, 400 x 400 pixels) and hidden in the least significant bit of the **blue channel** of a cover PNG (`qr_lsb.py`). The pixel positions are shuffled with a permutation seeded from the password (PBKDF2-HMAC-SHA256, 200,000 iterations).

### Decoding

```mermaid
flowchart LR
    PNG["meme_stego.png"] --> LSB["LSB extraction + permutation (password)"]
    LSB --> QR["QR code"]
    QR --> KEY["Key"]

    WAV["out.wav"] --> SPEC["Spectrogram analysis"]
    SPEC --> DEC["Decryption (ChaCha20 + XOR)"]
    KEY --> DEC
    DEC --> MSG["Secret image"]
```

A wrong password gives an unreadable QR code, and `decode.py` stops with `FAILED: Extraction failed: wrong password or no QR in image`.

## Project structure

| File | Role |
|---|---|
| `encode.py` | Full encoding pipeline (command line) |
| `decode.py` | Full decoding pipeline (command line) |
| `crypto.py` | Keystream derivation and XOR encryption (same function encrypts and decrypts) |
| `qr_lsb.py` | QR code creation, password-based LSB embedding and extraction |
| `spectro.py` | Image to WAV (`image_to_wav`) and WAV to image (`wav_to_image`) |
| `make_secret.py` | Generates a sample secret image (`assets/secret.png`) |
| `make_cover.py` | Converts a sound to a 44.1 kHz background WAV (40 s max) |
| `ber.py` | Measures the error rate under Gaussian noise and plots `ber.png` |
| `check_spectro.py` | Plots the spectrogram of a generated WAV |
| `tests/` | Tests for the crypto, QR/LSB, spectrogram and full pipeline |
| `assets/` | Sample cover image and sample secret image |

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Main dependencies: NumPy, SciPy, Pillow, OpenCV, qrcode, SoundFile, Cryptography, Matplotlib (and Pytest to run the tests).

## Usage

Encode (the password is asked interactively):

```bash
python encode.py --meme assets/meme.png --secret assets/secret.png
```

This creates `meme_stego.png` and `out.wav`. Options:

| Option | Default | Meaning |
|---|---|---|
| `--meme` | `assets/meme.png` | Cover image (use PNG) |
| `--secret` | `assets/secret.png` | Secret image to hide |
| `--cover-wav` | none | Background sound to mix with the message (must be 44.1 kHz, see `make_cover.py`) |
| `--out-png` | `meme_stego.png` | Output image |
| `--out-wav` | `out.wav` | Output sound |

Decode:

```bash
python decode.py --png meme_stego.png --wav out.wav --out secret_decoded.png
```

Optional helpers:

```bash
python make_secret.py                       # sample secret image
python make_cover.py input.mp3 cover.wav    # background sound at 44.1 kHz
python ber.py                               # noise robustness, writes ber.png
pytest                                      # run the tests
```

## Robustness

`ber.py` adds Gaussian noise to the WAV and measures the share of wrong pixels in the recovered image, with and without a x3 repetition of the pattern (`repeat` in `spectro.py`). The encrypted image is more fragile than a clear one, because a single flipped pixel corrupts the clear message at that pixel. Without noise the decoding is exact.

Keep both files **lossless**: save the cover as PNG (never JPEG) and the sound as WAV. Lossy compression such as MP3 or JPEG destroys the hidden data.

## Limits

- The password only **locates** the QR data (it seeds the pixel permutation). It does not encrypt it. The key is protected by the hiding, not by encryption.
- The WAV has **no tamper detection**: a modified file is not reported as such.
- The salt for the position seed is fixed in the code, and the ChaCha20 nonce is constant. The nonce is safe here only because the key is new for every message, so never reuse a key.
- Fixed formats: the secret is a 64 x 256 black-and-white image, the QR is 400 x 400 pixels (so the cover needs at least 160,000 pixels), and the sound is 44.1 kHz.
- No network transfer is implemented: send the two files by any channel you like.

## Ideas for next steps

- A versioned format with authenticated encryption (AEAD) to detect modified files and wrong passwords reliably.
- Repetition or error correction on the sound to survive more noise.
- Random salt and nonce stored in a header.

## Context

Student project (engineering cycle) on steganography, combining image LSB, audio spectrogram and modern encryption.
