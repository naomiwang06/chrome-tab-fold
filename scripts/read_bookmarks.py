#!/usr/bin/env python3
"""從 Chrome 書籤讀出「將所有分頁加入書籤」存下的分頁（唯讀）。Windows 和 Mac 都能用。

  python -I read_bookmarks.py --list                     列出最近建立的書籤資料夾
  python -I read_bookmarks.py --folder 大掃除 --out tabs.tsv   讀出名稱含「大掃除」的資料夾
  --html 書籤.html   改讀從書籤管理員「匯出書籤」的檔案（書籤檔被加密、讀不到時用），可搭配 --list 或 --folder
  [--profile "Profile 1"]  只看某個 Chrome 帳號    [--chrome 目錄]  自訂 Chrome 資料位置

輸出欄位和 list_tabs.sh 相同：資料夾名 <Tab> 空白 <Tab> 標題 <Tab> 網址
"""
import argparse, datetime, glob, json, os, sys
from html.parser import HTMLParser

for s in (sys.stdout, sys.stderr):
    try: s.reconfigure(encoding='utf-8', errors='replace')
    except Exception: pass

def default_dir():
    if sys.platform == 'win32':
        return os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Google', 'Chrome', 'User Data')
    if sys.platform == 'darwin':
        return os.path.expanduser('~/Library/Application Support/Google/Chrome')
    return os.path.expanduser('~/.config/google-chrome')

def clean(s):
    return ' '.join((s or '').split())

def urls_in(node):
    for c in node.get('children', []):
        if c.get('type') == 'url':
            yield clean(c.get('name')), c.get('url', '')
        else:
            yield from urls_in(c)

def folders(node):
    for c in node.get('children', []):
        if c.get('type') == 'folder':
            yield c
            yield from folders(c)

class Exported(HTMLParser):
    """把匯出的書籤 HTML 轉成和 Chrome 書籤檔一樣的樹。"""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = {'type': 'folder', 'name': '', 'children': []}
        self.stack, self.next, self.cur = [self.root], None, None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'h3':
            sec = a.get('add_date') or '0'
            self.cur = {'type': 'folder', 'name': '', 'children': [], 'date_added': (int(sec) + 11644473600) * 10**6 if sec.isdigit() else 0}
            self.stack[-1]['children'].append(self.cur); self.next = self.cur
        elif tag == 'a':
            self.cur = {'type': 'url', 'name': '', 'url': a.get('href') or ''}
            self.stack[-1]['children'].append(self.cur)
        elif tag == 'dl':
            self.stack.append(self.next or self.stack[-1]); self.next = None
    def handle_endtag(self, tag):
        if tag in ('h3', 'a'): self.cur = None
        elif tag == 'dl' and len(self.stack) > 1: self.stack.pop()
    def handle_data(self, d):
        if self.cur is not None: self.cur['name'] += d

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true'); ap.add_argument('--folder', action='append', default=[])
    ap.add_argument('--out'); ap.add_argument('--html'); ap.add_argument('--profile'); ap.add_argument('--chrome', default=default_dir())
    a = ap.parse_args()
    if not a.list and not (a.folder and a.out):
        ap.error('請用 --list，或同時給 --folder 和 --out')
    found, locked = [], False
    if a.html:
        p = Exported()
        with open(a.html, encoding='utf-8') as h:
            p.feed(h.read())
        found = [(int(x.get('date_added') or 0), '匯出檔', x) for x in folders(p.root)]
    elif not os.path.isdir(a.chrome):
        sys.exit(f'找不到 Chrome 資料夾：{a.chrome}')
    for prof in [] if a.html else sorted(glob.glob(os.path.join(glob.escape(a.chrome), '*'))):
        name = os.path.basename(prof)
        if a.profile and name != a.profile:
            continue
        for plain, enc in (('Bookmarks', 'EncryptedBookmarks2'), ('AccountBookmarks', 'EncryptedAccountBookmarks2')):
            p1, p2 = os.path.join(prof, plain), os.path.join(prof, enc)
            if os.path.isfile(p2) and (not os.path.isfile(p1) or os.path.getmtime(p2) > os.path.getmtime(p1) + 60):
                locked = True
        for fn in ('Bookmarks', 'AccountBookmarks'):  # 後者是登入 Google 帳號後的書籤
            f = os.path.join(prof, fn)
            if not os.path.isfile(f):
                continue
            try:
                with open(f, encoding='utf-8') as h:
                    roots = json.load(h).get('roots', {})
            except (OSError, ValueError) as e:
                print(f'讀不到 {f}：{e}', file=sys.stderr); continue
            for r in roots.values():
                if isinstance(r, dict):
                    found += [(int(x.get('date_added') or 0), name, x) for x in folders(r)]
    if locked:
        print('注意：這台電腦的 Chrome 有加密的書籤檔，下面的內容可能不是最新的。找不到剛存的資料夾時，請改用「匯出書籤」加 --html。')
    found.sort(key=lambda x: -x[0])
    if a.list:
        for ts, prof, x in found[:20]:
            d = datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(microseconds=ts)
            print(f"{d.astimezone():%Y-%m-%d %H:%M}  [{prof}] {clean(x.get('name'))}（{sum(1 for _ in urls_in(x))} 個）")
        if not found: print('沒有書籤資料夾')
        return
    n, done = 0, set()
    lines = []
    for ts, prof, x in found:
        if id(x) in done or not any(k in clean(x.get('name')) for k in a.folder):
            continue
        done.update(id(y) for y in folders(x))  # 子資料夾已經包含在內，不重複算
        rows = [(t, u) for t, u in urls_in(x) if u.startswith(('http://', 'https://'))]
        print(f"讀取 [{prof}] {clean(x.get('name'))}：{len(rows)} 個分頁"); n += len(rows)
        lines += [f"{clean(x.get('name'))}\t\t{t}\t{u}" for t, u in rows]
    if not n:
        sys.exit('沒有讀到分頁。剛存好的書籤要等幾秒才會寫進檔案，等一下再試；或用 --list 看資料夾名稱；還是沒有，就從書籤管理員匯出書籤，改用 --html。')
    with open(a.out, 'w', encoding='utf-8', newline='\n') as h:
        h.write('\n'.join(lines) + '\n')
    print(f'共 {n} 個分頁（含重複開的），存到 {a.out}')

if __name__ == '__main__':
    main()
