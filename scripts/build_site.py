#!/usr/bin/env python3
"""Собирает общий сайт: список проектов и историю каждого из sites/<папка>/.

usage: python scripts/build_site.py [out_dir]      (нужен пакет markdown-it-py)

Новый проект: папка sites/<имя>/ с site.py, home.html, docs/, assets/, data/.
Если в текстах встречается ████, на его месте рисуется размытая заглушка.
"""
import html, importlib.util, json, re, shutil, sys
from pathlib import Path
from urllib.parse import unquote
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / '_site')
MASK = '<span class="mask"><i aria-hidden="true">0000</i><span class="sr">скрыто</span></span>'
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M3 24C8 24 8 7 14 7s5 17 10 17 5-5 5-5' "
        "fill='none' stroke='%23257de0' stroke-width='4.5' stroke-linecap='round'/%3E%3C/svg%3E")




def load(folder):
    spec = importlib.util.spec_from_file_location('site_' + folder.name.replace('-', '_'), folder / 'site.py')
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    s.dir = folder
    s.slug = folder.name
    s.url = {p[0]: p[1] for p in s.PAGES}
    s.figs = s.charts()
    return s


def mask(s):
    return re.sub('█+', MASK, s)


def slug(text):  # как якоря на GitHub
    return re.sub(r'[^\w\- ]', '', text.strip().lower()).replace(' ', '-')


def chart(c):
    ru = lambda d: f'{d[8:]}.{d[5:7]}.{d[:4]}'
    legend = ''.join(f'<li><b style="background:{s["color"]}"></b>{s["label"]}</li>' for s in c['series'])
    head = ''.join(f'<th>{s["label"]}</th>' for s in c['series'])
    trs = ''.join('<tr><td>' + ru(r[0]) + '</td>' + ''.join(f'<td>{"—" if v is None else v}</td>' for v in r[1:]) + '</tr>' for r in c['rows'])
    ev = ''.join(f'<li><strong>{e["title"]}</strong>, {e["date"]}. {e["text"]}</li>' for e in c['events'])
    data = json.dumps({k: c[k] for k in ('series', 'rows', 'start', 'end', 'ymax', 'ticks', 'marks', 'aria')}
                      | {'events': [{'from': e['from'], 'to': e['to']} for e in c['events']]}, ensure_ascii=False).replace('</', '<\\/')
    return f'''<figure class="pos">
<ul class="legend">{legend}</ul>
<div class="plot" tabindex="0" role="group" aria-label="График. Стрелки влево и вправо переключают даты"></div>
<figcaption>{c['caption']}</figcaption>
<ol class="events">{ev}</ol>
<details><summary>Показать данные таблицей</summary><div class="scroll"><table><thead><tr><th>Дата</th>{head}</tr></thead><tbody>{trs}</tbody></table></div></details>
<script type="application/json" class="pos-data">{data}</script>
</figure>'''


def figure(s, name):
    if name in s.figs:
        return chart(s.figs[name])
    if name in getattr(s, 'FIT', ()):
        return f'<figure class="fit"><img src="assets/{name}" alt="{s.ALT[name]}"></figure>'
    return f'<figure><div class="scroll"><img src="assets/{name}" alt="{s.ALT[name]}" loading="lazy"></div></figure>'


def fix_link(s, href):
    if href.startswith(('http', '#', 'mailto:')):
        return href
    path, _, frag = href.partition('#')
    name = Path(path).name
    if name == 'README.md':
        return 'index.html'
    if name.endswith('.md'):
        return s.url[name[:-3]] + (f'#{frag}' if frag else '')
    return path.replace('../', '')


def convert(s, src):
    diagrams = s.DIAGRAMS.get(src, [])
    text = (s.dir / 'docs' / f'{src}.md').read_text(encoding='utf-8')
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
            t.type, t.content = 'html_block', diagrams[n]
            n += 1
    if n != len(diagrams):
        sys.exit(f'{src}: схем в тексте {n}, в DIAGRAMS {len(diagrams)}')
    body = md.renderer.render(toks, md.options, {})
    body = re.sub(r'href="([^"]+)"', lambda m: f'href="{fix_link(s, unquote(html.unescape(m[1])))}"', body)
    body = re.sub(r'<p><img src="\.\./assets/([^"]+)"[^>]*></p>',
                  lambda m: figure(s, m[1]), body)
    body = body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
    body = body.replace('<div class="scroll"><div class="scroll"><table>', '<div class="scroll"><table>').replace('</table></div></div>', '</table></div>')
    body = re.sub(r'(?<![\w&/"=])#(\d{8})\b', r'<span class="task">#\1</span>', body)
    return title, toc, mask(body)



