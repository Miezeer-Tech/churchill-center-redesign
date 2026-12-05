#!/usr/bin/env python3
"""Rebuild the static Churchill Center mirror with one premium template.

Reads the current pages, keeps their copy, images, and URLs, and writes them
back in the paper-and-ink system. Redirect stubs are left untouched.
"""
import os, re, html, sys
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)

PHONE = "(626) 842-9123"
TEL = "tel:626-842-9123"
ADDR = "289 W Huntington Dr, Ste 307, Arcadia, CA 91007"
SKIP_PREFIX = ("wp-content/", "wp-admin/", "wp-includes/", "assets/", "docs/", "tools/")
UI = re.compile(
    r"^(book appointment|call(\s*\(626\)\s*842-9123)?|learn more(\s+for\s+\w+)?|read more|continue reading|all treatments( & services)?|all reviews|blog|view treatment)$",
    re.I,
)

def esc(s):
    return html.escape(s or "", quote=True)

def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()

def clean_label(s):
    s = re.sub(r"[→↗›»]+", "", s or "")
    return norm(s)

def ui_only(s):
    return bool(UI.match(clean_label(s)))

def pages():
    out = []
    for dirpath, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in (".git", "wp-content", "wp-admin", "wp-includes", "assets", "docs", "tools")]
        rel = dirpath[2:] if dirpath.startswith("./") else dirpath
        if rel.startswith(SKIP_PREFIX) or rel == "docs":
            continue
        if "index.html" in files:
            path = "index.html" if rel in ("", ".") else rel + "/index.html"
            out.append(path)
    return sorted(out)

def depth_of(path):
    d = path.count("/")
    return d  # index.html at root is 0; treatments/x/index.html is 2

def relpath(path, target):
    """target is site-root relative, no leading slash."""
    up = "../" * depth_of(path)
    return (up + target) if target else (up or "./")

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")

NAV = [
    ("Treatments", "services/"),
    ("Doctors", "ourdoctors/"),
    ("Dr. Dana Show", "dr-dana-show/"),
    ("Blog", "category/blog/"),
    ("Contact", "contact-us/"),
]

def current(path, target):
    folder = path.rsplit("/", 1)[0] + "/" if "/" in path else ""
    if path == "index.html" and target in ("", "index.html"):
        return True
    return folder.rstrip("/") == target.rstrip("/")

