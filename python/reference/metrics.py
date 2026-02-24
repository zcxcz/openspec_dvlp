import numpy as np

def psnr(a: np.ndarray, b: np.ndarray, max_val: int = 255) -> float:
    a = a.astype(np.float64)
    b = b.astype(np.float64)
    mse = np.mean((a - b) ** 2)
    if mse == 0:
        return float('inf')
    return 20.0 * np.log10(max_val) - 10.0 * np.log10(mse)

def hist(a: np.ndarray, bins: int = 256):
    a = a.astype(np.int64)
    mn = int(a.min())
    mx = int(a.max())
    h, edges = np.histogram(a, bins=bins, range=(0, max(mx, 255)))
    return h, edges
