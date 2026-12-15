#!/usr/bin/env python3
"""Build one self-contained, X/Twitter-styled HTML from every data/YYYY-MM-DD.json.

Usage:  python3 build.py              -> writes <newest-date>.html next to this file
        python3 build.py -o out.html
"""
import argparse, glob, html, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
WEEK = "一二三四五六日"
EMOJI = {"體育": "⚽", "國際政治": "🌐", "政治": "🏛️", "國際": "🌐", "社會": "👥", "台灣": "🇹🇼",
         "娛樂": "🎬", "音樂": "🎵", "科技": "💻", "財經": "📈", "遊戲": "🎮", "動漫": "🎌",
         "生活": "☕", "AI": "🤖", "開發": "👩‍💻", "晶片": "🔲", "資安": "🔒", "雲端": "☁️", "開源": "🐧", "產業": "🏢", "政策": "🏛️", "開發工具": "🛠️", "健康": "🩺", "天氣": "⛅", "犯罪": "🚨", "迷因": "😂", "其他": "🔥"}
LOGO = ('<svg viewBox="0 0 24 24" aria-hidden="true" class="logo"><path fill="currentColor" d="M18.244 2.25h3.308'
        'l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 '
        '17.52h1.833L7.084 4.126H5.117z"/></svg>')
ICONS = {  # simple outline icons, decorative only (no fake counts)
 "reply": '<path d="M1.75 10c0-4.42 3.58-8 8-8h4.36c4.42 0 8.14 3.58 8.14 8 0 4.42-3.58 8-8 8H12l-5 3.5V18c-3-.9-5.25-4.1-5.25-8z"/>',
 "rt": '<path d="M4.5 3.88 0 8.06l1.36 1.47L3.5 7.54V16c0 2.2 1.8 4 4 4H13v-2H7.5c-1.1 0-2-.9-2-2V7.54l2.14 1.99L9 8.06 4.5 3.88zM16.5 6H11V4h5.5c2.2 0 4 1.8 4 4v8.46l2.14-1.99L24 15.94l-4.5 4.18-4.5-4.18 1.36-1.47 2.14 1.99V8c0-1.1-.9-2-2-2z" fill="currentColor" stroke="none"/>',
 "like": '<path d="M12 20.5s-8.5-5.1-8.5-11A4.75 4.75 0 0 1 12 6.6a4.75 4.75 0 0 1 8.5 2.9c0 5.9-8.5 11-8.5 11z"/>',
 "share": '<path d="M12 3v12M7 8l5-5 5 5M4 14v5a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"/>',
 "views": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
}
def icon(k):
    return (f'<span class="act {k}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">{ICONS[k]}</svg></span>')

