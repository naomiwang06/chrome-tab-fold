#!/usr/bin/env python3
"""產生收藏頁和 Chrome 書籤匯入檔。Windows 和 Mac 都能用。

python3 -I build_pages.py --tabs tabs.json --out 資料夾 --date 1223 \
    [--prev 上一版/分頁收藏-1210.html] [--analysis analysis.html] [--open]

tabs.json: [{"title","url","cat","src"}]
"""
import argparse, html, json, os, re, subprocess, sys, time
from urllib.parse import urlsplit, parse_qsl, urlencode, urlunsplit

for _s in (sys.stdout, sys.stderr):  # Windows 終端機預設編碼印不出部分中文和 emoji
    try: _s.reconfigure(encoding='utf-8', errors='replace')
    except Exception: pass

def open_page(p):
    if sys.platform == 'win32':
        os.startfile(p)
    elif sys.platform == 'darwin':
        subprocess.run(['open', '-a', 'Google Chrome', p])
    else:
        print('請手動打開：', p)

TRACK = re.compile(r'^(utm_|fbclid|gclid|igshid|mibextid|si$|ref$|ref_src|xmt|__)')

def norm_url(u):
    try:
        p = urlsplit(u)
        q = urlencode([(k, v) for k, v in parse_qsl(p.query) if not TRACK.match(k)])
        return urlunsplit((p.scheme, p.netloc.lower(), p.path.rstrip('/'), q, ''))
    except Exception:
        return u

CSS = """
:root{--bg:#F5F5F2;--card:#FFFFFF;--ink:#1F2328;--mute:#6B7078;--line:#E2E3E0;--acc:#3557C9;--chip:#ECEDEA}
@media (prefers-color-scheme:dark){:root{--bg:#17191C;--card:#212429;--ink:#ECEDEF;--mute:#9AA0A8;--line:#33373D;--acc:#8FA8FF;--chip:#2B2F35}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"PingFang TC","Noto Sans TC",sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:28px 16px 80px}h1{margin:0 0 4px;font-size:26px}.sub{color:var(--mute);margin:0 0 16px}
.bar{position:sticky;top:0;background:var(--bg);padding:10px 0;z-index:2}.filters{margin-bottom:8px}.more{background:none;border:0;color:var(--acc);cursor:pointer;font-size:13px}
input[type=search]{width:100%;padding:12px 14px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:15px}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.chips b{font-size:12px;color:var(--mute);align-self:center;margin-right:2px}
.chip{background:var(--chip);border:0;border-radius:99px;padding:4px 11px;font-size:13px;color:var(--ink);cursor:pointer}.chip.on{background:var(--acc);color:#fff}
.ana{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:6px 18px;margin:0 0 16px}.ana summary{cursor:pointer;font-weight:600;padding:8px 0} .ana ul{margin:0 0 10px;padding-left:20px}
.grp{margin:10px 0}.grp>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:10px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;font-weight:600;font-size:17px}.grp>summary::-webkit-details-marker{display:none}
.grp>summary::before{content:"▸";color:var(--acc)}.grp[open]>summary::before{content:"▾"}.grp>summary span{margin-left:auto;font-size:13px;font-weight:400;color:var(--mute)}.grp>.item{margin-left:14px}
.item{display:flex;gap:10px;align-items:flex-start;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:8px 0}
.item.keep{border-color:var(--acc)}.item.drop{opacity:.45}
.item a{color:var(--ink);text-decoration:none;font-weight:500;word-break:break-word}.item a:hover{color:var(--acc)}
.meta{font-size:12px;color:var(--mute)}.tg{display:inline-block;border-radius:99px;font-size:11px;padding:0 7px;margin-right:6px;background:var(--chip)}.tg.new{background:var(--acc);color:#fff}
.btns{margin-left:auto;display:flex;gap:4px;flex-shrink:0}.btns button{border:1px solid var(--line);background:var(--chip);color:var(--ink);border-radius:8px;width:34px;height:30px;cursor:pointer}
.btns button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
.empty{color:var(--mute);padding:30px;text-align:center}
"""

