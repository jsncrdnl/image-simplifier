import cv2
import argparse
import os
import numpy as np
import shutil  # <-- ajouté

def denoise_advanced(img):
    img = cv2.bilateralFilter(img, 9, 75, 75)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3))
    img = cv2.morphologyEx(img, cv2.MORPH_OPEN, kernel)
    return img

def vectorize_edges(edge_img):
    skel = np.zeros_like(edge_img)
    temp = edge_img.copy()
    kernel = cv2.getStructuringElement(cv2.MORPH_CROSS, (3,3))
    while True:
        eroded = cv2.erode(temp, kernel)
        opened = cv2.dilate(eroded, kernel)
        temp2 = cv2.subtract(temp, opened)
        skel = cv2.bitwise_or(skel, temp2)
        temp = eroded.copy()
        if cv2.countNonZero(temp) == 0:
            break
    return skel

def upscale_and_clean(img):
    h, w = img.shape[:2]
    scale = 3 if max(h, w) < 900 else 2
    new_w = w * scale
    new_h = h * scale
    img_up = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
    img_up = cv2.fastNlMeansDenoising(img_up, None, 12, 7, 21)
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8,8))
    img_up = clahe.apply(img_up)
    img_up = cv2.GaussianBlur(img_up, (3,3), 0)
    return img_up

def sketch_effect(img):
    inverted = cv2.bitwise_not(img)
    blur = cv2.GaussianBlur(inverted, (13,13), 0)
    dodge = cv2.divide(img, 255 - blur, scale=256)
    _, out = cv2.threshold(dodge, 0, 255, cv2.THRESH_OTSU)
    return out

def save_image_unicode(path, array, ext=None):
    """
    Sauvegarde une image numpy via cv2.imencode + open(...) pour garantir
    que le nom de fichier Unicode est respecté sous Windows.
    `ext` doit être comme '.png' ou '.jpg'. Si None, on déduit depuis path.
    """
    if ext is None:
        _, ext = os.path.splitext(path)
        if not ext:
            ext = ".png"
    # cv2.imencode attend l'extension sans le point en paramètre après le point, mais on peut passer ".png"
    success, buf = cv2.imencode(ext, array)
    if not success:
        raise IOError(f"Impossible d'encoder l'image en {ext}")
    with open(path, "wb") as f:
        f.write(buf.tobytes())

def process_image(path, options):
    # --- prepare paths & backups BEFORE any image processing ---
    dirname, filename = os.path.split(path)
    name, ext = os.path.splitext(filename)

    # If preserve_original: output will be .converted<ext>, do NOT overwrite original.
    if options.preserve_original:
        output_path = os.path.join(dirname, f"{name}.converted{ext}")
    else:
        # Default: replace original, but first create a byte-exact backup of the original file.
        backup = os.path.join(dirname, f"{name}.original{ext}")
        if not os.path.exists(backup):
            try:
                shutil.copy2(path, backup)   # <-- copy file as-is BEFORE any reading/modification
                print(f"[OK] Backup créé (fichier inchangé) : {backup}")
            except Exception as e:
                print(f"[WARN] Impossible de créer la backup automatique : {e}")
        output_path = path

    # --- Now read the image for processing (grayscale) ---
    # ----------- LECTURE UNICODE-SAFE -------------
    try:
        with open(path, "rb") as f:
            file_bytes = np.asarray(bytearray(f.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_GRAYSCALE)
    except Exception as e:
        print(f"Erreur lecture fichier {path}: {e}")
        return

    if img is None:
        print(f"Impossible de lire l'image: {path}")
        return

    # store original size for later downscale
    orig_h, orig_w = img.shape[:2]

    # HQ-UP par défaut sauf si --no-hq-up
    if not options.no_hq_up:
        img = upscale_and_clean(img)

    # DENOISE avancé
    if options.denoise:
        img = denoise_advanced(img)

    # SKETCH ou contours
    if options.sketch:
        final = sketch_effect(img)
    else:
        edges = cv2.Canny(img, options.low_threshold, options.high_threshold)
        if options.vectorize:
            final = vectorize_edges(edges)
        else:
            final = edges

    # ÉPAISSISSEMENT
    if options.thickness > 0:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,
                                           (options.thickness, options.thickness))
        final = cv2.dilate(final, kernel)

    # Retour à la taille originale (important après HQ-UP)
    final = cv2.resize(final, (orig_w, orig_h), interpolation=cv2.INTER_AREA)

    # Inversion finale : fond noir / traits blancs (décommenter si souhaité)
    # final = cv2.bitwise_not(final)

    # Sauvegarde Unicode-safe
    try:
        save_image_unicode(output_path, final)
        print(f"✔ Image convertie : {output_path}")
    except Exception as e:
        print(f"[ERREUR] impossible de sauvegarder {output_path}: {e}")

# -------------------
# CLI
# -------------------
parser = argparse.ArgumentParser()
parser.add_argument("images", nargs="+")
parser.add_argument("--vectorize", action="store_true")
parser.add_argument("--sketch", action="store_true")
parser.add_argument("--denoise", action="store_true", default=True)
parser.add_argument("--low-threshold", type=int, default=1)
parser.add_argument("--high-threshold", type=int, default=50)
parser.add_argument("--thickness", type=int, default=5)
parser.add_argument("--preserve-original", action="store_true")
parser.add_argument(
    "--no-hq-up",
    action="store_true",
    help="Disable high-quality upscale + clean (HQ-UP)"
)

options = parser.parse_args()

for img_path in options.images:
    process_image(img_path, options)
