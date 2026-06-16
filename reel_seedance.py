"""BytePlus ModelArk - Seedance 1.5 Pro image-to-video.

Resmi akis: video generation task olustur -> durumu sorgula -> video_url indir.
Doc: ModelArk > Video generation API > Create/Retrieve a video generation task.

ONEMLI:
- BYTEPLUS_ARK_BASE bolgene gore degisir (konsoldan dogrula).
- SEEDANCE_MODEL_ID konsoldaki model/endpoint ID'sidir.
- image_url HERKESE ACIK bir URL olmali (S3/CDN/host). Lokal dosya calismaz;
  hero foto'sunu once host'una yukleyip URL'ini ver.
"""
import os, time, requests

ARK_BASE = os.environ.get("BYTEPLUS_ARK_BASE", "https://ark.ap-southeast.bytepluses.com/api/v3")
ARK_KEY = os.environ.get("BYTEPLUS_API_KEY", "")
MODEL_ID = os.environ.get("SEEDANCE_MODEL_ID", "seedance-1-5-pro")


def create_i2v_task(prompt, image_url, ratio="9:16", resolution="1080p",
                    duration=5, camera_fixed=False):
    """Image-to-video gorevi olustur. Seedance parametreleri prompt'a --komut olarak eklenir."""
    cmd = (f" --resolution {resolution} --ratio {ratio} "
           f"--duration {duration} --camerafixed {str(camera_fixed).lower()}")
    body = {
        "model": MODEL_ID,
        "content": [
            {"type": "text", "text": prompt + cmd},
            {"type": "image_url", "image_url": {"url": image_url}},
        ],
    }
    r = requests.post(f"{ARK_BASE}/contents/generations/tasks",
                      headers={"Authorization": f"Bearer {ARK_KEY}",
                               "Content-Type": "application/json"},
                      json=body, timeout=60)
    r.raise_for_status()
    return r.json()["id"]


def wait_for_video(task_id, poll=5, timeout=900):
    url = f"{ARK_BASE}/contents/generations/tasks/{task_id}"
    waited = 0
    while waited < timeout:
        r = requests.get(url, headers={"Authorization": f"Bearer {ARK_KEY}"}, timeout=30)
        r.raise_for_status()
        data = r.json()
        status = data.get("status")
        if status == "succeeded":
            content = data.get("content", {})
            return content.get("video_url") or data.get("video_url")
        if status in ("failed", "cancelled"):
            raise RuntimeError(f"Seedance gorevi basarisiz: {data}")
        time.sleep(poll)
        waited += poll
    raise TimeoutError("Seedance video zaman asimina ugradi")


def download(video_url, dest):
    r = requests.get(video_url, stream=True, timeout=180)
    r.raise_for_status()
    with open(dest, "wb") as f:
        for chunk in r.iter_content(8192):
            f.write(chunk)
    return dest


def generate_reel(prompt, image_url, dest):
    tid = create_i2v_task(prompt, image_url)
    print("Seedance task:", tid)
    video_url = wait_for_video(tid)
    return download(video_url, dest)
