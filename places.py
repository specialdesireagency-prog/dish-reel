"""Google Places (New) API ile restoran + fotoğraf çekme."""
import os, shutil, requests

PLACES_KEY = os.environ.get("GOOGLE_PLACES_API_KEY", "")
BASE = "https://places.googleapis.com/v1"


def search_restaurants(city: str, cuisine: str, limit: int = 20):
    """Text Search -> restoran listesi."""
    url = f"{BASE}/places:searchText"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": PLACES_KEY,
        "X-Goog-FieldMask": (
            "places.id,places.displayName,places.formattedAddress,"
            "places.rating,places.userRatingCount,places.photos,"
            "places.internationalPhoneNumber,places.nationalPhoneNumber"
        ),
    }
    body = {"textQuery": f"{cuisine} restaurants in {city}", "pageSize": min(limit, 20)}
    r = requests.post(url, headers=headers, json=body, timeout=30)
    r.raise_for_status()
    return r.json().get("places", [])


def photo_media_url(photo_name: str, max_px: int = 1200) -> str:
    """photo_name örn: 'places/XXX/photos/YYY'."""
    return f"{BASE}/{photo_name}/media?key={PLACES_KEY}&maxWidthPx={max_px}"


def download_photo(photo_name: str, dest: str) -> str:
    r = requests.get(photo_media_url(photo_name), stream=True, timeout=60)
    r.raise_for_status()
    with open(dest, "wb") as f:
        shutil.copyfileobj(r.raw, f)
    return dest


if __name__ == "__main__":
    import sys, json
    res = search_restaurants(sys.argv[1], sys.argv[2], int(sys.argv[3] if len(sys.argv) > 3 else 5))
    print(json.dumps(res, indent=2, ensure_ascii=False))
