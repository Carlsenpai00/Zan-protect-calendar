"""Сборка лендинга: src/*.json -> index.html, kz/index.html, en/index.html, sitemap.xml.

Запуск из любой папки:  python src/build.py
Тексты правятся в ru.json, kk.json и en.json, ссылки, отзывы и счётчики в site.json.
"""
import hashlib
import json
import re
from html import escape as e
from pathlib import Path
from urllib.parse import quote

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
SITE = json.loads((SRC / "site.json").read_text("utf-8"))


def asset(path):
    """Путь к файлу с меткой версии: после правки браузер не возьмёт старый из кэша."""
    digest = hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]
    return f"/{path}?v={digest}"


def icon(name, cls="ico"):
    svg = (SRC / "icons" / f"{name}.svg").read_text("utf-8")
    return re.sub(r"<svg ", f'<svg class="{cls}" aria-hidden="true" ', svg.strip(), count=1)


def nb(text):
    """Экранирование и неразрывные пробелы: короткие предлоги, суммы, номера."""
    text = e(text, quote=False).replace("ZAN PROTECT", "ZAN\u00a0PROTECT").replace("Жан-А", "Жан-\u2060А").replace("IT-", "IT-\u2060")
    text = re.sub(r"(?<![\w-])([А-Яа-яЁё]{1,2}) (?=\S)", "\\1\u00a0", text)
    return re.sub(r"(\d) (?=млн|₸|офис|кеңсе|отзыв|пікір)|(?<=млн) (?=₸)", lambda m: (m[1] or "") + "\u00a0", text)


def wa(text):
    return f"https://wa.me/{SITE['whatsapp']}?text={quote(text)}"


def wa_btn(t, cls="btn", label=None):
    return (f'<a class="{cls}" href="{e(wa(t["wa_text"]))}" target="_blank" rel="noopener" data-goal="whatsapp" aria-label="{t["discuss"]}">'
            f'{icon("whatsapp-logo")}<span>{label or t["discuss"]}</span></a>')


def tel_btn(t, cls="btn btn-line"):
    return f'<a class="{cls}" href="tel:{SITE["phone"]}" data-goal="phone">{t["call"]}</a>'


def ext(url, body, cls="link", goal=None):
    g = f' data-goal="{goal}"' if goal else ""
    return f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener"{g}>{body}</a>'


def sign(t):
    return '<span class="sign"><b>{}</b> <em>{}</em></span>'.format(*t["sign"])


def anchor(t):
    """Политика открывается на языке страницы. Условия есть только на русском и казахском."""
    return "" if t["lang"] == "ru" else "#" + t["lang"]


def langs(t):
    row = "".join(
        f'<a href="{p}" hreflang="{l}" lang="{l}"{" aria-current=true" if t["lang"] == l else ""}>{n}</a>'
        for p, l, n in (("/", "ru", "RU"), ("/kz/", "kk", "KZ"), ("/en/", "en", "EN")))
    return f'<div class="langs" role="group" aria-label="{t["lang_label"]}">{row}</div>'


def header(t):
    nav = "".join(f'<li><a href="{i if i.startswith("/") else "#" + i}">{n}</a></li>' for i, n in t["nav"])
    return f'''<header class="top">
  <div class="wrap top-in">
    <a class="logo" href="{t["path"]}">{sign(t)}</a>
    <nav class="nav" aria-label="{t["menu"]}"><ul>{nav}</ul></nav>
    <div class="top-act">{langs(t)}{wa_btn(t, "btn btn-line btn-s top-wa", "WhatsApp")}</div>
    <button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="{t["menu"]}">{icon("list", "ico i-open")}{icon("x", "ico i-close")}</button>
  </div>
  <div class="menu" id="menu" hidden>
    <div class="wrap"><ul>{nav}</ul>{langs(t)}<div class="menu-act">{wa_btn(t)}{tel_btn(t)}</div></div>
  </div>
</header>'''


