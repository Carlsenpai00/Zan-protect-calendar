"""Сборка сайта: src/*.json и src/articles/*.md -> главные страницы, статьи, 404.html, sitemap.xml.

Запуск из любой папки:  python src/build.py
Тексты правятся в ru.json, kk.json и en.json, ссылки, отзывы и счётчики в site.json.
Статьи лежат в articles/<адрес>.<язык>.md, формат описан в README.
"""
import hashlib
import json
import re
import shutil
from datetime import date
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


def langs(t, urls=None):
    """urls: адреса этой же страницы на других языках. Чего нет, ведёт на главную того языка."""
    row = "".join(
        f'<a href="{(urls or {}).get(l, p)}" hreflang="{l}" lang="{l}"{" aria-current=true" if t["lang"] == l else ""}>{n}</a>'
        for p, l, n in (("/", "ru", "RU"), ("/kz/", "kk", "KZ"), ("/en/", "en", "EN")))
    return f'<div class="langs" role="group" aria-label="{t["lang_label"]}">{row}</div>'


def nav_items(t, home):
    """Пункты меню. Статьи стоят перед контактами и появляются, когда на этом языке есть хотя бы одна."""
    rows = [(("" if home else t["path"]) + "#" + i, n) for i, n in t["nav"]]
    if ARTICLES[t["lang"]]:
        rows.insert(-1, (list_url(t["lang"]), t["articles"]["nav"]))
    return "".join(f'<li><a href="{u}">{n}</a></li>' for u, n in rows)


def header(t, urls=None, home=True):
    nav = nav_items(t, home)
    return f'''<header class="top">
  <div class="wrap top-in">
    <a class="logo" href="{t["path"]}">{sign(t)}</a>
    <nav class="nav" aria-label="{t["menu"]}"><ul>{nav}</ul></nav>
    <div class="top-act">{langs(t, urls)}{wa_btn(t, "btn btn-line btn-s top-wa", "WhatsApp")}</div>
    <button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="{t["menu"]}">{icon("list", "ico i-open")}{icon("x", "ico i-close")}</button>
  </div>
  <div class="menu" id="menu" hidden>
    <div class="wrap"><ul>{nav}</ul>{langs(t, urls)}<div class="menu-act">{wa_btn(t)}{tel_btn(t)}</div></div>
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
    <img class="hero-pic" src="{asset("images/portrait-960.webp")}" srcset="{srcset}" sizes="(max-width: 680px) 100vw, 400px" width="1290" height="1620" alt="{h["alt"]}" fetchpriority="high">
  </div>
</section>'''


