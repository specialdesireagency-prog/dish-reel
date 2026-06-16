"""Hero tabaktan marka rengi/paleti ornekleme. Sadece Pillow kullanir."""
from collections import Counter
from PIL import Image


def dominant_palette(path: str, k: int = 5):
    img = Image.open(path).convert("RGB").resize((200, 200))
    q = img.quantize(colors=k, method=Image.MEDIANCUT)
    pal = q.getpalette()[: k * 3]
    counts = Counter(q.getdata())
    order = [idx for idx, _ in counts.most_common()]
    return [(pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2]) for i in order]


def to_hex(rgb) -> str:
    return "#%02x%02x%02x" % tuple(rgb)


def brand_color(path: str) -> str:
    return to_hex(dominant_palette(path, 5)[0])


if __name__ == "__main__":
    import sys
    pal = dominant_palette(sys.argv[1])
    print("Palette:", [to_hex(c) for c in pal])
    print("Brand:  ", to_hex(pal[0]))
