#!/usr/bin/env python3
"""Needs-based routing for the Churchill Center test site.

Rewrites the homepage, adds hub pages from treatments that already exist,
and updates shared chrome (nav, footer wordmark, breadcrumbs, related links).
Idempotent: safe to run again.
"""
import html
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)

ADDR = "289 W Huntington Dr, Ste 307, Arcadia, CA 91007"
PHONE = "(626) 842-9123"
TEL = "tel:626-842-9123"

# Groups are the treatments, guides, and live-site links already on this copy.
# Nothing here is a new service.
NEEDS = [
    {
        "id": "pain",
        "slug": "needs/pain/",
        "title": "Pain and nerve pain",
        "card": "Trigeminal neuralgia guide, and migraine and cluster headache.",
        "intro": "Two pages on this site: a patient guide to trigeminal neuralgia, and the drug-free option for migraine and cluster headache.",
        "pages": [
            ("trigeminal-neuralgia/", "New Regenerative Approaches to Trigeminal Neuralgia: A Patient Guide", "Patient guide"),
            ("the-drug-free-solution-for-migraine-and-cluster-headache/", "The Drug-Free Solution for Migraine and Cluster Headache", ""),
        ],
    },
    {
        "id": "recovery",
        "slug": "needs/recovery/",
        "title": "Joint and injury recovery",
        "card": "AcuRoma medical massage on this site. Joint pain and shockwave open the live site.",
        "intro": "AcuRoma medical massage is on this site. Joint pain regeneration and shockwave therapy open the live site.",
        "pages": [
            ("acuroma-wellness-lymphatic-therapy/", "AcuRoma™ Wellness & Lymphatic Therapy", "On this site"),
            ("https://thechurchillcenter.com/?page_id=11881", "Joint Pain Regeneration Treatment", "Page on the live site (not included in this test copy)."),
            ("https://thechurchillcenter.com/?page_id=12132", "Shockwave Therapy", "Page on the live site (not included in this test copy)."),
        ],
    },
    {
        "id": "energy",
        "slug": "needs/energy/",
        "title": "Energy and IV therapy",
        "card": "IV therapy and injections, plus the NAD guide.",
        "intro": "The IV therapy and injections page, and a guide on NAD. Both are already on this site.",
        "pages": [
            ("treatments/iv-therapy-and-injections/", "IV Therapy and Injections", ""),
            ("nad-powerful-molecule-for-energy-addiction-and-anti-aging/", "NAD: Powerful Molecule for Energy, Addiction, and Anti-Aging", "Guide"),
        ],
    },
    {
        "id": "hormones",
        "slug": "needs/hormones/",
        "title": "Hormones and wellness",
        "card": "Thyroid, women’s health, men’s health, prevention, and V.I.B.E.S.",
        "intro": "Thyroid care, women’s health, men’s health, prevention, and V.I.B.E.S. sound therapy. Each page is already on this site.",
        "pages": [
            ("treatments/hypothyroidism/", "Hypothyroidism Treatment", ""),
            ("treatments/women-health/", "Women’s Health", ""),
            ("treatments/mens-health/", "Men’s Health", ""),
            ("treatments/prevention-why/", "Women’s & Men’s Health and Prevention", ""),
            ("vibrational-individualized-body-enhancement-system-v-i-b-e-s/", "Vibrational Individualized Body Enhancement System (V.I.B.E.S)", ""),
        ],
    },
    {
        "id": "weight",
        "slug": "needs/weight/",
        "title": "Weight",
        "card": "Articles on this site about weight, and the thyroid treatment page.",
        "intro": "Articles and talks already on this site about weight, plus the hypothyroidism treatment page.",
        "pages": [
            ("functional-medicine-for-weight-loss-hope-for-everyone-whos-tried-everything/", "Functional Medicine for Weight Loss: Hope for Everyone Who’s Tried Everything", "Article"),
            ("latest-drugs-for-weight-loss/", "Latest Drugs for Weight Loss", "Article"),
            ("some-people-just-cant-lose-weight-heres-why-thyroid-expert-talk-with-dr-dana-churchill-nd-2/", "Some People Just Can’t Lose Weight – Here’s Why", "Article"),
            ("i-couldnt-lose-weight-until-this-thyroid-cortisol-igf-1-what-my-doctor-missed/", "I Couldn’t Lose Weight—Until This | Thyroid, Cortisol, IGF-1", "Article"),
            ("treatments/hypothyroidism/", "Hypothyroidism Treatment", "Treatment page"),
        ],
    },
    {
        "id": "aesthetics",
        "slug": "needs/aesthetics/",
        "title": "Aesthetics and beauty",
        "card": "Rejuvenation for women and men, anti-aging cream, and LED light therapy.",
        "intro": "Rejuvenation for women, rejuvenation for men, anti-aging cream, and LumaGenix LED light therapy.",
        "pages": [
            ("rejuvenation-treatment-for-women-beauty-therapy/", "Rejuvenation for Women", ""),
            ("rejuvenation-for-men-beauty-therapy/", "Rejuvenation for Men", ""),
            ("anti-aging-cream/", "Anti Aging Cream", ""),
            ("lumagenix-led-light-therapy/", "LumaGenix LED Light Therapy", ""),
        ],
    },
    {
        "id": "detox",
        "slug": "needs/detox/",
        "title": "Detox and testing",
        "card": "Detoxification and diagnostic testing.",
        "intro": "The detoxification page and the diagnostic testing page.",
        "pages": [
            ("treatments/detoxification/", "Detoxification", ""),
            ("treatments/diagnostic-testing/", "Diagnostic Testing", ""),
        ],
    },
    {
        "id": "new",
        "slug": "needs/new/",
        "title": "Not sure where to start",
        "card": "What naturopathic medicine is, testing, questions, and how to book.",
        "intro": "Start with what naturopathic medicine is, or book a visit at the Arcadia office.",
        "pages": [
            ("naturopathic-medicine-2/", "What is Naturopathic Medicine?", ""),
            ("treatments/diagnostic-testing/", "Diagnostic Testing", ""),
            ("appointments/", "Appointments", ""),
            ("contact-us/", "Contact", ""),
            ("faq/", "Frequently Asked Questions", ""),
        ],
    },
]

