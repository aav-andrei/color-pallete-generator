import numpy as np
from PIL import Image
from sklearn.cluster import KMeans

"""
Open an image, convert to RGB, downsample for speed
"""
def loadImageArray(path: str, maxDim: int = 300) -> np.ndarray:
    img = Image.open(path).convert("RGB")
    img.thumbnail((maxDim, maxDim), Image.LANCZOS)
    return np.array(img)

"""
Run K-Means on pixels pooled from all images and return a sorted palette
"""
def extractCombinePallete(imageArrays: list[np.ndarray], nColors: int) -> list[dict]:
    allPixels = np.vstack([a.reshape(-1, 3) for a in imageArrays]).astype(float)

    if len(allPixels) > 50_000:
        rng = np.random.default_rng(0)
        idx = rng.choice(len(allPixels), 50_000, replace=False)
        allPixels = allPixels[idx]

    km = KMeans(n_clusters=nColors, n_init=10, random_state=42)
    km.fit(allPixels)

    centers = km.cluster_centers_.astype(int)
    counts = np.bincount(km.labels_)
    order = np.argsort(-counts)
    total = counts.sum()

    palette = []
    for i in order:
        rgb = tuple(int(v) for v in np.clip(centers[i], 0, 255))
        lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
        palette.append({
            "rgb":  rgb,
            "hex":  "#{:02X}{:02X}{:02X}".format(*rgb),
            "pct":  counts[i] / total * 100,
            "dark": lum < 140,
        })

    return palette