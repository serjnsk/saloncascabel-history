#!/usr/bin/env python3
"""Собирает сайт GitHub Pages из docs/*.md, assets/, data/ и site/.

usage: python scripts/build_site.py <out_dir>      (нужен пакет markdown-it-py)

Скрытые значения в текстах записаны как ████. Сборщик рисует на их месте
размытую заглушку из нулей: настоящих значений в исходниках нет.
"""
import csv, html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import unquote
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '_site')
REPO = 'https://github.com/serjnsk/saloncascabel-history'
MASK = '<span class="mask"><i aria-hidden="true">0000</i><span class="sr">скрыто</span></span>'

PAGES = [  # исходник, адрес, название, описание для главной
    ('01-chronology', 'chronology.html', 'Хронология', 'Вся история по этапам и месяцам, 2022–2026'),
    ('02-positions', 'positions.html', 'Позиции', 'Даты обвалов, какие страницы потеряли топ-10, новый домен'),
    ('03-money', 'money.html', 'Деньги и продажа', 'FTD, партнёрки и офферы, переговоры о продаже. Суммы скрыты'),
    ('04-schemes', 'schemes.html', 'Схемы и домены', 'Подклейки, редиректы, поддомены: что делали и что получилось'),
    ('05-works', 'works.html', 'Работы', 'Техника, дизайн, контент, ссылки, EEAT и часы по годам'),
    ('06-team-and-sources', 'team.html', 'Команда и источники', 'Кто чем занимался, откуда данные, ограничения'),
]
URL = {src: url for src, url, *_ in PAGES}

ALT = {
    'lifecycle.svg': 'Шкала 2022–2026: пять этапов, подклейки доменов, эксперименты после падения и ключевые события',
    'hours.svg': 'Часы в Worksection: 2022 — 12, 2023 — 252, 2024 — 234, 2025 — 438, 2026 — 66',
    'pagetypes.svg': 'Ключи в топ-10 по типам страниц на 07.07, 09.07 и 28.11.2025; те же числа есть в таблице ниже',
}

EVENTS = [
    ('08.07.2025', 'Core update Google', 'Раскатка шла 30.06–17.07. В топ-10 осталось 223 ключа из 592, в топ-3 — 44 из 229.'),
    ('22–28.11.2025', 'Второй обвал', 'Со 189 до 69 ключей. Перед ним сайт не открывался, а ссылки /go/ не работали.'),
    ('11–30.12.2025', 'Поддомен casino.', 'Полная копия сайта. Основной домен упал до 3 ключей.'),
    ('20.01–04.03.2026', 'Копия на домене eu.com', 'Основной домен частично вернулся, до 83 ключей. Сам eu.com в топ не вышел.'),
    ('24.02–07.05.2026', '7 поддоменов', 'К 05.03 основной домен полностью выпал из топ-10.'),
    ('14–26.05.2026', 'Схема на co.com', 'Без видимого эффекта. 21.05 решили откатить все схемы.'),
    ('10.09.2026', 'Переезд на casinoteca.es', 'Пик нового домена — 31 ключ 02.10. К 23.10 не осталось ни одного.'),
]


def mask(s):
    return re.sub('█+', MASK, s)


def chart(with_title=None):
    rows = []
    for r in csv.DictReader(open(ROOT / 'data/positions_crab_4180.csv', encoding='utf-8')):
        new = int(r['casinoteca_top10']) if r['date'] >= '2026-09-01' else None
        rows.append([r['date'], int(r['sc_top10']), int(r['sc_top3']), new])
    ru = lambda d: f'{d[8:]}.{d[5:7]}.{d[:4]}'
    trs = ''.join(f'<tr><td>{ru(d)}</td><td>{a}</td><td>{b}</td><td>{"—" if c is None else c}</td></tr>' for d, a, b, c in rows)
    ev = ''.join(f'<li><strong>{t}</strong>, {d}. {x}</li>' for d, t, x in EVENTS)
    return f'''<figure class="pos">
<ul class="legend"><li><b style="background:#257de0"></b>saloncascabel.com, топ-10</li><li><b style="background:#f47230"></b>saloncascabel.com, топ-3</li><li><b style="background:#00b894"></b>casinoteca.es, топ-10</li></ul>
<div class="plot" tabindex="0" role="group" aria-label="График позиций. Стрелки влево и вправо переключают даты"><noscript><img src="assets/positions.svg" alt="График позиций, март 2025 – декабрь 2026"></noscript></div>
<figcaption>Сколько ключей из ~2000 сайт держал в Google Испании, данные CRAB. Наведите курсор или коснитесь графика, чтобы увидеть числа на дату.</figcaption>
<ol class="events">{ev}</ol>
<details><summary>Показать данные таблицей</summary><div class="scroll"><table><thead><tr><th>Дата</th><th>Топ-10</th><th>Топ-3</th><th>casinoteca.es, топ-10</th></tr></thead><tbody>{trs}</tbody></table></div></details>
<script type="application/json" id="pos-data">{json.dumps(rows)}</script>
</figure>'''