def shell(path, title, desc, main, canonical, preload=False, book_href=None, book_label="Book an appointment"):
    r = lambda t: relpath(path, t)
    links = []
    for name, href in NAV:
        cur = ' aria-current="page"' if current(path, href) else ""
        links.append(f'<a href="{esc(r(href))}"{cur}>{esc(name)}</a>')
    links.append(f'<a class="book-link" href="{esc(r("appointments/"))}">Book an appointment</a>')
    pre = ""
    if preload:
        pre = f'<link rel="preload" as="image" href="{esc(r("assets/premium/img/hero-dana.webp"))}" fetchpriority="high">'
    font = f'<link rel="preload" href="{esc(r("assets/premium/fonts/schibsted-grotesk-latin.woff2"))}" as="font" type="font/woff2" crossorigin>'
    desc_m = f'<meta name="description" content="{esc(norm(desc)[:300])}">' if desc else ""
    can = f'<link rel="canonical" href="{esc(canonical)}">' if canonical else ""
    book = book_href or r("appointments/")
    close = f'''<section class="close"><div class="grid close-grid">
<h2 class="span-4">The Churchill Center</h2>
<p>Arcadia office. Consultations in person or virtual.</p>
<a class="btn" href="{esc(book)}">{esc(book_label)}</a>
</div></section>'''
    legal = f'''<nav class="legal" aria-label="Legal and more">
<a href="{esc(r("privacy-policy/"))}">Privacy</a>
<a href="{esc(r("terms-conditions/"))}">Terms</a>
<a href="{esc(r("faq/"))}">FAQ</a>
<a href="{esc(r("category/reviews/"))}">Reviews</a>
<a href="{esc(r("dr-dana-show/"))}">Dr. Dana Show</a>
<a href="https://thechurchillcenter.store/">Shop</a>
<a href="{TEL}">{PHONE}</a>
<span>{ADDR}</span>
<span>© The Churchill Center</span>
</nav>'''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
{desc_m}
{can}
<meta name="robots" content="noindex">
<link rel="icon" href="{esc(r("wp-content/uploads/2024/11/cropped-Logo-Thechurchill.png"))}">
{font}
{pre}
<link rel="stylesheet" href="{esc(r("assets/premium/site.css"))}">
</head>
<body data-root="{esc("../"*depth_of(path))}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="head-in">
<a class="logo" href="{esc(r("index.html") if path!="index.html" else "./")}">Churchill Center</a>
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
{close}
<footer>
<div class="wordmark-wrap"><p class="wordmark">Churchill</p></div>
{legal}
</footer>
<script src="{esc(r("assets/premium/site.js"))}" defer></script>
</body>
</html>
'''

def head_bits(raw):
    soup = BeautifulSoup(raw, "lxml")
    title = soup.title.get_text(strip=True) if soup.title else "The Churchill Center"
    md = soup.find("meta", attrs={"name": "description"})
    desc = md.get("content", "") if md else ""
    can = soup.find("link", rel="canonical")
    canonical = can.get("href", "") if can else ""
    return soup, title, desc, canonical

PASS = {"p","h2","h3","h4","h5","h6","ul","ol","li","a","strong","b","em","br","img","table","thead","tbody","tr","td","th","iframe","details","summary","blockquote","figure","figcaption","sup","sub"}

def serialize(node, eager=False):
    if isinstance(node, NavigableString):
        return esc(str(node))
    if not isinstance(node, Tag):
        return ""
    if node.name in ("script", "style", "noscript"):
        return ""
    classes = set(node.get("class") or [])
    if classes & {"kicker", "cta-row", "cf-sticky", "when-open", "card-dot"}:
        return ""
    if node.name == "br":
        return "<br>"
    if node.name == "a":
        label = clean_label(node.get_text(" ", strip=True))
        if not label or ui_only(label):
            return ""
        href = node.get("href") or ""
        attrs = f' href="{esc(href)}"'
        if node.get("target"):
            attrs += ' target="_blank" rel="noopener"'
        inner = "".join(serialize(c) for c in node.children)
        # drop leftover arrow characters inside
        inner = inner.replace("→", "").replace("↗", "").replace("›", "").replace("»", "")
        return f"<a{attrs}>{inner}</a>"
    if node.name == "img":
        src = node.get("src") or ""
        if not src or src.startswith("data:"):
            return ""
        alt = node.get("alt") or ""
        wh = ""
        if (node.get("width") or "").isdigit() and (node.get("height") or "").isdigit():
            wh = f' width="{node["width"]}" height="{node["height"]}"'
        loading = "eager" if eager else "lazy"
        return f'<img src="{esc(src)}" alt="{esc(alt)}"{wh} loading="{loading}" decoding="async">'
    if node.name == "iframe":
        src = node.get("src") or node.get("data-src") or ""
        if not src:
            return ""
        title = node.get("title") or "Embedded content"
        kind = "video" if ("youtube" in src or "vimeo" in src) else "map"
        return f'<div class="{kind}"><iframe src="{esc(src)}" title="{esc(title)}" loading="lazy" allowfullscreen></iframe></div>'
    if node.name == "table":
        inner = "".join(serialize(c) for c in node.children)
        return f'<table class="specs">{inner}</table>'
    if node.name in PASS:
        inner = "".join(serialize(c, eager=eager) for c in node.children)
        if node.name in ("p", "h2", "h3", "h4", "h5", "h6") and not norm(BeautifulSoup(inner, "lxml").get_text(" ")):
            return ""
        return f"<{node.name}>{inner}</{node.name}>"
    return "".join(serialize(c, eager=eager) for c in node.children)

def article_html(main):
    """Body copy with chrome stripped. Skips the hero h1 (returned separately)."""
    h1 = ""
    lead = ""
    hero = main.find("section", class_="hero") or main.find("section")
    if hero:
        h = hero.find("h1")
        if h:
            h1 = norm(h.get_text(" ", strip=True))
        ld = hero.find(class_="lead")
        if ld:
            lead = serialize(ld)
        img = hero.find("img")
    else:
        img = None
    parts = []
    first_img = True
    # hero image first
    if hero and hero.find("img"):
        parts.append(serialize(hero.find("img"), eager=True))
        first_img = False
    for sec in main.find_all("section"):
        if sec is hero:
            continue
        # related card grids are rendered separately
        if sec.select("article.card") and not sec.select("p") and not sec.select("table") and not sec.select("details"):
            continue
        chunk = serialize(sec, eager=first_img)
        first_img = False
        if norm(BeautifulSoup(chunk, "lxml").get_text(" ")):
            parts.append(chunk)
    # cards that sit beside prose (related links)
    related = []
    for card in main.select("article.card"):
        a = card.find("a", href=True)
        if not a:
            continue
        label = clean_label(a.get_text(" ", strip=True))
        # prefer heading text
        h = card.find(["h2", "h3", "h4"])
        if h:
            label = clean_label(h.get_text(" ", strip=True))
        if not label or ui_only(label):
            continue
        related.append((a["href"], label))
    return h1, lead, "\n".join(parts), related

def list_items(main):
    items = []
    cards = main.select("article.card, article.post")
    if not cards:
        # archive headings that are links
        for h in main.find_all(["h2", "h3"]):
            a = h.find("a", href=True)
            if a:
                items.append({"href": a["href"], "title": clean_label(a.get_text(" ")), "img": "", "meta": "", "sum": ""})
        return items
    for card in cards:
        a = card.find("a", href=True)
        if not a:
            continue
        h = card.find(["h2", "h3", "h4"])
        title = clean_label(h.get_text(" ") if h else a.get_text(" "))
        if not title or ui_only(title):
            continue
        img = card.find("img")
        src = img.get("src") if img else ""
        alt = img.get("alt") if img else ""
        meta_el = card.find(class_="meta")
        meta = clean_label(meta_el.get_text(" ")) if meta_el else ""
        ps = [clean_label(p.get_text(" ")) for p in card.find_all("p") if not p.find_parent(class_="meta")]
        summary = ""
        for p in ps:
            if p and p.lower() != title.lower() and not ui_only(p) and p != meta:
                summary = p
                break
        items.append({"href": a["href"], "title": title, "img": src or "", "alt": alt or "", "meta": meta, "sum": summary})
    return items

def is_list_page(main):
    cards = main.select("article.card")
    if len(cards) < 4:
        return False
    if main.select("article.profile"):
        return False
    # long article with a few related cards
    words = len(re.findall(r"\w+", main.get_text(" ")))
    if words > 700 and len(cards) < 8:
        return False
    return True

SERVICE_DIRS = {
    "treatments/prevention-why/",
    "treatments/diagnostic-testing/",
    "treatments/detoxification/",
    "treatments/iv-therapy-and-injections/",
    "treatments/hypothyroidism/",
    "treatments/women-health/",
    "treatments/mens-health/",
    "naturopathic-medicine-2/",
    "the-drug-free-solution-for-migraine-and-cluster-headache/",
    "vibrational-individualized-body-enhancement-system-v-i-b-e-s/",
    "lumagenix-led-light-therapy/",
    "acuroma-wellness-lymphatic-therapy/",
    "rejuvenation-treatment-for-women-beauty-therapy/",
    "rejuvenation-for-men-beauty-therapy/",
    "anti-aging-cream/",
    "appointments/",
    "contact-us/",
}

def aside_html(path):
    r = lambda t: relpath(path, t)
    if path == "appointments/index.html":
        action = f'<a class="btn" href="{TEL}">Call the office</a>'
    else:
        action = f'<a class="btn" href="{esc(r("appointments/"))}">Book an appointment</a>'
    return f'''<aside class="aside"><table class="specs">
