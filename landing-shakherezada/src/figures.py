"""Схемы исследования для казахской и английской страниц: SVG с живым текстом, по размерам схем из PDF."""
from html import escape
N, B, L, M, G, P = "#0F1B2D", "#2F5FE0", "#A8BDF5", "#4A5A70", "#C9CEC8", "#F4F4F1"

T = {
"en": dict(
 seller_card="Seller, cardholder", payer="Payer", fraud="Fraudster", buyer_acc="Buyer's account", claim="claim", money="money", persuades="persuades", who="who controlled it?",
 seller="Seller", brother="Buyer's brother", buyer="Buyer", friend="Seller's friend", q1=("Who instructed the transfer,", "what did the payer know?"), q2=("Who named the card, on whose", "instructions was money taken?"),
 out=("Granted", "In part", "Dismissed"), of="{} of {}", pct="{}%", sums=("Up to 300,000", "300,000–600,000", "600,000–1 million", "1–2 million", "Over 2 million"),
 feat=(("Court applied the old ban on", "“issue and circulation”"), ("Platform replied: claimant", "not registered"), ("Verification mentioned",), ("Claimant's care", "mentioned"), ("Voidness or invalidity", "mentioned"), ("Court applied the new ban on", "“organising circulation”"), ("Court noted the transaction", "was not challenged")), avg="average 42.5%",
 t1="from 1 April 2023", t2="“organising circulation” from 18 January 2026", t3="Art. 12-1 from 1 May 2026", ban="“issue and circulation”", e1="Law before it took effect", e2="New rule, old transaction", e3="Old rule, new transaction",
 order="Order", stmt="Bank statement", nst=("name", "amount", "time"),
 two=(("Panfilov District Court", "KZT 525,000 awarded", "Told to wait for the judgment:", "the respondent"), ("Saryagash District Court", "Claim dismissed", "Told to wait for the judgment:", "the claimant")),
 holder="Cardholder", got="recovered the money", dem=("claimed", "the money"), void="claim: transaction is void", plaintiff="Claimant", cseller="Cryptocurrency seller",
 st="Statement", rec="Payment recipients", crypto="cryptocurrency"),
"kk": dict(
 seller_card="Сатушы, карта иесі", payer="Төлеуші", fraud="Алаяқ", buyer_acc="Сатып алушы аккаунты", claim="талап", money="ақша", persuades="көндіреді", who="кім басқарды?",
 seller="Сатушы", brother="Сатып алушының бауыры", buyer="Сатып алушы", friend="Сатушының досы", q1=("Аударуды кім тапсырды?", "Төлеуші не білді?"), q2=("Картаны кім ұсынды? Ақша кімнің", "тапсырмасымен қабылданды?"),
 out=("Толық", "Ішінара", "Талап қанағаттандырылмады"), of="{1}-{2} {0}", pct="{} %", sums=("300 мыңға дейін", "300–600 мың", "600 мың – 1 млн", "1–2 млн", "2 млн-нан астам"),
 feat=(("Шығару мен айналымға", "бұрынғы тыйым қолданылған"), ("Платформа жауабы бойынша", "талап қоюшы тіркелмеген"), ("Верификация аталған",), ("Талап қоюшының сақтық", "танытуы аталған"), ("Мәміленің маңызсыздығы", "не жарамсыздығы аталған"), ("Айналымды ұйымдастыруға", "жаңа тыйым қолданылған"), ("Сот мәмілеге дау", "айтылмағанын көрсеткен")), avg="орташа үлес 42,5 %",
 t1="2023 ж. 1 сәуірден", t2="«айналымды ұйымдастыру» 2026 ж. 18 қаңтардан", t3="12-1-бап 2026 ж. 1 мамырдан", ban="«шығару және айналым»", e1="Заң енгізілгенге дейін", e2="Бұрынғы мәмілеге жаңа норма", e3="Жаңа мәмілеге бұрынғы норма",
 order="Ордер", stmt="Банктің үзінді көшірмесі", nst=("аты-жөні", "сома", "уақыт"),
 two=(("Панфилов аудандық соты", "525 000 ₸ өндірілді", "Үкімді күтуді ұсынды:", "жауапкерге"), ("Сарыағаш аудандық соты", "Талап қанағаттандырылмады", "Үкімді күтуді ұсынды:", "талап қоюшыға")),
 holder="Карта иесі", got="ақшаны өндіріп алды", dem=("ақшаны", "талап етті"), void="маңызсыздығы туралы талап", plaintiff="Талап қоюшы", cseller="Криптовалюта сатушысы",
 st="Үзінді көшірме", rec="Төлем алушылар", crypto="криптовалюта"),
}