def domain_map():
    INK, MUT = '#191919', '#5b5f66'
    KIND = {'g': ('#d6f4ec', '#00a383'), 'v': ('#e7e2fc', '#6a4ce2'), 'b': ('#d8e8fb', '#257de0')}
    o = []

    def box(x, y, w, lines, kind, note=''):
        fill, stroke = KIND[kind]
        h = 20 + 19 * len(lines) + (18 if note else 0)
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
        for i, l in enumerate(lines):
            o.append(f'<text x="{x+14}" y="{y+25+19*i}" font-size="15" font-weight="600" fill="{INK}">{l}</text>')
        if note:
            o.append(f'<text x="{x+14}" y="{y+25+19*len(lines)}" font-size="13.5" fill="{MUT}">{note}</text>')
        return y + h / 2

    def link(x1, y1, x2, y2, dash=False):
        m = (x1 + x2) / 2
        dashes = ' stroke-dasharray="5 4"' if dash else ''
        o.append(f'<path d="M{x1} {y1}C{m} {y1} {m} {y2} {x2-3} {y2}" fill="none" stroke="#7d838d" stroke-width="1.6"{dashes} marker-end="url(#ar)"/>')

    o.append(f'<text x="0" y="18" font-size="14" fill="{MUT}">Клеили к змее</text>')
    o.append(f'<text x="270" y="18" font-size="14" fill="{MUT}">Через прокладку</text>')
    o.append(f'<text x="752" y="18" font-size="14" fill="{MUT}">Выносили со змеи</text>')
    SX, SY, SW, SH = 520, 178, 172, 104
    a = box(0, 34, 222, ['discordea.net'], 'g', '301 постранично, 03–10.2023')
    b = box(0, 112, 222, ['siemcalsa.com', 'spainfrankfurt2022.com', 'nonsmokingchallenge.com', 'mateoybernabe.com'], 'g', 'подклейка, 2024')
    c = box(0, 246, 222, ['diocesisdecanarias.net'], 'g', '«Канары», 301 на прокладку')
    c2 = box(270, 246, 190, ['casinoganador.es'], 'g', '301, 03–12.2025')
    d = box(0, 324, 222, ['eljunco.com'], 'g', '301 на прокладку')
    d2 = box(270, 324, 190, ['ganaencasino.es'], 'g', '301, с 03.2025')
    link(222, a, SX, SY + 22); link(222, b, SX, SY + 42)
    link(222, c, 270, c2); link(460, c2, SX, SY + 64)
    link(222, d, 270, d2); link(460, d2, SX, SY + 84)
    o.append(f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="14" fill="#257de0"/>')
    o.append(f'<text x="{SX+SW/2}" y="{SY+48}" text-anchor="middle" font-size="16" font-weight="700" fill="#fff">saloncascabel.com</text>')
    o.append(f'<text x="{SX+SW/2}" y="{SY+71}" text-anchor="middle" font-size="14" fill="#fff">«Змея»</text>')
    right = [(34, ['casinoteca.es'], 'b', '301 «раз в раз», с 31.08.2026', False),
             (112, ['casino.saloncascabel.com'], 'v', 'копия сайта, 12.2025', True),
             (190, ['saloncascabel.eu.com'], 'v', 'копия сайта, 01–03.2026', True),
             (268, ['7 поддоменов'], 'v', 'статьи на главных, 02–05.2026', True),
             (346, ['SLD на co.com'], 'v', 'одна главная, 05.2026', True)]
    for i, (y, lines, k, note, dash) in enumerate(right):
        link(SX + SW, SY + 18 + 17 * i, 752, box(752, y, 236, lines, k, note), dash)
    return ('<figure class="map"><div class="scroll"><svg viewBox="-2 0 992 408" role="img" aria-label="Карта доменов: '
            'какие сайты клеили к saloncascabel.com и куда потом выносили его контент. Подробности в таблицах ниже." '
            'font-family="system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif">'
            '<defs><marker id="ar" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#7d838d"/></marker></defs>'
            + ''.join(o) + '</svg></div><figcaption>Сплошные стрелки — редиректы и подклейки, пунктир — копии и вынос контента без постоянного переезда.</figcaption></figure>')


SALE = f'''<ol class="flow">
<li><small>17.06.2025</small>Решили продавать сайт на максимуме дохода</li>
<li><small>Оценка</small>Стартовая цена {MASK} $</li>
<li><small>Переговоры</small>Составили список потенциальных покупателей</li>
<li><small>Лучшее предложение</small>{MASK} $, около 7 месяцев дохода</li>
<li class="down"><small>08.07.2025</small>Core update: −62 % ключей в топ-10</li>
<li class="down"><small>После падения</small>Предложения стали резко ниже</li>
<li class="down"><small>01.09.2025</small>Продажу остановили</li>
</ol>'''

SOURCES = '''<ul class="src">
<li><b>keks</b>≈1450 сообщений, 11.2022 – 12.2026. Решения, продажа, схемы</li>
<li><b>Worksection</b>≈110 задач и ≈1000 часов, 12.2022 – 12.2026</li>
<li><b>CRAB</b>60 срезов по ~2000 ключам, 03.2025 – 12.2026</li>
</ul>'''

DIAGRAMS = {'03-money': [SALE], '04-schemes': [domain_map()], '06-team-and-sources': [SOURCES]}


def slug(text):  # как якоря на GitHub
    return re.sub(r'[^\w\- ]', '', text.strip().lower()).replace(' ', '-')


def fix_link(href):
    if href.startswith(('http', '#', 'mailto:')):
        return href
    path, _, frag = href.partition('#')
    name = Path(path).name
    if name == 'README.md':
        return 'index.html'
    if name.endswith('.md'):
        return URL[name[:-3]] + (f'#{frag}' if frag else '')
    clean = path.replace('../', '')
    return f'{REPO}/{"tree" if clean.endswith("/") else "blob"}/main/{clean}'


def convert(src):
    text = (ROOT / 'docs' / f'{src}.md').read_text(encoding='utf-8')
    lines = [l for l in text.split('\n') if '[← На главную]' not in l]  # своя навигация
    text = re.sub(r'\n-{3}\s*$', '', '\n'.join(lines).strip())
    md = MarkdownIt('commonmark').enable('table')
    toks = md.parse(text)
    title, toc, n = '', [], 0
    for i, t in enumerate(toks):
        if t.type == 'heading_open':
            inline = toks[i + 1]
            plain = ''.join(c.content for c in inline.children)
            if t.tag == 'h1':
                title = re.sub(r'^\d+ · ', '', plain)
                inline.children = md.parseInline(title)[0].children
            else:
                t.attrSet('id', slug(plain))
                if t.tag == 'h2':
                    toc.append((slug(plain), plain))
        elif t.type == 'fence' and t.info.strip() == 'mermaid':
            t.type, t.content = 'html_block', DIAGRAMS[src][n]
            n += 1
    if n != len(DIAGRAMS.get(src, [])):
        sys.exit(f'{src}: схем в тексте {n}, в DIAGRAMS {len(DIAGRAMS.get(src, []))}')
    body = md.renderer.render(toks, md.options, {})
    body = re.sub(r'href="([^"]+)"', lambda m: f'href="{fix_link(unquote(html.unescape(m[1])))}"', body)
    body = re.sub(r'<p><img src="\.\./assets/([^"]+)"[^>]*></p>',
                  lambda m: chart() if m[1] == 'positions.svg' else figure(m[1]), body)
    body = body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
    body = body.replace('<div class="scroll"><div class="scroll"><table>', '<div class="scroll"><table>').replace('</table></div></div>', '</table></div>')
    body = re.sub(r'(?<![\w&/"=])#(\d{8})\b', r'<span class="task">#\1</span>', body)
    return title, toc, mask(body)


def figure(name):
    return f'<figure><div class="scroll"><img src="assets/{name}" alt="{ALT[name]}" loading="lazy"></div></figure>'


ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M3 24C8 24 8 7 14 7s5 17 10 17 5-5 5-5' "
        "fill='none' stroke='%23257de0' stroke-width='4.5' stroke-linecap='round'/%3E%3C/svg%3E")


