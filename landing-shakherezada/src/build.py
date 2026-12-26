"""Сборка лендинга: src/*.json -> index.html, kz/index.html, sitemap.xml.

Запуск из любой папки:  python src/build.py
Тексты правятся в ru.json и kk.json, ссылки, отзывы и счётчики в site.json.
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
    text = e(text, quote=False).replace("ZAN PROTECT", "ZAN\u00a0PROTECT")
    text = re.sub(r"(?<![\w-])([А-Яа-яЁё]{1,2}) (?=\S)", "\\1\u00a0", text)
    return re.sub(r"(\d) (?=млн|₸|офис|кеңсе|отзыв|пікір)|(?<=млн) (?=₸)", lambda m: (m[1] or "") + "\u00a0", text)


def wa(t, topic=None):
    text = t["wa_text"] + (f"\n{t['wa_topic']}: {topic}." if topic else "")
    return f"https://wa.me/{SITE['whatsapp']}?text={quote(text)}"


def wa_btn(t, cls="btn", topic=None, arrow=False):
    return (f'<a class="{cls}" href="{e(wa(t, topic))}" target="_blank" rel="noopener" data-goal="whatsapp">'
            f'{t["discuss"]}{icon("arrow-right") if arrow else ""}</a>')


def tel_btn(t, cls="btn btn-line"):
    return f'<a class="{cls}" href="tel:{SITE["phone"]}" data-goal="phone">{t["call"]}</a>'


def ext(url, body, cls="link", goal=None):
    g = f' data-goal="{goal}"' if goal else ""
    return f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener"{g}>{body}</a>'


def items(rows, cls="ticks"):
    return f'<ul class="{cls}">' + "".join(f"<li>{nb(r)}</li>" for r in rows) + "</ul>"


def redacted(rows):
    return "".join(f'<li><span>{r}</span><i class="bar bar-{n % 5 + 1}"></i></li>' for n, r in enumerate(rows))


SIGN = '<span class="sign"><b>Шехерезада</b> <em>Құралбек</em></span>'


def langs(t):
    row = "".join(
        f'<a href="{p}" hreflang="{l}" lang="{l}"{" aria-current=true" if t["lang"] == l else ""}>{n}</a>'
        for p, l, n in (("/", "ru", "RU"), ("/kz/", "kk", "KZ")))
    return f'<div class="langs" role="group" aria-label="{t["lang_label"]}">{row}</div>'


def header(t):
    nav = "".join(f'<li><a href="#{i}">{n}</a></li>' for i, n in t["nav"])
    return f'''<header class="top">
  <div class="wrap top-in">
    <a class="logo" href="{t["path"]}">{SIGN}</a>
    <nav class="nav" aria-label="{t["menu"]}"><ul>{nav}</ul></nav>
    <div class="top-act">{langs(t)}{tel_btn(t, "btn btn-line btn-s")}{wa_btn(t, "btn btn-s")}</div>
    <button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="{t["menu"]}">{icon("list", "ico i-open")}{icon("x", "ico i-close")}</button>
  </div>
  <div class="menu" id="menu" hidden>
    <div class="wrap"><ul>{nav}</ul>{langs(t)}<div class="menu-act">{wa_btn(t)}{tel_btn(t)}</div></div>
  </div>
</header>'''


def hero(t):
    h = t["hero"]
    stats = "".join(f"<li><b>{nb(a)}</b><span>{nb(b)}</span></li>" for a, b in h["stats"])
    return f'''<section class="hero" id="top">
  <div class="wrap">
    <div class="hero-grid">
      <div class="hero-copy">
        <p class="label">{h["label"]}</p>
        <h1>{h["h1"][0]} <em>{nb(h["h1"][1])}</em></h1>
        <p class="lead">{nb(h["text"])}</p>
        <p class="slogan">{h["slogan"]}</p>
        <div class="acts">{wa_btn(t)}{tel_btn(t)}</div>
      </div>
      <div class="hero-pic">
        <img src="/images/portrait-960.webp" srcset="/images/portrait-640.webp 640w, /images/portrait-960.webp 960w" sizes="(max-width: 860px) 92vw, 500px" width="960" height="1249" alt="{h["alt"]}" fetchpriority="high">
        <ul class="sheet sheet-s" aria-hidden="true">{redacted(h["sheet"])}</ul>
      </div>
    </div>
    <ul class="stats">{stats}</ul>
  </div>
</section>'''


def about(t):
    a = t["about"]
    return f'''<section id="about">
  <div class="wrap about">
    <figure class="rv">
      <img src="/images/about-720.webp" width="720" height="900" loading="lazy" alt="{t["hero"]["alt"]}">
      <figcaption>{a["caption"]}</figcaption>
    </figure>
    <div class="rv">
      <h2>{a["h2"]}</h2>
      <p class="lead">{nb(a["text"])}</p>
      <div class="about-lists">
        <div><h3 class="label">{a["edu_h"]}</h3>{items(a["edu"], "rows")}</div>
        <div><h3 class="label">{a["work_h"]}</h3>{items(a["work"], "rows")}</div>
      </div>
    </div>
  </div>
</section>'''


def services(t):
    s = t["services"]
    cards = ""
    for c in s["cards"]:
        cards += f'''<article class="card rv">
      <div class="card-head">{icon(c["icon"], "ico ico-l")}<h3>{c["h3"]}</h3><p>{nb(c["text"])}</p></div>
      {items(c["list"]) if c["list"] else ""}
      {wa_btn(t, "btn btn-line", c["h3"], True)}
    </article>'''
    return f'''<section id="services">
  <div class="wrap"><h2 class="rv">{s["h2"]}</h2><div class="cards">{cards}</div></div>
</section>'''


def process(t):
    p = t["process"]
    steps = "".join(
        f'<li><span class="par">§&nbsp;{n}</span><h3>{a}</h3><p>{nb(b)}</p></li>'
        for n, (a, b) in enumerate(p["steps"], 1))
    return f'''<section id="process">
  <div class="wrap">
    <p class="label rv">{p["label"]}</p>
    <h2 class="h-xl rv">{p["h2"][0]} <em>{p["h2"][1]}</em></h2>
    <div class="sheet sheet-l rv"><ol>{steps}</ol><p class="pay"><b>{p["pay"][0]}</b><span>{nb(p["pay"][1])}</span></p></div>
  </div>
</section>'''


def why(t):
    w = t["why"]
    li = "".join(f"<li><h3>{a}</h3><p>{nb(b)}</p></li>" for a, b in w["items"])
    return f'''<section id="why">
  <div class="wrap">
    <h2 class="rv">{nb(w["h2"])}</h2>
    <div class="why">
      <div class="sheet sheet-m rv" aria-hidden="true"><p class="sheet-h">{w["sheet_h"]}</p><ul>{redacted(w["sheet"])}</ul><p class="note">{nb(w["note"])}</p></div>
      <ul class="points rv">{li}</ul>
    </div>
  </div>
</section>'''


def media(t):
    m = t["media"]

    def date(x):
        return f'<time datetime="{x["iso"]}">{x["date"]}</time>' if x.get("date") else ""

    def read(x, cls):
        label = e(f'{m["read"]}: {x["h3"]}')
        return ext(x["url"], m["read"] + icon("arrow-up-right"), cls).replace("<a ", f'<a aria-label="{label}" ', 1) if x.get("url") else ""

    pubs = "".join(f'''<article class="pub"><p class="pub-src"><b>{x["src"]}</b>{date(x)}</p>
      <h4{f' lang="{x["h3_lang"]}"' if x.get("h3_lang") else ""}>{nb(x["h3"])}</h4><p>{nb(x["text"])}</p>{read(x, "btn btn-line")}</article>''' for x in m["pubs"])
    talks = "".join(f'''<li><p class="talk-place">{nb(x["place"])}{date(x)}</p>
      <div><h4>{nb(x["h3"])}</h4><p>{nb(x["text"])}</p>{read(x, "link")}</div></li>''' for x in m["talks"])
    return f'''<section id="media">
  <div class="wrap">
    <h2 class="rv">{m["h2"]}</h2>
    <h3 class="label rv">{m["pub_h"]}</h3><div class="pubs rv">{pubs}</div>
    <h3 class="label rv">{m["talk_h"]}</h3><ul class="talks rv">{talks}</ul>
  </div>
</section>'''


def clients(t):
    c = t["clients"]
    li = "".join(f'<li><h3>{nb(a)}</h3><p>{nb(b)}</p>{wa_btn(t, "btn btn-line", a)}</li>' for a, b in c["items"])
    return f'''<section id="clients">
  <div class="wrap"><h2 class="rv">{c["h2"]}</h2><ul class="clients rv">{li}</ul></div>
</section>'''


def reviews(t):
    r = t["reviews"]
    quotes = "".join(
        f'<li><p>{e(x["text"])}</p><footer><b>{e(x["name"])}</b><span>{e(x["date"])}</span></footer></li>'
        for x in SITE["reviews"])
    return f'''<section id="reviews">
  <div class="wrap">
    <div class="score rv">
      <h2>{r["h2"]}</h2>
      <p class="score-n" aria-hidden="true">{r["score"]}</p>
      <div><p class="score-c">{nb(r["caption"])}</p><p>{nb(r["text"])}</p>{ext(SITE["gis_reviews"], r["btn"] + icon("arrow-up-right"), "btn btn-line", "2gis")}</div>
    </div>
    {f'<ul class="quotes rv">{quotes}</ul>' if quotes else ""}
  </div>
</section>'''


def faq(t):
    f = t["faq"]
    li = "".join(f'<details><summary>{nb(q)}{icon("plus")}</summary><p>{nb(a)}</p></details>' for q, a in f["items"])
    return f'''<section id="faq">
  <div class="wrap faq"><h2 class="rv">{f["h2"]}</h2><div class="rv">{li}</div></div>
</section>'''


def contacts(t):
    c = t["contacts"]

    def options(rows):
        return f'<option value="">{c["f_choose"]}</option>' + "".join(f"<option>{e(r)}</option>" for r in rows)

    def err(k):
        return f'<span class="err" id="e-{k}" hidden>{c["e_" + k]}</span>'

    offices = "".join(
        f'<li><b>{city}</b><span>{nb(adr)}</span>{ext(SITE[key], c["map"] + icon("arrow-up-right"), "link", "2gis")}</li>'
        for city, adr, key in c["offices"])
    return f'''<section id="contacts">
  <div class="wrap contacts">
    <div class="rv">
      <h2>{c["h2"]}</h2>
      <p class="lead">{nb(c["text"])}</p>
      <h3 class="label">{c["c_h"]}</h3>
      <ul class="ways">
        <li>{icon("phone")}<a href="tel:{SITE["phone"]}" data-goal="phone">{SITE["phone_text"].replace(" ", chr(160))}</a></li>
        <li>{icon("whatsapp-logo")}{ext(wa(t), "WhatsApp", "", "whatsapp")}</li>
        <li>{icon("instagram-logo")}{ext(SITE["instagram"], "Instagram " + SITE["handle"], "", "instagram")}</li>
        <li>{icon("threads-logo")}{ext(SITE["threads"], "Threads " + SITE["handle"], "", "threads")}</li>
      </ul>
      <h3 class="label">{c["o_h"]}</h3>
      <ul class="offices">{offices}</ul>
      <h3 class="label">{c["h_h"]}</h3>
      <p class="hours">{"<br>".join(c["hours"])}</p>
    </div>
    <div class="folder rv">
      <p class="tab">{c["tab"]}</p>
      <form class="sheet form" id="lead" action="https://wa.me/{SITE["whatsapp"]}" method="get" target="_blank" novalidate
        data-head="{e(c["msg_head"])}" data-src="{e(c["msg_src"])}">
        <label class="f">{c["f_issue"]}<textarea name="text" rows="4" required maxlength="1500" placeholder="{c["f_issue_ph"]}" aria-describedby="e-issue" data-k="issue" data-l="{c["f_issue"]}"></textarea>{err("issue")}</label>
        <div class="f2">
          <label class="f">{c["f_sum"]}<select required aria-describedby="e-sum" data-k="sum" data-l="{c["f_sum"]}">{options(c["sums"])}</select>{err("sum")}</label>
          <label class="f">{c["f_stage"]}<select required aria-describedby="e-stage" data-k="stage" data-l="{c["f_stage"]}">{options(c["stages"])}</select>{err("stage")}</label>
        </div>
        <label class="f">{c["f_contact"]}<input type="tel" autocomplete="tel" required maxlength="40" placeholder="{c["f_contact_ph"]}" aria-describedby="e-contact" data-k="contact" data-l="{c["f_contact"]}">{err("contact")}</label>
        <button class="btn" type="submit">{c["send"]}</button>
        <label class="agree"><input type="checkbox" required aria-describedby="e-consent" data-k="consent"><span>{c["consent"]}</span></label>
        {err("consent")}
        <p class="done" role="status" hidden>{c["ok"]} <a href="#" target="_blank" rel="noopener">{c["retry"]}</a></p>
      </form>
    </div>
  </div>
</section>'''


def footer(t):
    f, h = t["footer"], "#kk" if t["lang"] == "kk" else ""
    return f'''<footer class="foot"><div class="wrap">
  {SIGN}
  <p>{f["text"]}</p>
  <p class="foot-b"><span>{f["copy"]}</span><a href="/privacy.html{h}">{f["privacy"]}</a><a href="/terms.html{h}">{f["terms"]}</a></p>
</div></footer>'''


def cookies(t):
    if not (SITE["metrika_id"] or SITE["ga_id"]):
        return ""
    c = t["cookies"]
    return f'''<div class="cookies" id="cookies" role="region" aria-label="Cookies" data-ym="{SITE["metrika_id"]}" data-ga="{SITE["ga_id"]}" hidden>
  <p>{c["text"]} <a href="/privacy.html{"#kk" if t["lang"] == "kk" else ""}">{t["footer"]["privacy"]}</a></p>
  <div><button class="btn btn-s" type="button" data-ok="1">{c["yes"]}</button><button class="btn btn-line btn-s" type="button" data-ok="0">{c["no"]}</button></div>
</div>'''


def schema(t):
    url, d = SITE["domain"] + t["path"], SITE["domain"]
    social = [SITE["instagram"], SITE["threads"]]
    graph = [
        {"@type": "LegalService", "@id": d + "/#service",
         "name": "Шехерезада Куралбек, судебный юрист" if t["lang"] == "ru" else "Шехерезада Құралбек, сот заңгері",
         "description": t["description"], "url": url, "image": d + "/images/og.jpg", "telephone": SITE["phone"],
         "sameAs": social, "areaServed": {"@type": "Country", "name": t["country"]}, "knowsLanguage": ["ru", "kk"],
         "address": [{"@type": "PostalAddress", "streetAddress": a, "addressLocality": c, "addressCountry": "KZ"}
                     for c, a, _ in t["contacts"]["offices"]],
         "openingHoursSpecification": [
             {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "19:00"},
             {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "10:00", "closes": "15:00"}],
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": t["services"]["h2"], "itemListElement": [
             {"@type": "Offer", "itemOffered": {"@type": "Service", "name": c["h3"], "description": c["text"]}}
             for c in t["services"]["cards"]]},
         "founder": {"@id": d + "/#person"}},
        {"@type": "Person", "@id": d + "/#person", "name": "Шехерезада Құралбек",
         "alternateName": ["Шехерезада Куралбек", "Құралбек Шехерезада Жан-Айдарқызы", "Shekherezada Kuralbek"],
         "jobTitle": t["job"], "url": url, "image": d + "/images/portrait-960.webp",
         "worksFor": {"@type": "Organization", "name": "ZAN PROTECT"}, "sameAs": social,
         "knowsAbout": [c["h3"] for c in t["services"]["cards"]]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": t["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]["items"]]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")


def alternates():
    d = SITE["domain"]
    return [("ru-KZ", d + "/"), ("kk-KZ", d + "/kz/"), ("x-default", d + "/")]


def page(t):
    url = SITE["domain"] + t["path"]
    alt = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l, u in alternates())
    body = "\n\n".join(f(t) for f in (hero, about, services, process, why, media, clients, reviews, faq, contacts))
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
<meta property="og:image" content="{SITE["domain"]}/images/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{t["og_locale"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0F1B2D">
<link rel="icon" type="image/svg+xml" href="{asset("assets/favicon.svg")}">
<link rel="icon" type="image/png" sizes="32x32" href="{asset("assets/favicon-32.png")}">
<link rel="apple-touch-icon" href="{asset("assets/apple-touch-icon.png")}">
<link rel="preload" href="/assets/fonts/inter-cyrillic-700-normal.woff2" as="font" type="font/woff2" crossorigin>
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


def sitemap():
    links = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l, u in alternates())
    rows = "".join(f'  <url><loc>{SITE["domain"]}{p}</loc><lastmod>{SITE["lastmod"]}</lastmod>{links if p in ("/", "/kz/") else ""}</url>\n'
                   for p in ("/", "/kz/", "/privacy.html", "/terms.html"))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{rows}</urlset>\n')


def write(path, text):
    out = ROOT / path
    out.parent.mkdir(exist_ok=True)
    out.write_text(text, "utf-8", newline="\n")
    print(f"{path}: {len(text.encode()) // 1024} КБ")


if __name__ == "__main__":
    write("index.html", page(json.loads((SRC / "ru.json").read_text("utf-8"))))
    write("kz/index.html", page(json.loads((SRC / "kk.json").read_text("utf-8"))))
    write("sitemap.xml", sitemap())
