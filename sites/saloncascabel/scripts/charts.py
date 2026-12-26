#!/usr/bin/env python3
"""Build SVG charts for the saloncascabel.com history repo.

usage: venv/bin/python charts.py <summary_4180.json> <out_dir>
"""
import json, sys, os
from datetime import date, datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager as fm

SUMMARY, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

for f in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'):
    fm.fontManager.addfont(f)

# palette (reference instance, light surface)
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    '#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647')
INK, INK2, GRID, AXIS, PLANE = '#191919', '#666666', '#e7e7e7', '#c2c2c2', '#f9f9f9'
CRIT = '#dc3c3d'

plt.rcParams.update({
    'font.family': 'Arial', 'font.size': 11, 'text.color': INK,
    'axes.edgecolor': AXIS, 'axes.labelcolor': INK2, 'axes.linewidth': 1,
    'xtick.color': INK2, 'ytick.color': INK2, 'xtick.labelsize': 10, 'ytick.labelsize': 10,
    'axes.spines.top': False, 'axes.spines.right': False,
    'svg.fonttype': 'path', 'figure.facecolor': 'white', 'axes.facecolor': 'white',
    'savefig.facecolor': 'white',
})

RU_MON = ['янв', 'фев', 'мар', 'апр', 'май', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек']


def ru_month_fmt(x, pos=None):
    d = mdates.num2date(x)
    if d.month == 1:
        return f"{RU_MON[0]}\n{d.year}"
    return RU_MON[d.month - 1]


def D(s):
    return datetime.strptime(s, '%Y-%m-%d')


def title(ax, t, sub=None):
    ax.text(0, 1.13 if sub else 1.06, t, transform=ax.transAxes, fontsize=15, fontweight='bold', color=INK, va='bottom')
    if sub:
        ax.text(0, 1.06, sub, transform=ax.transAxes, fontsize=10.5, color=INK2, va='bottom')


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, format='svg', bbox_inches='tight', pad_inches=0.25)
    fig.savefig(p.replace('.svg', '.png'), format='png', dpi=110, bbox_inches='tight', pad_inches=0.25)
    plt.close(fig)
    print('saved', p)


# ---------------------------------------------------------------- 1. positions
S = json.load(open(SUMMARY))
xs = [D(r['date']) for r in S]
top10 = [r['sc']['top10'] for r in S]
top3 = [r['sc']['top3'] for r in S]
ct10 = [r['casinoteca']['top10'] for r in S]

fig, ax = plt.subplots(figsize=(11.5, 5.4))
spans = [  # (start, end, label)
    ('2025-12-11', '2025-12-30', '3'),
    ('2026-01-20', '2026-03-04', '4'),
    ('2026-02-24', '2026-05-07', '5'),
    ('2026-05-14', '2026-05-26', '6'),
]
for i, (a, b, lab) in enumerate(spans):
    ax.axvspan(D(a), D(b), color='#eef0f3', zorder=0, lw=0)
events = [('2025-07-08', '1'), ('2025-11-25', '2'), ('2026-09-10', '7')]
for d, lab in events:
    ax.axvline(D(d), color=AXIS, lw=1, ls=(0, (3, 3)), zorder=1)
# numbered badges on top
badge_x = {'1': '2025-07-08', '2': '2025-11-25', '3': '2025-12-20', '4': '2026-01-27',
           '5': '2026-04-01', '6': '2026-05-20', '7': '2026-09-10'}
for lab, d in badge_x.items():
    y = 650 if lab != '4' else 650
    ax.annotate(lab, (D(d), 655), ha='center', va='center', fontsize=9.5, fontweight='bold', color='white',
                bbox=dict(boxstyle='circle,pad=0.28', fc=INK2, ec='white', lw=1.5), zorder=6, annotation_clip=False)