CSS = r""":root{--bg:#000;--ink:#e7e9ea;--mute:#71767b;--line:#2f3336;--blue:#1d9bf0;--panel:#16181c;--hover:#080808}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;-webkit-text-size-adjust:100%}
a{color:inherit}
.app{display:grid;grid-template-columns:260px 600px 350px;justify-content:center;min-height:100vh}
.left{position:sticky;top:0;height:100vh;padding:8px 20px;display:flex;flex-direction:column;gap:6px;border-right:1px solid var(--line)}
.left .logo{width:34px;height:34px;margin:10px 8px 14px}
.brand{font-size:1.45rem;font-weight:800;padding:0 8px;margin:0 0 6px}
.navitem{display:flex;align-items:center;gap:14px;padding:11px 14px;border-radius:999px;font-size:1.15rem;cursor:pointer;border:0;background:none;color:var(--ink);text-align:left;font:inherit}
.navitem:hover{background:#181818}
.navitem.on{font-weight:800}
.datelist{display:flex;flex-direction:column;gap:2px;overflow:auto;padding-bottom:12px}
.datelist .navitem{font-size:1rem;padding:9px 14px}
.main{border-right:1px solid var(--line);min-width:0}
.top{position:sticky;top:0;z-index:5;background:rgba(0,0,0,.72);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.top .row{display:flex;align-items:center;gap:12px;padding:10px 16px}
.top .logo{width:26px;height:26px;display:none}
.top h1{font-size:1.25rem;margin:0;font-weight:800}
.top .sub{color:var(--mute);font-size:.82rem}
.top .ctrl{margin-left:auto;display:flex;gap:6px;align-items:center}
.top button,.top select{font:inherit;font-size:.88rem;color:var(--ink);background:#000;border:1px solid var(--line);border-radius:999px;padding:6px 12px;cursor:pointer}
.top button:disabled{opacity:.35;cursor:default}
.tabs{display:flex}
.tabs .tab{flex:1;text-align:center;padding:14px 0;color:var(--mute);font-weight:600;font-size:.95rem;background:none;border:0;border-radius:0;font-family:inherit;cursor:pointer}
.tabs .tab:hover{background:#181818}
.tabs .tab.on{color:var(--ink);position:relative;font-weight:800}
.tabs .tab.on:after{content:"";position:absolute;left:50%;bottom:0;transform:translateX(-50%);width:56px;height:4px;border-radius:2px;background:var(--blue)}
.day[hidden],.dayr[hidden],.pane[hidden]{display:none}
.divh{padding:14px 16px 10px;font-weight:800;font-size:1.05rem;border-bottom:1px solid var(--line)}
.av.ini{color:#fff;font-weight:800;font-size:1.1rem}
.co{border:1px solid;border-radius:999px;font-size:.7rem;padding:0 7px;margin-left:4px;font-weight:600}
.tx{white-space:pre-wrap;word-break:break-word;font-size:.96rem;line-height:1.5;margin:4px 0 8px}
.inl{color:var(--blue);text-decoration:none}.inl:hover{text-decoration:underline}
.zl{color:var(--blue);font-size:.72rem;font-weight:700;margin-right:8px}
.zh{background:#16181c;border:1px solid var(--line);border-radius:12px;padding:8px 12px;font-size:.9rem;color:#d6d9db;line-height:1.5}
.mx{display:flex;align-items:center;gap:2px;font-size:.82rem}
.mx .act{padding:4px}
.ag{padding:6px 16px 8px}.agh{font-size:.8rem;font-weight:700;margin-bottom:6px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font-size:.78rem;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:2px 9px;color:var(--ink)}
.chip:hover{background:#1d1f23}
.fbar{display:flex;gap:8px;overflow-x:auto;padding:10px 16px;border-bottom:1px solid var(--line);scrollbar-width:thin}
.fb{flex:0 0 auto;background:transparent;color:var(--ink);border:1px solid #536471;border-radius:999px;padding:4px 12px;font-size:.82rem;font-weight:700;cursor:pointer}
.fb.on{background:var(--ink);color:#000;border-color:var(--ink)}
.post.tweet[hidden]{display:none}
.role{color:var(--mute);font-size:.78rem;margin:2px 0 0}
.post{display:flex;gap:12px;padding:12px 16px;border-bottom:1px solid var(--line);transition:background .15s}
.post:hover{background:var(--hover)}
.av{flex:0 0 40px;height:40px;border-radius:50%;background:#202327;display:flex;align-items:center;justify-content:center;font-size:1.25rem}
.av.pin{background:var(--blue)}
.pb{min-width:0;flex:1}
.hd{display:flex;flex-wrap:wrap;align-items:center;gap:4px;font-size:.94rem;line-height:1.3}
.hd b{font-weight:700}
.hd .g{color:var(--mute)}
.badge{background:var(--blue);color:#fff;font-size:.7rem;font-weight:700;border-radius:4px;padding:1px 6px;margin-left:4px}
.pinned{color:var(--mute);font-size:.8rem;font-weight:700;margin:0 0 4px 52px;padding-top:10px}
.pt{font-weight:700;font-size:1.02rem;margin:4px 0 4px;line-height:1.45}
.ps{margin:0;font-size:.95rem;line-height:1.55;color:#d6d9db}
.tl{margin:4px 0 0;padding-left:1.2em;font-size:.95rem;line-height:1.6}
.acts{display:flex;align-items:center;justify-content:space-between;margin-top:10px;max-width:440px;color:var(--mute)}
.act svg{width:18px;height:18px;display:block}
.act{padding:6px;border-radius:50%}
.act.reply:hover,.act.share:hover{color:var(--blue)}
.act.rt:hover{color:#00ba7c}.act.like:hover{color:#f91880}
.btn{display:inline-block;background:var(--ink);color:#000;text-decoration:none;font-weight:700;font-size:.85rem;border-radius:999px;padding:6px 14px}
.btn:hover{background:#d7dbdc}
.right{padding:12px 24px;min-width:0;position:sticky;top:0;max-height:100vh;overflow-y:auto;scrollbar-width:thin}
.rbox{background:var(--panel);border-radius:16px;overflow:hidden;margin-bottom:16px;border:1px solid #16181c}
.rbox h2{font-size:1.25rem;font-weight:800;margin:0;padding:12px 16px}
.tr{display:block;padding:10px 16px;text-decoration:none;transition:background .15s}
.tr:hover{background:#1d1f23}
.tr .c{color:var(--mute);font-size:.78rem}
.tr .n{font-weight:700;font-size:.95rem;word-break:break-word}
.rnote{color:var(--mute);font-size:.78rem;padding:10px 16px 14px}
.empty{padding:30px 16px;color:var(--mute);text-align:center}
.foot{color:var(--mute);font-size:.78rem;padding:16px;line-height:1.6}
@media (max-width:1250px){.app{grid-template-columns:88px 600px 350px}.left{padding:8px 10px;align-items:center}.brand,.datelist,.left .lbl{display:none}}
@media (max-width:1050px){.app{grid-template-columns:600px}.left{display:none}.top .logo{display:block}.main{border-left:1px solid var(--line)}
 .right{padding:16px;border-top:1px solid var(--line);position:static;max-height:none;overflow:visible}}
@media (max-width:620px){.app{grid-template-columns:100%}.main{border-right:0;border-left:0}.top .row{flex-wrap:wrap}.top .ctrl{margin-left:0;width:100%}.top select{flex:1}
 .post{padding:12px}.right{padding:12px}.tabs .tab{font-size:.85rem;padding:12px 4px}}
"""