def shell(title, desc, side, body, base=''):
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{ICON}">
<link rel="stylesheet" href="{base}style.css">
<script>document.documentElement.className='js'</script>
</head>
<body>
<a class="skip" href="#main">К содержанию</a>
<div class="layout">
<header class="side"><div class="side-in">
{side}
</div></header>
<main id="main">
{body}
</main>
</div>
<script src="{base}site.js"></script>
</body>
</html>
'''


def page(s, url, title, desc, body, toc=(), idx=None):
    items = []
    for u, name in [('index.html', 'Главное')] + [(p[1], p[2]) for p in s.PAGES]:
        cur = u == url
        sub = ''
        if cur and toc:
            sub = '<ul class="toc">' + ''.join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t in toc) + '</ul>'
        items.append(f'<li><a href="{u}"{" aria-current=page" if cur else ""}>{name}</a>{sub}</li>')
    pager = ''
    if idx is not None:
        prev = ('index.html', 'Главное') if idx == 0 else s.PAGES[idx - 1][1:3]
        nxt = s.PAGES[idx + 1][1:3] if idx + 1 < len(s.PAGES) else None
        pager = f'<div class="pager"><a href="{prev[0]}">← {prev[1]}</a>' + (f'<a href="{nxt[0]}">{nxt[1]} →</a>' if nxt else '') + '</div>'
    head = title if url == 'index.html' else f'{title} — {s.NAME}'
    side = f'''<a class="up" href="../index.html">← Все сайты</a>
<a class="brand" href="index.html">{s.NAME}<small>{s.SUB}</small></a>
<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Разделы</button>
<nav id="nav" aria-label="Разделы"><ul>{''.join(items)}</ul></nav>'''
    return shell(head, desc, side, f'{body}\n{pager}\n<footer>{s.FOOTER}</footer>', '../')


def build(s):
    out = OUT / s.slug
    out.mkdir(parents=True)
    for d in ('assets', 'data', 'scripts'):
        if (s.dir / d).exists():
            shutil.copytree(s.dir / d, out / d, ignore=shutil.ignore_patterns('__pycache__'))
    for i, (src, url, name, desc) in enumerate(s.PAGES):
        title, toc, body = convert(s, src)
        (out / url).write_text(page(s, url, title, desc, body, toc, i), encoding='utf-8')
    home = (s.dir / 'home.html').read_text(encoding='utf-8')
    sections = ''.join(f'<li><a href="{u}">{n}</a><span>{d}</span></li>' for _, u, n, d in s.PAGES)
    home = home.replace('{{sections}}', sections)
    home = re.sub(r'\{\{([\w.-]+)\}\}', lambda m: figure(s, m[1]), home)
    (out / 'index.html').write_text(page(s, 'index.html', s.TITLE, s.DESC, mask(home)), encoding='utf-8')


def check():
    bad = 0
    pages = {p.resolve(): p.read_text(encoding='utf-8') for p in OUT.rglob('*.html')}
    for f, text in pages.items():
        for href in re.findall(r'(?:href|src)="([^"]+)"', text):
            if href.startswith(('http', 'data:', 'mailto:')):
                continue
            path, _, frag = html.unescape(unquote(href)).partition('#')
            target = (f.parent / path).resolve() if path else f
            if not target.exists() or (frag and f'id="{frag}"' not in pages.get(target, '')):
                print('битая ссылка', f.relative_to(OUT.resolve()), href)
                bad += 1
    print(f'страниц: {len(pages)}, битых ссылок: {bad}')
    return bad


def main():
    marker = OUT / '.nojekyll'
    if OUT.exists():
        if any(OUT.iterdir()) and not marker.exists():
            sys.exit(f'{OUT} не похожа на прошлую сборку, не удаляю')
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    marker.touch()
    for f in ('style.css', 'site.js'):
        shutil.copy(ROOT / 'web' / f, OUT / f)
    sites = [load(p.parent) for p in sorted((ROOT / 'sites').glob('*/site.py'))]
    for s in sites:
        build(s)
    side = '''<a class="brand" href="index.html">История сайтов<small>что делали, где упали, что помогло</small></a>
<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Сайты</button>
<nav id="nav" aria-label="Сайты"><ul><li><a href="index.html" aria-current="page">Сравнение</a></li>''' + ''.join(
        f'<li><a href="{s.slug}/index.html">{s.NAME}</a></li>' for s in sites) + '</ul></nav>'
    body = (ROOT / 'web/home.html').read_text(encoding='utf-8')
    (OUT / 'index.html').write_text(shell('История сайтов', 'Сравнение сайтов: запуск, пик, падение, попытки вернуть позиции', side, body), encoding='utf-8')
    sys.exit(1 if check() else 0)


main()