l1, = ax.plot(xs, top10, color=BLUE, lw=2.2, zorder=4, solid_capstyle='round')
l2, = ax.plot(xs, top3, color=ORANGE, lw=2.2, zorder=4, solid_capstyle='round')
l3, = ax.plot(xs, ct10, color=AQUA, lw=2.2, zorder=4, solid_capstyle='round')
# selective labels
pk = max(range(len(S)), key=lambda i: top10[i])
ax.scatter([xs[pk]], [top10[pk]], s=46, color=BLUE, edgecolor='white', lw=2, zorder=5)
ax.annotate(f'Пик: {top10[pk]} ключей в топ-10\n07.07.2025', (xs[pk], top10[pk]), xytext=(14, 2),
            textcoords='offset points', fontsize=10, color=INK, va='center', ha='left',
            arrowprops=dict(arrowstyle='-', color=AXIS, lw=1))
i9 = [r['date'] for r in S].index('2025-07-09')
ax.scatter([xs[i9]], [top10[i9]], s=46, color=BLUE, edgecolor='white', lw=2, zorder=5)
ax.annotate('09.07.2025: 223\n(−62% за двое суток)', (xs[i9], top10[i9]), xytext=(18, 18), textcoords='offset points',
            fontsize=10, color=INK, arrowprops=dict(arrowstyle='-', color=AXIS, lw=1))
ic = [r['date'] for r in S].index('2026-10-02')
ax.scatter([xs[ic]], [ct10[ic]], s=46, color=AQUA, edgecolor='white', lw=2, zorder=5)
ax.annotate('casinoteca.es: 31\n(02.10.2026)', (xs[ic], ct10[ic]), xytext=(-30, 42), textcoords='offset points',
            fontsize=10, color=INK, ha='center', arrowprops=dict(arrowstyle='-', color=AXIS, lw=1))
ih = [r['date'] for r in S].index('2026-01-29')
ax.annotate('частичный возврат: 83', (xs[ih], top10[ih]), xytext=(38, 48), textcoords='offset points',
            fontsize=10, color=INK, ha='center', arrowprops=dict(arrowstyle='-', color=AXIS, lw=1))

ax.set_ylim(0, 680)
ax.set_xlim(D('2025-02-20'), D('2026-12-31'))
ax.yaxis.grid(True, color=GRID, lw=1)
ax.set_axisbelow(True)
ax.tick_params(axis='y', length=0)
ax.spines['left'].set_visible(False)
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(plt.FuncFormatter(ru_month_fmt))
ax.set_ylabel('ключей в выдаче, шт.')
leg = ax.legend([l1, l2, l3], ['saloncascabel.com — топ-10', 'saloncascabel.com — топ-3', 'casinoteca.es (новый домен) — топ-10'],
                loc='upper right', bbox_to_anchor=(1.0, 0.93), frameon=False, fontsize=10, handlelength=1.6)
title(ax, 'Позиции в Google Испании: ~2000 ключей, мониторинг CRAB 4180',
      'Сколько ключей сайт держал в топ-10 и топ-3. Цифры в кружках — события, расшифровка под графиком.')
save(fig, 'positions.svg')

# ---------------------------------------------------------------- 2. lifecycle
fig, ax = plt.subplots(figsize=(12, 6.6))
x0, x1 = D('2022-11-01'), D('2027-01-01')
phases = [
    ('2022-11-22', '2023-01-31', 'Запуск', '#dbe9fb'),
    ('2023-02-01', '2023-12-31', 'Становление', '#e9f6f2'),
    ('2024-01-01', '2024-12-31', 'Рост и монетизация', '#dbe9fb'),
    ('2025-01-01', '2025-12-31', 'Пик, продажа, падение', '#fdeee6'),
    ('2026-01-01', '2026-12-31', 'Схемы, откат, переезд', '#efedfb'),
]
ROW_PH = 5.0
for a, b, lab, col in phases:
    ax.barh(ROW_PH, (D(b) - D(a)).days, left=D(a), height=0.9, color=col, edgecolor='white', lw=2)
    ax.text(D(a) + (D(b) - D(a)) / 2, ROW_PH, lab, ha='center', va='center', fontsize=10.5 if len(lab) > 8 else 8.5, fontweight='bold', color=INK)