def services(t):
    s = t["services"]

    def item(n, x):
        rows = "".join(f"<li>{nb(r)}</li>" for r in x["list"])
        url = wa(f'{t["wa_topic"]} «{x["h3"]}».' if t["lang"] != "en" else f'{t["wa_topic"]} “{x["h3"]}”.')
        ask = f'<a class="ask" href="{e(url)}" target="_blank" rel="noopener" data-goal="whatsapp" aria-label="{t["wa_ask"]}: {e(x["h3"])}">{t["wa_ask"]}</a>'
        read = "".join(f'<li><a href="{a["url"]}">{nb(a["title"])}</a></li>' for a in ARTICLES[t["lang"]] if a["service"] == n)
        read = f'<div class="read"><p class="small">{t["articles"]["nav"]}</p><ul>{read}</ul></div>' if read else ""
        return (f'<li><div><h3>{nb(x["h3"])}</h3><p class="small">{nb(x["who"])}</p></div>'
                f'<div><p>{nb(x["text"])}</p><ul class="does">{rows}</ul>{ask}{read}</div></li>')

    return f'''<section id="services">
  <div class="wrap"><h2>{nb(s["h2"])}</h2><p class="lead">{nb(s["lead"])}</p>
  <ul class="services">{"".join(item(n, x) for n, x in enumerate(s["items"], 1))}</ul>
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
         "worksFor": {"@type": "Organization", "name": "ZAN PROTECT"}, "sameAs": social,
         "knowsAbout": [x["h3"] for x in t["services"]["items"]] + ["OSINT"]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": t["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]["items"]]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")




def alternates(urls):
    """hreflang для страницы, у которой есть переводы. Одна версия в пометках не нуждается."""
    if len(urls) < 2:
        return []
    rows = [(code, SITE["domain"] + urls[l]) for l, code in (("ru", "ru-KZ"), ("kk", "kk-KZ"), ("en", "en")) if l in urls]
    return rows + [("x-default", SITE["domain"] + (urls.get("ru") or next(iter(urls.values()))))]


def page(t, body, *, path, title, description, ld, urls=None, og_type="website", index=True, home=False):
    """Общий каркас: шапка, подвал и метатеги одинаковы у главной, статей и страницы 404."""
    url = SITE["domain"] + path
    alt = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l, u in alternates(urls or {}))
    seo = f'<link rel="canonical" href="{url}">\n{alt}' if index else '<meta name="robots" content="noindex">'
    ld = f'<script type="application/ld+json">{ld}</script>' if ld else ""
    return f'''<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{seo}
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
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
{ld}
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
{header(t, urls, home)}
<main id="main">
{body}
</main>
{footer(t)}
{cookies(t)}
<script src="{asset("assets/js/site.js")}" defer></script>
</body>
</html>
'''


def home_page(t):
    body = "\n\n".join(f(t) for f in (hero, services, osint, process, fresh, about, reviews, contacts) if f(t))
    return page(t, body, path=t["path"], title=t["title"], description=t["description"], ld=schema(t), urls=HOME, home=True)


# ── Статьи ──

def list_url(lang):
    return HOME[lang] + "articles/"


def load_articles():
    """articles/<адрес>.<язык>.md: шапка «ключ: значение» между --- и текст. Свежие первыми."""
    out = {l: [] for l in HOME}
    for f in sorted((SRC / "articles").glob("*.md")):
        slug, lang = f.stem.rsplit(".", 1)
        _, head, text = f.read_text("utf-8").split("---\n", 2)
        a = dict(row.split(": ", 1) for row in head.strip().splitlines())
        a.update(slug=slug, lang=lang, text=text.strip(), url=f"{list_url(lang)}{slug}/", service=int(a.get("service", 0)))
        a.setdefault("updated", a["published"])
        out[lang].append(a)
    for rows in out.values():
        rows.sort(key=lambda a: a["published"], reverse=True)
    return out


def translations(slug):
    return {l: a["url"] for l, rows in ARTICLES.items() for a in rows if a["slug"] == slug}


def day(t, iso):
    d, s = date.fromisoformat(iso), t["articles"]
    text = s["date"].format(d=d.day, m=s["months"][d.month - 1], y=d.year).replace(" ", "\u00a0")
    return f'<time datetime="{iso}">{text}</time>'


def inline(text):
    text = re.sub(r"(?<!\w)((?:[Сс]т|п|№)\.?) (?=\d)", "\\1\u00a0", nb(text))
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)


def markdown(text):
    """Только то, что нужно статьям: ## и ###, абзацы, списки, цитаты, таблицы, **жирный**, [ссылки](https://…)."""
    out, toc = [], []
    for block in re.split(r"\n\s*\n", text):
        rows = block.strip().splitlines()
        first = rows[0]
        if first.startswith("## "):
            toc.append(first[3:])
            out.append(f'<h2 id="p{len(toc)}">{inline(first[3:])}</h2>')
        elif first.startswith("### "):
            out.append(f"<h3>{inline(first[4:])}</h3>")
        elif first.startswith("- "):
            out.append("<ul>" + "".join(f"<li>{inline(r[2:])}</li>" for r in rows) + "</ul>")
        elif re.match(r"\d+\. ", first):
            out.append("<ol>" + "".join(f'<li>{inline(r.split(". ", 1)[1])}</li>' for r in rows) + "</ol>")
        elif first.startswith("> "):
            out.append(f'<blockquote><p>{inline(" ".join(r[2:] for r in rows))}</p></blockquote>')
        elif first.startswith("|"):
            cells = [[inline(c.strip()) for c in r.strip().strip("|").split("|")] for r in rows if not re.fullmatch(r"[|\s:-]+", r)]
            head = "".join(f'<th scope="col">{c}</th>' for c in cells[0])
            body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f'<div class="tbl"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
        else:
            out.append(f'<p>{inline(" ".join(rows))}</p>')
    return "\n".join(out), toc


def cards(t, rows, tag="h3"):
    return '<ul class="posts">' + "".join(
        f'<li><p class="small">{day(t, a["published"])}</p><div><{tag}><a href="{a["url"]}">{inline(a["title"])}</a></{tag}><p>{inline(a["summary"])}</p></div></li>'
        for a in rows) + "</ul>"


def fresh(t):
    s, rows = t["articles"], ARTICLES[t["lang"]]
    if not rows:
        return ""
    more = f'<p><a class="ask" href="{list_url(t["lang"])}">{s["all"]}</a></p>' if len(rows) > 3 else ""
    return f'''<section id="articles">
  <div class="wrap"><h2>{s["h1"]}</h2>{cards(t, rows[:3])}{more}</div>