def page(url, title, desc, body, toc=(), idx=None):
    items = []
    for u, name in [('index.html', 'Главное')] + [(p[1], p[2]) for p in PAGES]:
        cur = u == url
        sub = ''
        if cur and toc:
            sub = '<ul class="toc">' + ''.join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t in toc) + '</ul>'
        mark = ' aria-current="page"' if cur else ''
        items.append(f'<li><a href="{u}"{mark}>{name}</a>{sub}</li>')
    pager = ''
    if idx is not None:
        prev = ('index.html', 'Главное') if idx == 0 else PAGES[idx - 1][1:3]
        nxt = PAGES[idx + 1][1:3] if idx + 1 < len(PAGES) else None
        pager = f'<div class="pager"><a href="{prev[0]}">← {prev[1]}</a>' + (f'<a href="{nxt[0]}">{nxt[1]} →</a>' if nxt else '') + '</div>'
    head = title if url == 'index.html' else f'{title} — история saloncascabel.com'
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{head}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{ICON}">
<link rel="stylesheet" href="style.css">
<script>document.documentElement.className='js'</script>
</head>
<body>
<a class="skip" href="#main">К содержанию</a>
<div class="layout">
<header class="side"><div class="side-in">
<a class="brand" href="index.html">saloncascabel.com<small>история сайта, 2022–2026</small></a>
<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Разделы</button>
<nav id="nav" aria-label="Разделы"><ul>{''.join(items)}</ul></nav>
</div></header>
<main id="main">
{body}
{pager}
<footer>Составлено 18.12.2026 по keks, Worksection и CRAB. Суммы, ставки и данные серверов скрыты. <a href="{REPO}">Исходники на GitHub</a></footer>
</main>
</div>
<script src="site.js"></script>
</body>
</html>
'''


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copytree(ROOT / 'assets', OUT / 'assets')
    for f in ('style.css', 'site.js'):
        shutil.copy(ROOT / 'site' / f, OUT / f)
    (OUT / '.nojekyll').touch()
    for i, (src, url, name, desc) in enumerate(PAGES):
        title, toc, body = convert(src)
        (OUT / url).write_text(page(url, title, desc, body, toc, i), encoding='utf-8')
    home = (ROOT / 'site/home.html').read_text(encoding='utf-8')
    sections = ''.join(f'<li><a href="{u}">{n}</a><span>{d}</span></li>' for _, u, n, d in PAGES)
    for key, val in {'{{chart}}': chart(), '{{lifecycle}}': figure('lifecycle.svg'), '{{sections}}': sections}.items():
        assert key in home, key
        home = home.replace(key, val)
    (OUT / 'index.html').write_text(page('index.html', 'История saloncascabel.com', 'Как испанский обзорник казино вырос, упал и переехал: 2022–2026',
                                         mask(home)), encoding='utf-8')
    # проверка внутренних ссылок и якорей
    bad = 0
    pages = {p.name: p.read_text(encoding='utf-8') for p in OUT.glob('*.html')}
    for name, text in pages.items():
        for href in re.findall(r'(?:href|src)="([^"]+)"', text):
            if href.startswith(('http', 'data:')):
                continue
            path, _, frag = href.partition('#')
            target = path or name
            if not (OUT / target).exists() or (frag and f'id="{frag}"' not in pages.get(target, '')):
                print('битая ссылка', name, href)
                bad += 1
    print(f'страниц: {len(pages)}, битых ссылок: {bad}')
    sys.exit(1 if bad else 0)


main()
