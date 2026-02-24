from python.reference.config import load_crop_config

def test_load_crop_config():
    cfg = load_crop_config("/home/sheldon/vibe-dvlp/hls/python/tests/data/crop.json")
    assert cfg["in_width"] == 10
    assert cfg["in_height"] == 10
    assert cfg["x"] == 2
    assert cfg["y"] == 3
    assert cfg["w"] == 4
    assert cfg["h"] == 5