JS = r"""
(function(){
  var days=[].slice.call(document.querySelectorAll('.day'));
  var dates=days.map(function(d){return d.dataset.date;});   // newest first
  var sel=document.getElementById('sel'),prev=document.getElementById('prev'),next=document.getElementById('next');
  var rs=[].slice.call(document.querySelectorAll('.dayr'));
  var items=[].slice.call(document.querySelectorAll('.datelist .navitem'));
  function show(dt,push){
    var i=dates.indexOf(dt); if(i<0){i=0;dt=dates[0];}
    days.forEach(function(d,k){d.hidden=(k!==i);});
    rs.forEach(function(r){r.hidden=(r.dataset.date!==dt);});
    items.forEach(function(b){b.classList.toggle('on',b.dataset.date===dt);});
    sel.value=dt; prev.disabled=(i>=dates.length-1); next.disabled=(i<=0);
    document.title=days[i].dataset.title;
    if(push!==false && location.hash!==hashFor(dt, curTab)){history.replaceState(null,'',hashFor(dt, curTab));}
    window.scrollTo(0,0);
  }
  sel.addEventListener('change',function(){show(sel.value);});
  items.forEach(function(b){b.addEventListener('click',function(){show(b.dataset.date);});});
  prev.addEventListener('click',function(){var i=dates.indexOf(sel.value);if(i<dates.length-1)show(dates[i+1]);});
  next.addEventListener('click',function(){var i=dates.indexOf(sel.value);if(i>0)show(dates[i-1]);});
  window.addEventListener('hashchange',function(){var s=parseHash();tab(s.tab,false);show(s.dt,false);});
  document.addEventListener('keydown',function(e){if(e.target.tagName==='SELECT')return;if(e.key==='ArrowLeft')prev.click();if(e.key==='ArrowRight')next.click();});
  var TABS={tech:1,global:1,ai:1};
  var tabs=[].slice.call(document.querySelectorAll('.tab'));
  var curTab='tech';
  function hashFor(dt, tabName){
    return (tabName && tabName!=='tech') ? ('#'+dt+'/'+tabName) : ('#'+dt);
  }
  function parseHash(){
    var h=(location.hash||'').replace(/^#/,'');
    var q='';
    try{q=new URLSearchParams(location.search).get('tab')||'';}catch(_){}
    var dt=dates[0], tabName='tech';
    if(h){
      var parts=h.split('/');
      if(TABS[parts[0]] && parts.length===1){tabName=parts[0];}
      else {dt=parts[0]; if(parts[1]&&TABS[parts[1]]) tabName=parts[1];}
    }
    if(q && TABS[q]) tabName=q;
    return {dt:dt, tab:tabName};
  }
  function tab(name, push){
    if(!TABS[name]) name='tech';
    curTab=name;
    tabs.forEach(function(t){var on=t.dataset.tab===name;t.classList.toggle('on',on);t.setAttribute('aria-selected',on);});
    [].forEach.call(document.querySelectorAll('.pane'),function(p){p.hidden=(p.dataset.pane!==name);});
    if(push!==false){
      var want=hashFor(sel.value, curTab);
      if(location.hash!==want) history.replaceState(null,'',want);
    }
  }
  tabs.forEach(function(t){t.addEventListener('click',function(){tab(t.dataset.tab);window.scrollTo(0,0);});});
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('.fb'); if(!b)return;
    var bar=b.parentNode, k=b.dataset.co, pane=bar.parentNode;
    [].forEach.call(bar.querySelectorAll('.fb'),function(x){x.classList.toggle('on',x===b);});
    [].forEach.call(pane.querySelectorAll('.post.tweet'),function(p){p.hidden=!(k==='all'||p.dataset.company===k);});
  });
  var start=parseHash();
  tab(start.tab, false);
  show(start.dt, false);
  // Plain links work everywhere (also sandboxed iframes). Upgrade to a new tab only when popups are allowed.
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a.ext'); if(!a||e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey)return;
    var w=null; try{w=window.open(a.href,'_blank');}catch(_){w=null;}
    if(w){try{w.opener=null;}catch(_){} e.preventDefault();}
  });
})();
"""

