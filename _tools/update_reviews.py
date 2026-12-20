"""Haalt de actuele review-score van Knipklok op en zet die in alle taalversies.

Draait automatisch via .github/workflows/reviews.yml (dagelijks).
Wijzigt alleen iets als de cijfers echt veranderd zijn en er geldig uitzien.
"""
import os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "https://knipklok.nl/shops/barbershop-million-hair-zevenaar"
PAGES = {"index.html": ",", "pl/index.html": ",", "en/index.html": "."}


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (review-sync)"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    m = re.search(r"Gemiddelde beoordeling ([0-9]+(?:[.,][0-9])?) uit 5\. Op basis van ([0-9]+) beoordelingen", html)
    if not m:
        sys.exit("Score niet gevonden op Knipklok (pagina veranderd?) - niets aangepast.")
    return float(m.group(1).replace(",", ".")), int(m.group(2))


def main():
    avg, count = fetch()
    cur = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    old = re.search(r'"reviewCount":"(\d+)"', cur)
    old_count = int(old.group(1)) if old else 0
    # Veiligheidscheck: geen rare waarden of plotselinge grote daling overnemen
    if not (1.0 <= avg <= 5.0) or count < 100 or count < old_count * 0.9:
        sys.exit("Onlogische waarden (%.1f / %d, was %d) - niets aangepast." % (avg, count, old_count))
    changed = False
    for page, sep in PAGES.items():
        path = os.path.join(ROOT, page)
        if not os.path.exists(path):
            continue
        h = open(path, encoding="utf-8").read()
        n = h
        n = re.sub(r'(data-kk="avg">)[0-9][.,][0-9](<)', r"\g<1>%s\g<2>" % ("%.1f" % avg).replace(".", sep), n)
        n = re.sub(r'(data-kk="count">)[0-9]+(<)', r"\g<1>%d\g<2>" % count, n)
        n = re.sub(r'"ratingValue":"[^"]*"', '"ratingValue":"%.1f"' % avg, n)
        n = re.sub(r'"reviewCount":"[^"]*"', '"reviewCount":"%d"' % count, n)
        if n != h:
            open(path, "w", encoding="utf-8").write(n)
            changed = True
    print(("Bijgewerkt naar" if changed else "Al actueel:"), "%.1f uit %d" % (avg, count))


if __name__ == "__main__":
    main()