def hero(t):
    h = t["hero"]
    srcset = ", ".join(f'{asset(f"images/portrait-{w}.webp")} {w}w' for w in (640, 960, 1290))
    return f'''<section class="hero" id="top">
  <div class="wrap hero-in">
    <div class="hero-copy">
      <h1>{nb(h["h1"])}</h1>
      <p class="lead">{nb(h["text"])}</p>
      {wa_btn(t)}
      <p class="note">{nb(h["note"])}</p>
    </div>
    <img class="hero-pic" src="{asset("images/portrait-960.webp")}" srcset="{srcset}" sizes="(max-width: 680px) 128px, 400px" width="1290" height="1620" alt="{h["alt"]}" fetchpriority="high">
  </div>
</section>'''


def services(t):
    s = t["services"]

    def item(x):
        rows = "".join(f"<li>{nb(r)}</li>" for r in x["list"])
        url = wa(f'{t["wa_topic"]} «{x["h3"]}».' if t["lang"] != "en" else f'{t["wa_topic"]} “{x["h3"]}”.')
        ask = f'<a class="ask" href="{e(url)}" target="_blank" rel="noopener" data-goal="whatsapp" aria-label="{t["wa_ask"]}: {e(x["h3"])}">{t["wa_ask"]}</a>'
        more = f'<p><a href="{x["more"][0]}">{nb(x["more"][1])}</a></p>' if x.get("more") else ""
        return (f'<li><div><h3>{nb(x["h3"])}</h3><p class="small">{nb(x["who"])}</p></div>'
                f'<div><p>{nb(x["text"])}</p><ul class="does">{rows}</ul>{more}{ask}</div></li>')

    return f'''<section id="services">
  <div class="wrap"><h2>{nb(s["h2"])}</h2><p class="lead">{nb(s["lead"])}</p>
  <ul class="services">{"".join(map(item, s["items"]))}</ul>
  <p class="not"><b>{s["no"][0]}</b> {nb(s["no"][1])}</p></div>
</section>'''


def osint(t):
    o = t["osint"]
    li = "".join(f"<li><h3>{nb(a)}</h3><p>{nb(b)}</p></li>" for a, b in o["items"])
    return f'''<section class="grey" id="osint">
  <div class="wrap"><h2>{nb(o["h2"])}</h2><p class="lead">{nb(o["lead"])}</p><ul class="qa osint">{li}</ul><p class="not">{nb(o["note"])}</p></div>
</section>'''


def process(t):
    p = t["process"]
    li = "".join(f'<li><span class="par" aria-hidden="true">§&nbsp;{n}</span><h3>{nb(a)}</h3><p>{nb(b)}</p></li>'
                 for n, (a, b) in enumerate(p["steps"], 1))
    return f'''<section class="dark" id="process">
  <div class="wrap"><h2>{nb(p["h2"])}</h2><ol class="steps rv">{li}</ol></div>
</section>'''


def about(t):
    a, src = t["about"], SITE["about_photo"]
    pic = f'<img src="{asset(src)}" width="820" height="615" loading="lazy" alt="{a["alt"]}">' if src else ""
    head = f'<h2>{a["h2"]}</h2>'
    press = "".join(f"<li><span>{nb(x)}</span>{ext(u, nb(n), '')}</li>" for x, n, u in a["press"])
    return f'''<section class="grey" id="about">
  <div class="wrap">
    <div class="about">{pic or head}<div>{head if pic else ""}<p class="lead">{nb(a["text"])}</p><p>{nb(a["more"])}</p></div></div>
    <ul class="press">{press}</ul>
  </div>
</section>'''


def reviews(t):
    """Отзывы и вопросы. Пока отзывов в site.json нет, остаётся строка с оценкой."""
    r, f = t["reviews"], t["faq"]
    score = f'<p><b>{r["score"]}</b> {nb(r["text"])} {ext(SITE["gis_reviews"], r["btn"], "", "2gis")}</p>'
    quotes = "".join(f'<li><p>{e(x["text"])}</p><footer>{e(x["name"])}, {e(x["date"])}</footer></li>' for x in SITE["reviews"])
    qa = "".join(f"<li><h3>{nb(q)}</h3><p>{nb(a)}</p></li>" for q, a in f["items"])
    top = (f'<div class="rate"><h2>{r["h2"]}</h2>{score}</div><ul class="quotes">{quotes}</ul>' if quotes
           else f'<div class="rate"><h2>{f["h2"]}</h2>{score}</div>')
    return f'''<section id="faq">
  <div class="wrap">{top}<ul class="qa">{qa}</ul></div>
</section>'''