e = lambda s: html.escape(str(s), quote=True)

def long_date(d):
    y, m, dd = map(int, d.split("-"))
    return f"{y} 年 {m} 月 {dd} 日 · 週{WEEK[date(y, m, dd).weekday()]}"

def short_label(d):
    y, m, dd = map(int, d.split("-"))
    return f"{m}/{dd}（{WEEK[date(y, m, dd).weekday()]}）"

def sort_topics(topics):
    """Hourly additions first (latest first_seen on top), then morning topics in file order."""
    idx = {id(t): i for i, t in enumerate(topics)}
    return sorted(topics, key=lambda t: (0 if t.get("is_new_hourly") else 1,
                                         "" if not t.get("is_new_hourly") else "".join(chr(0x10FFFF - ord(c)) for c in t.get("first_seen", "")),
                                         idx[id(t)]))

def acts():
    return f'<div class="acts">{icon("reply")}{icon("rt")}{icon("like")}{icon("share")}</div>'

def render_topic(t, d):
    cat = t.get("category") or "其他"
    emo = t.get("emoji") or EMOJI.get(cat, "🔥")
    new = '<span class="badge">新</span>' if t.get("is_new_hourly") else ""
    label = "每小時新增" if t.get("is_new_hourly") else "早報"
    return (f'<article class="post" id="{e(d)}-{e(t["id"])}"><div class="av" title="{e(cat)}">{e(emo)}</div><div class="pb">'
            f'<div class="hd"><b>{e(cat)}</b><span class="g">@x_trends · {e(t.get("first_seen",""))} · {label}</span>{new}</div>'
            f'<div class="pt">{e(t["name"])}</div><p class="ps">{e(t.get("summary",""))}</p>'
            f'{acts()}<a class="btn ext" href="{e(t["url"])}" rel="noopener noreferrer">在 X 上查看 ↗</a></div></article>')


COMPANY_COLOR = {"google": "#4285f4", "nvidia": "#76b900", "microsoft": "#00a4ef", "other": "#6e767d"}
COMPANIES = {}   # company_key -> {label, color}, from tech-accounts.json

def co_key(p, acc):
    k = p.get("company_key") or acc.get("company_key") or acc.get("category")
    if k: return k
    return re.sub(r"[^a-z0-9]+", "", (p.get("company") or "other").lower()) or "other"

def co_color(k):
    return (COMPANIES.get(k) or {}).get("color") or COMPANY_COLOR.get(k, "#6e767d")

def co_label(k, fallback=""):
    return (COMPANIES.get(k) or {}).get("label") or fallback or k

def load_accounts():
    p = os.path.join(HERE, "tech-accounts.json")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        j = json.load(f)
    COMPANIES.clear(); COMPANIES.update(j.get("companies", {}))
    return j.get("accounts", [])

ACCOUNTS = []

def num(n):
    n = int(n or 0)
    if n >= 100000000: return f"{n/100000000:.1f}".rstrip("0").rstrip(".") + " 億"
    if n >= 10000: return f"{n/10000:.1f}".rstrip("0").rstrip(".") + " 萬"
    return f"{n:,}"

