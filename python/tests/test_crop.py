import numpy as np
from python.reference.crop import crop

def test_crop_grayscale():
    img = np.arange(0, 100, dtype=np.uint16).reshape(10, 10)
    out = crop(img, 2, 3, 4, 5)
    assert out.shape == (5, 4)
    assert np.array_equal(out, img[3:3+5, 2:2+4])

def test_crop_rgb():
    img = np.random.randint(0, 256, size=(12, 16, 3), dtype=np.uint8)
    out = crop(img, 1, 2, 8, 6)
    assert out.shape == (6, 8, 3)
    assert np.array_equal(out, img[2:2+6, 1:1+8, :])
