# 🍔 Dish Reel

**Turn a restaurant's weakest dish photo into a cinematic 9:16 reel — automatically.**

Dish Reel is an end-to-end automation pipeline for restaurant marketing. Give it a city and a cuisine, and it discovers restaurants, scores their food photos with a vision model, regenerates the best dish as a cinematic vertical reel, and prepares ready-to-send outreach (WhatsApp message + QR landing page).

---

## ✨ Features

- 🔎 **Restaurant discovery** via Google Places API (by city + cuisine)
- 🖼️ **AI photo scoring** — a vision model picks the strongest "hero" shot and the weakest signature-dish shot
- 🎨 **Brand color extraction** from the hero image
- 🎬 **Cinematic reel generation** (image-to-video, 9:16) via BytePlus Seedance 1.5 Pro
- ☁️ **Media hosting** on Cloudflare R2 / AWS S3
- 💬 **Outreach kit** — prewritten WhatsApp message + click-to-chat link per restaurant
- 📂 **Organized output** — every restaurant gets its own folder with the reel, landing page, and outreach data

---

## 🔧 How it works

```
City + cuisine
   -> Google Places (restaurants + photos)
   -> Vision model (score photos, pick hero / weakest)
   -> Color extraction (brand palette)
   -> Seedance 1.5 Pro (image-to-video, 9:16 reel)
   -> Upload to R2/S3 (public URL)
   -> Generate QR + landing page
   -> Build WhatsApp outreach queue
```

---

## 🧰 Tech stack

| Layer | Service |
|-------|---------|
| Restaurant data | Google Places API |
| Photo selection | OpenAI-compatible vision model (e.g. GPT-4o) |
| Reel generation | BytePlus Seedance 1.5 Pro |
| Media storage | Cloudflare R2 / AWS S3 |
| Outreach | WhatsApp Business (manual send) |
| Runtime | Python |

---

## 🚀 Getting started

### Prerequisites
- Python 3.10+
- API keys for: Google Places, BytePlus (Seedance), an OpenAI-compatible vision model, and an S3-compatible store (Cloudflare R2 or AWS S3)

### Installation
```bash
git clone https://github.com/<your-username>/dish-reel.git
cd dish-reel
pip install -r requirements.txt
```

### Configuration
Copy the example env file and fill in your own keys:
```bash
cp .env.example .env
```
Then edit `.env` and set every value. **Never commit your real `.env`.**

### Usage
Run a small test first:
```bash
python run.py --cuisine burger --limit 2
```
Then run the full pipeline:
```bash
python run.py
```

---

## 📂 Output

```
out/
├── burger/
│   ├── pipeline.json
│   └── <restaurant>/
│       ├── photo_0.jpg
│       ├── reel.mp4
│       └── index.html
└── outreach_queue.html
```

---

## ⚠️ Disclaimer

- This tool calls paid third-party APIs. **You are responsible for your own usage costs.** Always start with small limits.
- Respect the Google Places Photos terms of use (attribution, caching rules).
- Sending unsolicited (cold) WhatsApp messages may violate WhatsApp's Business Policy and can get your number banned. Send manually, in low volume, and personalized — or get restaurants to message you first.

---

## 📜 License

MIT — see [LICENSE](LICENSE).