# Treatment pages that should list siblings from their primary group only.
PRIMARY = {
    "trigeminal-neuralgia/index.html": "pain",
    "the-drug-free-solution-for-migraine-and-cluster-headache/index.html": "pain",
    "acuroma-wellness-lymphatic-therapy/index.html": "recovery",
    "treatments/iv-therapy-and-injections/index.html": "energy",
    "treatments/hypothyroidism/index.html": "hormones",
    "treatments/women-health/index.html": "hormones",
    "treatments/mens-health/index.html": "hormones",
    "treatments/prevention-why/index.html": "hormones",
    "vibrational-individualized-body-enhancement-system-v-i-b-e-s/index.html": "hormones",
    "functional-medicine-for-weight-loss-hope-for-everyone-whos-tried-everything/index.html": "weight",
    "latest-drugs-for-weight-loss/index.html": "weight",
    "some-people-just-cant-lose-weight-heres-why-thyroid-expert-talk-with-dr-dana-churchill-nd-2/index.html": "weight",
    "i-couldnt-lose-weight-until-this-thyroid-cortisol-igf-1-what-my-doctor-missed/index.html": "weight",
    "rejuvenation-treatment-for-women-beauty-therapy/index.html": "aesthetics",
    "rejuvenation-for-men-beauty-therapy/index.html": "aesthetics",
    "anti-aging-cream/index.html": "aesthetics",
    "lumagenix-led-light-therapy/index.html": "aesthetics",
    "treatments/detoxification/index.html": "detox",
    "treatments/diagnostic-testing/index.html": "detox",
    "naturopathic-medicine-2/index.html": "new",
}