def contacts(t):
    c = t["contacts"]

    def options(rows):
        return f'<option value="">{c["f_choose"]}</option>' + "".join(f"<option>{e(r)}</option>" for r in rows)

    def err(k):
        return f'<span class="err" id="e-{k}" hidden>{c["e_" + k]}</span>'

    offices = "".join(f"<li>{ext(SITE[key], nb(f'{city}, {adr}'), '', '2gis')}</li>" for city, adr, key in c["offices"])
    return f'''<section class="dark" id="contacts">
  <div class="wrap contacts">
    <div>
      <h2>{nb(c["h2"])}</h2>
      <p class="lead">{nb(c["text"])}</p>
      <p class="tel"><a href="tel:{SITE["phone"]}" data-goal="phone">{SITE["phone_text"].replace(" ", chr(160))}</a></p>
      <ul class="offices">{offices}<li>{", ".join(c["hours"])}</li></ul>
      <p class="social">{ext(SITE["instagram"], "Instagram", "", "instagram")}{ext(SITE["threads"], "Threads", "", "threads")}</p>
    </div>
    <form class="form" id="lead" action="https://wa.me/{SITE["whatsapp"]}" method="get" target="_blank" novalidate
      data-head="{e(c["msg_head"])}" data-src="{e(c["msg_src"])}">
      <label class="f">{c["f_issue"]}<textarea name="text" rows="4" required maxlength="1500" placeholder="{c["f_issue_ph"]}" aria-describedby="e-issue" data-k="issue" data-l="{c["f_issue"]}"></textarea>{err("issue")}</label>
      <label class="f">{c["f_sum"]}<select required aria-describedby="e-sum" data-k="sum" data-l="{c["f_sum"]}">{options(c["sums"])}</select>{err("sum")}</label>
      <label class="agree"><input type="checkbox" required aria-describedby="e-consent" data-k="consent"><span>{c["consent"]}</span></label>
      {err("consent")}
      <button class="btn" type="submit">{c["send"]}</button>
      <p class="hint">{nb(c["hint"])}</p>
      <p class="done" role="status" hidden>{c["ok"]} <a href="#" target="_blank" rel="noopener">{c["retry"]}</a></p>
    </form>
  </div>
</section>'''


def footer(t):
    f = t["footer"]
    return f'''<footer class="foot"><div class="wrap">
  {sign(t)}
  <p>{f["text"]}</p>
  <p class="foot-b"><span>{nb(f["copy"])}</span><a href="/privacy.html{anchor(t)}">{f["privacy"]}</a><a href="/terms.html{"#kk" if t["lang"] == "kk" else ""}">{f["terms"]}</a></p>
</div></footer>'''


def cookies(t):
    if not (SITE["metrika_id"] or SITE["ga_id"]):
        return ""
    c = t["cookies"]
    return f'''<div class="cookies" id="cookies" role="region" aria-label="Cookies" data-ym="{SITE["metrika_id"]}" data-ga="{SITE["ga_id"]}" hidden>
  <p>{c["text"]} <a href="/privacy.html{anchor(t)}">{t["footer"]["privacy"]}</a></p>
  <div><button class="btn btn-s" type="button" data-ok="1">{c["yes"]}</button><button class="btn btn-line btn-s" type="button" data-ok="0">{c["no"]}</button></div>
</div>'''


def og(t):
    return "images/og-en.jpg" if t["lang"] == "en" else "images/og.jpg"