def linkify(text):
    out = e(text)
    return re.sub(r'(https?://[^\s<]+)', lambda m: f'<a class="ext inl" href="{m.group(1)}" rel="noopener noreferrer">{m.group(1)}</a>', out)

def sort_posts(posts):
    return sorted(posts, key=lambda p: (0 if p.get("is_new_hourly") else 1,
                                        "" if not p.get("is_new_hourly") else "".join(chr(0x10FFFF - ord(c)) for c in p.get("first_seen", "")),
                                        -engagement(p)))

def engagement(p):
    """熱度分數：讚 + 2×轉推 + 2×引用 + 回覆（轉推欄位相容 retweet_count / repost_count）。"""
    m = p.get("public_metrics") or {}
    g = lambda k: int(m.get(k) or 0)
    return g("like_count") + 2 * (g("retweet_count") or g("repost_count")) + 2 * g("quote_count") + g("reply_count")

def mact(k, n):
    return f'<span class="mx">{icon(k)}<span>{num(n)}</span></span>'

def render_post(p, d):
    acc = next((a for a in ACCOUNTS if a["username"].lower() == p["username"].lower()), {})
    k = co_key(p, acc)
    color = co_color(k)
    role = p.get("role") or acc.get("note") or ""
    initial = (p.get("author_name") or p["username"]).strip()[:1].upper()
    m = p.get("public_metrics") or {}
    new = '<span class="badge">新</span>' if p.get("is_new_hourly") else ""
    co = f'<span class="co" style="border-color:{color};color:{color}">{e(p["company"])}</span>' if p.get("company") else ""
    t = p.get("created_at", "")
    views = f'<span class="mx">{icon("views")}<span>{num(m.get("impression_count"))}</span></span>' if m.get("impression_count") else icon("share")
    return (f'<article class="post tweet" data-company="{e(k)}" id="{e(d)}-p{e(p["id"])}"><div class="av ini" style="background:{color}">{e(initial)}</div><div class="pb">'
            f'<div class="hd"><b>{e(p.get("author_name") or p["username"])}</b><span class="g">@{e(p["username"])} · {e(t[5:].replace("-", "/"))}</span>{co}{new}</div>'
            + (f'<div class="role">{e(role)}</div>' if role else "")
            + f'<div class="tx">{linkify(p.get("text", ""))}</div>'
            + (f'<div class="zh"><span class="zl">繁中摘要</span>{e(p["summary"])}</div>' if p.get("summary") else "")
            + f'<div class="acts">{mact("reply", m.get("reply_count"))}{mact("rt", m.get("retweet_count", m.get("repost_count")))}{mact("like", m.get("like_count"))}{views}</div>'
            f'<a class="btn ext" href="{e(p["url"])}" rel="noopener noreferrer">在 X 上查看 ↗</a></div></article>')

def accounts_box():
    if not ACCOUNTS:
        return ""
    order = []
    for a in ACCOUNTS:
        k = co_key({}, a)
        if k not in order: order.append(k)
    rows = []
    for k in order:
        xs = [a for a in ACCOUNTS if co_key({}, a) == k]
        chips = "".join(f'<a class="chip ext" href="https://x.com/{e(a["username"])}" rel="noopener noreferrer" title="{e(a.get("note") or a.get("company",""))}">{e(a["name"])}</a>' for a in xs)
        rows.append(f'<div class="ag"><div class="agh" style="color:{co_color(k)}">{e(co_label(k, xs[0].get("company","")))} · {len(xs)}</div><div class="chips">{chips}</div></div>')
    return (f'<section class="rbox"><h2>追蹤中的帳號</h2>{"".join(rows)}'
            f'<div class="rnote">共 {len(ACCOUNTS)} 位熱門工程師／研究員（在職、前大廠、獨立都有；近兩週有原創貼文）</div></section>')