def t(x, y, s, size=8.5, a="middle", c=N, w=400, it=False):
    f = ' font-family="Lora,Georgia,serif" font-style="italic"' if it else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{a}" fill="{c}" font-weight="{w}"{f}>{escape(s)}</text>'


def ln(x1, y1, x2, y2, c=N, w=1.1, d="", m=""):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{d}"' if d else "")
            + (f' marker-end="url(#{m})"' if m else "") + "/>")


def ci(x, y, r=10, f="none", c=N, w=1.3, d=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{d}"' if d else "") + "/>"


def re(x, y, w, h, f=N, r=0, s=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" rx="{r}"' + (f' stroke="{s}"' if s else "") + "/>"


def num(x, y, n):
    return ci(x, y, 6.6, P, B, .9) + t(x, y + 3.3, str(n), 9.5, c=B, it=True)


def bars(d, rows, x0, full, top, step, ticks, labels):
    o = "".join(ln(x0 + full * k / 100, top - 12, x0 + full * k / 100, top + step * len(rows) - 14, G, .6) + t(x0 + full * k / 100, top + step * len(rows) - 2, d["pct"].format(k), 7.3, c=M) for k in ticks)
    for i, ((a, b, p), lab) in enumerate(zip(rows, labels)):
        y = top + i * step
        up = 9.5 * (len(lab) - 1)
        o += "".join(t(x0 - 12, y - up / 2 + 9.5 * j, s, 7.9, "end") for j, s in enumerate(lab)) + t(x0 - 12, y + up / 2 + 10, d["of"].format(a, b, SUF.get(b, "")), 7.1, "end", M)
        o += re(x0, y - 4, full * a / b, 12, B) + t(x0 + full * a / b + 6, y + 5, d["pct"].format(p), 8.5, "start", w=600).replace("<text", f'<text paint-order="stroke" stroke="{P}" stroke-width="3"')
    return o


SUF = {15: "тен", 52: "ден", 46: "дан", 25: "тен", 17: "ден", 29: "дан", 16: "дан", 74: "тен", 53: "тен", 6: "дан", 45: "тен"}


def fig(name, lang, alt):
    d = T[lang]
    if name == "treugolnik":
        h = 205
        o = t(193, 30, d["seller_card"]) + ci(193, 46) + ci(64, 155) + ci(193, 155, d="2.5 2") + ci(322, 155, f=B, c=B)
        o += ln(60, 139, 177, 40, B, 1.1, m="b") + ln(79, 151, 186, 61, m="n") + ln(205, 56, 310, 145, B, m="b") + ln(178, 155, 80, 155, m="n") + ln(208, 155, 306, 155, M, 1, "2 3")
        o += num(104, 101.5, 4) + num(141, 99, 2) + num(257.5, 100.5, 3) + num(128.5, 155, 1)
        o += t(92, 97, d["claim"], c=B, a="end") + t(153, 109, d["money"], a="start") + t(270, 96, "USDT", c=B, a="start") + t(128.5, 172, d["persuades"], 7.9, c=M) + t(257, 149, d["who"], 10, c=M, it=True)
        o += t(64, 180, d["payer"]) + t(193, 180, d["fraud"]) + t(322, 180, d["buyer_acc"])
    elif name == "tretye-lico":
        h = 181
        o = ln(193, 21, 193, 160, G, .7)
        o += t(92, 25, d["seller"]) + ci(92, 41) + ci(40, 101) + ci(148, 101, f=B, c=B) + ln(47, 89, 81, 52, m="n") + ln(103, 52, 137, 89, B, m="b") + ln(55, 101, 132, 101, M, 1, "2 3")
        o += t(58, 67, d["money"], 7.9, "end") + t(130, 67, "USDT", 7.9, "start", B) + t(4 if lang == "kk" else 40, 124, d["brother"], 7.6 if lang == "kk" else 8.5, "start" if lang == "kk" else "middle") + t(148, 124, d["buyer"], 7.6 if lang == "kk" else 8.5)
        o += t(294, 25, d["seller"]) + ci(294, 41) + ci(238, 101, f=B, c=B) + ci(350, 101) + ln(283, 52, 249, 89, B, m="b") + ln(305, 52, 340, 90, M, 1, "2 3") + ln(253, 101, 334, 101, m="n")
        o += t(256, 67, "USDT", 7.9, "end", B) + t(294, 95, d["money"], 7.9) + t(238, 124, d["buyer"], 7.6 if lang == "kk" else 8.5) + t(350, 124, d["friend"], 7.6 if lang == "kk" else 8.5)
        o += "".join(t(94, 146 + 12.5 * i, s, 9.3, c=M, it=True) for i, s in enumerate(d["q1"])) + "".join(t(294, 146 + 12.5 * i, s, 9.3, c=M, it=True) for i, s in enumerate(d["q2"]))
    elif name == "iskhody":
        h = 58
        W = 366; a, b = W * 56 / 160, W * 12 / 160
        o = re(12, 13, a - .7, 24, B) + re(12 + a, 13, b - .7, 24, L) + re(12 + a + b, 13, W - a - b, 24, G)
        xs = (12 + a / 2, 12 + a + b / 2, 12 + a + b + (W - a - b) / 2)
        o += "".join(t(x, 28.5, n, 9.5, c=c, w=600) for x, n, c in zip(xs, ("56", "12", "92"), (P, N, N))) + "".join(t(x, 50, s, 7.9) for x, s in zip(xs, d["out"]))
    elif name == "summa-iska":
        h = 173
        o = bars(d, ((6, 15, 40), (23, 52, 44), (20, 46, 43), (13, 25, 52), (6, 17, 35)), 100, 246, 24, 27.6, range(0, 101, 20), [(s,) for s in d["sums"]])
    elif name == "priznaki":
        h = 292
        x = 152 + 196 * .425
        o = ln(x, 22, x, 273, N, .8, "2 2") + t(x, 16, d["avg"], 7.3, c=M) + bars(d, ((23, 29, 79), (12, 16, 75), (22, 74, 30), (13, 53, 25), (12, 52, 23), (1, 6, 17), (4, 45, 9)), 152, 196, 38, 35.6, range(0, 101, 25), d["feat"])
    elif name == "redakcii":
        h = 150
        o = "".join(ln(x, 52, x, 129, G, .6) for x in (47, 320, 348)) + re(22, 35, 24, 18, G) + re(47, 35, 272, 18, L) + re(320, 35, 27, 18, B) + re(348.5, 35, 15, 18, N)
        o += t(183, 47, d["ban"]) + t(47, 28.5, d["t1"], 7.6, "start", M) + t(326, 27, d["t2"], 7.6, "end", B) + t(348, 13, d["t3"], 7.6, "end")
        o += f'<path d="M329 24.500h4.500v9" fill="none" stroke="{B}" stroke-width=".8"/><path d="M351 10.500h5v23" fill="none" stroke="{N}" stroke-width=".8"/>'
        o += ci(26, 72.5, 3, N) + ln(26, 72.5, 58, 72.5, w=1.3, m="n") + t(66, 75.5, d["e1"], 8.5, "start")
        o += ci(205.500, 95, 3, N) + ci(287, 95, 3, N) + ln(205, 95, 327, 95, w=1.3, m="n") + t(197, 98, d["e2"], 8.5, "end")
        o += ci(341.500, 117.500, 3, N) + ln(341, 117.500, 311, 117.500, w=1.3, m="n") + t(304, 120.500, d["e3"], 8.5, "end")
    elif name == "order-platezh":
        h = 140
        o = t(67, 18, d["order"], 9, w=600) + t(318, 18, d["stmt"], 9, w=600) + re(8, 27, 118, 105, "#fff", 3, G) + re(258, 27, 118, 105, "#fff", 3, G)
        for x in (21, 271):
            o += "".join(re(x, y, w, 4, G) for y, w in ((38, 51), (69, 91), (97, 42))) + "".join(re(x, y, w, 9, N) for y, w in ((53.5, 78), (81.5, 54), (109.5, 64)))
        for y, x, s in zip((58, 86, 114), (105, 81, 91), d["nst"]):
            o += ci(x, y, 1.8, B, B) + ln(x, y, 160, y, B, .9) + ln(226, y, 265, y, B, .9) + ci(265, y, 1.8, B, B) + t(193, y + 3.5, s, 11.2, c=B, it=True)
    elif name == "dva-itoga":
        h = 112
        o = re(8, 6, 184, 98, N, 3) + re(202, 6, 184, 98, "#E3E6E1", 3)
        for x, r, c in ((22, d["two"][0], ("#B8C4D6", P, P, "#8FAEFF")), (216, d["two"][1], (M, N, N, B))):
            o += t(x, 27, r[0], 7.9, "start", c[0]) + t(x, 46, r[1], 10.8 if lang == "kk" else 13.2, "start", c[1], 600) + t(x, 67, r[2], 8.5, "start", c[2]) + t(x, 84, r[3], 11.2, "start", c[3], it=True)
    elif name == "tri-iz-159":
        h = 48
        o = "".join(ci(14 + (i // 4) * 9.35, 10 + (i % 4) * 9.35, 3, B if i >= 156 else G, "none", 0) for i in range(159))
    elif name == "odin-spor":
        h = 160
        o = t(193, 19, d["holder"]) + ci(193, 37) + ci(79, 120) + ci(306, 120) + ln(90, 112, 180, 46, m="n") + ln(205, 46, 294, 111, B, 1.1, "4 2.500", "b") + ln(292, 120, 95, 120, B, 1.1, "4 2.500", "b")
        o += num(135, 79, 1) + num(250, 79, 2) + num(193, 120, 3) + t(122, 70, d["got"], a="end") + "".join(t(263, 64 + 11 * i, s, a="start", c=B) for i, s in enumerate(d["dem"])) + t(193, 136, d["void"], 7.6, c=B)
        o += t(79, 142, d["plaintiff"]) + t(306, 142, d["cseller"])
    elif name == "vypiska":
        h = 158
        o = t(60, 19, d["st"], 9, w=600) + t(197, 19, d["rec"], 9, w=600) + t(331, 19, d["buyer"], 9, w=600) + re(8, 28, 105, 117, "#fff", 3, G)
        for i, w in enumerate((67, 52, 75.5, 59, 46)):
            y = 44.5 + 21 * i
            o += re(19, y - 3.5, w, 7, N) + ln(116, y, 187, y, m="n") + ci(197, y, 6.5) + ln(207, y + (86.5 - y) * .08, 317, 86.5 + (y - 86.5) * .13, B, 1)
        o += ci(331, 86.5, 16, B, B) + t(331, 89.5, "USDT", 7.9, c=P, w=600) + t(155, 146, d["money"]) + t(270, 146, d["crypto"], c=B)
    mk = lambda i, c: f'<marker id="{i}" viewBox="0 0 8 6" refX="7" refY="3" markerWidth="8" markerHeight="6" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L8 3L0 6z" fill="{c}"/></marker>'
    if 'marker-end' in o:
        o = o.replace("url(#n)", f"url(#{name}-n)").replace("url(#b)", f"url(#{name}-b)")
        o = "<defs>" + mk(name + "-n", N) + mk(name + "-b", B) + "</defs>" + o
    return f'<svg viewBox="0 0 394 {h}" role="img" aria-label="{escape(alt)}" font-family="Inter,Helvetica,Arial,sans-serif">{o}</svg>'