def schema(t):
    url, d = SITE["domain"] + t["path"], SITE["domain"]
    social = [SITE["instagram"], SITE["threads"]]
    profiles = social + [SITE["linkedin"]]
    graph = [
        {"@type": "LegalService", "@id": d + "/#service",
         "name": {"ru": "Шехерезада Куралбек, судебный юрист", "kk": "Шехерезада Құралбек, сот заңгері",
                  "en": "Shekherezada Kuralbek, litigation lawyer"}[t["lang"]],
         "description": t["description"], "url": url, "image": d + "/" + og(t), "telephone": SITE["phone"],
         "sameAs": social, "areaServed": {"@type": "Country", "name": t["country"]}, "knowsLanguage": ["ru", "kk"],
         "address": [{"@type": "PostalAddress", "streetAddress": a, "addressLocality": c, "addressCountry": "KZ"}
                     for c, a, _ in t["contacts"]["offices"]],
         "openingHoursSpecification": [
             {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "19:00"},
             {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "10:00", "closes": "15:00"}],
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": t["services"]["h2"], "itemListElement": [
             {"@type": "Offer", "itemOffered": {"@type": "Service", "name": x["h3"], "description": ", ".join(x["list"])}}
             for x in t["services"]["items"]]},
         "founder": {"@id": d + "/#person"}},
        {"@type": "Person", "@id": d + "/#person", "name": " ".join(t["sign"]),
         "alternateName": ["Шехерезада Құралбек", "Шехерезада Куралбек", "Құралбек Шехерезада Жан-Айдарқызы", "Shekherezada Kuralbek"],
         "jobTitle": t["job"], "url": url, "image": d + "/images/portrait-960.webp",
         "worksFor": {"@type": "Organization", "name": "ZAN PROTECT"}, "sameAs": profiles,
         "knowsAbout": [x["h3"] for x in t["services"]["items"]] + ["OSINT"]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": t["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]["items"]]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")


PAGES = {"/": "ru", "/kz/": "kk", "/en/": "en"}


def alternates():
    d = SITE["domain"]
    return [("ru-KZ", d + "/"), ("kk-KZ", d + "/kz/"), ("en", d + "/en/"), ("x-default", d + "/")]


def page(t):
    url = SITE["domain"] + t["path"]
    alt = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l, u in alternates())
    body = "\n\n".join(f(t) for f in (hero, services, osint, process, about, reviews, contacts))
    return f'''<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["description"])}">
<link rel="canonical" href="{url}">
{alt}
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["description"])}">
<meta property="og:image" content="{SITE["domain"]}{asset(og(t))}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{t["og_locale"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0F1B2D">
<link rel="icon" type="image/svg+xml" href="{asset("assets/favicon.svg")}">
<link rel="icon" type="image/png" sizes="32x32" href="{asset("assets/favicon-32.png")}">
<link rel="apple-touch-icon" href="{asset("assets/apple-touch-icon.png")}">
<link rel="preload" href="/assets/fonts/inter-{"latin" if t["lang"] == "en" else "cyrillic"}-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{asset("assets/css/fonts.css")}">
<link rel="stylesheet" href="{asset("assets/css/site.css")}">
<script>document.documentElement.className = "js"</script>
<script type="application/ld+json">{schema(t)}</script>
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
{header(t)}
<main id="main">
{body}
</main>
{footer(t)}
{cookies(t)}
<script src="{asset("assets/js/site.js")}" defer></script>
</body>
</html>
'''


STUDY = {"ru": "/issledovaniya/p2p-953/", "kk": "/kz/zertteuler/p2p-953/", "en": "/en/research/p2p-953/"}


def sitemap():
    links = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l, u in alternates())
    study = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE["domain"]}{u}"/>' for l, u in (*STUDY.items(), ("x-default", STUDY["ru"])))
    rows = "".join(f'  <url><loc>{SITE["domain"]}{p}</loc><lastmod>{SITE["lastmod_pages"].get(p, SITE["lastmod"])}</lastmod>{links if p in PAGES else study if p in STUDY.values() else ""}</url>\n'
                   for p in (*PAGES, "/issledovaniya/", *STUDY.values(), "/privacy.html", "/terms.html"))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{rows}</urlset>\n')


def write(path, text):
    out = ROOT / path
    out.parent.mkdir(exist_ok=True)
    out.write_text(text, "utf-8", newline="\n")
    print(f"{path}: {len(text.encode()) // 1024} КБ")


if __name__ == "__main__":
    for path, lang in PAGES.items():
        write(path[1:] + "index.html", page(json.loads((SRC / f"{lang}.json").read_text("utf-8"))))
    write("sitemap.xml", sitemap())
    import research  # noqa: F401  раздел «Исследования», берёт шапку из собранных страниц
