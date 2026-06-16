"""WhatsApp yari-otomatik gonderim kuyrugu.

Her restoran icin: telefonu normalize et, hazir mesaj + tikla-konus (wa.me) linki uret.
Reel videosu mp4 olarak LOKAL kalir; kullanici WhatsApp'ta elle ekler.
Ban riskini azaltmak icin: az sayida, kisisellestirilmis, ELLE gonderim.
"""
import urllib.parse, html


def normalize_phone(phone):
    """+90 212 ... -> 90212... (sadece rakam). wa.me bu formati ister."""
    digits = "".join(c for c in (phone or "") if c.isdigit())
    return digits or None


def build_message(name):
    return (
        f"Merhaba {name} ekibi! \U0001F44B\n\n"
        "En lezzetli tabaklarinizdan birini sinematik kisa bir tanitim videosuna (reel) "
        "donusturduk; sosyal medyada dikkat cekmesi icin hazirladik. Videoyu birazdan "
        "buradan paylasiyoruz \U0001F3AC\n\n"
        "Begenirseniz menunuzun tamami icin profesyonel icerik uretebiliriz. "
        "Bilgi almak ister misiniz?"
    )


def wa_link(phone, message):
    d = normalize_phone(phone)
    if not d:
        return None
    return "https://wa.me/" + d + "?text=" + urllib.parse.quote(message)


_ROW = """<tr>
  <td>__N__</td><td>__CAT__</td><td>__PHONE__</td>
  <td>__REEL__</td>
  <td>__BTN__</td>
</tr>"""

_PAGE = """<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>WhatsApp Gonderim Kuyrugu</title>
<style>
 body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;background:#0d0d0f;color:#eee;padding:20px}
 h1{font-size:22px;margin-bottom:4px}
 .sub{color:#9a9aa5;margin-bottom:18px;font-size:14px}
 table{width:100%;border-collapse:collapse;font-size:14px}
 th,td{padding:10px 12px;border-bottom:1px solid #26262d;text-align:left;vertical-align:top}
 th{color:#9a9aa5;font-weight:600}
 .btn{display:inline-block;background:#25D366;color:#06321b;font-weight:700;
      text-decoration:none;padding:9px 14px;border-radius:10px;white-space:nowrap}
 .reel{color:#bdbdc6;font-family:monospace;font-size:12px}
</style></head><body>
<h1>WhatsApp Gonderim Kuyrugu</h1>
<div class="sub">Butona bas -> WhatsApp mesaj yazili acilir -> ilgili reel.mp4'i EKLE -> Gonder. Gunde ~10 tane, elle gonder.</div>
<table>
<tr><th>Restoran</th><th>Kategori</th><th>Telefon</th><th>Eklenecek video</th><th>Aksiyon</th></tr>
__ROWS__
</table></body></html>"""


def build_queue_html(rows, out_path):
    body = []
    for r in rows:
        link = r.get("wa_link")
        btn = (f'<a class="btn" href="{link}" target="_blank">WhatsApp\'ta Ac</a>'
               if link else '<span style="color:#e06666">telefon yok</span>')
        body.append(_ROW
            .replace("__N__", html.escape(r.get("name", "")))
            .replace("__CAT__", html.escape(r.get("cuisine", "")))
            .replace("__PHONE__", html.escape(r.get("phone") or "-"))
            .replace("__REEL__", f'<span class="reel">{html.escape(r.get("reel_path",""))}</span>')
            .replace("__BTN__", btn))
    htmlout = _PAGE.replace("__ROWS__", "\n".join(body))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(htmlout)
    return out_path