<tr><th>Office</th><td>{ADDR}</td></tr>
<tr><th>Phone</th><td><a href="{TEL}">{PHONE}</a></td></tr>
<tr><th>Visit</th><td>In person or virtual. Confirm the office on the <a href="{esc(r("contact-us/"))}">contact page</a>.</td></tr>
</table>
{action}</aside>'''

def render_article(path, main, with_aside=False):
    h1, lead, body, related = article_html(main)
    if not h1:
        h1 = "The Churchill Center"
    rel = ""
    if related:
        rows = "".join(f'<a class="list-row" href="{esc(h)}"><span class="list-title">{esc(t)}</span></a>' for h, t in related)
        rel = f'<section class="block"><div class="grid"><h2 class="span-12">Related</h2>{rows}</div></section>'
    aside = aside_html(path) if with_aside else ""
    klass = "with-aside" if with_aside else ""
    lead_html = f'<p class="page-lead">{lead}</p>' if lead and norm(BeautifulSoup(lead, "lxml").get_text()) else ""
    # lead serialize already wrapped? serialize(ld) includes the tag contents only if we passed the tag... we passed ld which is a tag, serialize wraps p. Don't double wrap.
    if lead.startswith("<p>"):
        lead_html = f'<div class="page-lead prose">{lead}</div>' if norm(BeautifulSoup(lead, "lxml").get_text()) else ""
    return f'''<header class="page-hd"><div class="grid"><h1>{esc(h1)}</h1>{lead_html}</div></header>
<div class="page-body"><div class="grid {klass}"><div class="prose">{body}</div>{aside}</div></div>
{rel}'''

def render_list(path, main, h1):
    items = list_items(main)
    rows = []
    for it in items:
        img = f'<img src="{esc(it["img"])}" alt="{esc(it.get("alt") or "")}" loading="lazy" decoding="async">' if it.get("img") else "<span></span>"
        meta = f'<span class="list-meta">{esc(it["meta"])}</span>' if it.get("meta") else ""
        summ = f'<span class="finder-sum">{esc(it["sum"])}</span>' if it.get("sum") else ""
        rows.append(f'<a class="list-row" href="{esc(it["href"])}">{img}<span class="list-title">{esc(it["title"])}{summ}</span>{meta}</a>')
    title = h1 or "Archive"
    return f'''<header class="page-hd"><div class="grid"><h1>{esc(title)}</h1></div></header>