# schemes rows
T_AQ, T_VI, T_BL = '#c4efe5', '#ddd6fa', '#cfe2f9'
B_AQ, B_VI, B_BL = AQUA, VIOLET, BLUE
schemes = [  # start, end, label, row, fill, border, label position
    ('2023-03-23', '2023-10-16', 'discordea.net → 301', 4.0, T_AQ, B_AQ, 'in'),
    ('2024-01-30', '2024-12-12', 'подклейка испанских дропов', 4.0, T_AQ, B_AQ, 'in'),
    ('2025-03-14', '2025-12-26', 'Канары, eljunco → 301', 4.0, T_AQ, B_AQ, 'in'),
    ('2026-08-31', '2026-12-31', 'casinoteca', 4.0, T_BL, B_BL, 'in'),
    ('2025-12-11', '2025-12-30', 'поддомен casino.', 3.35, T_VI, B_VI, 'left'),
    ('2026-05-14', '2026-05-26', 'SLD co.com', 3.35, T_VI, B_VI, 'right'),
    ('2026-01-20', '2026-03-04', 'saloncascabel.eu.com', 2.7, T_VI, B_VI, 'left'),
    ('2026-02-24', '2026-05-07', '7 поддоменов', 2.05, T_VI, B_VI, 'right'),
]
for a, b, lab, row, fc, ec, pos in schemes:
    w = max((D(b) - D(a)).days, 8)
    ax.barh(row, w, left=D(a), height=0.46, color=fc, edgecolor=ec, lw=1.4)
    if pos == 'in':
        ax.text(D(a) + (D(b) - D(a)) / 2, row, lab, ha='center', va='center', fontsize=9.2, color=INK)
    elif pos == 'left':
        ax.text(D(a), row, lab + '  ', ha='right', va='center', fontsize=9.2, color=INK)
    else:
        ax.text(D(a) + (D(b) - D(a)), row, '  ' + lab, ha='left', va='center', fontsize=9.2, color=INK)
ax.text(x0, 4.0, 'Подклейки\nи переезд', ha='left', va='center', fontsize=9.5, color=INK2, fontweight='bold')
ax.text(x0, 2.7, 'Эксперименты\nпосле падения', ha='left', va='center', fontsize=9.5, color=INK2, fontweight='bold')

# events (markers on timeline row)
ROW_EV = 0.95
ev = [  # date, label, level (+ up / - down)
    ('2022-12-01', 'покупка\nдропа', 1),
    ('2022-12-29', 'первые\nпозиции', -1),
    ('2023-10-10', 'массовые\nвылеты', 1),
    ('2023-12-13', 'восстановление', -1),
    ('2024-10-03', '98% ES-трафика\nкомпании', 1),
    ('2024-12-11', 'свой VPS', -1),
    ('2025-06-17', 'пик дохода,\nпопытка продажи', 1),
    ('2025-07-08', 'core update:\n−62% позиций', -1),
    ('2025-09-01', 'продажа\nостановлена', 2),
    ('2026-03-05', 'вне топ-10', -1),
    ('2026-05-21', 'откат\nсхем', 1),
    ('2026-10-23', 'casinoteca\nвыпал', -1),
]
ax.hlines(ROW_EV, x0, x1, color=AXIS, lw=1.2)
for d, lab, lvl in ev:
    col = CRIT if any(w in lab for w in ('core', 'вне', 'вылеты', 'выпал')) else INK
    ax.scatter([D(d)], [ROW_EV], s=52, color=col, edgecolor='white', lw=1.8, zorder=5)
    dy = {1: 0.55, 2: 1.0, -1: -0.55}[lvl]
    ax.vlines(D(d), ROW_EV, ROW_EV + dy - (0.22 if dy > 0 else -0.22), color=AXIS, lw=1)
    ax.text(D(d), ROW_EV + dy, lab, ha='center', va='center', fontsize=9.3, color=col)

