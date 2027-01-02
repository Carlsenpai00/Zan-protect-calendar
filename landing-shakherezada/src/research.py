"""Раздел «Исследования»: шапка и подвал берутся из собранных index.html и en/index.html.

Запускать после build.py: python src/research.py. Тексты лежат в src/research/.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "research"
sys.path.insert(0, str(ROOT / "src"))
from figures import fig  # noqa: E402
B = "https://digital-lawyer.kz"
SITE = json.loads((ROOT/"src"/"site.json").read_text("utf-8"))
RU='/issledovaniya/p2p-953/'; EN='/en/research/p2p-953/'; KK='/kz/zertteuler/p2p-953/'; IDX='/issledovaniya/'
PDF=RU+'Kuralbek_P2P_953_2026_v1.0.pdf'
PDFS={'ru':PDF,'kk':KK+'Kuralbek_P2P_953_2026_KZ_v1.0.pdf','en':PDF}
PDFV={'ru':'','kk':'?v=2','en':''}  # увеличить после пересборки PDF: Cloudflare держит старый файл до 4 часов
def nb(t): return re.sub(r'(?<=\d) (?=%|млн|\d{3}\b|из\b|акт|реш)','\u00a0',t)
def inl(t):
    t=html.escape(t,quote=False); t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t); t=re.sub(r'\*(.+?)\*',r'<i>\1</i>',t)
    t=re.sub(r'\[([^\]]+)\]\((#[\w-]+)\)',r'<a href="\2">\1</a>',t)
    t=re.sub(r'(https://[^\s<]+[^\s<.])',r'<a href="\1">\1</a>',t); return nb(t)
def md(s):
    o=[];toc=[];faq=[];n=0;L=s.strip().split('\n');i=0;h2=''
    while i<len(L):
        l=L[i]
        if l.startswith('## '):
            n+=1;h2=l[3:];toc.append((n,h2));o.append(f'<h2 id="p{n}">{inl(h2)}</h2>')
        elif l.startswith('### '):
            q=h2.startswith(('Вопросы','Questions','Сұрақтар'))
            if q: faq.append((l[4:],L[i+1]))
            o.append(f'<h3 id="q{len(faq)}">{inl(l[4:])}</h3>' if q else f'<h3>{inl(l[4:])}</h3>')
        elif l.startswith('| '):
            rows=[]
            while i<len(L) and L[i].startswith('| '): rows.append([c.strip() for c in L[i].strip('| ').split('|')]);i+=1
            i-=1
            o.append('<div class="tbl"><table><thead><tr>'+''.join(f'<th scope="col">{inl(c)}</th>' for c in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{inl(c)}</td>' for c in r)+'</tr>' for r in rows[1:])+'</tbody></table></div>')
        elif re.match(r'- |\d+\. ',l):
            tag='ul' if l[0]=='-' else 'ol';it=[]
            while i<len(L) and re.match(r'- |\d+\. ',L[i]): it.append(re.sub(r'^(- |\d+\. )','',L[i]));i+=1
            i-=1;o.append(f'<{tag}>'+''.join(f'<li>{inl(x)}</li>' for x in it)+f'</{tag}>')
        elif l.strip(): o.append(f'<p>{inl(l)}</p>')
        i+=1
    return '\n'.join(o),toc,faq
def head(t,path,title,desc,ogt,ogd,img,ld,extra='',typ='article',loc='ru_KZ'):
    t=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',t,count=1,flags=re.S)
    t=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m[1]+desc,t,count=1)
    t=re.sub(r'<link rel="canonical"[^>]*>(\s*<link rel="alternate"[^>]*>)*',lambda m:f'<link rel="canonical" href="{B}{path}">\n'+extra,t,count=1)
    for k,v in(('og:type',typ),('og:url',B+path),('og:title',ogt),('og:description',ogd),('og:image',B+img)):
        t=re.sub(r'(<meta property="%s" content=")[^"]*'%k,lambda m:m[1]+v,t,count=1)
    t=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m:'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',t,count=1,flags=re.S)
    return t
OGV={'ru':'og.png?v=2','kk':'og.png?v=3','en':'og.png?v=2'}
HOME={'ru':'/','kk':'/kz/','en':'/en/'}
def page(lang): return re.sub(r'href="#(?!main)',f'href="{HOME[lang]}#',(ROOT/HOME[lang].strip('/')/'index.html').read_text('utf-8'))
def nav(t,urls,lang):
    a=''.join(f'<a href="{urls[l]}" hreflang="{l}" lang="{l}"{" aria-current=true" if l==lang else ""}>{n}</a>' for l,n in(('ru','RU'),('kk','KZ'),('en','EN')))
    return re.sub(r'(<div class="langs"[^>]*>).*?</div>',lambda m:m[1]+a+'</div>',t,flags=re.S)
def save(path,t):
    (ROOT/path.strip('/')).mkdir(parents=True,exist_ok=True)
    (ROOT/path.strip('/')/'index.html').write_text(t,'utf-8',newline='\n')
def main(t,m): return re.sub(r'<main id="main">.*</main>',lambda _:'<main id="main">\n'+m+'\n</main>',t,count=1,flags=re.S)
PERSON={'ru':("Шехерезада Құралбек","Судебный юрист"),'kk':("Шехерезада Құралбек","Сот заңгері"),'en':("Shekherezada Kuralbek","Litigation lawyer")}
def person(l):
    n,j=PERSON[l]
    return {"@type":"Person","@id":B+"/#person","name":n,"alternateName":["Shekherezada Kuralbek","Шехерезада Құралбек","Шехерезада Куралбек"],"jobTitle":j,"url":B+"/","image":B+"/images/portrait-960.webp","worksFor":{"@type":"Organization","name":"ZAN PROTECT"},"knowsAbout":L[l]['about_ld'],"sameAs":[SITE["instagram"],SITE["threads"],SITE["linkedin"]]}
css='<style>.head .lead+.by{margin-top:28px}.text>h2:first-child{margin-top:0}.head .btn.res-btn{margin-top:32px}.dark .res-note{color:var(--mute-d)}</style>\n'
cssf='''<style>
.head .acts{margin-top:32px}
.duo{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:40px clamp(32px,5vw,80px);align-items:center}
.pair{margin:0}.pair figcaption{color:var(--mute-d);font-size:15px;line-height:1.5}
.pair blockquote{margin:16px 0 0;padding:20px 24px;border-radius:4px;background:var(--paper);color:var(--night)}
.pair p{margin:0;font:italic 400 18px/1.45 var(--serif)}.pair p b{color:var(--blue-p)}
.pair footer{margin-top:12px;font-size:15px;line-height:1.5;color:var(--mute)}.pair strong{font-size:19px;color:var(--night)}
.ann{padding:0}.ann .post{padding-bottom:clamp(40px,5vw,72px)}.ann h2{margin:0;line-height:1.2;font-size:clamp(25px,2.6vw,32px)}
.no{white-space:nowrap}.side{align-self:stretch}.toc summary{font-weight:700;cursor:pointer}.toc nav p{margin-top:20px}
.full h2 .num{margin-right:.35em;color:var(--blue-p);font:italic 400 1em/1 var(--serif)}
.full blockquote footer{margin-top:14px;font:400 15px/1.5 var(--sans);color:var(--mute)}
.full figure{margin:36px 0}.full figure img,.full figure svg{display:block;width:100%;max-width:600px;height:auto;margin-top:14px}
.full figcaption{margin-top:12px;font-size:15px;line-height:1.5;color:var(--mute)}
.nums{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px 28px;margin:32px 0!important;padding:24px 0;border:solid var(--rule);border-width:1px 0}
.nums dt{font-size:26px;font-weight:700;line-height:1.2}.nums dd{margin:8px 0 0;font-size:15px;line-height:1.5;color:var(--mute)}
.full tr:has(>:nth-child(3))>*{width:auto}.full .four tr>:last-child{width:45%}.four td:nth-child(-n+2){white-space:nowrap}
.tr{padding-bottom:20px;border-bottom:1px solid var(--rule);font-size:15px;line-height:1.55;color:var(--mute)}.tr+h2{margin-top:36px!important}.pdf-line{margin-top:40px!important}.full .pdf-line a{color:var(--on-blue)}.full hr{margin:64px 0 0;border:0;border-top:1px solid var(--night)}
@media(max-width:1000px){.duo{grid-template-columns:minmax(0,1fr)}}
@media(max-width:860px){.ann .post{gap:18px}.side{position:static}.nums{grid-template-columns:minmax(0,1fr)}.toc summary{padding:6px 0}.four table{min-width:600px}.full .four td{hyphens:none}}
</style>
'''
def crumbs(l): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":B+u} for i,(n,u) in enumerate(l)]}
URLS={'ru':RU,'kk':KK,'en':EN}
# тексты интерфейса и поиска для трёх языков; t и d: заголовок и описание в поиске, kw: запросы, по которым страницу должны находить
L={
'ru':dict(url=RU,h1='Криптовалюта и неосновательное обогащение',sub='Похожие споры о P2P-сделках суды решают по-разному. Разбор 205 судебных актов 2026 года о статье 953 ГК РК.',
 t='Неосновательное обогащение и криптовалюта: судебная практика РК',d='Как суды Казахстана решают споры о P2P-сделках с USDT по ст. 953 ГК РК: что доказывает ордер, ничтожна ли сделка, кто возвращает деньги. Анализ 205 актов.',
 kw=['неосновательное обогащение криптовалюта','статья 953 ГК РК','ст 953 ГК РК судебная практика','P2P сделка суд','иск к продавцу USDT','перевод на карту неосновательное обогащение','ничтожная сделка криптовалюта','судебная практика криптовалюта Казахстан','закон о цифровых активах статья 11','статья 12-1 цифровые активы'],
 ogt='Криптовалюта и неосновательное обогащение',ogd='Похожие споры о P2P-сделках суды решают по-разному. Разбор 205 судебных актов Казахстана 2026 года.',
 up=f'<p><a href="{IDX}">Исследования</a></p>\n  ',name='Шехерезада Құралбек',job='судебный юрист',date='31 декабря 2026 года',ver='версия 1.0',read='Читать исследование',pdf='Открыть PDF',note='PDF, 30 страниц. Бесплатно, без регистрации.',
 ab='Аннотация',toc='Содержание',about='Об исследовании',tr='',pdf2='Открыть исследование в PDF',legal='Материал носит информационный характер и не заменяет консультацию по конкретному делу.',
 crumbs=[("Главная","/"),("Исследования",IDX),('Криптовалюта и неосновательное обогащение',RU)],about_ld=["статья 953 ГК РК","P2P-сделки","USDT","цифровые активы","неосновательное обогащение","судебная практика Казахстана"]),
'kk':dict(url=KK,h1='Криптовалюта және негізсіз баю',sub='Соттар P2P мәмілелері туралы ұқсас дауларды әрқалай шешеді. ҚР Азаматтық кодексінің 953-бабына қатысты 2026 жылғы 205 сот актісіне талдау.',
 t='Криптовалюта және негізсіз баю: АК 953-бабы, сот практикасы',d='Қазақстан соттары USDT-мен P2P мәмілелер туралы дауларды қалай шешеді: ордер нені дәлелдейді, мәміле қашан маңызсыз, ақшаны кім қайтарады. 205 сот актісі.',
 kw=['негізсіз баю криптовалюта','негізсіз байлықты қайтару','АК 953-бабы','P2P мәміле сот','USDT сот практикасы','картаға ақша аудару негізсіз баю','маңызсыз мәміле криптовалюта','цифрлық активтер туралы заң','криптовалюта Қазақстан сот'],
 ogt='Криптовалюта және негізсіз баю',ogd='Соттар P2P мәмілелері туралы ұқсас дауларды әрқалай шешеді. Қазақстанның 2026 жылғы 205 сот актісіне талдау.',
 up='',name='Шехерезада Құралбек',job='сот заңгері',date='2026 жылғы 31 желтоқсан',ver='1.0 нұсқасы',read='Зерттеуді оқу',pdf='PDF ашу',note=f'PDF қазақ тілінде, 34 бет. Тегін, тіркелусіз. <a href="{PDF}" hreflang="ru" data-goal="pdf953">Орыс тіліндегі PDF</a>.',
 ab='Аңдатпа',toc='Мазмұны',about='Зерттеу туралы',tr=f'Сот актілері мен сот практикасына жасалған талдаулардан алынған үзінділер зерттеудегі орысша мәтіннен аударылды. Олар соттардың ресми қазақша мәтіні ретінде берілмейді. Іздеу кезінде қолданылған сөздер мен сөз бөліктері бастапқы қалпында сақталды. <a href="{RU}" hreflang="ru">Орыс тіліндегі нұсқа</a>.',pdf2='Зерттеуді PDF-те ашу',legal='Материал ақпараттық сипатта және нақты іс бойынша консультацияны алмастырмайды.',
 crumbs=[("Басты бет","/kz/"),('Криптовалюта және негізсіз баю',KK)],about_ld=["ҚР АК 953-бабы","P2P мәмілелер","USDT","цифрлық активтер","негізсіз баю","Қазақстанның сот практикасы"]),
'en':dict(url=EN,h1='Cryptocurrency and Unjust Enrichment',sub='Courts decide similar P2P crypto disputes differently. An analysis of 205 judicial acts of 2026 on Article 953 of the Civil Code of Kazakhstan.',
 t='Crypto P2P Disputes in Kazakhstan: Unjust Enrichment, Art. 953',d='How courts in Kazakhstan decide P2P crypto disputes: what a USDT order proves, when a trade is void and who returns the money. A study of 205 judicial acts.',
 kw=['Kazakhstan crypto court cases','P2P crypto dispute Kazakhstan','unjust enrichment cryptocurrency','Article 953 Civil Code Kazakhstan','USDT seller sued','Kazakhstan digital assets law','void crypto transaction','crypto litigation lawyer Kazakhstan'],
 ogt='Cryptocurrency and Unjust Enrichment',ogd='Courts decide similar P2P crypto disputes differently. An analysis of 205 judicial acts of 2026 from Kazakhstan.',
 up='',name='Shekherezada Kuralbek',job='litigation lawyer',date='31 December 2026',ver='version 1.0',read='Read the study',pdf='Open the PDF',note='PDF, 30 pages, in Russian. Free, no registration.',
 ab='Abstract',toc='Contents',about='About the study',tr=f'This is an English translation of the study. Quotations from judicial acts and the Supreme Court’s analysis are translated from Russian and are not official translations. If the texts differ, the <a href="{RU}" hreflang="ru">Russian version</a> prevails.',pdf2='Open the study in PDF',legal='For information only. This is not legal advice.',
 crumbs=[("Home","/en/"),('Cryptocurrency and Unjust Enrichment',EN)],about_ld=["Article 953 of the Civil Code of Kazakhstan","P2P trades","USDT","digital assets","unjust enrichment","court practice in Kazakhstan"]),
}
alt=''.join(f'<link rel="alternate" hreflang="{l}" href="{B}{u}">\n' for l,u in(*URLS.items(),('x-default',RU)))
cit=f'''<meta name="citation_title" content="Криптовалюта и неосновательное обогащение. Кто несёт потери в P2P-сделке, когда деньги перевёл один человек, а цифровой актив получил другой?">
<meta name="citation_author" content="Құралбек, Шехерезада">
<meta name="citation_publication_date" content="2026/12/31">
<meta name="citation_language" content="ru">
<meta name="citation_pdf_url" content="{B}{PDF}">
'''
MOD=SITE['lastmod_pages'][RU]
META=f'''<meta name="robots" content="max-snippet:-1,max-image-preview:large">
<meta property="article:published_time" content="2026-12-31">
<meta property="article:modified_time" content="{MOD}">
<meta property="article:author" content="{B}/">
'''
# две выдержки в шапке, раздел 6.4: почти одинаковая фраза, противоположный итог
PAIR={
'ru':('Почти одинаковая фраза, противоположный итог',('Панфиловский районный суд','Деньги взысканы','«Если приговором суда будет установлена вина иных лиц и непричастность <b>ответчика</b>…»'),('Сарыагашский районный суд','В иске отказано','«Если приговором суда будет установлена вина иных лиц и непричастность <b>истца</b>…»')),
'kk':('Тұжырымдары ұқсас, шешімдері қарама-қарсы',('Панфилов аудандық соты','Ақша өндіріп алынды','«Егер сот үкімімен өзге адамдардың кінәсі және <b>жауапкердің</b> құқыққа қайшы әрекеттерге қатысы жоқ екені анықталса…»'),('Сарыағаш аудандық соты','Талап қанағаттандырылмады','«Егер сот үкімімен өзге адамдардың кінәсі және <b>талап қоюшының</b> құқыққа қайшы әрекеттерге қатысы жоқ екені анықталса…»')),
'en':('Almost the same sentence, opposite results',('Panfilov District Court','Repayment ordered','“If a criminal judgment establishes the guilt of other persons and the <b>respondent’s</b> non-involvement…”'),('Saryagash District Court','Claim dismissed','“If a criminal judgment establishes the guilt of other persons and the <b>claimant’s</b> non-involvement…”')),
}
def pair(l):
    c,*q=PAIR[l]
    return f'<figure class="pair"><figcaption>{c}</figcaption>'+''.join(f'<blockquote><p>{t}</p><footer><strong>{r}</strong><br>{k}</footer></blockquote>' for k,r,t in q)+'</figure>'
def plain(t): return re.sub(r'\*','',t)
def study(lang):
    """Порядок: аннотация, полный текст исследования, ниже справочные разделы."""
    c=L[lang]; tpl=page(lang); url=c['url']
    ann,rest=re.split(r'\n(?=## )',(SRC/f'p2p-953.{lang}.md').read_text('utf-8').strip(),maxsplit=1)
    ann=ann.split('\n',1)[1]; annb=md(ann)[0]; body,toc,faq=md(rest)
    full=(SRC/('p2p-953.text.html' if lang=='ru' else f'p2p-953.text.{lang}.html')).read_text('utf-8')
    full=re.sub(r'\{\{fig:([\w-]+)\|(.*?)\}\}',lambda m:fig(m[1],lang,html.unescape(m[2])),full)
    ftoc=re.findall(r'<h2 id="(s\d+)">(?:<span class="num">(\d+)</span> )?(.*?)</h2>',full)
    full=re.sub(r'<h3>(?=6\.(\d) )',r'<h3 id="s6-\1">',full)
    src=[{"@type":"CreativeWork","name":html.unescape(n),"url":html.unescape(u)} for u,n in re.findall(r'<a href="(https://[^"]+)"[^>]*>(.*?)</a>',full[full.index('id="s14"'):])]
    rep={"@type":["Article","Report"],"@id":B+url+"#report","headline":c['h1'],"name":c['h1'],"description":c['d'],"abstract":plain(ann.split('\n')[0]),"keywords":', '.join(c['kw']),"inLanguage":lang,"url":B+url,"mainEntityOfPage":B+url,"image":B+url+OGV[lang],"datePublished":"2026-12-31","dateModified":MOD,"version":"1.0","isAccessibleForFree":True,"author":{"@id":B+"/#person"},"publisher":{"@id":B+"/#person"},"about":c['about_ld'],"spatialCoverage":"Kazakhstan","temporalCoverage":"2026-01/2026-09","citation":src}
    if lang=='ru': rep.update(encoding={"@type":"MediaObject","contentUrl":B+PDF,"encodingFormat":"application/pdf"},workTranslation=[{"@id":B+u+"#report"} for l,u in URLS.items() if l!='ru'])
    else: rep.update(translationOfWork={"@id":B+RU+"#report"})
    if lang=='kk': rep.update(encoding={"@type":"MediaObject","contentUrl":B+PDFS['kk'],"encodingFormat":"application/pdf","inLanguage":"kk"})
    qa={"@type":"FAQPage","@id":B+url+"#faq","inLanguage":lang,"mainEntity":[{"@type":"Question","name":q,"url":f"{B}{url}#q{i}","acceptedAnswer":{"@type":"Answer","text":plain(a)}} for i,(q,a) in enumerate(faq,1)]}
    ld={"@context":"https://schema.org","@graph":[person(lang),rep,qa,crumbs(c['crumbs'])]}
    img=re.search(r'/images/portrait-640\.webp\?v=\w+',tpl)[0]
    toch=f'<details class="toc" open><summary>{c["toc"]}</summary><nav aria-label="{c["toc"]}"><ol>'+''.join(f'<li><a href="#{i}">{(n+". ") if n else ""}{h}</a></li>' for i,n,h in ftoc)+f'</ol><p>{c["about"]}</p><ol>'+''.join(f'<li><a href="#p{n}">{html.escape(h)}</a></li>' for n,h in toc)+'</ol></nav></details><script>if(innerWidth<861)document.querySelector(".toc").open=false</script>'
    hl=' hreflang="ru"' if lang=='en' else ''
    m=f'''<article>
<header class="dark head"><div class="wrap duo"><div>
  {c['up']}<h1>{c['h1']}</h1>
  <p class="lead">{c['sub']}</p>
  <p class="by"><img src="{img}" width="640" height="804" alt=""><span><a href="{HOME[lang]}#about">{c['name']}</a>, {c['job']}<br><time datetime="2026-12-31">{c['date']}</time>, {c['ver']}</span></p>
  <div class="acts"><a class="btn" href="#text">{c['read']}</a><a class="btn btn-line" href="{PDFS[lang]}{PDFV[lang]}"{hl} data-goal="pdf953">{c['pdf']}</a></div>
  <p class="small res-note">{c['note']}</p>
  </div>
  {pair(lang)}
</div></header>
<section class="grey ann"><div class="wrap post"><h2 id="abstract">{c['ab']}</h2><div class="text">
{annb}
</div></div></section>
<div class="wrap post" id="text">
  <div class="side">{toch}</div>
  <div class="text full">
{f'<p class="tr">{c["tr"]}</p>' if c['tr'] else ''}
{full}
<p class="pdf-line"><a class="btn" href="{PDFS[lang]}{PDFV[lang]}"{hl} data-goal="pdf953">{c['pdf2']}</a></p>
{f'<p>{c["note"]}</p>' if lang=="kk" else ""}
<hr>
{body}
<p class="small">{c['legal']}</p>
  </div>
</div>
</article>'''
    kw=f'<meta name="keywords" content="{", ".join(c["kw"])}">\n'
    save(url,main(nav(head(tpl,url,c['t'],c['d'],c['ogt'],c['ogd'],url+OGV[lang],ld,alt+kw+META+(cit if lang=='ru' else '')+css+cssf),URLS,lang),m))
for lang in L: study(lang)
# section index
ildx={"@context":"https://schema.org","@graph":[person("ru"),{"@type":"CollectionPage","name":"Исследования и публикации","url":B+IDX,"inLanguage":"ru","hasPart":{"@id":B+RU+"#report"}},crumbs([("Главная","/"),("Исследования",IDX)])]}
im=f'''<section class="dark head"><div class="wrap"><h1>Исследования и публикации</h1><p class="lead">Судебная практика Казахстана по цифровым активам и доказательствам. Тексты открыты, регистрация не нужна.</p></div></section>
<section><div class="wrap"><ul class="posts"><li><p class="small">№ 01<br><time datetime="2026-12-31">31 декабря 2026 года</time></p><div><h2><a href="{RU}">Криптовалюта и неосновательное обогащение</a></h2><p>Похожие споры о P2P-сделках суды решают по-разному. Разбор 205 судебных актов 2026 года, 30 страниц.</p></div></li></ul></div></section>'''
t=main(nav(head(page('ru'),IDX,'Исследования и публикации | Шехерезада Құралбек','Исследования судебной практики Казахстана: P2P-сделки, цифровые активы, доказательства. Автор: судебный юрист Шехерезада Құралбек. Открытый доступ.','Исследования и публикации','Судебная практика Казахстана по цифровым активам и доказательствам.','/images/og.jpg',ildx,typ='website'),{'ru':IDX,'kk':KK,'en':EN},'ru'),im); save(IDX,t)