<div class="page-body"><div class="grid">{"".join(rows) if rows else "<p class='prose'>No entries on this page.</p>"}</div></div>'''

def render_doctors(path, main):
    h1, lead, _, _ = article_html(main)
    blocks = []
    for art in main.select("article.profile"):
        img = art.find("img")
        img_html = serialize(img, eager=True) if img else ""
        name = art.find(["h2", "h3"])
        name_html = serialize(name) if name else ""
        cred = art.find(class_="cred")
        cred_html = f'<p class="cred">{esc(norm(cred.get_text(" ")))}</p>' if cred and norm(cred.get_text()) else ""
        # body without the photo and the name heading
        body_bits = []
        for child in art.select(".profile-body") or [art]:
            for el in child.children:
                if isinstance(el, Tag) and el.name in ("h2",) and el.find_parent(class_="profile-body"):
                    continue
                if isinstance(el, Tag) and "cred" in (el.get("class") or []):
                    continue
                body_bits.append(serialize(el))
        ident = art.get("id") or ""
        idattr = f' id="{esc(ident)}"' if ident else ""
        blocks.append(f'<article class="doc"{idattr}><div class="doc-photo">{img_html}</div><div class="prose">{name_html}{cred_html}{"".join(body_bits)}</div></article>')
    # remaining sections (AcuRoma) that are not the hero or the profile band
    extra = []
    for sec in main.find_all("section"):
        if sec.find(class_="hero-text") or sec.select("article.profile"):
            continue
        if "hero" in (sec.get("class") or []):
            continue
        chunk = serialize(sec)
        if norm(BeautifulSoup(chunk, "lxml").get_text(" ")):
            extra.append(chunk)
    lead_html = ""
    if lead.startswith("<p>") and norm(BeautifulSoup(lead, "lxml").get_text()):
        lead_html = f'<div class="page-lead prose">{lead}</div>'
    extra_html = f'<section class="block"><div class="grid"><div class="prose span-8">{"".join(extra)}</div></div></section>' if extra else ""
    return f'''<header class="page-hd"><div class="grid"><h1>{esc(h1 or "Our Doctors")}</h1>{lead_html}</div></header>