TABS_JS = r"""
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let M={};try{M=JSON.parse(localStorage.getItem('tabMarks')||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem('tabMarks',JSON.stringify(M))}catch(e){}};
const F={new:'新',open:'又開著',old:'之前收過'};let st={c:'全部',s:'全部',f:'全部',m:'還沒決定'};
const cntBy=k=>{const c={};DATA.forEach(d=>c[d[k]]=(c[d[k]]||0)+1);return Object.keys(c).sort((a,b)=>c[b]-c[a])};let showAll={};const O=new Set();
const uniq=k=>{const all=cntBy(k);const L=showAll[k]||all.length<=14?all:all.slice(0,12);if(!L.includes(st[k])&&st[k]!=='全部')L.push(st[k]);return ['全部',...L]};
function chips(id,label,k,opts){$(id).innerHTML=`<b>${label}</b>`+opts.map(o=>{const n=o==='全部'?'':' '+(k==='m'?DATA.filter(d=>mk(d)===o).length:DATA.filter(d=>(k==='f'?F[d.f]:d[k])===o).length);return `<button class="chip ${st[k]===o?'on':''}" data-k="${k}" data-v="${esc(o)}">${esc(o)}${n}</button>`}).join('')+((k==='c'||k==='s')&&cntBy(k).length>14?`<button class="more" data-more="${k}">${showAll[k]?'收起':'更多…'}</button>`:'')}
const mk=d=>M[d.u]==='keep'?'✓ 留著':M[d.u]==='drop'?'✕ 不要':'還沒決定';
function render(){chips('#c1','分類','c',uniq('c'));chips('#c2','來源','s',uniq('s'));chips('#c3','狀態','f',['全部',...Object.values(F)]);chips('#c4','標記','m',['全部','還沒決定','✓ 留著','✕ 不要']);
const q=$('#q').value.trim().toLowerCase();const L=DATA.filter(d=>(st.c==='全部'||d.c===st.c)&&(st.s==='全部'||d.s===st.s)&&(st.f==='全部'||F[d.f]===st.f)&&(st.m==='全部'||mk(d)===st.m)&&(!q||(d.t+' '+d.u).toLowerCase().includes(q)));
const auto=q||st.c!=='全部'||st.s!=='全部',G={};L.forEach(d=>(G[d.c]=G[d.c]||[]).push(d));const row=d=>`<div class="item ${M[d.u]||''}"><div><a href="${esc(d.u)}" target="_blank" rel="noopener">${esc(d.t||d.u)}</a><div class="meta"><span class="tg ${d.f==='new'?'new':''}">${F[d.f]}</span>${d.n>1?`<span class="tg">開了 ${d.n} 次</span>`:''}${esc(d.s)}</div></div><div class="btns"><button data-u="${esc(d.u)}" data-m="keep" class="${M[d.u]==='keep'?'on':''}" title="留著">✓</button><button data-u="${esc(d.u)}" data-m="drop" class="${M[d.u]==='drop'?'on':''}" title="不要">✕</button></div></div>`;
$('#list').innerHTML=L.length?Object.keys(G).sort((a,b)=>G[b].length-G[a].length).map(c=>`<details class="grp" data-c="${esc(c)}" ${auto||O.has(c)?'open':''}><summary>${esc(c)}<span>${G[c].length} 個</span></summary>${G[c].map(row).join('')}</details>`).join(''):'<div class="empty">沒有符合的項目</div>';label()}
const label=()=>{const g=[...document.querySelectorAll('.grp')];$('#all').textContent=g.length&&g.every(x=>x.open)?'全部收合':'全部打開'};
$('#list').addEventListener('click',e=>{const s=e.target.closest('.grp>summary');if(!s)return;const g=s.parentNode;g.open?O.delete(g.dataset.c):O.add(g.dataset.c);setTimeout(label)});
$('#all').onclick=()=>{const g=[...document.querySelectorAll('.grp')],o=!g.every(x=>x.open);g.forEach(x=>{x.open=o;o?O.add(x.dataset.c):O.delete(x.dataset.c)});label()};
document.onclick=e=>{const mo=e.target.closest('[data-more]');if(mo){showAll[mo.dataset.more]=!showAll[mo.dataset.more];render();return}const c=e.target.closest('.chip');if(c){st[c.dataset.k]=c.dataset.v;render();return}const b=e.target.closest('[data-m]');if(b){M[b.dataset.u]=M[b.dataset.u]===b.dataset.m?undefined:b.dataset.m;save();render()}};
$('#q').oninput=render;render();
"""