def filter_bar(posts):
    seen = []
    for p in posts:
        acc = next((a for a in ACCOUNTS if a["username"].lower() == p["username"].lower()), {})
        k = co_key(p, acc)
        if k not in [x[0] for x in seen]: seen.append((k, co_label(k, p.get("company", ""))))
    if len(seen) < 2: return ""
    cnt = lambda k: sum(1 for p in posts if co_key(p, next((a for a in ACCOUNTS if a["username"].lower() == p["username"].lower()), {})) == k)
    seen.sort(key=lambda x: (-cnt(x[0]), x[1]))
    btns = f'<button type="button" class="fb on" data-co="all">全部 {len(posts)}</button>' + "".join(
        f'<button type="button" class="fb" data-co="{e(k)}">{e(lab)} {cnt(k)}</button>' for k, lab in seen)
    return f'<div class="fbar" role="group" aria-label="依公司篩選">{btns}</div>'

def ai_metric(item, *keys):
    """Return the first present engagement number, or None if the pick has none."""
    m = item.get("public_metrics") or {}
    for k in keys:
        if k in m and m[k] is not None and m[k] != "":
            return int(m[k])
    for k in keys:
        if k in item and item[k] is not None and item[k] != "":
            return int(item[k])
    return None

def render_ai_item(p):
    username = p.get("username") or ""
    name = p.get("author_name") or username or "未知"
    initial = (name.strip()[:1].upper() if name.strip() else "A")
    likes = ai_metric(p, "like_count", "likes")
    rts = ai_metric(p, "repost_count", "retweet_count", "reposts")
    views = ai_metric(p, "view_count", "views", "impression_count")
    bits = []
    if likes is not None: bits.append(mact("like", likes))
    if rts is not None: bits.append(mact("rt", rts))
    if views is not None: bits.append(mact("views", views))
    acts_html = f'<div class="acts">{"".join(bits)}</div>' if bits else ""
    handle = f'<span class="g">@{e(username)}</span>' if username else ""
    return (f'<article class="post"><div class="av ini" style="background:#8b93ff">{e(initial)}</div><div class="pb">'
            f'<div class="hd"><b>{e(name)}</b>{handle}</div>'
            f'<p class="ps">{e(p.get("reason") or "")}</p>'
            f'{acts_html}<a class="btn ext" href="{e(p.get("url") or "#")}" rel="noopener noreferrer">在 X 上查看 ↗</a></div></article>')

def batch_sort_key(b):
    """Newest batch on top. Overnight consolidates sit at 08:00, under daytime hourly runs."""
    if (b.get("kind") or "") == "overnight":
        return "08:00"
    label = str(b.get("batch") or "")
    m = re.search(r"(\d{1,2}):(\d{2})", label)
    if m:
        return f"{int(m.group(1)):02d}:{m.group(2)}"
    return "00:00"

def render_ai_picks(d):
    batches = [b for b in (d.get("ai_picks") or []) if b.get("items")]
    if not batches:
        return '<div class="empty">這天還沒有 AI 爆紅精選。</div>'
    batches = sorted(batches, key=batch_sort_key, reverse=True)
    parts = []
    for b in batches:
        items = b.get("items") or []
        label = b.get("batch") or ""
        parts.append(f'<div class="divh">{e(label)} · {len(items)} 則</div>')
        parts.extend(render_ai_item(p) for p in items)
    return "".join(parts)