H1_FIXES = {
    "rejuvenation-treatment-for-women-beauty-therapy/index.html": "Rejuvenation for Women",
    "rejuvenation-for-men-beauty-therapy/index.html": "Rejuvenation for Men",
}


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def prefix_of(path):
    depth = path.count("/")
    return "../" * depth


def need_by_id(nid):
    return next(n for n in NEEDS if n["id"] == nid)


def shell(path, title, desc, main, canonical):
    pre = prefix_of(path)
    book_cur = ' aria-current="page"' if path.startswith("appointments/") else ""
    links = []
    for href, label in (
        ("services/", "Treatments"),
        ("ourdoctors/", "About Dr. Churchill"),
        ("guides/", "Patient Guides"),
        ("contact-us/", "Contact"),
    ):
        cur = ' aria-current="page"' if path.startswith(href) else ""
        links.append(f'<a href="{pre}{href}"{cur}>{label}</a>')
    links.append(f'<a class="book-link" href="{pre}appointments/"{book_cur}>Book an appointment</a>')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta name="robots" content="noindex">
<link rel="icon" href="{pre}wp-content/uploads/2024/11/cropped-Logo-Thechurchill.png">
<link rel="preload" href="{pre}assets/premium/fonts/schibsted-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}assets/premium/site.css">
</head>
<body data-root="{pre}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="head-in">
<a class="logo" href="{pre}index.html">Churchill Center</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
<nav class="nav" id="nav" aria-label="Main">{"".join(links)}</nav>
<div class="head-tools"><button class="text-btn" type="button" data-search-open>Search</button></div>
</div></header>
<dialog class="search" aria-label="Search the site">
<form method="dialog" role="search"><label class="sr" for="q">Search the site</label>
<input id="q" type="search" placeholder="Search treatments, articles, reviews" autocomplete="off">
<button class="text-btn" value="cancel">Close</button></form>
<p class="search-count" aria-live="polite"></p>
<div class="search-res"></div>
</dialog>
<main id="main">
{main}
</main>
<section class="close"><div class="grid close-grid">
<h2 class="span-4">Book an appointment</h2>
<p>Arcadia office. In person or virtual. Friday closed.</p>
<a class="btn" href="{pre}appointments/">Book an appointment</a>
</div></section>
<footer>
<nav class="legal" aria-label="Legal and more">
<a href="{pre}privacy-policy/">Privacy</a>
<a href="{pre}terms-conditions/">Terms</a>
<a href="{pre}faq/">FAQ</a>
<a href="{pre}category/reviews/">Reviews</a>
<a href="{pre}dr-dana-show/">Dr. Dana Show</a>
<a href="https://thechurchillcenter.store/">Shop</a>
<a href="{TEL}">{PHONE}</a>
<span>{ADDR}</span>
<span>© The Churchill Center</span>
</nav>
</footer>
<script src="{pre}assets/premium/site.js" defer></script>
</body>
</html>
'''


def row(pre, href, title, note):
    ext = href.startswith("http")
    url = href if ext else pre + href
    attrs = ' target="_blank" rel="noopener"' if ext else ""
    sum_html = f'<span class="finder-sum">{esc(note)}</span>' if note else ""
    return f'<a class="list-row" href="{esc(url)}"{attrs}><span class="list-title">{esc(title)}</span>{sum_html}</a>'


def need_cards(pre):
    bits = []
    for i, n in enumerate(NEEDS, start=1):
        bits.append(
            f'<a class="need-card" href="{pre}{n["slug"]}">'
            f'<span class="need-kicker">{i:02d}</span>'
            f'<h2>{esc(n["title"])}</h2>'
            f'<p>{esc(n["card"])}</p></a>'
        )
    return "".join(bits)


def write_homepage():
    cards = need_cards("")
    hours = [
        ("Monday", "9am to 5pm. General Service"),
        ("Tuesday", "9am to 5pm"),
        ("Wednesday", "9am to 7pm. IV therapy (9am-4pm) and Blood Draws (9am-12 pm) Only"),
        ("Thursday", "9am to 5pm. General Service"),
        ("Friday", "Closed"),
        ("Saturday", "9am to 1pm. By Appointment Only: General Service"),
    ]
    rows = "".join(f"<tr><th>{esc(d)}</th><td>{esc(h)}</td></tr>" for d, h in hours)
    main = f'''<section class="hero" aria-label="The Churchill Center">