def page(title, sub, body, script, data_js):
    return f"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body><div class="wrap"><h1>{html.escape(title)}</h1><p class="sub">{html.escape(sub)}</p>
{body}</div><script>{data_js}{script}</script></body></html>"""

def js_json(x):
    return json.dumps(x, ensure_ascii=False).replace('</', '<\\/')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tabs', required=True); ap.add_argument('--out', required=True); ap.add_argument('--date', default=time.strftime('%m%d'))
    ap.add_argument('--prev'); ap.add_argument('--analysis'); ap.add_argument('--open', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tabs = json.load(open(a.tabs, encoding='utf-8'))
    prev = []
    if a.prev:
        m = re.search(r'const DATA=(\[.*?\]);', open(a.prev, encoding='utf-8').read(), re.S)
        prev = json.loads(m.group(1)) if m else []
    prev_by = {norm_url(d['u']): d for d in prev}
    data, seen = [], set()
    times = {}
    for t in tabs:
        k = norm_url(t['url']); times[k] = times.get(k, 0) + 1
    for t in tabs:
        k = norm_url(t['url'])
        if k in seen:
            continue
        seen.add(k)
        data.append({'t': t.get('title') or t['url'], 'u': t['url'], 'c': t.get('cat') or '其他', 's': t.get('src') or urlsplit(t['url']).netloc.replace('www.', ''),
                     'f': 'open' if k in prev_by else 'new', 'n': times[k]})
    for k, d in prev_by.items():
        if k not in seen:
            d = dict(d); d['f'] = 'old'; d['n'] = 1; data.append(d); seen.add(k)
    order = {'new': 0, 'open': 1, 'old': 2}
    data.sort(key=lambda d: (order[d['f']], d['c']))
    cnt = {f: sum(d['f'] == f for d in data) for f in order}
    ana = ''
    if a.analysis:
        ana = '<details class="ana" open><summary>🔍 為什麼一直開爆</summary>' + open(a.analysis, encoding='utf-8').read() + '</details>'
    dups = sorted((d for d in data if d['n'] > 1), key=lambda d: -d['n'])
    if dups:
        extra = sum(d['n'] - 1 for d in dups)
        ana += f'<details class="ana"><summary>👯 重複開的分頁：{len(dups)} 頁，多開了 {extra} 個</summary><ul>' + ''.join(
            f'<li><b>{d["n"]} 次</b> {html.escape(d["t"])}</li>' for d in dups) + '</ul></details>'
    body = ana + '<div class="bar"><input type="search" id="q" placeholder="搜尋標題或網址…"></div><div class="filters"><div class="chips" id="c1"></div><div class="chips" id="c2"></div><div class="chips" id="c3"></div><div class="chips" id="c4"></div></div><button class="more" id="all">全部打開</button><div id="list"></div>'
    sub = f"{time.strftime('%Y-%m-%d')} 折疊 · 共 {len(data)} 筆（新 {cnt['new']}、又開著 {cnt['open']}、之前收過 {cnt['old']}）· ✓/✕ 標記存在這台電腦的瀏覽器裡"
    p1 = os.path.join(a.out, f'分頁收藏-{a.date}.html')
    open(p1, 'w', encoding='utf-8').write(page('📚 分頁收藏', sub, body, TABS_JS, f'const DATA={js_json(data)};'))
    # 書籤匯入檔（只放這次新的）
    cats = {}
    for d in data:
        if d['f'] == 'new':
            cats.setdefault(d['c'], []).append(d)
    bm = ['<!DOCTYPE NETSCAPE-Bookmark-file-1>', '<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">', '<TITLE>Bookmarks</TITLE><H1>Bookmarks</H1><DL><p>',
          f'<DT><H3>分頁折疊 {a.date}</H3><DL><p>']
    for c, items in cats.items():
        bm.append(f'<DT><H3>{html.escape(c)}</H3><DL><p>')
        bm += [f'<DT><A HREF="{html.escape(d["u"])}">{html.escape(d["t"])}</A>' for d in items]
        bm.append('</DL><p>')
    bm.append('</DL><p></DL><p>')
    p2 = os.path.join(a.out, f'匯入Chrome書籤-{a.date}.html')
    open(p2, 'w', encoding='utf-8').write('\n'.join(bm))
    print('收藏頁：', p1); print('書籤檔：', p2)
    if a.open:
        open_page(os.path.abspath(p1))

if __name__ == '__main__':
    main()
