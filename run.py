"""Dish Reel otomasyonu - ANA CALISTIRICI (WhatsApp gonderim kuyrugu surumu).

Akis (her mutfak kategorisi icin ayri ayri):
  1) Places API ile restoranlari + TELEFONLARINI bul
  2) Her restoranin fotolarini indir
  3) Vision ile YEMEK fotolarini ayikla + hero sec
  4) Hero foto + sinematik prompt -> BytePlus Seedance 1.5 Pro -> reel.mp4 (LOKAL)
  5) Her restoran icin hazir WhatsApp mesaji + tikla-konus (wa.me) linki uret
  6) Hepsini out/outreach_queue.html (gonderim listesi) icine yaz

WhatsApp gonderimi ELLE yapilir: kuyruktan butona bas -> mesaj acilir ->
ilgili reel.mp4'i ekle -> gonder. (Ban riskini azaltmak icin az sayida, elle.)

Kullanim:
  python run.py                         -> tum kategoriler
  python run.py --cuisine burger --limit 5
"""
import os, json, argparse, traceback
from dotenv import load_dotenv

load_dotenv()

import places, vision, prompt_builder, reel_seedance, storage, whatsapp
from cuisines import CUISINES, slug

CITY = os.environ.get("TARGET_CITY", "Istanbul")
OUT = "out"


def normalize(place):
    """Google Places ham kaydini sade bir dict'e cevir (telefon dahil)."""
    return {
        "id": place.get("id", ""),
        "name": (place.get("displayName", {}) or {}).get("text", "Restoran"),
        "address": place.get("formattedAddress", ""),
        "phone": place.get("internationalPhoneNumber") or place.get("nationalPhoneNumber"),
        "photos": [p.get("name") for p in (place.get("photos") or []) if p.get("name")],
    }


def process_restaurant(r, cuisine, cat_dir):
    rid = (r["id"] or r["name"]).replace("/", "_")[:40]
    rdir = os.path.join(cat_dir, rid)
    os.makedirs(rdir, exist_ok=True)
    name = r["name"]
    print(f"   -> {name}")

    # 2) fotolar (en fazla 8)
    photos = []
    for i, pname in enumerate(r["photos"][:8]):
        dest = os.path.join(rdir, f"photo_{i}.jpg")
        try:
            places.download_photo(pname, dest); photos.append(dest)
        except Exception as e:
            print(f"      foto inmedi: {e}")
    if not photos:
        print("      foto yok, atlandi"); return None

    # 3) vision: YEMEK fotolarini ayikla + hero sec
    scores = vision.score_photos(photos)
    weakest, hero = vision.pick_weakest_and_hero(scores)
    if hero is None:
        print("      yemek fotosu bulunamadi, atlandi"); return None
    hero_path = photos[hero["index"]]

    # 4) hero'yu yukle (Seedance ACIK URL ister) -> reel uret (lokal kalir)
    dish = f"signature {cuisine.split(' /')[0]} dish"
    prompt = prompt_builder.build(dish=dish)
    hero_url = storage.upload(hero_path, key=f"{slug(name)}-{rid}/hero.jpg")
    reel_path = os.path.join(rdir, "reel.mp4")
    reel_seedance.generate_reel(prompt=prompt, image_url=hero_url, dest=reel_path)

    # 5) WhatsApp mesaji + link
    msg = whatsapp.build_message(name)
    link = whatsapp.wa_link(r["phone"], msg)

    return {"id": rid, "name": name, "cuisine": cuisine, "phone": r["phone"],
            "reel_path": reel_path, "wa_link": link, "message": msg}


def run_cuisine(cuisine, limit):
    print(f"\n== {cuisine} ==")
    cat_dir = os.path.join(OUT, slug(cuisine))
    os.makedirs(cat_dir, exist_ok=True)
    raw = places.search_restaurants(CITY, cuisine, limit=limit)
    results = []
    for place in raw:
        try:
            res = process_restaurant(normalize(place), cuisine, cat_dir)
            if res: results.append(res)
        except Exception:
            traceback.print_exc()
    with open(os.path.join(cat_dir, "pipeline.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cuisine", help="Tek bir kategori (bos ise hepsi taranir)")
    ap.add_argument("--limit", type=int, default=int(os.environ.get("LIMIT_PER_CUISINE", 5)))
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    cuisines = [args.cuisine] if args.cuisine else CUISINES
    all_rows = []
    for c in cuisines:
        all_rows.extend(run_cuisine(c, args.limit))

    # 6) tek bir gonderim kuyrugu (tum kategoriler)
    queue_path = os.path.join(OUT, "outreach_queue.html")
    whatsapp.build_queue_html(all_rows, queue_path)
    print(f"\nBITTI. Toplam {len(all_rows)} restoran islendi.")
    print(f"Gonderim listesi: {queue_path}  (tarayicida ac, butona bas, reel.mp4'i ekle, gonder)")


if __name__ == "__main__":
    main()
