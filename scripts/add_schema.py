"""Aggiunge dati strutturati JSON-LD a tutte le pagine del sito.
Idempotente: se il blocco e' gia' presente, non fa nulla.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://gabriruss1.github.io/preventivi24/"

ORG = {
    "@type": "Organization",
    "@id": BASE + "#organization",
    "name": "Preventivi24",
    "url": BASE,
    "email": "russo.enterprise.biz@gmail.com",
    "description": "Riscrittura di preventivi su tre opzioni per installatori e PMI.",
    "areaServed": {"@type": "Country", "name": "Italy"},
}
WEBSITE = {
    "@type": "WebSite",
    "@id": BASE + "#website",
    "url": BASE,
    "name": "Preventivi24",
    "publisher": {"@id": BASE + "#organization"},
    "inLanguage": "it",
}
SERVICE = {
    "@type": "Service",
    "name": "Riscrittura preventivi su 3 opzioni",
    "serviceType": "Consulenza commerciale per installatori e PMI",
    "provider": {"@id": BASE + "#organization"},
    "areaServed": {"@type": "Country", "name": "Italy"},
    "offers": [
        {"@type": "Offer", "name": "Pilota", "price": "190", "priceCurrency": "EUR"},
        {"@type": "Offer", "name": "Sistema", "price": "1290", "priceCurrency": "EUR"},
        {"@type": "Offer", "name": "Gestione", "price": "490", "priceCurrency": "EUR"},
    ],
}

changed = []
for path in sorted(ROOT.glob("*.html")):
    html = path.read_text(encoding="utf-8")
    if 'id="p24-schema"' in html:
        continue
    title_m = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    canon_m = re.search(r'<link rel="canonical" href="([^"]+)"', html, re.I)
    title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else "Preventivi24"
    url = canon_m.group(1) if canon_m else BASE + path.name
    webpage = {
        "@type": "WebPage",
        "url": url,
        "name": title,
        "isPartOf": {"@id": BASE + "#website"},
        "inLanguage": "it",
    }
    graph = {
        "@context": "https://schema.org",
        "@graph": [ORG, WEBSITE, webpage, SERVICE],
    }
    block = (
        '<script type="application/ld+json" id="p24-schema">\n'
        + json.dumps(graph, ensure_ascii=False, indent=2)
        + "\n</script>\n"
    )
    if "</head>" not in html:
        continue
    html = html.replace("</head>", block + "</head>", 1)
    path.write_text(html, encoding="utf-8")
    changed.append(path.name)

print("Pagine aggiornate:", len(changed))
for name in changed:
    print(" -", name)