<div class="grid hero-grid">
<div>
<p class="eyebrow">Arcadia office · {ADDR}</p>
<h1>Integrative and functional medicine in Arcadia</h1>
<p class="lead">A healing oriented approach to the whole person: body, mind, and spirit.</p>
<div class="cta-row"><a class="btn" href="appointments/">Book an appointment</a><a class="btn btn-line" href="services/">View treatments</a></div>
<p class="hero-phone"><a href="{TEL}">Call {PHONE}</a></p>
</div>
<div class="hero-portrait">
<img src="assets/premium/img/hero-dana.webp" alt="Dr. Dana Churchill, NMD" width="1024" height="857" fetchpriority="high" decoding="async">
</div>
</div>
</section>
<section class="block" id="what-brings-you-in">
<div class="grid">
<p class="eyebrow">01 — What brings you in?</p>
<h2 class="span-12">Choose a starting point</h2>
<p class="lead-in">Each choice opens the pages on this site for that need.</p>
<div class="need-grid">{cards}</div>
</div>
</section>
<section class="block">
<div class="grid about-grid">
<p class="eyebrow">02 — About Dr. Churchill</p>
<div class="span-5"><img src="wp-content/uploads/2023/01/Dr-Dana-Chruchill.jpg" alt="Dr. Dana Churchill, NMD" width="1024" height="997" loading="lazy" decoding="async"></div>
<div class="span-7">
<h2>Dr. Dana Churchill</h2>
<p class="about-copy">Medical Director of the Churchill Centers™. He brings over two decades of compassionate care and healing to his patients.</p>
<div class="cta-row"><a class="btn" href="ourdoctors/">About Dr. Churchill</a><a class="btn btn-line" href="welcome/">About the center</a></div>
</div>
</div>
</section>
<section class="block band-ink" id="visit">
<div class="grid visit-grid">
<p class="eyebrow">03 — The Arcadia office</p>
<div class="span-5"><img src="wp-content/uploads/2020/04/DrDana_Churchhill_Building.jpg" alt="The Churchill Center building" width="368" height="440" loading="lazy" decoding="async"></div>
<div class="span-7">
<h2>Hours and booking</h2>
<p>{ADDR}</p>
<p><a href="{TEL}">{PHONE}</a> · Fax (626) 842-9124</p>
<table class="specs">{rows}</table>
<div class="cta-row"><a class="btn" href="appointments/">Book an appointment</a><a class="btn btn-line" href="contact-us/">Contact</a></div>
</div>
</div>
</section>'''
    html_out = shell(
        "index.html",
        "Integrative and Functional Medicine in Arcadia | The Churchill Center",
        "The Churchill Centers™ offers a healing oriented approach to integrative medicine taking into account the whole person by focusing not only on the illness but also the body, mind, and spirit.",
        main,
        "https://thechurchillcenter.com/",
    )
    # Homepage logo points at ./
    html_out = html_out.replace('href="index.html">Churchill Center', 'href="./">Churchill Center', 1)
    html_out = html_out.replace('data-root=""', 'data-root=""')
    # Drop the extra close band; the visit section is the booking band.
    html_out = re.sub(r'\n<section class="close">.*?</section>', '', html_out, count=1, flags=re.S)
    # Preload the portrait
    html_out = html_out.replace(
        '<link rel="stylesheet" href="assets/premium/site.css">',
        '<link rel="preload" as="image" href="assets/premium/img/hero-dana.webp" fetchpriority="high">\n<link rel="stylesheet" href="assets/premium/site.css">',
        1,
    )
    Path("index.html").write_text(html_out, encoding="utf-8")


def write_hubs():
    for n in NEEDS:
        path = n["slug"] + "index.html"
        pre = prefix_of(path)
        rows = "".join(row(pre, href, title, note) for href, title, note in n["pages"])
        main = f'''<header class="page-hd"><div class="grid">
