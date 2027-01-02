"""PDF исследования на казахском: текст берётся из src/research/p2p-953.text.kk.html, стиль повторяет русский PDF.

Запуск: python3 src/pdf-kk/build.py (нужны node с playwright, pdftotext, шрифты Inter и Lora из assets/fonts).
"""
import html, re, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parent.parent
sys.path.insert(0, str(ROOT / "src"))
import research as R
from figures import fig
OUT = ROOT / "kz/zertteuler/p2p-953/Kuralbek_P2P_953_2026_KZ_v1.0.pdf"
TMP = Path("/tmp/pdfkk"); TMP.mkdir(exist_ok=True)
fonts = ""
for css in (ROOT / "assets").rglob("*.css"):
    fonts += "".join(re.findall(r"@font-face\s*\{.*?\}", css.read_text("utf-8"), re.S))
for w, f in ((400, "Regular"), (700, "Bold")):  # знака ₸ и неразрывного дефиса в веб-шрифте нет
    fonts += f'@font-face{{font-family:"Inter";font-weight:{w};src:url(x/Inter-{f}.otf);unicode-range:U+20B8,U+2011}}'
fonts = re.sub(r"url\(['\"]?[^)]*?([\w-]+\.woff2)[^)]*\)", lambda m: f"url(file://{ROOT}/assets/fonts/{m[1]})", fonts)
t = (R.SRC / "p2p-953.text.kk.html").read_text("utf-8")
t = re.sub(r"\{\{fig:([\w-]+)\|(.*?)\}\}", lambda m: fig(m[1], "kk", html.unescape(m[2])), t)
heads = re.findall(r'<h2 id="(s\d+)">(?:<span class="num">(\d+)</span> )?(.*?)</h2>', t)
t = re.sub(r'<figure><p><b>(.*?)</b></p>', r'<figure><h3>\1</h3>', t)
t = re.sub(r'<h3>(\d\.\d) (.*?)</h3>', r'<h2><em>\1</em>\2</h2>', re.sub(r'<h3>(?!\d\.\d)((?:(?!</h3>).)*)</h3>(?!<svg|<div|\s*<svg)', r'<H>\1</H>', t))
t = t.replace("<H>", "<h2>").replace("</H>", "</h2>")
t = re.sub(r'<h2 id="(s\d+)">(?:<span class="num">(\d+)</span> )?(.*?)</h2>', lambda m: f'<h1 id="{m[1]}"{" class=first" if m[1]=="s1" else ""}>' + (f"<em>{m[2]}</em>" if m[2] else "") + m[3] + "</h1>", t)
t = re.sub(r'<p><b>([^<]*)</b></p>', r'<p class="k2"><b>\1</b></p>', t)
t = re.sub(r'<footer>(.*?)</footer>', lambda m: "<cite>" + re.sub(r'<br>\s*<b>(.*?)</b>', r'<strong>\1</strong>', m[1]) + "</cite>", t, flags=re.S)
t = re.sub(r'<dl class="nums">(.*?)</dl>', lambda m: '<div class="stats">' + re.sub(r'<dt>(.*?)</dt><dd>(.*?)</dd>', r'<b>\1</b><p>\2</p>', m[1]) + "</div>", t, flags=re.S)
t = t.replace('class="tbl four"', 'class="n4"').replace('class="tbl"', 'class="n2"').replace('class="no"', 'class="nw"')
cap, *q = R.PAIR["kk"]
pr = f'<div class="pr"><p>{cap}</p>' + "".join(f"<div><p>{x}</p><small><strong>{r}</strong>{k}</small></div>" for k, r, x in q) + "</div>"
note = re.sub(r" <a .*", "", R.L["kk"]["tr"])
fonts = fonts.replace("url(x/", "url(file:///usr/share/fonts/opentype/inter/")
def doc(pages):
    toc = "".join(f'<a href="#{i}"><em>{n}</em><span>{h}</span><b>{pages.get(i,"")}</b></a>' for i, n, h in heads)
    return f'''<!doctype html><html lang="kk"><meta charset="utf-8"><title>Криптовалюта және негізсіз баю</title><meta name="author" content="Шехерезада Құралбек"><style>{fonts}{(H/"style.css").read_text("utf-8")}</style>
<section class="cover"><p class="k">Сот практикасына арналған авторлық зерттеу</p><p class="ct">Криптовалюта<br>және негізсіз баю</p><p class="q">P2P мәмілесінде ақшаны бір адам аударып, цифрлық активті басқа адам алса, шығынды кім көтереді?</p>{pr}
<div class="cf"><p>Қазақстан соттарының практикасында ҚР Азаматтық кодексінің 953-бабы қалай қолданылады? 205 сот актісіне талдау</p><div><p class="sg"><b>Шехерезада</b> <em>Құралбек</em></p><p>2026 жылғы желтоқсан</p></div></div></section>
<section class="toc"><h2 class="tt">Мазмұны</h2>{toc}<p class="fine">{note}</p></section>
<main>{t}<div class="end"><p class="sg"><b>Шехерезада</b> <em>Құралбек</em></p><a href="https://digital-lawyer.kz/kz/zertteuler/p2p-953/">digital-lawyer.kz</a></div></main></html>'''
JS = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file:///tmp/pdfkk/doc.html');await p.evaluate(()=>document.fonts.ready);await p.pdf({path:process.argv[2],preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});await b.close()})()"
(TMP / "pdf.js").write_text(JS)
def render(pages):
    (TMP / "doc.html").write_text(doc(pages), "utf-8"); subprocess.run(["node", str(TMP / "pdf.js"), str(OUT)], check=True)
norm = lambda s: re.sub(r"\s+", "", html.unescape(s))
render({})
txt = subprocess.run(["pdftotext", "-layout", str(OUT), "-"], capture_output=True, text=True).stdout.split("\f")
pages = {}; cur = 2
for i, n, h in heads:
    cur = next(k for k in range(cur, len(txt)) if norm(h) in norm(txt[k])); pages[i] = cur + 1
render(pages); print(pages, len(txt) - 1)
