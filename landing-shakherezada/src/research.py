"""Раздел «Исследования»: шапка и подвал берутся из собранных index.html и en/index.html.

Запускать после build.py: python src/research.py. Тексты лежат в src/research/.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "research"
B = "https://digital-lawyer.kz"
RU='/issledovaniya/p2p-953/'; EN='/en/research/p2p-953/'; IDX='/issledovaniya/'
PDF=RU+'Kuralbek_P2P_953_2026_v1.0.pdf'
def nb(t): return re.sub(r'(?<=\d) (?=%|млн|\d{3}\b|из\b|акт|реш)','\u00a0',t)
def inl(t):
    t=html.escape(t,quote=False); t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t); t=re.sub(r'\*(.+?)\*',r'<i>\1</i>',t)
    t=re.sub(r'(https://[^\s<]+[^\s<.])',r'<a href="\1">\1</a>',t); return nb(t)
def md(s):
    o=[];toc=[];faq=[];n=0;L=s.strip().split('\n');i=0;h2=''
    while i<len(L):
        l=L[i]
        if l.startswith('## '):
            n+=1;h2=l[3:];toc.append((n,h2));o.append(f'<h2 id="p{n}">{inl(h2)}</h2>')
        elif l.startswith('### '):
            o.append(f'<h3>{inl(l[4:])}</h3>')
            if h2.startswith('Вопросы'): faq.append((l[4:],L[i+1]))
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
tpl=idxt=re.sub(r'href="#(?!main)','href="/#',(ROOT/'index.html').read_text('utf-8'))
ent=re.sub(r'href="#(?!main)','href="/en/#',(ROOT/'en'/'index.html').read_text('utf-8'))
def head(t,path,title,desc,ogt,ogd,img,ld,extra='',typ='article',loc='ru_KZ'):
    t=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',t,count=1,flags=re.S)
    t=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m[1]+desc,t,count=1)
    t=re.sub(r'<link rel="canonical"[^>]*>(\s*<link rel="alternate"[^>]*>)*',lambda m:f'<link rel="canonical" href="{B}{path}">\n'+extra,t,count=1)
    for k,v in(('og:type',typ),('og:url',B+path),('og:title',ogt),('og:description',ogd),('og:image',B+img)):
        t=re.sub(r'(<meta property="%s" content=")[^"]*'%k,lambda m:m[1]+v,t,count=1)
    t=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m:'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',t,count=1,flags=re.S)
    return t
def nav(t,path,en=False):
    if en:
        return t
    t=re.sub(r'<div class="langs".*?</div>',f'<div class="langs" role="group" aria-label="Язык сайта"><a href="{path}" hreflang="ru" lang="ru" aria-current=true>RU</a><a href="/kz/" hreflang="kk" lang="kk">KZ</a><a href="{EN if path==RU else "/en/"}" hreflang="en" lang="en">EN</a></div>',t,flags=re.S)
    return t
def save(path,t):
    (ROOT/path.strip('/')/'index.html').write_text(t,'utf-8',newline='\n')
def main(t,m): return re.sub(r'<main id="main">.*</main>',lambda _:'<main id="main">\n'+m+'\n</main>',t,count=1,flags=re.S)
person={"@type":"Person","@id":B+"/#person","name":"Шехерезада Құралбек","alternateName":["Shekherezada Kuralbek","Шехерезада Куралбек"],"jobTitle":"Судебный юрист","url":B+"/","sameAs":["https://www.instagram.com/shekherezada.kuralbek","https://www.threads.com/@shekherezada.kuralbek"]}
T='Криптовалюта и неосновательное обогащение. Анализ 205 судебных актов'
DESC='Кто несёт потери в P2P-сделке? Исследование практики судов Казахстана по статье 953 ГК РК: 205 актов 2026 года, цифры, расхождения, запросы. PDF бесплатно.'
OGT='Криптовалюта и неосновательное обогащение'
OGD='Деньги перевёл один человек, USDT получил другой. Кто несёт потери? 205 судебных актов Казахстана.'
body,toc,faq=md((SRC/'p2p-953.ru.md').read_text('utf-8'))
abstract=re.search(r'## Аннотация\n(.+)',(SRC/'p2p-953.ru.md').read_text('utf-8'))[1]
ABEN=re.search(r'## Abstract\n(.+)',(SRC/'p2p-953.en.md').read_text('utf-8'))[1]
def crumbs(l): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":B+u} for i,(n,u) in enumerate(l)]}
rep={"@type":"Report","@id":B+RU+"#report","headline":T,"name":T,"alternateName":"Cryptocurrency and Unjust Enrichment: Who Bears the Loss in a P2P Trade?","abstract":abstract,"inLanguage":"ru","url":B+RU,"mainEntityOfPage":B+RU,"image":B+RU+"og.png","dateCreated":"2026-12","datePublished":"2026-12-31","dateModified":"2026-12-31","version":"1.0","isAccessibleForFree":True,"author":{"@id":B+"/#person"},"publisher":{"@id":B+"/#person"},"about":["статья 953 ГК РК","P2P-сделки","цифровые активы","неосновательное обогащение"],"spatialCoverage":"Казахстан","temporalCoverage":"2026-01/2026-09","encoding":{"@type":"MediaObject","contentUrl":B+PDF,"encodingFormat":"application/pdf"}}
ld={"@context":"https://schema.org","@graph":[person,rep,crumbs([("Главная","/"),("Исследования",IDX),(OGT,RU)])]}
alt=f'<link rel="alternate" hreflang="ru" href="{B}{RU}">\n<link rel="alternate" hreflang="en" href="{B}{EN}">\n<link rel="alternate" hreflang="x-default" href="{B}{RU}">\n'
cit=f'''<meta name="citation_title" content="Криптовалюта и неосновательное обогащение. Кто несёт потери в P2P-сделке, когда деньги перевёл один человек, а цифровой актив получил другой?">
<meta name="citation_author" content="Құралбек, Шехерезада">
<meta name="citation_publication_date" content="2026/12/31">
<meta name="citation_language" content="ru">
<meta name="citation_pdf_url" content="{B}{PDF}">
'''
by='<img src="%s" width="640" height="804" alt="">'%re.search(r'/images/portrait-640\.webp\?v=\w+',tpl)[0]
toch='<nav class="toc" aria-label="Содержание"><p>Содержание</p><ol>'+''.join(f'<li><a href="#p{n}">{html.escape(h)}</a></li>' for n,h in toc)+'</ol></nav>'
size='PDF, 30 страниц'
m=f'''<article>
<header class="dark head"><div class="wrap">
  <p><a href="{IDX}">Исследования</a></p>
  <h1>Криптовалюта и неосновательное обогащение</h1>
  <p class="lead">Кто несёт потери в P2P-сделке, когда деньги перевёл один человек, а цифровой актив получил другой? Статья 953 ГК РК. Анализ 205 судебных актов.</p>
  <p class="by">{by}<span><a href="/#about">Шехерезада Құралбек</a>, судебный юрист<br><time datetime="2026-12-31">31 декабря 2026 года</time>, версия 1.0</span></p>
  <a class="btn res-btn" href="{PDF}" data-goal="pdf953">Открыть исследование</a>
  <p class="small res-note">{size}. Бесплатно, без регистрации.</p>
</div></header>
<div class="wrap post">
  {toch}
  <div class="text">
{body}
<p class="small">Материал носит информационный характер и не заменяет консультацию по конкретному делу.</p>
  </div>
</div>
</article>
<section class="dark"><div class="wrap"><h2>Полный текст</h2><p class="lead">30 страниц с цитатами, номерами дел и таблицей редакций закона.</p><a class="btn" href="{PDF}" data-goal="pdf953">Открыть исследование</a></div></section>'''
css='<style>.head .lead+.by{margin-top:28px}.text>h2:first-child{margin-top:0}.head .btn.res-btn{margin-top:32px}.dark .res-note{color:var(--mute-d)}</style>\n'
t=main(nav(head(tpl,RU,'Криптовалюта и статья 953 ГК РК: исследование 205 актов',DESC,OGT,OGD,RU+'og.png',ld,alt+cit+css),RU),m); save(RU,t)
# section index
ildx={"@context":"https://schema.org","@graph":[person,{"@type":"CollectionPage","name":"Исследования и публикации","url":B+IDX,"inLanguage":"ru","hasPart":{"@id":B+RU+"#report"}},crumbs([("Главная","/"),("Исследования",IDX)])]}
im=f'''<section class="dark head"><div class="wrap"><h1>Исследования и публикации</h1><p class="lead">Судебная практика Казахстана по цифровым активам и доказательствам. Тексты открыты, регистрация не нужна.</p></div></section>
<section><div class="wrap"><ul class="posts"><li><p class="small">№ 01<br><time datetime="2026-12-31">31 декабря 2026 года</time></p><div><h2><a href="{RU}">Криптовалюта и неосновательное обогащение</a></h2><p>Кто несёт потери в P2P-сделке, когда деньги перевёл один человек, а цифровой актив получил другой. 205 судебных актов, 30 страниц.</p></div></li></ul></div></section>'''
t=main(nav(head(idxt,IDX,'Исследования и публикации | Шехерезада Құралбек','Исследования судебной практики Казахстана: P2P-сделки, цифровые активы, доказательства. Автор: судебный юрист Шехерезада Құралбек. Открытый доступ.','Исследования и публикации','Судебная практика Казахстана по цифровым активам и доказательствам.','/images/og.jpg',ildx,typ='website'),IDX),im); save(IDX,t)
# EN
eb,etoc,_=md((SRC/'p2p-953.en.md').read_text('utf-8'))
rep2=dict(rep,headline="Cryptocurrency and Unjust Enrichment: Who Bears the Loss in a P2P Trade?",abstract=ABEN); 
page={"@type":"WebPage","url":B+EN,"inLanguage":"en","name":"Cryptocurrency and Unjust Enrichment","description":ABEN,"about":{"@id":B+RU+"#report"}}
etoch='<nav class="toc" aria-label="Contents"><p>Contents</p><ol>'+''.join(f'<li><a href="#p{n}">{h}</a></li>' for n,h in etoc)+'</ol></nav>'
em=f'''<article>
<header class="dark head"><div class="wrap">
  <h1>Cryptocurrency and Unjust Enrichment</h1>
  <p class="lead">Who bears the loss in a P2P trade when one person sent the money and another received the digital asset? Article 953 of the Civil Code of Kazakhstan. Analysis of 205 judicial acts.</p>
  <p class="by">{by}<span><a href="/en/#about">Shekherezada Kuralbek</a>, litigation lawyer<br><time datetime="2026-12-31">31 December 2026</time>, version 1.0</span></p>
  <a class="btn res-btn" href="{PDF}" hreflang="ru" data-goal="pdf953">Open the study</a>
  <p class="small res-note">PDF, 30 pages, in Russian. Free, no registration.</p>
</div></header>
<div class="wrap post">
  {etoch}
  <div class="text">
{eb}
<p class="small">For information only. This is not legal advice.</p>
  </div>
</div>
</article>'''
e=head(ent,EN,'P2P Crypto Trades and Article 953: 205 Kazakh Court Acts','How courts in Kazakhstan resolve P2P crypto disputes under Article 953 of the Civil Code. A study of 205 judicial acts of 2026. Free PDF in Russian.','Cryptocurrency and Unjust Enrichment','One person sent the money, another received the USDT. Who bears the loss? 205 judicial acts from Kazakhstan.',EN+'og.png',{"@context":"https://schema.org","@graph":[person,rep,page]},alt+css)
e=re.sub(r'<div class="langs".*?</div>',f'<div class="langs" role="group" aria-label="Language"><a href="{RU}" hreflang="ru" lang="ru">RU</a><a href="/kz/" hreflang="kk" lang="kk">KZ</a><a href="{EN}" hreflang="en" lang="en" aria-current=true>EN</a></div>',e,flags=re.S)
save(EN,main(e,em))
