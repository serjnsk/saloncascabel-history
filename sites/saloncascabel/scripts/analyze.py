#!/usr/bin/env python3
"""Aggregate CRAB SERP exports for saloncascabel.com (project 1968 and related).

usage: python3 -I analyze.py <csv_dir> <out_dir> <monitoring_id>
"""
import csv, glob, json, os, re, sys
from collections import defaultdict
from urllib.parse import urlparse

csv.field_size_limit(10**8)
CSV_DIR, OUT_DIR, MON = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT_DIR, exist_ok=True)

CTR = {1: .28, 2: .15, 3: .10, 4: .07, 5: .05, 6: .04, 7: .03, 8: .025, 9: .02, 10: .018}


def ctr(p):
    if p is None:
        return 0.0
    if p <= 10:
        return CTR[p]
    if p <= 20:
        return 0.008
    return 0.0


def klass(host):
    host = host.lower()
    if host.startswith('www.'):
        host = host[4:]
    if host == 'saloncascabel.com':
        return 'sc'
    if host.endswith('.saloncascabel.com'):
        return 'sc_sub'
    if host.endswith('saloncascabel.eu.com'):
        return 'sc_eucom'
    if host.endswith('saloncascabel.co.com'):
        return 'sc_cocom'
    if host == 'casinoteca.es' or host.endswith('.casinoteca.es'):
        return 'casinoteca'
    if 'saloncascabel' in host:
        return 'sc_other'
    return None


def is_service_kw(k):
    k = k.strip().lower()
    return k.startswith('http') or 'saloncascabel' in k or 'salon cascabel' in k or 'casinoteca' in k


summary = []
kw_hist = defaultdict(dict)  # kw -> {date: {class: pos}}
kw_sv = {}
url_traffic = {}  # date -> {url: est}
comp = {}  # date -> {domain: visibility}

files = sorted(glob.glob(os.path.join(CSV_DIR, f'monitoring-{MON}-run-*.csv')))
for f in files:
    with open(f, encoding='utf-8', newline='') as fh:
        head = fh.read(7)
        if head != 'keyword':
            print('skip bad', f, file=sys.stderr)
            continue
        fh.seek(0)
        rd = csv.DictReader(fh)
        best = defaultdict(dict)  # kw -> class -> (pos,url)
        kws_with_data = set()
        all_kws = set()
        maxpos = 0
        date = None
        domvis = defaultdict(float)
        for r in rd:
            k = r['keyword']
            all_kws.add(k)
            if date is None:
                date = r['run_date'][:10]
            sv = r['search_volume']
            try:
                svv = int(sv) if sv not in ('', None) else 0
            except ValueError:
                svv = 0
            kw_sv[k] = svv
            if not r['position']:
                continue
            p = int(r['position'])
            kws_with_data.add(k)
            maxpos = max(maxpos, p)
            host = urlparse(r['url']).netloc or r['domain']
            c = klass(host)
            if not is_service_kw(k) and p <= 10:
                d = r['domain'].lower()
                domvis[d] += svv * CTR.get(p, 0)
            if c:
                cur = best[k].get(c)
                if cur is None or p < cur[0]:
                    best[k][c] = (p, r['url'])
    if date is None:
        continue
    row = {'file': os.path.basename(f), 'date': date, 'depth': maxpos,
           'keywords': len(all_kws), 'keywords_with_serp': len(kws_with_data)}
    ut = defaultdict(float)
    for c in ('sc', 'sc_sub', 'sc_eucom', 'sc_cocom', 'casinoteca', 'sc_other', 'any_ours'):
        cnt = dict(top1=0, top3=0, top10=0, top20=0, top50=0, top100=0)
        sv10 = 0
        est = 0.0
        possum = 0
        n = 0
        for k, d in best.items():
            if is_service_kw(k):
                continue
            if c == 'any_ours':
                cand = [v for v in d.values()]
                if not cand:
                    continue
                p, u = min(cand)
            else:
                if c not in d:
                    continue
                p, u = d[c]
            n += 1
            possum += p
            for lim, name in ((1, 'top1'), (3, 'top3'), (10, 'top10'), (20, 'top20'), (50, 'top50'), (100, 'top100')):
                if p <= lim:
                    cnt[name] += 1
            if p <= 10:
                sv10 += kw_sv.get(k, 0)
            e = kw_sv.get(k, 0) * ctr(p)
            est += e
            if c == 'any_ours':
                ut[u] += e
        cnt['ranked'] = n
        cnt['avg_pos'] = round(possum / n, 1) if n else None
        cnt['sv_top10'] = sv10
        cnt['est_traffic'] = round(est)
        row[c] = cnt
    summary.append(row)
    url_traffic[date] = dict(sorted(ut.items(), key=lambda x: -x[1])[:40])
    comp[date] = dict(sorted(domvis.items(), key=lambda x: -x[1])[:30])
    for k, d in best.items():
        kw_hist[k][date] = {c: v[0] for c, v in d.items()}
    print(date, 'done', file=sys.stderr)

summary.sort(key=lambda r: r['date'])
json.dump(summary, open(os.path.join(OUT_DIR, f'summary_{MON}.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(url_traffic, open(os.path.join(OUT_DIR, f'urls_{MON}.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(comp, open(os.path.join(OUT_DIR, f'comp_{MON}.json'), 'w'), ensure_ascii=False, indent=1)
json.dump({'sv': kw_sv, 'hist': kw_hist}, open(os.path.join(OUT_DIR, f'kw_{MON}.json'), 'w'), ensure_ascii=False)

# compact table
cols = ['date', 'depth', 'keywords_with_serp']
print('date       depth kws | SC: top1 top3 top10 top20 top100 est | sub top10 | eucom top10 | casinoteca: top3 top10 top100 est | ANY est')
for r in summary:
    s, sub, eu, ct, an = r['sc'], r['sc_sub'], r['sc_eucom'], r['casinoteca'], r['any_ours']
    print(f"{r['date']} {r['depth']:>4} {r['keywords_with_serp']:>5} | {s['top1']:>4} {s['top3']:>4} {s['top10']:>5} {s['top20']:>5} {s['top100']:>6} {s['est_traffic']:>6} | {sub['top10']:>4} | {eu['top10']:>4} | {ct['top3']:>4} {ct['top10']:>5} {ct['top100']:>6} {ct['est_traffic']:>6} | {an['est_traffic']:>6}")