<p class="eyebrow">What brings you in?</p>
<h1>{esc(n["title"])}</h1>
<p class="page-lead">{esc(n["intro"])}</p>
<p class="span-12"><a class="btn" href="{pre}appointments/">Book an appointment</a></p>
</div></header>
<div class="page-body"><div class="grid">
<h2 class="span-12">Pages for this need</h2>
{rows}
<a class="list-row" href="{pre}services/"><span class="list-title">All treatments</span></a>
</div></div>'''
        text = shell(
            path,
            f'{n["title"]} | The Churchill Center',
            n["intro"],
            main,
            "https://thechurchillcenter.com/" + n["slug"],
        )
        dest = Path(path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")


def write_guides():
    path = "guides/index.html"
    pre = prefix_of(path)
    items = [
        ("trigeminal-neuralgia/", "New Regenerative Approaches to Trigeminal Neuralgia: A Patient Guide", "Patient guide"),
        ("category/blog/", "Doctor’s Blog", ""),
        ("faq/", "Frequently Asked Questions", ""),
        ("dr-dana-show/", "Dr. Dana Show", ""),
        ("needs/weight/", "Weight", "Articles and the thyroid page"),
    ]
    rows = "".join(row(pre, h, t, note) for h, t, note in items)
    main = f'''<header class="page-hd"><div class="grid">
<h1>Patient guides</h1>
<p class="page-lead">Guides, the doctor’s blog, questions, and the Dr. Dana Show. For a treatment, start from what brings you in.</p>
</div></header>
<div class="page-body"><div class="grid">
{rows}
<a class="list-row" href="{pre}index.html#what-brings-you-in"><span class="list-title">What brings you in?</span></a>
</div></div>'''
    Path("guides").mkdir(exist_ok=True)
    Path(path).write_text(shell(
        path,
        "Patient Guides | The Churchill Center",
        "Patient guides, the doctor’s blog, questions, and the Dr. Dana Show.",
        main,
        "https://thechurchillcenter.com/guides/",
    ), encoding="utf-8")


def move_center_copy():
    src = Path("index.html").read_text(encoding="utf-8") if False else None
    # Read the pre-change homepage from git if the working tree homepage is already new.
    # The caller saves the old homepage text before write_homepage.
    pass


def append_welcome(old_home):
    chapters = re.findall(r'<article class="chapter">(.*?)</article>', old_home, flags=re.S)
    thesis = ""
    m = re.search(r'<section class="block thesis">.*?<p>(.*?)</p>', old_home, flags=re.S)
    if m:
        thesis = m.group(1).strip()
    if not chapters and not thesis:
        return
    pre = "../"
    body = ""
    if thesis:
        body += f"<p>{rebase(thesis, pre)}</p>"
    for ch in chapters:
        body += rebase(ch, pre)
    body += '<h2>The store</h2><p><a href="https://thechurchillcenter.store/" target="_blank" rel="noopener">Visit Our Brand New Churchill Center Store</a>. Natural Supplements Plant-based tinctures for immune support, hormonal balance, and detoxification.</p>'
    section = f'''<section class="block" id="center">
<div class="grid">
<p class="eyebrow">The center</p>
<h2 class="span-12">About the center</h2>
<div class="prose span-8">{body}</div>
</div>
</section>
'''
    path = Path("welcome/index.html")
    text = path.read_text(encoding="utf-8")
    if 'id="center"' in text:
        return
    text = text.replace("</main>", section + "</main>", 1)
    path.write_text(text, encoding="utf-8")


def rebase(fragment, pre):
    def repl(m):
        href = m.group(1)
        if href.startswith(("http", "tel:", "mailto:", "#", "../", "data:")):
            return m.group(0)
        return f'href="{pre}{href}"'
    return re.sub(r'href="([^"]*)"', repl, fragment)


def add_offer():
    path = Path("appointments/index.html")
    text = path.read_text(encoding="utf-8")
    if "15-minute" in text:
        return
    sentence = "<p>Sign up today and receive a FREE 15-minute Online consultation with our Expert Team. Discover how we can help you - don&#x27;t miss out!</p>"
    text = text.replace("</div><aside class=\"aside\">", sentence + "</div><aside class=\"aside\">", 1)
    path.write_text(text, encoding="utf-8")


def add_services_needs():
    path = Path("services/index.html")
    text = path.read_text(encoding="utf-8")
    if 'id="what-brings-you-in"' in text:
        text = re.sub(
            r'<div class="need-grid">.*?</div>',
            '<div class="need-grid">' + need_cards("../") + "</div>",
            text,
            count=1,
            flags=re.S,
        )
    if 'id="what-brings-you-in"' not in text:
        cards = need_cards("../")
        block = f'''<section class="block" id="what-brings-you-in"><div class="grid">