<div class="grid">{"".join(blocks)}</div>
{extra_html}'''

def text_of(el):
    return norm(el.get_text(" ", strip=True)) if el else ""

def render_home(index_soup, sources):
    H = index_soup.find("main")
    # intro paragraph
    intro = ""
    for p in H.find_all("p"):
        t = text_of(p)
        if t.startswith("The Churchill Centers"):
            intro = t
            break
    sentences = re.split(r"(?<=\.)\s+", intro)
    thesis = sentences[0] if sentences else intro
    rest = " ".join(sentences[1:]) if len(sentences) > 1 else ""

    def card_after(heading_startswith):
        for h in H.find_all(["h2", "h3"]):
            if text_of(h).startswith(heading_startswith):
                # following paragraph
                p = h.find_next("p")
                return text_of(h), text_of(p) if p else ""
        return heading_startswith, ""

    chapters_src = []
    # pull the six benefit headings by walking h3s inside cards
    benefits = []
    for h in H.find_all("h3"):
        title = text_of(h)
        if title.startswith("Beauty") or title.startswith("New Mobile") or "Read" in title:
            continue
        p = h.find_next("p")
        if p and len(text_of(p)) > 80:
            para = text_of(p).replace("seamless access", "access")
            benefits.append((title, para))
    # doctor blurb
    doc_p = ""
    for p in H.find_all("p"):
        if "Dr. Dana Churchill" in text_of(p) and "Medical Director" in text_of(p):
            doc_p = text_of(p)
            break
    doc_more = ""
    det = H.find("details")
    if det:
        doc_more = text_of(det.find(class_="more-body") or det)

    # offers
    offers = []
    for h in H.find_all("h3"):
        a = h.find("a", href=True)
        if not a:
            continue
        href = a["href"]
        if "store" not in href and "appointment" not in href.lower():
            continue
        title = clean_label(a.get_text(" "))
        p = h.find_next("p")
        offers.append((href, title, text_of(p) if p else ""))

    # posts
    posts = []
    for card in H.select("article.card.post"):
        a = card.find("a", href=True)
        if not a:
            continue
        h = card.find("h3")
        meta = card.find(class_="meta")
        img = card.find("img")
        posts.append({
            "href": a["href"],
            "title": text_of(h),
            "meta": text_of(meta),
            "img": img.get("src") if img else "",
            "alt": img.get("alt") if img else "",
        })

    # reviews: titles + links; quote pulled from the quick-health page
    reviews = []
    for card in H.select("article.card.review"):
        h = card.find("h3")
        a = card.find("a", href=True)
        if h and a:
            reviews.append((a["href"], text_of(h)))

    q_html = sources.get("quick-health-improvement/index.html", "")
    quote = "I feel better today than I did 20 years ago!"
    who = "Armando N."
    if q_html:
        qm = re.search(r"I feel better today than I did 20 years ago!", q_html)
        if qm:
            quote = qm.group(0)
        am = re.search(r"Armando N\.", q_html)
        if am:
            who = am.group(0)

    # 15-minute offer sentence
    offer_sentence = ""
    for _, title, blurb in offers:
        if "15-minute" in blurb or "15-minute" in title:
            offer_sentence = blurb
            break
    if not offer_sentence:
        m = re.search(r"[^.]{0,80}15-minute[^.]+\.", H.get_text(" "))
        offer_sentence = m.group(0) if m else ""

    acu = sources.get("acuroma-wellness-lymphatic-therapy/index.html", "")
    acu_line = ""
    m = re.search(r"AcuRoma Medical Massage\s*1 hr 30 min", acu)
    if m:
        acu_line = m.group(0)
    def src_from(page, src):
        if not src or src.startswith(("http", "data:")):
            return src
        return os.path.normpath(os.path.join(os.path.dirname(page), src)).lstrip("./")
    # Julietta photo from doctors page, rewritten for the homepage
    doc_soup = BeautifulSoup(sources.get("ourdoctors/index.html", ""), "lxml")
    thong_img = ""
    for art in doc_soup.select("article.profile"):
        if "Thong" in art.get_text(" "):
            im = art.find("img")
            if im:
                thong_img = src_from("ourdoctors/index.html", im.get("src") or "")
            break
    dana_src = "assets/premium/img/hero-dana.webp"
    dana_photo = "wp-content/uploads/2023/01/Dr-Dana-Chruchill.jpg"

    # hours from contact
    contact = BeautifulSoup(sources.get("contact-us/index.html", ""), "lxml")
    hours_rows = []
    table = contact.find("table")
    if table:
        for tr in table.find_all("tr"):
            cells = [norm(td.get_text(" ")) for td in tr.find_all(["td", "th"])]
            if len(cells) >= 2 and cells[0].lower() != "day":
                hours_rows.append(cells)

    fax = ""
    fm = re.search(r"F:\s*\(?626\)?\s*842-9124", contact.get_text(" "))
    if fm:
        fax = "(626) 842-9124"

    # FAQ first three
    faq = BeautifulSoup(sources.get("faq/index.html", ""), "lxml")
    faqs = []
    for d in faq.select("details"):
        q = d.find("summary")
        if not q:
            continue
        body = "".join(serialize(c) for c in d.children if not (isinstance(c, Tag) and c.name == "summary"))
        faqs.append((text_of(q), body))
        if len(faqs) == 3:
            break

    # appointments steps
    appt = BeautifulSoup(sources.get("appointments/index.html", ""), "lxml")
    appt_ps = [text_of(p) for p in appt.find_all("p") if len(text_of(p)) > 30]
    zoom = next((t for t in appt_ps if "Zoom" in t or "zoom" in t), "")
    confirm = next((t for t in appt_ps if "CONFIRM" in t or "Confirm" in t), "")

    # treatment feature images already on the homepage
    def first_img_before(heading_bit):
        for h in H.find_all(["h3"]):
            if heading_bit.lower() in text_of(h).lower():
                img = h.find_previous("img")
                return img.get("src") if img else ""
        return ""

    # Build chapters from real blocks
    ch = []
    # 1 integrative
    bits = [f"<p>{esc(rest)}</p>"] if rest else []
    for title, para in benefits:
        if title.startswith("Experience the Power") or title.startswith("Embrace a New Standard"):
            bits.append(f"<h3>{esc(title)}</h3><p>{esc(para)}</p>")
    ch.append(("Integrative medicine", "".join(bits) or f"<p>{esc(intro)}</p>"))
    # 2 arcadia functional + pharmacy + spa so none of the homepage copy is dropped
    bits = []
    for title, para in benefits:
        if title.startswith("Integrative Medicine") or title.startswith("Functional Medicine") or title.startswith("24-Hour") or title.startswith("Indulge"):
            bits.append(f"<h3>{esc(title)}</h3><p>{esc(para)}</p>")
    ch.append(("In Arcadia", "".join(bits)))
    # 3 doctors
    doc_html = f"<p>{esc(doc_p)}</p>" if doc_p else ""
    if doc_more:
        doc_html += f"<p>{esc(doc_more)}</p>"
    doc_html += '<p><a href="ourdoctors/">Our doctors</a></p><p><a href="dr-dana-show/">Dr. Dana Show</a></p>'
    ch.append(("The doctors", doc_html))

    chapters = "".join(f'<article class="chapter"><h2>{esc(t)}</h2>{b}</article>' for t, b in ch if b)

    # hero
    hero = f'''<section class="hero" aria-label="The Churchill Center">
