"""Vision modeli ile foto skorlama + YEMEK FOTOSU tespiti (OpenAI-uyumlu uc nokta).

Her foto icin: bu bir yemek fotosu mu (is_food), imza yemegi mi (is_signature),
ve kalite skoru (0-100). Reel sadece gercek yemek fotolari arasindan secilir;
ic mekan / menu / logo / dis cephe fotolari elenir.
"""
import os, base64, json, requests

VISION_API_KEY = os.environ.get("VISION_API_KEY", "")
VISION_BASE_URL = os.environ.get("VISION_BASE_URL", "https://api.openai.com/v1")
VISION_MODEL = os.environ.get("VISION_MODEL", "gpt-4o")

PROMPT = (
    "Sen bir food-photography editorusun. Sana bir restoranin fotograflari verilecek. "
    "Her foto icin degerlendir: gercek bir YEMEK/icecek fotosu mu (is_food), restoranin "
    "one cikan imza yemegi mi (is_signature), ve 0-100 kalite skoru (isik, netlik, "
    "kompozisyon, istah acicilik). Ic mekan, dis cephe, menu, logo, insan fotolari "
    "is_food=false olmali. SADECE su JSON dizisini dondur:\n"
    '[{"index": 0, "label": "...", "is_food": true, "is_signature": true, "score": 0}]'
)


def _b64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def score_photos(image_paths):
    content = [{"type": "text", "text": PROMPT}]
    for i, p in enumerate(image_paths):
        content.append({"type": "text", "text": f"index {i}:"})
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/jpeg;base64,{_b64(p)}"},
        })
    body = {"model": VISION_MODEL, "temperature": 0,
            "messages": [{"role": "user", "content": content}]}
    r = requests.post(f"{VISION_BASE_URL}/chat/completions",
                      headers={"Authorization": f"Bearer {VISION_API_KEY}",
                               "Content-Type": "application/json"},
                      json=body, timeout=120)
    r.raise_for_status()
    txt = r.json()["choices"][0]["message"]["content"]
    s, e = txt.find("["), txt.rfind("]") + 1
    return json.loads(txt[s:e])


def pick_weakest_and_hero(scores):
    """Sadece yemek fotolari arasindan sec. Yemek yoksa None doner."""
    food = [s for s in scores if s.get("is_food")]
    if not food:
        return None, None
    signature = [s for s in food if s.get("is_signature")] or food
    weakest = min(signature, key=lambda s: s["score"])
    hero = max(food, key=lambda s: s["score"])
    return weakest, hero