ax.set_ylim(0.0, 5.55)
ax.set_xlim(x0, x1)
ax.set_yticks([])
ax.spines['left'].set_visible(False)
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_minor_locator(mdates.MonthLocator((4, 7, 10)))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.tick_params(axis='x', which='major', labelsize=11, length=6)
ax.xaxis.grid(True, which='major', color=GRID, lw=1)
ax.set_axisbelow(True)
title(ax, 'Жизненный цикл saloncascabel.com: ноябрь 2022 – декабрь 2026',
      'Этапы, схемы с другими доменами и ключевые события. Красным — падения.')
save(fig, 'lifecycle.svg')

# ---------------------------------------------------------------- 3. hours by year
fig, ax = plt.subplots(figsize=(8.5, 4.2))
yrs = ['2022', '2023', '2024', '2025', '2026']
hrs = [12, 252, 234, 438, 66]
bars = ax.bar(yrs, hrs, color=BLUE, width=0.56, edgecolor='white', lw=2)
for b, h in zip(bars, hrs):
    ax.text(b.get_x() + b.get_width() / 2, h + 8, f'{h} ч', ha='center', va='bottom', fontsize=10.5, color=INK)
ax.set_ylim(0, 500)
ax.yaxis.grid(True, color=GRID, lw=1)
ax.set_axisbelow(True)
ax.spines['left'].set_visible(False)
ax.tick_params(axis='y', length=0)
ax.tick_params(axis='x', length=0, labelsize=11)
title(ax, 'Часы в Worksection по годам: ≈1000 ч всего',
      'Списанное время по задачам сайта. Пик в 2025 году — EEAT, линкбилдинг и попытки вернуть позиции.')
save(fig, 'hours.svg')

# ---------------------------------------------------------------- 4. page types
cats = ['Моноревью брендов\nи провайдеров', 'Платёжки', 'Офлайн-казино\nпо городам', 'Дженерики',
        'Инфо и игры', 'Бонусы', 'Подстраницы\nмоноревью', 'Слоты']
a = [373, 142, 23, 19, 14, 8, 7, 6]
b = [145, 43, 9, 4, 9, 0, 5, 5]
c = [27, 17, 4, 0, 1, 0, 1, 4]
fig, ax = plt.subplots(figsize=(10, 5.6))
import numpy as np
y = np.arange(len(cats))[::-1]
h = 0.26
ax.barh(y + h, a, height=h, color=BLUE, edgecolor='white', lw=1.5, label='07.07.2025 — пик')
ax.barh(y, b, height=h, color=ORANGE, edgecolor='white', lw=1.5, label='09.07.2025 — после core update')
ax.barh(y - h, c, height=h, color=AQUA, edgecolor='white', lw=1.5, label='28.11.2025 — после второго обвала')
for yy, v in zip(y, a):
    ax.text(v + 4, yy + h, str(v), va='center', fontsize=9.5, color=INK)
for yy, v in zip(y, b):
    ax.text(v + 4, yy, str(v), va='center', fontsize=9.5, color=INK2)
for yy, v in zip(y, c):
    ax.text(v + 4, yy - h, str(v), va='center', fontsize=9.5, color=INK2)
ax.set_yticks(y)
ax.set_yticklabels(cats, fontsize=10.5, color=INK)
ax.tick_params(axis='y', length=0)
ax.set_xlim(0, 420)
ax.xaxis.grid(True, color=GRID, lw=1)
ax.set_axisbelow(True)
ax.spines['left'].set_visible(False)
ax.set_xlabel('ключей в топ-10')
ax.legend(loc='lower right', frameon=False, fontsize=10)
title(ax, 'Какие страницы потеряли позиции',
      'Ключи, которые были в топ-10 на пике, по типу ранжирующейся страницы. Просели все типы сразу.')
save(fig, 'pagetypes.svg')