<div class="hero-facts">
<p class="hero-spec tl"><strong>Arcadia, CA</strong>289 W Huntington Dr</p>
<p class="hero-spec tr"><strong>{PHONE}</strong><a href="{TEL}">Call the office</a></p>
<p class="hero-spec bl"><strong>In person or virtual</strong>Consultations</p>
<p class="hero-spec br"><strong>Mandarin spoken</strong><span class="cjk">我们讲普通话</span></p>
</div>
<h1 class="hero-title"><span class="sr">The Churchill Center</span><span aria-hidden="true">Churchill</span></h1>
<div class="hero-subject">
<img class="hero-cutout" src="assets/premium/img/hero-dana.webp" alt="Dr. Dana Churchill, NMD" width="1024" height="857" fetchpriority="high" decoding="async">
<span class="sweep" aria-hidden="true"></span>
</div>
<div class="dock">
<p>Arcadia office<span>289 W Huntington Dr, Ste 307</span></p>
<a class="btn" href="appointments/">Book an appointment</a>
</div>
</section>'''

    thesis_html = f'<section class="block thesis"><div class="grid"><p>{esc(thesis)}</p></div></section>'
    dissect = f'''<section class="block"><div class="grid"><div class="dissect">
<div class="pin"><img src="{dana_src}" alt="" width="1024" height="993"></div>
<div>{chapters}</div>
</div></div></section>'''

    macro = '''<figure class="macro"><img src="assets/premium/img/macro-herbs.webp" alt="Herbs, capsules, a dropper bottle, and a stethoscope" width="1587" height="1570" loading="lazy" decoding="async"><figcaption>From the center’s image files.</figcaption></figure>'''

    # splits
    split_15 = ""
    if offer_sentence:
        split_15 = f'''<section class="block"><div class="grid split">
<div class="span-7"><img src="{esc(dana_photo)}" alt="Dr. Dana Churchill, NMD" width="1024" height="997" loading="lazy" decoding="async"></div>
<div class="span-5"><p class="num">15<sup>1</sup></p><p class="fine">Minutes. Online consultation, as stated in the center’s offer.</p><h2>Online consultation</h2><div class="prose"><p>{esc(offer_sentence)}</p><p><a href="appointments/">How appointments work</a></p></div></div>
</div></section>'''
    split_90 = ""
    if acu_line and thong_img:
        split_90 = f'''<section class="block"><div class="grid split">
<div class="span-4"><p class="num">90<sup>2</sup></p><p class="fine">Minutes. Listed on the AcuRoma page as 1 hr 30 min.</p><h2>AcuRoma medical massage</h2><div class="prose"><p>{esc(acu_line)}. Dr. Julietta Thong, DAIM, practices at the Arcadia office.</p><p><a href="acuroma-wellness-lymphatic-therapy/">AcuRoma wellness and lymphatic therapy</a></p></div></div>
<div class="span-8"><img src="{esc(thong_img)}" alt="Dr. Julietta Thong, DAIM" loading="lazy" decoding="async"></div>
</div></section>'''

    # how a visit works + hours table
    rows = [
        ("Office", ADDR),
        ("Phone", f'<a href="{TEL}">{PHONE}</a>'),
        ("Fax", fax or "—"),
    ]
    for cells in hours_rows:
        day, hours = cells[0], cells[1]
        extra = cells[2] if len(cells) > 2 and cells[2] else ""
        # Owner confirmed the Arcadia office is closed on Friday.
        if day.lower() == "friday":
            rows.append((day, "Closed"))
            continue
        val = esc(hours) + (f". {esc(extra)}" if extra else "")
        rows.append((day, val))
    if zoom:
        rows.append(("Consultation", esc(zoom)))
    if confirm:
        rows.append(("Confirm", esc(confirm) + ' <a href="contact-us/">Contact page</a>'))
    rows.append(("Opened", "2005<sup>3</sup>"))
    rows.append(("Mandarin", "我们讲普通话. Noted on the contact page."))
    # healthprofs
    badge = H.find("img", src=re.compile("healthprofs"))
    if badge:
        parent = badge.find_parent("a")
        href = parent.get("href") if parent else "https://www.healthprofs.com/us/naturopaths/dana-churchill-arcadia-ca/500409"
        rows.append(("Listing", f'<a href="{esc(href)}"><img src="{esc(badge.get("src"))}" alt="Verified by HealthProfs.com" width="160" height="57" loading="lazy"></a>'))
    spec_rows = "".join(f"<tr><th>{esc(k)}</th><td>{v if v.startswith('<') or v.startswith('我们') else v}</td></tr>" if False else f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    # The Mandarin cell and html cells are already safe or escaped above. Phone and listing are html. Hours val is escaped. Consultation escaped.
    notes = []
    if offer_sentence:
        notes.append(f"<p><sup>1</sup> {esc(offer_sentence)}</p>")
    if acu_line:
        notes.append(f"<p><sup>2</sup> {esc(acu_line)}, on the AcuRoma page. The same page also lists a 1 hr appointment.</p>")
    notes.append("<p><sup>3</sup> Dr. Churchill’s biography on the Our Doctors page: “Established in 2005, The Churchill Center is a naturopathic medical clinic.”</p>")
    notes.append("<p>Hours, fax, and the Mandarin note are copied from the contact page. The consultation lines are copied from the appointments page.</p>")
    table = f'''<section class="block"><div class="grid"><h2 class="span-12">The visit</h2>
