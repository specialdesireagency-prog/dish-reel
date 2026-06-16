"""Seedance image-to-video icin sinematik prompt uretici.

I2V'de modele konuyu yeniden anlatmazsin (konu zaten goselde) -> HAREKET, KAMERA,
ISIK EVRIMI ve ATMOSFER tarif edersin. En iyi sonuc icin: tek net kamera hareketi,
yumusak isik gecisi, sig alan derinligi, premium reklam tonu.
"""

MASTER = (
    "Cinematic slow dolly-in toward the {dish}, hero food-commercial shot. "
    "Gentle steam rising, glistening juicy textures and melting details catching the light, "
    "tiny natural motion (a drip, a slow sizzle). "
    "Warm {tone} key light slowly blooms from the side, deepening contrast and richness. "
    "Shallow depth of field with soft creamy bokeh, delicate rack focus settling on the dish. "
    "Premium restaurant advertisement mood, photorealistic, high dynamic range, "
    "smooth stabilized camera, vertical 9:16 framing. No text, no people, no hands."
)

# Alternatif kamera hareketleri (cesitlilik icin)
CAMERA_VARIANTS = {
    "dolly_in": "Cinematic slow dolly-in",
    "orbit": "Slow 180-degree orbit around",
    "top_down": "Smooth top-down descent toward",
    "rack_focus": "Static frame with elegant rack focus onto",
}


def build(dish="signature dish", tone="golden-hour", camera="dolly_in"):
    move = CAMERA_VARIANTS.get(camera, CAMERA_VARIANTS["dolly_in"])
    prompt = MASTER.format(dish=dish, tone=tone)
    # ilk cumledeki kamera hareketini sec
    return prompt.replace("Cinematic slow dolly-in", move)


if __name__ == "__main__":
    print(build("smash cheeseburger with crispy onions and fries"))
