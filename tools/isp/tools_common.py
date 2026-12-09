#!/usr/bin/env python3
"""Общий каркас инструментов бюро: стиль калькулятора ТЭП, верхняя панель со ссылками, сборка и шифрование.
Каждый инструмент = отдельный gen_*.py, который вызывает run(). Пароль только через ISP_PASS, как у gen_tep.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_isp as G
import gen_tep as T

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "..", "corp")

# Список инструментов для верхней панели. slug = имя файла в corp/
TOOLS = [
    ("tep", "Калькулятор ТЭП"),
    ("sverka", "Сверка ТЗ и ТЭП"),
    ("econ", "Экономика"),
    ("zapiska", "Записка"),
    ("mini", "Мини-инструменты"),
    ("extract", "Данные из PDF"),
]

EXTRA = r"""
.t-nav{display:flex;gap:4px;margin-left:auto}
.t-nav a{flex:none;height:30px;display:inline-flex;align-items:center;padding:0 10px;border-radius:8px;font:600 12.5px/1 var(--sans);color:var(--ink);text-decoration:none;border:1px solid transparent}
.t-nav a:hover{border-color:#c9c2b2;background:#fff}
.t-nav a.on{background:var(--ink);color:var(--paper)}
.t-tabs{display:flex;gap:6px;flex-wrap:wrap;margin:14px 0 0}
.t-tabs button{height:34px;padding:0 14px;border:1px solid #c9c2b2;border-radius:8px;background:#fff;color:var(--ink);font:700 13px/1 var(--sans);cursor:pointer}
.t-tabs button.on{background:var(--ink);border-color:var(--ink);color:var(--paper)}
.t-pane{display:none}.t-pane.on{display:block}
.t-ta{width:100%;min-height:180px;padding:12px;border:1px solid #d6cfbd;border-radius:8px;background:#FFFBE3;color:var(--ink);font:500 14px/1.5 var(--sans);resize:vertical}
.t-ta:focus{outline:0;border-color:var(--cobalt);box-shadow:0 0 0 3px rgba(30,60,200,.18);background:#fff}
.t-tbl{width:100%;border-collapse:collapse;font-size:13.5px}
.t-tbl th{font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--gray);text-align:right;padding:6px 8px;border-bottom:1px solid #d9d3c6}
.t-tbl th:first-child,.t-tbl td:first-child{text-align:left}
.t-tbl td{padding:7px 8px;border-bottom:1px solid #eee9de;text-align:right;font-variant-numeric:tabular-nums;vertical-align:middle}
.t-tbl tr:last-child td{border-bottom:0}
.t-tbl .t-in{height:34px;font-size:14px}
.t-tbl td.bad{background:var(--blush)}
.t-tbl td.good{background:#E7F2E3}
.t-sc{overflow-x:auto}
.t-chip{display:inline-block;margin:2px 4px 2px 0;padding:3px 8px;border:1px solid #c9c2b2;border-radius:999px;background:#fff;font:600 12px/1.3 var(--sans);cursor:pointer;color:var(--ink)}
.t-chip:hover{background:var(--cobalt);border-color:var(--cobalt);color:#fff}
.t-note{padding:10px 14px;border:1px dashed #c9c2b2;border-radius:10px;font-size:13px;color:var(--muted);margin:10px 0}
.t-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0 0}
.t-ok{color:#2E7D32;font-weight:700}
pre.t-pre{white-space:pre-wrap;margin:0;padding:12px;background:#F6F4F0;border:1px solid #e4dfd2;border-radius:8px;font:500 13px/1.5 var(--sans)}
.t-two.c2{grid-template-columns:repeat(2,minmax(0,1fr))}
.t-r.w3{grid-template-columns:minmax(0,1.2fr) minmax(0,1.5fr) minmax(0,1.5fr)}
.t-r.w2{grid-template-columns:minmax(0,1fr) minmax(0,1.6fr)}
@media(max-width:640px){.t-nav{display:none}.t-two.c2{grid-template-columns:1fr}.t-r.w3,.t-r.w2{grid-template-columns:1fr}}
"""

def nav(slug):
    return '<span class="t-nav">' + "".join(
        '<a href="/corp/%s"%s>%s</a>' % (s, ' class="on"' if s == slug else "", n) for s, n in TOOLS) + "</span>"

def page(slug, title, body, js, css=""):
    return ('<!DOCTYPE html>\n<html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="robots" content="noindex, nofollow, noarchive"><meta name="color-scheme" content="light"><meta name="theme-color" content="#F6F4F0">'
            '<title>%s · ИСП</title><link rel="icon" type="image/x-icon" href="/favicon.ico">'
            '<style>%s</style></head><body>%s<script>%s</script></body></html>\n') % (
            title, T.CSS + T.EXTRA + EXTRA + css, body, js)

COMMON_JS = r"""
function $(i){return document.getElementById(i);}
function num(s){if(s==null)return NaN;s=String(s).replace(/\s| /g,'').replace(',','.');if(s==='')return NaN;var v=parseFloat(s);return isFinite(v)?v:NaN;}
function fmt(v,d){if(!isFinite(v))return '—';return v.toLocaleString('ru-RU',{minimumFractionDigits:d,maximumFractionDigits:d});}
function dlText(name,text,type){var b=new Blob([text],{type:type||'text/plain;charset=utf-8'});var u=URL.createObjectURL(b);var a=document.createElement('a');a.href=u;a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(u);a.remove();},500);}
function copyText(t,btn,label){function ok(){if(btn){btn.textContent='Скопировано';setTimeout(function(){btn.textContent=label;},1600);}}
  if(navigator.clipboard)navigator.clipboard.writeText(t).then(ok);else{var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');ok();}catch(e){}ta.remove();}}
function lsGet(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}}
function lsSet(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true;}catch(e){return false;}}
function tabs(){var bs=document.querySelectorAll('.t-tabs button');bs.forEach(function(b){b.onclick=function(){bs.forEach(function(x){x.classList.remove('on');});b.classList.add('on');document.querySelectorAll('.t-pane').forEach(function(p){p.classList.toggle('on',p.id===b.dataset.p);});};});}
"""

def run(slug, title, bar_title, build_fn):
    """build_fn() -> plain html. Без ISP_PASS или с --plain пишет /tmp/<slug>_plain.html, иначе corp/<slug>.html под паролем."""
    G.SHELL = (G.SHELL.replace("ИСП × AI2ARCH — методическое пособие", title + " · ИСП")
                      .replace("Методическое пособие", bar_title))
    plain = build_fn()
    pw = os.environ.get("ISP_PASS")
    if "--plain" in sys.argv or not pw:
        p = "/tmp/%s_plain.html" % slug
        open(p, "w", encoding="utf-8").write(plain); print("plain ->", p)
    else:
        out = os.path.join(OUTDIR, slug + ".html")
        open(out, "w", encoding="utf-8").write(G.encrypt(plain, pw)); print("ok (encrypted)", out, os.path.getsize(out))