<table class="specs">{spec_rows}</table>
<div class="footnotes">{"".join(notes)}</div></div></section>'''

    quote_html = f'''<section class="block"><div class="grid">
<blockquote class="quote"><span class="mark">“</span>{esc(quote.lstrip("“").rstrip("”"))}<cite>{esc(who)}, <a href="quick-health-improvement/">Quick Health Improvement</a></cite></blockquote>
</div></section>'''
    rev_rows = "".join(f'<a class="list-row" href="{esc(h)}"><span class="list-title">{esc(t)}</span></a>' for h, t in reviews)
    rev_html = f'<section class="block"><div class="grid"><h2 class="span-12">More reviews</h2>{rev_rows}<a class="list-row" href="category/reviews/"><span class="list-title">All reviews</span></a></div></section>' if reviews else ""

    # treatments finder jump + category links
    cats = [
        ("Core Treatments", "core-treatments"),
        ("Women’s and men’s health", "women-s-men-s-health"),
        ("Therapies", "therapies"),
        ("Beauty and rejuvenation", "beauty-rejuvenation"),
    ]
    cat_rows = "".join(f'<a class="list-row" href="services/?c={esc(s)}"><span class="list-title">{esc(n)}</span></a>' for n, s in cats)
    finder = f'''<section class="block"><div class="grid">
<h2 class="span-12">Treatments</h2>
<form class="finder-jump" action="services/" method="get" role="search">
<label for="hq">Search</label>
<input id="hq" name="q" type="search" placeholder="Thyroid, detox, skin">
<button class="btn" type="submit">Find a treatment</button>
</form>
{cat_rows}
</div></section>'''

    faq_html = ""
    if faqs:
        items = "".join(f'<details class="qa"><summary>{esc(q)}</summary><div class="qa-body prose">{a}</div></details>' for q, a in faqs)
        faq_html = f'''<section class="block"><div class="grid"><div class="span-8"><h2>Questions</h2>{items}<p class="next"><a href="faq/">All questions</a></p></div></div></section>'''

    post_rows = []
    for p in posts:
        img = f'<img src="{esc(p["img"])}" alt="{esc(p["alt"])}" loading="lazy" decoding="async">' if p["img"] else "<span></span>"
        meta = f'<span class="list-meta">{esc(p["meta"])}</span>' if p["meta"] else ""
        post_rows.append(f'<a class="list-row" href="{esc(p["href"])}">{img}<span class="list-title">{esc(p["title"])}</span>{meta}</a>')
    blog = f'<section class="block"><div class="grid"><h2 class="span-12">From the blog</h2>{"".join(post_rows)}<a class="list-row" href="category/blog/"><span class="list-title">All posts</span></a></div></section>' if posts else ""

    offer_rows = ""
    for href, title, blurb in offers:
        ext = href.startswith("http")
        offer_rows += f'<a class="list-row" href="{esc(href)}"{" target=\"_blank\" rel=\"noopener\"" if ext else ""}><span class="list-title">{esc(title)}</span><span class="finder-sum">{esc(blurb)}</span></a>'
    offer_html = f'<section class="block"><div class="grid"><h2 class="span-12">Offers</h2>{offer_rows}</div></section>' if offer_rows else ""

    return hero + thesis_html + dissect + macro + finder + split_15 + split_90 + table + quote_html + rev_html + faq_html + blog + offer_html

def render_services(path, main):
    # category from the nearest previous h2
    rows = []
    cat = ""
    for el in main.find_all(["h2", "h3"]):
        if el.name == "h2":
            cat = text_of(el)
            continue
        a = el.find("a", href=True) or el.find_parent("a", href=True)
        if not a:
            # card structure: h3 text, link elsewhere
            card = el.find_parent("article") or el.find_parent(class_="card")
            if card:
                a = card.find("a", href=True)
        title = text_of(el)
        if not a or not title:
            continue
        card = el.find_parent("article") or el.parent
        summary = ""
        if card:
            for p in card.find_all("p"):
                t = text_of(p)
                if t and not ui_only(t) and t != title:
                    summary = t
                    break
        rows.append((cat, title, a["href"], summary))
    # dedupe by href+title
    seen = set()
    uniq = []
    for row in rows:
        key = (row[1], row[2])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(row)
    cats = []
    for c, *_ in uniq:
        if c and c not in cats:
            cats.append(c)
    chips = '<button type="button" aria-pressed="true" data-cat="" data-slug="">All</button>'
    for c in cats:
        chips += f'<button type="button" aria-pressed="false" data-cat="{esc(c)}" data-slug="{esc(slug(c))}">{esc(c)}</button>'
    body = []
    for c, title, href, summary in uniq:
        k = esc((title + " " + summary + " " + c).lower())
        ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
        body.append(
            f'<a class="finder-row" href="{esc(href)}"{ext} data-cat="{esc(c)}" data-k="{k}">'
            f'<span class="list-title">{esc(title)}</span>'
            f'<span class="finder-cat">{esc(c)}</span>'
            f'<span class="finder-sum">{esc(summary)}</span></a>'
        )
    r = lambda t: relpath(path, t)
    return f'''<header class="page-hd"><div class="grid"><h1>Treatments and services</h1>