def render_day(d):
    dt = d["date"]
    topics = sort_topics(d.get("topics", []))
    tl = "".join(f"<li>{e(x)}</li>" for x in d.get("tldr", []))
    pin = ""
    if tl:
        pin = (f'<div class="pinned">📌 置頂</div><article class="post" style="padding-top:4px"><div class="av pin">⚡</div><div class="pb">'
               f'<div class="hd"><b>今日重點</b><span class="g">@x_trends · {e(long_date(dt))}</span></div>'
               f'<ol class="tl">{tl}</ol></div></article>')
    nnew = sum(1 for t in topics if t.get("is_new_hourly"))
    posts = "".join(render_topic(t, dt) for t in topics) or '<div class="empty">今天還沒有話題</div>'
    tt = sort_topics(d.get("tech_topics", []))
    tp = sort_posts(d.get("tech_posts", []))
    if tt or tp:
        tech = ""
        if tt:
            tech += f'<div class="divh">🔥 科技圈熱門話題 · {len(tt)}</div>' + "".join(render_topic(t, dt) for t in tt)
        if tp:
            tech += f'<div class="divh">🧑‍💻 工程師分享 · {len(tp)}</div>' + filter_bar(tp) + "".join(render_post(p, dt) for p in tp)
    else:
        tech = '<div class="empty">這天還沒有科技區資料，請切到「全球熱門」。</div>'
    ai = render_ai_picks(d)
    nai = sum(len(b.get("items") or []) for b in d.get("ai_picks") or [])
    trends = "".join(f'<a class="tr ext" href="{e(x["url"])}" rel="noopener noreferrer"><div class="c">{k} · 全球趨勢</div>'
                     f'<div class="n">{e(x["name"])}</div></a>' for k, x in enumerate(d.get("trends", []), 1))
    fetched = f'抓取時間：{e(d["trends_fetched_at"])}' if d.get("trends_fetched_at") else ""
    right = (f'<aside class="right dayr" data-date="{e(dt)}" hidden><section class="rbox"><h2>現正流行</h2>{trends or "<div class=empty>沒有趨勢資料</div>"}'
             f'<div class="rnote">全球趨勢（X 未提供台灣專屬趨勢榜）。{fetched}</div></section>'
             f'{accounts_box()}<div class="foot">本日全球 {len(topics)} 則（{nnew} 則每小時新增）、科技話題 {len(d.get("tech_topics", []))} 則、工程師分享 {len(d.get("tech_posts", []))} 則、AI 爆紅精選 {nai} 則。內容整理自 X 的新聞摘要與趨勢，摘要可能隨時間變動。</div></aside>')
    title = f"X 熱門話題 · {dt}"
    return (f'<div class="day" data-date="{e(dt)}" data-title="{e(title)}" hidden>{pin}'
            f'<div class="pane" data-pane="tech">{tech}</div>'
            f'<div class="pane" data-pane="global" hidden>{posts}</div>'
            f'<div class="pane" data-pane="ai" hidden>{ai}</div></div>', right)

def load_days(data_dir):
    days = []
    for p in sorted(glob.glob(os.path.join(data_dir, "*.json"))):
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}\.json", os.path.basename(p)):
            continue
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        d.setdefault("date", os.path.basename(p)[:-5])
        days.append(d)
    days.sort(key=lambda d: d["date"], reverse=True)
    return days

def build(days):
    global ACCOUNTS
    ACCOUNTS = load_accounts()
    opts = "".join(f'<option value="{e(d["date"])}">{e(d.get("label") or short_label(d["date"]))}</option>' for d in days)
    dl = "".join(f'<button class="navitem" type="button" data-date="{e(d["date"])}">📅 {e(d.get("label") or short_label(d["date"]))}</button>' for d in days)
    left = (f'<nav class="left">{LOGO}<div class="brand">X 熱門話題</div>'
            f'<div class="navitem on">🏠 <span class="lbl">首頁</span></div><div class="navitem">🔍 <span class="lbl">探索</span></div>'
            f'<div class="datelist">{dl}</div></nav>')
    top = (f'<div class="top"><div class="row">{LOGO}<div><h1>X 熱門話題</h1><div class="sub">每天 08:00 早報 · 每小時追加新話題</div></div>'
           f'<div class="ctrl"><button id="prev" type="button" aria-label="前一天">◀</button>'
           f'<select id="sel" aria-label="選擇日期">{opts}</select>'
           f'<button id="next" type="button" aria-label="後一天">▶</button></div></div>'
           f'<div class="tabs" role="tablist"><button type="button" class="tab on" data-tab="tech" role="tab">科技圈</button>'
           f'<button type="button" class="tab" data-tab="global" role="tab">全球熱門</button>'
           f'<button type="button" class="tab" data-tab="ai" role="tab">AI 爆紅精選</button></div></div>')
    parts = [render_day(d) for d in days]
    body = "".join(p[0] for p in parts).replace(" hidden>", ">", 1)   # newest visible without JS
    rights = "".join(p[1] for p in parts).replace(" hidden>", ">", 1)
    return ('<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark">'
            f'<title>X 熱門話題 · {e(days[0]["date"])}</title><style>{CSS}</style></head>'
            f'<body><div class="app">{left}<main class="main">{top}{body}</main><div class="rightslot">{rights}</div></div>'
            f'<script>{JS}</script></body></html>')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(HERE, "data"))
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    days = load_days(a.data)
    if not days:
        sys.exit("no data/*.json found")
    out = a.out or os.path.join(HERE, f'{days[0]["date"]}.html')
    with open(out, "w", encoding="utf-8") as f:
        f.write(build(days))
    print(f"wrote {out}  ({len(days)} days: {', '.join(d['date'] for d in days)})")

if __name__ == "__main__":
    main()
