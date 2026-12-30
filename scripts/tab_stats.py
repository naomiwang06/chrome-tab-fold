#!/usr/bin/env python3
"""統計分頁習慣，給「為什麼一直開爆」分析用。python3 -I tab_stats.py tabs.json"""
import json, sys, re, collections
from urllib.parse import urlsplit, parse_qsl
try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception: pass
T = json.load(open(sys.argv[1], encoding='utf-8'))
dom = collections.Counter(urlsplit(t['url']).netloc.replace('www.', '') for t in T)
cat = collections.Counter(t.get('cat', '其他') for t in T)
TRACK = re.compile(r'^(utm_|fbclid|gclid|igshid|mibextid|si$|ref$|ref_src|xmt|__)')
def norm(u):
    p = urlsplit(u)
    return (p.netloc.lower(), p.path.rstrip('/'), tuple(kv for kv in parse_qsl(p.query) if not TRACK.match(kv[0])))
urls = collections.Counter(norm(t['url']) for t in T)
name = {norm(t['url']): t.get('title') or t['url'] for t in T}
dup = {u: n for u, n in urls.items() if n > 1}
search = [t for t in T if re.search(r'[?&](q|query|search|keyword|k)=|/search', t['url'])]
home = [t for t in T if urlsplit(t['url']).path in ('', '/')]
print(f'分頁總數：{len(T)}')
print('最多的網站：', ', '.join(f'{d} {n}' for d, n in dom.most_common(10)))
print('分類：', ', '.join(f'{c} {n}' for c, n in cat.most_common()))
print(f'重複開的同一頁：{len(dup)} 頁（多開了 {sum(dup.values()) - len(dup)} 個分頁）')
for u, n in sorted(dup.items(), key=lambda x: -x[1])[:20]: print(f'  - {n} 次：{name[u]}')
print(f'搜尋結果頁：{len(search)} 個；首頁：{len(home)} 個')
print('同一網站開 8 個以上（可能是在比價／比較）：', ', '.join(d for d, n in dom.items() if n >= 8) or '無')
