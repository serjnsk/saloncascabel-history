#!/usr/bin/env python3
"""Графики обзора «Коннекта». usage: python scripts/charts.py   (нужен matplotlib)"""
import csv
from datetime import datetime
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager as fm

H = Path(__file__).resolve().parent.parent
for f in ('Arial.ttf', 'Arial Bold.ttf'):
    p = Path('/System/Library/Fonts/Supplemental') / f
    if p.exists():
        fm.fontManager.addfont(p)
BLUE, ORANGE, AQUA, VIOLET, CRIT = '#257de0', '#f47230', '#00b894', '#6a4ce2', '#dc3c3d'
INK, INK2, GRID, AXIS = '#191919', '#5b5f66', '#e7e7e7', '#c2c2c2'
plt.rcParams.update({'font.family': ['Arial', 'DejaVu Sans'], 'font.size': 12, 'text.color': INK, 'axes.edgecolor': AXIS,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'svg.fonttype': 'path', 'svg.hashsalt': 'connect'})
MON = ['янв', 'фев', 'мар', 'апр', 'май', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек']
D = lambda s: datetime.strptime(s, '%Y-%m-%d')


def save(fig, name):
    fig.savefig(H / 'assets' / name, bbox_inches='tight', pad_inches=.15, metadata={'Date': None})
    plt.close(fig)


# 1. публикации по месяцам
rows = list(csv.DictReader(open(H / 'data/publications.csv')))
rows = [r for r in rows if r['month'] >= '2025-10']
v = [int(r['articles_live_on_2026_12_25']) for r in rows]
fig, ax = plt.subplots(figsize=(7.8, 3.7))
cut = [r['month'] for r in rows].index('2026-08')
bars = ax.bar(range(len(v)), v, color=[BLUE if i < cut else AXIS if i == cut else ORANGE for i in range(len(v))], width=.72)
for i, x in enumerate(v):
    ax.text(i, x + 7, str(x), ha='center', fontsize=10)
ax.set_xticks(range(len(v)))
ax.set_xticklabels([MON[int(r['month'][5:]) - 1] + (f"\n{r['month'][:4]}" if i == 0 or r['month'].endswith('-01') else '') for i, r in enumerate(rows)])
ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.set_ylim(0, 540)
ax.text(1.5, 497, 'перенос из блога,\nдаты сохранены', ha='left', va='center', fontsize=11, color=INK2)
ax.text(cut, v[cut] + 48, 'обвал\n21.08', ha='center', fontsize=11, color=CRIT, fontweight='bold')
save(fig, 'publications.svg')

# 2. визиты из Google
rows = list(csv.DictReader(open(H / 'data/google_visits.csv')))
fig, ax = plt.subplots(figsize=(5.2, 2.2))
y = range(len(rows))[::-1]
v = [int(r['google_visits_per_day']) for r in rows]
ax.barh(list(y), v, color=[BLUE, CRIT, CRIT, CRIT], height=.62)
for yy, x in zip(y, v):
    ax.text(x + 20, yy, f'≈{x}'.replace('2100', '2 100') + ('' if x == 2100 else f'  (−{round((1 - x / 2100) * 100)} %)'), va='center')
ax.set_yticks(list(y)); ax.set_yticklabels([r['period'] for r in rows]); ax.set_xticks([])
ax.spines['bottom'].set_visible(False); ax.set_xlim(0, 2700); ax.tick_params(axis='y', length=0)
save(fig, 'google.svg')

# 3. темы перед обвалом
fig, ax = plt.subplots(figsize=(5.4, 1.3))
x = 0
for n, s, c in (('18+ и ИИ-девушки', 52, CRIT), ('Аккаунты', 21, ORANGE), ('Накрутка', 18, VIOLET), ('Digital', 9, AQUA)):
    ax.barh(0, s - .4, left=x, color=c, height=.6)
    ax.text(x + s / 2, 0, f'{s} %', ha='center', va='center', color='white', fontweight='bold', fontsize=14)
    ax.text(x + s / 2, -.36, n, ha='center', va='top', fontsize=9.5)
    x += s
ax.axis('off'); ax.set_xlim(0, 100); ax.set_ylim(-.65, .4)
save(fig, 'topics.svg')

# 4. жизненный цикл
fig, ax = plt.subplots(figsize=(12, 4.9))
for a, b, n, c in (('2025-07-17', '2025-10-20', 'Идея', AXIS), ('2025-10-20', '2026-02-28', 'Запуск и перенос', BLUE),
                   ('2026-03-01', '2026-08-20', 'Рост на «серых» темах', AQUA), ('2026-08-21', '2026-12-25', 'Обвал', CRIT)):
    ax.barh(0, D(b) - D(a), left=D(a), height=.5, color=c)
    ax.text(D(a) + (D(b) - D(a)) / 2, 0, n, ha='center', va='center', color=INK if c == AXIS else 'white', fontweight='bold')
EV = [('2025-09-08', 1, 'блокировка РКН\n08–23.09.2025'), ('2025-10-20', 2, 'выкат\n20.10.2025'), ('2025-12-04', 1, 'массовый перенос\nблога, 12.2025'),
      ('2026-02-02', 2, 'личный кабинет\n02.02.2026'), ('2026-07-08', 2, '500 сервисов\n08.07.2026'),
      ('2026-08-21', 1, 'обвал в Google\n21.08.2026'), ('2026-11-09', 2, 'массовые ИИ-статьи\nс 09.11.2026'), ('2026-12-18', 1, 'noindex\n18.12.2026')]
for d, lv, t in EV:
    yy = .55 + lv * .62
    c = CRIT if 'обвал' in t else INK2
    ax.plot([D(d)] * 2, [.25, yy - .05], color=c, lw=1)
    ax.text(D(d), yy, t, ha='center', va='bottom', fontsize=11, color=c)
for a, b, yy, t, c in (('2026-01-03', '2026-09-12', -.62, 'статьи 18+', CRIT), ('2026-07-08', '2026-08-12', -1.0, 'выкат каталога', VIOLET),
                       ('2026-11-09', '2026-12-16', -1.0, 'массовая выписка', VIOLET)):
    ax.barh(yy, D(b) - D(a), left=D(a), height=.17, color=c)
    ax.text(D(a), yy - .13, t, va='top', fontsize=10.5)
ax.set_ylim(-1.75, 2.35); ax.yaxis.set_visible(False)
for s in ax.spines.values():
    s.set_visible(False)
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p=None: MON[mdates.num2date(x).month - 1] + (f'\n{mdates.num2date(x).year}' if mdates.num2date(x).month in (1,) else '')))
ax.set_xlim(D('2025-07-01'), D('2027-01-12')); ax.tick_params(length=0)
save(fig, 'lifecycle.svg')
