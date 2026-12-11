"""Faza 4: arkusz porównania 3 wariantów tematu (po 2 fragmenty z różnych zdjęć na klasę) → qc\\arkusze\\warianty_tematu.png."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18)
FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
W = {
    "A: produkty spożywcze i materiały naturalne": ["lentils1", "linseeds1", "oatmeal1", "pearlsugar1", "rice1", "rice2",
                                                   "sesameseeds1", "sand1", "grass1", "stone1"],
    "B: tkaniny i materiały obiciowe": ["blanket1", "blanket2", "canvas1", "cushion1", "rug1", "scarf1", "scarf2", "screen1",
                                        "seat1", "seat2"],
    "C: powierzchnie budowlane i wykończeniowe": ["ceiling1", "ceiling2", "floor1", "floor2", "wall1", "stone1", "stone2",
                                                  "stone3", "stoneslab1", "sand1"],
}
B = 150  # bok miniatury


def plik(k, nr):  # parzyste numery leżą w valid, nieparzyste w train
    return ROOT / "dane_surowe" / ("valid" if nr % 2 == 0 else "train") / f"Kyberge_{k}" / f"{nr}.jpg"


ark = Image.new("RGB", (10 * (B + 10) + 10, 3 * (2 * B + 70) + 10), "white")
d = ImageDraw.Draw(ark)
for w, (tytul, klasy) in enumerate(W.items()):
    y0 = 10 + w * (2 * B + 70)
    d.text((10, y0), tytul, fill="black", font=FB)
    for i, k in enumerate(klasy):
        x = 10 + i * (B + 10)
        for j, nr in enumerate([0, 121]):  # zdjęcie 1 i zdjęcie 4
            ark.paste(Image.open(plik(k, nr)).convert("RGB").resize((B, B)), (x, y0 + 30 + j * (B + 4)))
        d.text((x, y0 + 34 + 2 * (B + 4)), k, fill="black", font=F)
ark.save(ROOT / "qc" / "arkusze" / "warianty_tematu.png")
print("ok")
