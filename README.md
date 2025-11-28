# 🖼️ Image Simplify Tool — README

Cet outil permet de simplifier, nettoyer, vectoriser et convertir des images en blanc sur fond noir.
Il inclut :

- HQ Upscale automatique (+ option pour le désactiver)
- Réduction avancée du bruit
- Vectorisation (squelettisation)
- Mode “sketch” (effet crayon)
- Contrôle des thresholds Canny
- Épaississement configurable
- Préservation ou remplacement de l’image originale
- Support complet des noms Unicode (é, à, ç, emoji, etc.)

---

## 📦 1. Installation & Build de l’exécutable

### ✔️ Prérequis

Installer Python 3.x :  
https://www.python.org/downloads/  
(Important : cocher **Add Python to PATH**)

### ✔️ Installer les dépendances

```bash
pip install opencv-python pyinstaller numpy pillow
```

### ✔️ Builder l’exécutable Windows

Place `process_image.py` dans un dossier puis exécute :

```bash
pyinstaller --onefile --clean --name process_image process_image.py
```

L’exécutable final se trouvera dans :

```
dist/process_image.exe
```

---

## 🚀 2. Utilisation de l’exécutable

Format général :

```bash
process_image.exe [options] image1.png image2.jpg ...
```

### ✔️ Options disponibles

| Option | Description |
|--------|-------------|
| `--vectorize` | Active la vectorisation (squelettisation propre). |
| `--sketch` | Mode crayon (sketch) basé sur un effet "dodge". |
| `--denoise` | Active la réduction avancée du bruit (activée par défaut). |
| `--low-threshold N` | Seuil bas pour Canny (défaut : 1). |
| `--high-threshold N` | Seuil haut pour Canny (défaut : 50). |
| `--thickness N` | Épaissit les traits en pixels (défaut : 5). |
| `--preserve-original` | Conserve l’image source et génère `image.converted.png`. |
| `--no-hq-up` | Désactive le HQ Upscale (activé par défaut). |

### ✔️ Comportement des fichiers

- Par défaut : l’image est **remplacée**, et une sauvegarde est créée :  
  ```
  image.original.png
  ```

- Avec `--preserve-original` :  
  ```
  image.converted.png
  ```

Toujours avec **nom original conservé**, même avec accents ou Unicode.

---

## 🧪 3. Exemples d'utilisation

### Vectorisation propre + épaississement

```bash
process_image.exe --vectorize --thickness 4 image.png
```

### Mode sketch

```bash
process_image.exe --sketch image.png
```

### Conversion sans HQ-upscale

```bash
process_image.exe --no-hq-up image.png
```

### Préserver l’original

```bash
process_image.exe --preserve-original image.png
```

---

## 📜 4. Notes techniques

- L’outil force la lecture en Unicode (UTF-8) pour corriger les chemins accentués.
- Le HQ-upscale ×2/×3 améliore énormément les résultats sur les images 320×240.
- Le retour à la résolution originale est toujours effectué (préservation 1:1).
- Compatible : PNG, JPG, WEBP, BMP.

---

## ✔️ 5. Licence

Libre d’usage et de modification.
