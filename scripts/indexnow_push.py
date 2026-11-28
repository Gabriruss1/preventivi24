"""Notifica le URL del sito a IndexNow (Bing, Yandex e altri motori).
La chiave deve essere pubblicata come file .txt alla radice del sito.
"""
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://gabriruss1.github.io/preventivi24/"
KEY = "b7f3c1e9a24d6085f2c47a1d9b3e0f62"

urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
payload = {
    "host": "gabriruss1.github.io",
    "key": KEY,
    "keyLocation": BASE + KEY + ".txt",
    "urlList": urls,
}
req = urllib.request.Request(
    "https://api.indexnow.org/indexnow",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json; charset=utf-8"},
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print("Status:", r.status)
        print("Risposta:", r.read().decode("utf-8", "replace")[:500])
        print("URL inviate:", len(urls))
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode("utf-8", "replace")[:500])
except Exception as e:
    print("Errore:", repr(e))