<p class="eyebrow">01 — What brings you in?</p>
<h2 class="span-12">Choose a starting point</h2>
<p class="lead-in">Each choice opens the pages on this site for that need. The full list is below.</p>
<div class="need-grid">{cards}</div>
</div></section>
'''
        text = text.replace('<div class="page-body">', block + '<div class="page-body">', 1)
    if ">All treatments</h2>" not in text:
        text = text.replace(
            '<div class="grid" data-finder>',
            '<div class="grid" data-finder>\n<h2 class="span-12">All treatments</h2>',
            1,
        )
    old_lead = "Search by a concern, or browse the list."
    new_lead = "Start with what brings you in, or search by a concern and browse the full list."
    if old_lead in text and new_lead not in text:
        text = text.replace(old_lead, new_lead, 1)
    path.write_text(text, encoding="utf-8")


def add_doctors_link():
    path = Path("ourdoctors/index.html")
    text = path.read_text(encoding="utf-8")
    if "About the center" in text:
        return
    snippet = '<p class="span-12"><a href="../welcome/">About the center</a></p>'
    text = text.replace("</div></header>", snippet + "</div></header>", 1)
    path.write_text(text, encoding="utf-8")


def nav_html(path):
    pre = prefix_of(path)
    book_cur = ' aria-current="page"' if path.startswith("appointments/") else ""
    parts = []
    for href, label in (
        ("services/", "Treatments"),
        ("ourdoctors/", "About Dr. Churchill"),
        ("guides/", "Patient Guides"),
        ("contact-us/", "Contact"),
    ):
        cur = ' aria-current="page"' if path.startswith(href) or (href == "guides/" and path.startswith("guides/")) else ""
        parts.append(f'<a href="{pre}{href}"{cur}>{label}</a>')
    parts.append(f'<a class="book-link" href="{pre}appointments/"{book_cur}>Book an appointment</a>')
    return '<nav class="nav" id="nav" aria-label="Main">' + "".join(parts) + "</nav>"


def h1_text(text):
    m = re.search(r"<h1>(.*?)</h1>", text, flags=re.S)
    if not m:
        return ""
    raw = re.sub(r"<[^>]+>", "", m.group(1))
    raw = html.unescape(raw)
    return re.sub(r"\s+", " ", raw).strip()


def crumb_for(path, text):
    pre = prefix_of(path)
    title = h1_text(text) or "This page"
    home = f'<a href="{pre}index.html">Home</a>'
    if path in ("index.html",):
        return ""
    if path.startswith("needs/") and path.count("/") == 2:
        return f'<p class="crumb">{home} / <a href="{pre}index.html#what-brings-you-in">What brings you in</a> / <span>{esc(title)}</span></p>'
    if path in PRIMARY:
        nid = PRIMARY[path]
        n = need_by_id(nid)
        return f'<p class="crumb">{home} / <a href="{pre}{n["slug"]}">{esc(n["title"])}</a> / <span>{esc(title)}</span></p>'
    if path.startswith("services/"):
        return f'<p class="crumb">{home} / <span>Treatments</span></p>'
    if path.startswith("guides/"):
        return f'<p class="crumb">{home} / <span>Patient guides</span></p>'
    if path.startswith("ourdoctors/"):
        return f'<p class="crumb">{home} / <span>About Dr. Churchill</span></p>'
    return f'<p class="crumb">{home} / <span>{esc(title)}</span></p>'


def related_for(path):
    if path not in PRIMARY:
        return ""
    nid = PRIMARY[path]
    n = need_by_id(nid)
    pre = prefix_of(path)
    # This file's directory href, with trailing slash, relative to site root.
    here = str(Path(path).parent).replace("\\", "/")
    if here == ".":
        here = ""
    else:
        here = here + "/"
    bits = []
    for href, title, note in n["pages"]:
        if href.rstrip("/") == here.rstrip("/"):
            continue
        bits.append(row(pre, href, title, note))
    bits.append(row(pre, n["slug"], "More in " + n["title"], ""))
    bits.append(row(pre, "services/", "All treatments", ""))
    return (
        '<section class="block"><div class="grid">'
        '<p class="eyebrow">Related</p>'
        '<h2 class="span-12">Related for this need</h2>'
        + "".join(bits)
        + f'<p class="span-12"><a class="btn" href="{pre}appointments/">Book an appointment</a></p>'
        '</div></section>'
    )


def patch_file(path):
    file = Path(path)
    text = file.read_text(encoding="utf-8")
    if '<nav class="nav" id="nav"' not in text:
        return False
    text2 = re.sub(
        r'<nav class="nav" id="nav" aria-label="Main">.*?</nav>',
        nav_html(path),
        text,
        count=1,
        flags=re.S,
    )
    text2 = re.sub(
        r'\s*<div class="wordmark-wrap">\s*<p class="wordmark">Churchill</p>\s*</div>',
        "\n",
        text2,
        count=1,
    )
    if path in H1_FIXES:
        text2 = re.sub(r"<h1>.*?</h1>", f"<h1>{esc(H1_FIXES[path])}</h1>", text2, count=1, flags=re.S)
    if path != "index.html" and 'class="crumb"' not in text2 and "<header class=\"page-hd\"><div class=\"grid\">" in text2:
        crumb = crumb_for(path, text2)
        if crumb:
            text2 = text2.replace(
                '<header class="page-hd"><div class="grid">',
                '<header class="page-hd"><div class="grid">' + crumb,
                1,
            )
    if path in PRIMARY and "Related for this need" not in text2:
        block = related_for(path)
        text2 = text2.replace("</main>", block + "\n</main>", 1)
    if text2 != text:
        file.write_text(text2, encoding="utf-8")
    return True


def update_search():
    path = Path("assets/findability/search-index.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    have = {item.get("u") for item in data}
    extra = []
    for n in NEEDS:
        extra.append({"t": n["title"], "u": n["slug"], "d": n["intro"], "x": n["card"] + " " + n["intro"]})
    extra.append({"t": "Patient guides", "u": "guides/", "d": "Guides, the doctor’s blog, questions, and the Dr. Dana Show.", "x": "patient guides blog faq"})
    extra.append({"t": "What brings you in?", "u": "index.html#what-brings-you-in", "d": "Choose a starting point by what you came in for.", "x": "pain hormones weight detox iv beauty"})
    for item in extra:
        if item["u"] not in have:
            data.append(item)
            have.add(item["u"])
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main():
    old_home = Path("index.html").read_text(encoding="utf-8")
    # Preserve the long center copy before the homepage is replaced.
    if 'id="center"' not in Path("welcome/index.html").read_text(encoding="utf-8"):
        # chapters live in the old homepage
        saved = old_home
    else:
        saved = ""
    write_homepage()
    if saved and "<article class=\"chapter\">" in saved:
        append_welcome(saved)
    write_hubs()
    write_guides()
    add_offer()
    add_services_needs()
    add_doctors_link()
    n = 0
    for p in sorted(ROOT.rglob("*.html")):
        rel = str(p.relative_to(ROOT))
        if patch_file(rel):
            n += 1
    update_search()
    print("patched", n)


if __name__ == "__main__":
    main()