</section>'''


def ld_json(*graph):
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")


def crumbs(*rows):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": name, "item": SITE["domain"] + url} for n, (name, url) in enumerate(rows, 1)]}


def list_page(t):
    s, rows, path = t["articles"], ARTICLES[t["lang"]], list_url(t["lang"])
    body = f'''<section class="dark head"><div class="wrap"><h1>{s["h1"]}</h1><p class="lead">{nb(s["lead"])}</p></div></section>
<section><div class="wrap">{cards(t, rows, "h2")}</div></section>'''
    return page(t, body, path=path, title=s["title"], description=s["description"],
                ld=ld_json(crumbs((s["home"], t["path"]), (s["h1"], path))),
                urls={l: list_url(l) for l in HOME if ARTICLES[l]})


def article_page(t, a):
    s, d = t["articles"], SITE["domain"]
    text, toc = markdown(a["text"])
    toc = "".join(f'<li><a href="#p{n}">{inline(h)}</a></li>' for n, h in enumerate(toc, 1))
    upd = f', {s["updated"]} {day(t, a["updated"])}' if a["updated"] != a["published"] else ""
    ask = (f'<a class="btn" href="{e(wa(s["wa"].format(a["title"])))}" target="_blank" rel="noopener" data-goal="whatsapp">'
           f'{icon("whatsapp-logo")}<span>{t["discuss"]}</span></a>')
    rest = [x for x in ARTICLES[t["lang"]] if x is not a]
    rest = sorted(rest, key=lambda x: x["service"] != a["service"])[:3]
    more = f'<section><div class="wrap"><h2>{s["more"]}</h2>{cards(t, rest)}</div></section>' if rest else ""
    person = f'<a href="{t["path"]}#about">{" ".join(t["sign"])}</a>'
    body = f'''<article>
<header class="dark head"><div class="wrap">
  <p><a href="{list_url(t["lang"])}">{s["h1"]}</a></p>
  <h1>{inline(a["title"])}</h1>
  <p class="by"><img src="{asset("images/portrait-640.webp")}" width="640" height="804" alt=""><span>{person}, {t["job"].lower()}<br>{day(t, a["published"])}{upd}</span></p>
</div></header>
<div class="wrap post">
  <nav class="toc" aria-label="{s["toc"]}"><p>{s["toc"]}</p><ol>{toc}</ol></nav>
  <div class="text">
{text}
<p class="small">{s["checked"]}: {day(t, a["checked"])}. {nb(s["note"])}</p>
  </div>
