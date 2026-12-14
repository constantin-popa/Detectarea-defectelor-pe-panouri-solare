import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

EXTENSII = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def preproceseaza_imagine(
    img_bgr: np.ndarray,
    aplica_bilateral: bool = True,
    aplica_clahe: bool = True,
    clip_limit: float = 1.8,
    tile_grid_size: tuple = (8, 8),
) -> np.ndarray:
    rezultat = img_bgr.copy()

    if aplica_bilateral:
        rezultat = cv2.bilateralFilter(rezultat, d=5, sigmaColor=40, sigmaSpace=40)

    if aplica_clahe:
        lab = cv2.cvtColor(rezultat, cv2.COLOR_BGR2LAB)
        l_ch, a_ch, b_ch = cv2.split(lab)

        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        l_imbunatatit = clahe.apply(l_ch)

        lab_imbunatatit = cv2.merge((l_imbunatatit, a_ch, b_ch))
        rezultat = cv2.cvtColor(lab_imbunatatit, cv2.COLOR_LAB2BGR)

    return rezultat


def preproceseaza_dataset(
    director_sursa: str | Path,
    director_destinatie: str | Path,
    clip_limit: float = 1.8,
) -> int:
    sursa = Path(director_sursa)
    dest = Path(director_destinatie)

    imagini = [p for p in sursa.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSII]
    procesate = 0

    for cale_img in imagini:
        img = cv2.imread(str(cale_img))
        if img is None:
            continue

        img_proc = preproceseaza_imagine(img, clip_limit=clip_limit)
        cale_out = dest / cale_img.relative_to(sursa)
        cale_out.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(cale_out), img_proc)
        procesate += 1

    print(f"Preprocesate {procesate}/{len(imagini)} imagini -> {dest}")
    return procesate


def compara_vizual(
    cale_imagine: str | Path,
    salveaza_in: str | Path | None = None,
    clip_limit: float = 1.8,
):
    img_bgr = cv2.imread(str(cale_imagine))
    if img_bgr is None:
        raise FileNotFoundError(f"Nu pot citi imaginea: {cale_imagine}")

    proc_bgr = preproceseaza_imagine(img_bgr, clip_limit=clip_limit)

    l_orig = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)[:, :, 0]
    l_proc = cv2.cvtColor(proc_bgr, cv2.COLOR_BGR2LAB)[:, :, 0]

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    axes[0, 0].imshow(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    axes[0, 0].set_title(f"Original: {Path(cale_imagine).name}")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(cv2.cvtColor(proc_bgr, cv2.COLOR_BGR2RGB))
    axes[0, 1].set_title(f"Bilateral + CLAHE LAB (clip={clip_limit})")
    axes[0, 1].axis("off")

    axes[1, 0].hist(l_orig.ravel(), bins=256, range=(0, 256), color="steelblue")
    axes[1, 0].set_title("Histograma L - Original")

    axes[1, 1].hist(l_proc.ravel(), bins=256, range=(0, 256), color="darkorange")
    axes[1, 1].set_title("Histograma L - Preprocesat")

    plt.tight_layout()
    if salveaza_in is not None:
        cale_salvare = Path(salveaza_in)
        cale_salvare.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(cale_salvare, dpi=150)
    plt.show()


if __name__ == "__main__":
    radacina = Path(__file__).resolve().parent.parent
    folder_test = radacina / "test_images"

    if folder_test.exists():
        poze = [p for p in folder_test.iterdir() if p.is_file() and p.suffix.lower() in EXTENSII]
        for poza in poze[:3]:
            compara_vizual(poza)
    else:
        print(f"Folderul nu exista: {folder_test}")