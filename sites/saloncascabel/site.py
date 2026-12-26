"""Описание сайта для общего сборщика: scripts/build_site.py."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

NAME = 'saloncascabel.com'
SUB = 'история сайта, 2022–2026'
TITLE = 'История saloncascabel.com'
DESC = 'Как испанский обзорник казино вырос, упал и переехал: 2022–2026'
FOOTER = 'Составлено 18.12.2026 по keks, Worksection и CRAB. Суммы, ставки и данные серверов скрыты. <a href="https://github.com/serjnsk/saloncascabel-history">Исходники на GitHub</a>'

PAGES = [  # исходник, адрес, название, описание для главной
    ('01-chronology', 'chronology.html', 'Хронология', 'Вся история по этапам и месяцам, 2022–2026'),
    ('02-positions', 'positions.html', 'Позиции', 'Даты обвалов, какие страницы потеряли топ-10, новый домен'),
    ('03-money', 'money.html', 'Деньги и продажа', 'FTD, партнёрки и офферы, переговоры о продаже. Суммы скрыты'),
    ('04-schemes', 'schemes.html', 'Схемы и домены', 'Подклейки, редиректы, поддомены: что делали и что получилось'),
    ('05-works', 'works.html', 'Работы', 'Техника, дизайн, контент, ссылки, EEAT и часы по годам'),
    ('06-team-and-sources', 'team.html', 'Команда и источники', 'Кто чем занимался, откуда данные, ограничения'),
]
ALT = {
    'lifecycle.svg': 'Шкала 2022–2026: пять этапов, подклейки доменов, эксперименты после падения и ключевые события',
    'hours.svg': 'Часы в Worksection: 2022 — 12, 2023 — 252, 2024 — 234, 2025 — 438, 2026 — 66',
    'pagetypes.svg': 'Ключи в топ-10 по типам страниц на 07.07, 09.07 и 28.11.2025; те же числа есть в таблице ниже',
}

EVENTS = [
    dict(date='08.07.2025', title='Core update Google', text='Раскатка шла 30.06–17.07. В топ-10 осталось 223 ключа из 592, в топ-3 — 44 из 229.', **{'from': '2025-07-08', 'to': None}),
    dict(date='22–28.11.2025', title='Второй обвал', text='Со 189 до 69 ключей. Перед ним сайт не открывался, а ссылки /go/ не работали.', **{'from': '2025-11-25', 'to': None}),
    dict(date='11–30.12.2025', title='Поддомен casino.', text='Полная копия сайта. Основной домен упал до 3 ключей.', **{'from': '2025-12-11', 'to': '2025-12-30'}),
    dict(date='20.01–04.03.2026', title='Копия на домене eu.com', text='Основной домен частично вернулся, до 83 ключей. Сам eu.com в топ не вышел.', **{'from': '2026-01-20', 'to': '2026-03-04'}),
    dict(date='24.02–07.05.2026', title='7 поддоменов', text='К 05.03 основной домен полностью выпал из топ-10.', **{'from': '2026-02-24', 'to': '2026-05-07'}),
    dict(date='14–26.05.2026', title='Схема на co.com', text='Без видимого эффекта. 21.05 решили откатить все схемы.', **{'from': '2026-05-14', 'to': '2026-05-26'}),
    dict(date='10.09.2026', title='Переезд на casinoteca.es', text='Пик нового домена — 31 ключ 02.10. К 23.10 не осталось ни одного.', **{'from': '2026-09-10', 'to': None}),
]



def charts():
    rows = []
    for r in csv.DictReader(open(HERE / 'data/positions_crab_4180.csv', encoding='utf-8')):
        new = int(r['casinoteca_top10']) if r['date'] >= '2026-09-01' else None
        rows.append([r['date'], int(r['sc_top10']), int(r['sc_top3']), new])
    return {'positions.svg': {
        'series': [{'label': 'saloncascabel.com, топ-10', 'color': '#257de0'},
                   {'label': 'saloncascabel.com, топ-3', 'color': '#f47230'},
                   {'label': 'casinoteca.es, топ-10', 'color': '#00b894'}],
        'rows': rows, 'start': '2025-03-01', 'end': '2026-12-31', 'ymax': 640, 'ticks': [0, 200, 400, 600],
        'events': EVENTS,
        'marks': [['2025-07-07', 0, '592 — пик', 11, 2], ['2025-07-09', 0, '223 через двое суток', 12, -10], ['2026-10-02', 2, '31', 0, -12]],
        'caption': 'Сколько ключей из ~2000 сайт держал в Google Испании, данные CRAB. Наведите курсор или коснитесь графика, чтобы увидеть числа на дату.',
        'aria': 'График: число ключей сайта в топ-10 и топ-3 Google Испании, март 2025 – декабрь 2026. Данные есть в таблице ниже.',
    }}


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


SALE = '''<ol class="flow">
<li><small>17.06.2025</small>Решили продавать сайт на максимуме дохода</li>
<li><small>Оценка</small>Стартовая цена ████ $</li>
<li><small>Переговоры</small>Составили список потенциальных покупателей</li>
<li><small>Лучшее предложение</small>████ $, около 7 месяцев дохода</li>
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
