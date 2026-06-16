"""Taranacak mutfak kategorileri. Istedigin gibi ekle/cikar.

Her kategori ayri klasore (out/<kategori>/) yazilir ve ayri ayri islenir.
"""

CUISINES = [
    "burger",
    "kebap",
    "pizza",
    "sushi",
    "doner",
    "lahmacun",
    "balik / deniz urunleri",
    "steakhouse",
    "kahvalti",
    "italyan",
    "cig kofte",
    "manti",
    "tatli / pastane",
    "cafe brunch",
    "vegan",
]


def slug(name: str) -> str:
    """Klasor adi icin guvenli sade isim."""
    keep = "abcdefghijklmnopqrstuvwxyz0123456789-"
    s = name.lower().replace(" / ", "-").replace(" ", "-")
    return "".join(c for c in s if c in keep) or "kategori"