<p class="page-lead">Search by a concern, or browse the list. Each row opens a page already on this site, except Joint Pain Regeneration and Shockwave Therapy, which open the live site.</p></div></header>
<div class="page-body"><div class="grid" data-finder>
<div class="finder-bar"><label class="sr" for="fq">Search treatments</label>
<input id="fq" type="search" placeholder="Thyroid, detox, skin" autocomplete="off"></div>
<div class="filters" role="group" aria-label="Filter by category">{chips}</div>
<p class="finder-count" aria-live="polite"></p>
{"".join(body)}
<p class="finder-empty" hidden>Nothing matches. Try another word, or <a href="{esc(r("contact-us/"))}">contact the office</a>.</p>
</div></div>'''

def main():
    probe = open("ourdoctors/index.html", encoding="utf-8", errors="ignore").read()
    if 'class="doc"' in probe and 'class="profile"' not in probe:
        sys.exit("Refusing to rebuild: doctors page is already in the premium template. Restore the source HTML first.")
    paths = pages()
    sources = {}
    for p in paths:
        raw = open(p, encoding="utf-8", errors="ignore").read()
        sources[p] = raw
    written = 0
    skipped = 0
    for p in paths:
        raw = sources[p]
        if 'http-equiv="refresh"' in raw[:800] or "http-equiv='refresh'" in raw[:800]:
            skipped += 1
            continue
        soup, title, desc, canonical = head_bits(raw)
        m = soup.find("main")
        if m is None:
            skipped += 1
            continue
        folder = p.rsplit("/", 1)[0] + "/" if "/" in p else ""
        if p == "index.html":
            body = render_home(soup, sources)
            html_out = shell(p, title, desc, body, canonical, preload=True)
        elif p == "appointments/index.html":
            body = render_article(p, m, with_aside=True)
            if "maps.google.com" not in body:
                pass
            html_out = shell(p, title, desc, body, canonical, book_href=TEL, book_label="Call the office")
        elif p == "contact-us/index.html":
            body = render_article(p, m, with_aside=True)
            body += '''<section class="block"><div class="grid"><div class="span-8"><div class="map"><iframe title="Map of the Arcadia office at 289 W Huntington Dr, Ste 307" src="https://maps.google.com/maps?q=289%20W%20Huntington%20Dr%2C%20Ste%20307%2C%20Arcadia%2C%20CA%2091007&amp;z=15&amp;output=embed" loading="lazy"></iframe></div></div></div></section>'''
            html_out = shell(p, title, desc, body, canonical)
        elif p == "services/index.html":
            body = render_services(p, m)
            html_out = shell(p, title, desc, body, canonical)
        elif p == "ourdoctors/index.html":
            body = render_doctors(p, m)
            html_out = shell(p, title, desc, body, canonical)
        elif is_list_page(m):
            h1el = m.find("h1")
            body = render_list(p, m, text_of(h1el) if h1el else title.split("-")[0].strip())
            html_out = shell(p, title, desc, body, canonical)
        else:
            body = render_article(p, m, with_aside=(folder in SERVICE_DIRS or p in ("appointments/index.html", "contact-us/index.html")))
            html_out = shell(p, title, desc, body, canonical)
        html_out = html_out.replace("<summary></summary>", "<summary>Read more</summary>")
        html_out = html_out.replace("natural and effortless", "natural")
        html_out = html_out.replace("expert care and real results", "expert care and results")
        html_out = html_out.replace("seamless access", "access")
        open(p, "w", encoding="utf-8").write(html_out)
        written += 1
    print("wrote", written, "skipped", skipped)

if __name__ == "__main__":
    main()
