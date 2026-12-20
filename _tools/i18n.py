"""Maakt /pl/ en /en/ opnieuw aan uit de Nederlandse index.html.

Gebruik:  python3 _tools/i18n.py
Werkwijze: pas ALLEEN index.html (NL) aan, voeg nieuwe/gewijzigde zinnen toe aan T hieronder,
en draai dit script. Het stopt met een foutmelding als een NL-zin niet (meer) gevonden wordt,
zodat er nooit stilletjes Nederlands op de PL/EN-pagina blijft staan.
(Mappen met een _ ervoor worden door GitHub Pages niet gepubliceerd.)
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://barbershopmillionhair.nl/"

HREFLANG = "".join('<link rel="alternate" hreflang="%s" href="%s">\n' % (h, u) for h, u in
                   (("nl", BASE), ("pl", BASE + "pl/"), ("en", BASE + "en/"), ("x-default", BASE)))

FLAG = {
 "nl": '<svg viewBox="0 0 9 6" aria-hidden="true"><path fill="#AE1C28" d="M0 0h9v2H0z"/><path fill="#fff" d="M0 2h9v2H0z"/><path fill="#21468B" d="M0 4h9v2H0z"/></svg>',
 "pl": '<svg viewBox="0 0 8 5" aria-hidden="true"><path fill="#fff" d="M0 0h8v2.5H0z"/><path fill="#DC143C" d="M0 2.5h8V5H0z"/></svg>',
 "en": '<svg viewBox="0 0 60 30" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path fill="#012169" d="M0 0h60v30H0z"/><path d="M0 0l60 30M60 0L0 30" stroke="#fff" stroke-width="6"/><path d="M0 0l60 30M60 0L0 30" stroke="#C8102E" stroke-width="3"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/><path d="M30 0v30M0 15h60" stroke="#C8102E" stroke-width="6"/></svg>',
}
LANGNAME = {"nl": "Nederlands", "pl": "Polski", "en": "English"}

LANG_CSS = """
/* ---------- TAALKEUZE ---------- */
.lang{display:flex;gap:2px;align-items:center;order:3;margin-left:22px}
.burger{order:4}
.lang a{display:flex;align-items:center;gap:5px;font-size:12px;font-weight:700;letter-spacing:.05em;color:var(--muted);text-decoration:none;padding:6px 7px;border-radius:6px;transition:color .2s,background .2s}
.lang a:hover{color:var(--ink)}
.lang a[aria-current]{color:var(--ink);background:rgba(255,255,255,.1)}
.lang svg{width:16px;height:11px;border-radius:2px;flex:none}
@media (max-width:1060px){.menu{gap:20px}.lang{margin-left:14px}.lang b{display:none}}
@media (max-width:820px){.lang{margin-left:auto;margin-right:4px}.lang a{padding:8px 6px}.lang svg{width:20px;height:14px}}
"""
CSS_START = "\n/* ---------- TAALKEUZE ---------- */"


def switcher(cur, prefix):
    hrefs = {"nl": prefix or "./", "pl": prefix + "pl/", "en": prefix + "en/"}
    out = ['<div class="lang" role="group" aria-label="Taal · Język · Language">']
    for code in ("nl", "pl", "en"):
        cur_attr = ' aria-current="page"' if code == cur else ""
        out.append('  <a href="%s" hreflang="%s" lang="%s" aria-label="%s"%s>%s<b>%s</b></a>'
                   % (hrefs[code], code, code, LANGNAME[code], cur_attr, FLAG[code], code.upper()))
    out.append('</div>')
    return "\n    ".join(out) + "\n    "


def strip(html):
    """Haal taalknop, hreflang en taal-CSS weg -> 'kale' NL-bron."""
    html = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', "", html)
    html = re.sub(r'<div class="lang".*?</div>\n    ', "", html, count=1, flags=re.S)
    i = html.find(CSS_START)
    if i != -1:
        j = html.index("</style>", i)
        html = html[:i] + "\n" + html[j:]
    return html


def add(html, cur, prefix):
    html = html.replace('<link rel="canonical"', HREFLANG + '<link rel="canonical"', 1)
    html = html.replace('<button class="burger"', switcher(cur, prefix) + '<button class="burger"', 1)
    html = html.replace("\n</style>", LANG_CSS + "</style>", 1)
    return html


def rep(html, pairs, lang):
    for old, new in pairs:
        if old not in html:
            sys.exit("[%s] NL-tekst niet gevonden (pas T aan): %r" % (lang, old))
        html = html.replace(old, new)
    return html


# (nl, pl, en) -- volgorde is belangrijk: specifieke/langere zinnen eerst
T = [
 ('<html lang="nl">', '<html lang="pl">', '<html lang="en">'),
 ('<title>Barbershop Million Hair · Barber Zevenaar</title>', '<title>Barber w Zevenaar · Barbershop Million Hair</title>', '<title>Barber in Zevenaar · Barbershop Million Hair</title>'),
 ('content="Barbershop Million Hair · Barber Zevenaar"', 'content="Barber w Zevenaar · Barbershop Million Hair"', 'content="Barber in Zevenaar · Barbershop Million Hair"'),
 ('<link rel="canonical" href="https://barbershopmillionhair.nl/">', '<link rel="canonical" href="https://barbershopmillionhair.nl/pl/">', '<link rel="canonical" href="https://barbershopmillionhair.nl/en/">'),
 ('<meta property="og:url" content="https://barbershopmillionhair.nl/">', '<meta property="og:url" content="https://barbershopmillionhair.nl/pl/">', '<meta property="og:url" content="https://barbershopmillionhair.nl/en/">'),
 ('content="nl_NL"', 'content="pl_PL"', 'content="en_GB"'),
 ('content="Barber in Zevenaar: Barbershop Million Hair. Fades, knippen en baard. Nieuwe Doelenstraat 8. Maak direct online een afspraak of bel 06 846 923 60."',
  'content="Barber w Zevenaar: Barbershop Million Hair. Fade, strzyżenie i broda. Nieuwe Doelenstraat 8. Umów się online lub zadzwoń: 06 846 923 60."',
  'content="Barber in Zevenaar, the Netherlands: Barbershop Million Hair. Fades, haircuts and beard trims. Nieuwe Doelenstraat 8. Book online or call +31 6 846 923 60."'),
 ('src="images/', 'src="../images/', 'src="../images/'),
 ('href="images/', 'href="../images/', 'href="../images/'),
 ('url("images/', 'url("../images/', 'url("../images/'),
 # nav
 ('>Prijzen</a>', '>Cennik</a>', '>Prices</a>'),
 ('>Over ons</a>', '>O nas</a>', '>About</a>'),
 ('>Reviews</a></li>', '>Opinie</a></li>', '>Reviews</a></li>'),
 ('Ons werk', 'Nasze prace', 'Our work'),
 ('Tijden &amp; route', 'Godziny i dojazd', 'Hours &amp; directions'),
 ('>Bel ons</a>', '>Zadzwoń</a>', '>Call us</a>'),
 # hero
 ('Openingstijden laden…', 'Ładowanie godzin…', 'Loading hours…'),
 ('Zevenaar · Sinds 2019', 'Zevenaar · Od 2019', 'Zevenaar · Since 2019'),
 ('</span> reviews</a>', '</span> opinii</a>', '</span> reviews</a>'),
 ('Een frisse fade, een strak getrimde baard of gewoon even bijwerken? Bij Million Hair zit je goed. In het centrum van Zevenaar, zes dagen per week voor je open.',
  'Świeży fade, równo przycięta broda czy szybkie odświeżenie fryzury? W Million Hair jesteś w dobrych rękach. W centrum Zevenaar, otwarte sześć dni w tygodniu.',
  "A fresh fade, a sharp beard trim or just a quick tidy-up? At Million Hair you're in good hands. In the centre of Zevenaar, open six days a week."),
 ('Maak een afspraak', 'Umów wizytę', 'Book an appointment'),
 # prices
 ('<h2>Onze prijzen</h2>', '<h2>Nasz cennik</h2>', '<h2>Our prices</h2>'),
 ('<h3>Knippen + baard</h3>', '<h3>Strzyżenie + broda</h3>', '<h3>Haircut + beard</h3>'),
 ('<h3>Knippen</h3>', '<h3>Strzyżenie</h3>', '<h3>Haircut</h3>'),
 ('<h3>Baard</h3>', '<h3>Broda</h3>', '<h3>Beard</h3>'),
 ('Fade, taper of klassiek, altijd strak afgewerkt. 25 min.', 'Fade, taper lub klasycznie, zawsze starannie wykończone. 25 min.', 'Fade, taper or classic, always a clean finish. 25 min.'),
 ('Haar en baard in één keer strak verzorgd. 30 min.', 'Włosy i broda dopracowane za jednym razem. 30 min.', 'Hair and beard sorted in one go. 30 min.'),
 ('Trimmen, strakke lijnen en verzorging.', 'Trymowanie, ostre kontury i pielęgnacja.', 'Trim, sharp lines and care.'),
 ('Kies een tijd →', 'Wybierz termin →', 'Pick a time →'),
 ('Bel voor een afspraak →', 'Zadzwoń, aby się umówić →', 'Call to book →'),
 ('>Populair<', '>Popularne<', '>Popular<'),
 ('€27,50</div>', '€27,50</div>', '€27.50</div>'),
 # about
 ('<div class="kicker">Over ons</div>', '<div class="kicker">O nas</div>', '<div class="kicker">About us</div>'),
 ('Meer dan een knipbeurt', 'Więcej niż strzyżenie', 'More than a haircut'),
 ('Sinds 2019 knippen we in het centrum van Zevenaar, aan de Nieuwe Doelenstraat 8. Bij Million Hair kom je binnen voor een frisse coupe en loop je met een goed gevoel weer naar buiten. We nemen de tijd, luisteren naar wat je wilt en leveren elke keer strak werk af.',
  'Od 2019 roku strzyżemy w centrum Zevenaar, przy Nieuwe Doelenstraat 8. Do Million Hair przychodzisz po świeżą fryzurę, a wychodzisz w świetnym humorze. Nie spieszymy się, słuchamy, czego chcesz, i za każdym razem robimy porządną robotę.',
  "Since 2019 we've been cutting hair in the centre of Zevenaar, at Nieuwe Doelenstraat 8. At Million Hair you walk in for a fresh cut and walk out feeling good. We take our time, listen to what you want and deliver sharp work every time."),
 ('Je wordt geknipt door ', 'Strzyże Cię ', 'Your barber is '),
 ('. Vaste klant of voor het eerst? Iedereen is welkom. Maak online een afspraak of bel even, dan zit je zo in de stoel.',
  '. Stały klient czy pierwszy raz? Każdy jest mile widziany. Umów się online albo zadzwoń, a zaraz siedzisz w fotelu.',
  ". Regular or first time? Everyone's welcome. Book online or give us a call and you'll be in the chair in no time."),
 ('<b>Sinds 2019</b>', '<b>Od 2019</b>', '<b>Since 2019</b>'),
 ('vertrouwd adres in Zevenaar', 'sprawdzone miejsce w Zevenaar', 'a trusted spot in Zevenaar'),
 ('<b>6 dagen</b>', '<b>6 dni</b>', '<b>6 days</b>'),
 ('per week open, vrijdag tot 20:00', 'w tygodniu, w piątek do 20:00', 'a week, Fridays until 20:00'),
 ('<b>Centrum</b>', '<b>Centrum</b>', '<b>Centre</b>'),
 # reviews
 ('<h2>Wat klanten zeggen</h2>', '<h2>Co mówią klienci</h2>', '<h2>What clients say</h2>'),
 ('aria-label="5 sterren"', 'aria-label="5 gwiazdek"', 'aria-label="5 stars"'),
 ('<span>gemiddeld, op basis van <span', '<span>średnio, na podstawie <span', '<span>average, based on <span'),
 ('</span> beoordelingen op Knipklok</span>', '</span> ocen na Knipklok (opinie po niderlandzku)</span>', '</span> ratings on Knipklok (reviews in Dutch)</span>'),
 ('Alle reviews lezen', 'Wszystkie opinie', 'Read all reviews'),
 # instagram
 ("Fades, baarden en het laatste werk van Onur. Bekijk alle foto's op Instagram.", "Fade'y, brody i najnowsze prace Onura. Zobacz wszystkie zdjęcia na Instagramie.", "Fades, beards and Onur's latest work. See all photos on Instagram."),
 ('Volg ons op Instagram', 'Obserwuj nas na Instagramie', 'Follow us on Instagram'),
 # visit
 ('>Langskomen<', '>Odwiedź nas<', '>Visit us<'),
 ('<h3>Openingstijden</h3>', '<h3>Godziny otwarcia</h3>', '<h3>Opening hours</h3>'),
 ('<h3>Hier vind je ons</h3>', '<h3>Tu nas znajdziesz</h3>', '<h3>Find us here</h3>'),
 ('alt="Gevel van Barbershop Million Hair aan de Nieuwe Doelenstraat"', 'alt="Fasada Barbershop Million Hair przy Nieuwe Doelenstraat"', 'alt="Front of Barbershop Million Hair on Nieuwe Doelenstraat"'),
 ('Tel. 06 846 923 60', 'Tel. 06 846 923 60', 'Tel. +31 6 846 923 60'),
 ('Route plannen →', 'Wyznacz trasę →', 'Get directions →'),
 # book band
 ('Tijd voor een fresh cut?', 'Czas na świeże cięcie?', 'Time for a fresh cut?'),
 ('Plan zelf online een tijd in of bel Onur even. Wij zorgen voor de rest.', 'Zarezerwuj termin online albo zadzwoń do Onura. Resztą zajmiemy się my.', "Book a slot online or give Onur a call. We'll take care of the rest."),
 ('>Bel 06 846 923 60<', '>Zadzwoń 06 846 923 60<', '>Call 06 846 923 60<'),
 ('>Route</a>', '>Dojazd</a>', '>Directions</a>'),
 # callbar
 ('Bellen</a>', 'Zadzwoń</a>', 'Call</a>'),
 ('Afspraak</a>', 'Wizyta</a>', 'Book</a>'),
 # JS
 ('["Zondag","Maandag","Dinsdag","Woensdag","Donderdag","Vrijdag","Zaterdag"]',
  '["Niedziela","Poniedziałek","Wtorek","Środa","Czwartek","Piątek","Sobota"]',
  '["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]'),
 ('" (vandaag)"', '" (dziś)"', '" (today)"'),
 ('"Nu open · tot "', '"Otwarte · do "', '"Open now · until "'),
 ('"Gesloten · vandaag open om "', '"Zamknięte · dziś otwieramy o "', '"Closed · opens today at "'),
 ('txt.textContent="Gesloten · "+(i===1?"morgen":NAMES[n].toLowerCase())+" open om "+HOURS[n][0];',
  'txt.textContent="Zamknięte · otwieramy "+(i===1?"jutro":"w "+["niedzielę","poniedziałek","wtorek","środę","czwartek","piątek","sobotę"][n])+" o "+HOURS[n][0];',
  'txt.textContent="Closed · opens "+(i===1?"tomorrow":NAMES[n])+" at "+HOURS[n][0];'),
 (':"Gesloten"', ':"Zamknięte"', ':"Closed"'),
]


def main():
    nl_path = os.path.join(ROOT, "index.html")
    base = strip(open(nl_path, encoding="utf-8").read())
    open(nl_path, "w", encoding="utf-8").write(add(base, "nl", ""))
    for idx, lang in ((1, "pl"), (2, "en")):
        html = rep(base, [(t[0], t[idx]) for t in T], lang)
        if lang == "en":   # Engelse notatie voor het gemiddelde
            html = re.sub(r'(data-kk="avg">)(\d),(\d)<', r'\1\2.\3<', html)
        os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
        open(os.path.join(ROOT, lang, "index.html"), "w", encoding="utf-8").write(add(html, lang, "../"))
    print("NL, PL en EN bijgewerkt")


if __name__ == "__main__":
    main()