</div>
</article>
<section class="dark"><div class="wrap"><h2>{s["ask_h"]}</h2><p class="lead">{nb(s["ask"])}</p>{ask}</div></section>
{more}'''
    ld = ld_json(
        {"@type": "BlogPosting", "headline": a["title"], "description": a["description"], "inLanguage": t["lang"],
         "url": d + a["url"], "mainEntityOfPage": d + a["url"], "image": d + "/" + og(t),
         "datePublished": a["published"], "dateModified": a["updated"],
         "author": {"@type": "Person", "@id": d + "/#person", "name": " ".join(t["sign"]), "jobTitle": t["job"], "url": d + t["path"],
                    "sameAs": [SITE["instagram"], SITE["threads"]]}},
        crumbs((s["home"], t["path"]), (s["h1"], list_url(t["lang"])), (a["title"], a["url"])))
    return page(t, body, path=a["url"], title=f'{a["title"]} | {t["title"].split(":")[0]}', description=a["description"],
                ld=ld, urls=translations(a["slug"]), og_type="article")


def not_found(texts):
    """Одна страница на все языки: Caddy отдаёт её с кодом 404 на любой неверный адрес."""
    ru = texts["ru"]
    also = "".join(f'<li lang="{l}">{nb(t["not_found"]["h1"])}. <a href="{t["path"]}">{t["not_found"]["btn"]}</a></li>'
                   for l, t in texts.items() if l != "ru")
    n = ru["not_found"]
    posts = f'<a class="btn btn-line" href="{list_url("ru")}">{ru["articles"]["nav"]}</a>' if ARTICLES["ru"] else ""
    body = (f'<section class="dark head"><div class="wrap"><h1>{n["h1"]}</h1><p class="lead">{nb(n["text"])}</p>'
            f'<p class="acts"><a class="btn" href="/">{n["btn"]}</a>{posts}</p><ul class="also">{also}</ul></div></section>')
    return page(ru, body, path="/404.html", title=n["h1"], description=n["text"], ld="", index=False)


def sitemap():
    def row(url, mod, urls=None):
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l, u in alternates(urls or {}))
        return f'  <url><loc>{SITE["domain"]}{url}</loc><lastmod>{mod}</lastmod>{links}</url>\n'

    lists = {l: list_url(l) for l in HOME if ARTICLES[l]}
    newest = {l: max(a["updated"] for a in ARTICLES[l]) for l in lists}
    rows = [row(p, max(SITE["lastmod"], newest.get(l, "")), HOME) for l, p in HOME.items()]
    rows += [row(p, newest[l], lists) for l, p in lists.items()]
    rows += [row(a["url"], a["updated"], translations(a["slug"])) for l in HOME for a in ARTICLES[l]]
    rows += [row(p, SITE["lastmod"]) for p in ("/privacy.html", "/terms.html")]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{"".join(rows)}</urlset>\n')


def write(path, text):
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, "utf-8", newline="\n")
    print(f"{path}: {len(text.encode()) // 1024} КБ")


HOME = {"ru": "/", "kk": "/kz/", "en": "/en/"}
ARTICLES = load_articles()

if __name__ == "__main__":
    texts = {l: json.loads((SRC / f"{l}.json").read_text("utf-8")) for l in HOME}
    for lang, t in texts.items():
        write(HOME[lang][1:] + "index.html", home_page(t))
        # папка статей собирается заново, чтобы снятая статья не осталась на сайте
        shutil.rmtree(ROOT / list_url(lang)[1:], ignore_errors=True)
        if ARTICLES[lang]:
            write(list_url(lang)[1:] + "index.html", list_page(t))
        for a in ARTICLES[lang]:
            write(a["url"][1:] + "index.html", article_page(t, a))
    write("404.html", not_found(texts))
    write("sitemap.xml", sitemap())
