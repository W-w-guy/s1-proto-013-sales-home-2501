# -*- coding: utf-8 -*-
"""服务端渲染看板 HTML：6 张指标卡、今日任务、SLA 预警、公海提醒、环形图、快捷按钮、状态帧。

★ 全部服务端渲染：平台预检不跑 JS，只有写在 HTML 里的内容它读得到。
JS 只做交互（切换时间范围、勾选任务、点卡跳占位页、切状态帧）。
★ 单卡报错帧里，另外 5 张卡正常值必须同时渲染出来 —— 只渲染「报错」看不出一张坏不影响其他。
"""
import json

import engine as E


def esc(x):
    return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


CSS = """
*{box-sizing:border-box}body{margin:0;font:13px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;
color:#1f2329;background:#f3f4f6}
.wrap{padding:16px;width:1440px}
.hd{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px}
.hd h1{margin:0;font-size:18px}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.pill{padding:3px 12px;border:1px solid #dcdfe6;border-radius:14px;font-size:12px;cursor:pointer;background:#fff}
.pill.on{background:#e8f3ff;border-color:#1668dc;color:#1668dc}
.cards{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-bottom:14px}
.card{background:#fff;border:1px solid #eceef1;border-radius:8px;padding:12px}
.card .lb{color:#646a73;font-size:12px}
.card .vl{font-size:22px;font-weight:600;margin:4px 0}
.card .un{font-size:12px;color:#646a73;margin-left:2px;font-weight:400}
.delta{font-size:12px}
.delta.up{color:#0f9d58}.delta.down{color:#d4380d}.delta.flat{color:#646a73}
.card.err{border-color:#d4380d;background:#fff7f5}
.card.err .vl{color:#d4380d;font-size:14px}
.grid2{display:grid;grid-template-columns:1fr 380px;gap:14px}
.panel{background:#fff;border:1px solid #eceef1;border-radius:8px;padding:14px;margin-bottom:14px}
.panel h3{margin:0 0 10px;font-size:14px}
.tbl{width:100%;border-collapse:collapse}
.tbl th,.tbl td{border-bottom:1px solid #eceef1;padding:7px 6px;text-align:left;font-size:12px}
.tbl th{color:#646a73;font-weight:500;background:#fafbfc}
.overdue{color:#d4380d;font-weight:600}
.soon{color:#d46b08}
.ok{color:#0f9d58}
.tag{display:inline-block;padding:1px 8px;border-radius:10px;background:#f2f3f5;font-size:12px;margin-right:6px}
.btn{display:inline-block;padding:4px 12px;border:1px solid #dcdfe6;border-radius:6px;background:#fff;
cursor:pointer;font-size:12px}
.btn.primary{background:#1668dc;border-color:#1668dc;color:#fff}
.frame{display:none;margin-top:12px;border:1px dashed #dcdfe6;border-radius:8px;padding:12px;background:#fff}
.frame.on{display:block}
.empty{color:#646a73;padding:16px 0}
.ring{display:flex;align-items:center;gap:14px}
.ring .num{font-size:26px;font-weight:600}
.err{color:#d4380d}
.sk{background:#eceef1;border-radius:4px;height:14px;margin:6px 0}
"""

SCRIPT = """
(function(){
  var D = window.__DATA__ || {};
  // 时间范围切换：切换后指标条与卡片保留（数据为原型常量），但状态写入 body 便于断言
  var pills = Array.prototype.slice.call(document.querySelectorAll('[data-range]'));
  pills.forEach(function(b){ b.addEventListener('click', function(){
    pills.forEach(function(x){x.classList.remove('on');}); b.classList.add('on');
    document.body.setAttribute('data-range', b.getAttribute('data-range'));
  });});
  // 勾选任务完成
  var boxes = Array.prototype.slice.call(document.querySelectorAll('[data-task-idx]'));
  boxes.forEach(function(c){ c.addEventListener('change', function(){
    var idx = c.getAttribute('data-task-idx');
    var row = document.querySelector('[data-task-row="'+idx+'"]');
    if(row){ row.setAttribute('data-done', c.checked ? '1':'0'); }
    var done = document.querySelectorAll('[data-done="1"]').length;
    document.body.setAttribute('data-tasks-done', String(done));
  });});
  // 点指标卡跳占位页
  Array.prototype.slice.call(document.querySelectorAll('[data-card]')).forEach(function(el){
    el.addEventListener('click', function(){
      var k = el.getAttribute('data-card');
      var p = document.getElementById('placeholder');
      p.textContent = '跳转到对应列表占位页：' + (D.card_links[k]||k);
      p.setAttribute('data-jumped', k);
    });
  });
  // 状态帧切换
  Array.prototype.slice.call(document.querySelectorAll('[data-state]')).forEach(function(b){
    b.addEventListener('click', function(){
      Array.prototype.slice.call(document.querySelectorAll('[data-state]')).forEach(function(x){x.classList.remove('on');});
      b.classList.add('on');
      Array.prototype.slice.call(document.querySelectorAll('.frame')).forEach(function(f){f.classList.remove('on');});
      var t = document.getElementById('frame-'+b.getAttribute('data-state'));
      if(t) t.classList.add('on');
    });
  });
})();
"""


def card_html(card, state="normal"):
    key, label, unit, cur, prev = card
    if state == "error":
        return ('<div class="card err" data-card="%s" data-card-state="error">'
                '<div class="lb">%s</div><div class="vl">加载失败</div>'
                '<div class="err">该指标获取失败，其余指标不受影响</div></div>'
                % (esc(key), esc(label)))
    d, txt = E.pct(cur, prev)
    arrow = {"up": "↑", "down": "↓", "flat": "→"}[d]
    return ('<div class="card" data-card="%s" data-card-state="normal">'
            '<div class="lb">%s</div>'
            '<div class="vl">%s<span class="un">%s</span></div>'
            '<div class="delta %s" data-delta="%s">%s %s</div></div>'
            % (esc(key), esc(label), esc(E.display_value(card)), esc(unit), d, d, arrow, esc(txt)))


def cards_html(err_key=None):
    out = []
    for c in E.CARDS:
        out.append(card_html(c, "error" if c[0] == err_key else "normal"))
    return "".join(out)


def tasks_html():
    rows = []
    for i, t in enumerate(E.tasks_sorted()):
        rows.append('<tr data-task-row="%d" data-done="0" data-kind="%s">'
                    '<td><input type="checkbox" data-task-idx="%d"></td>'
                    '<td><span class="tag">%s</span></td><td>%s</td><td>%s</td></tr>'
                    % (i, esc(t["kind"]), i, esc(t["kind"]), esc(t["at"]), esc(t["text"])))
    return ('<table class="tbl" id="taskTable"><thead><tr><th></th><th>类型</th><th>时间</th>'
            '<th>内容</th></tr></thead><tbody>%s</tbody></table>' % "".join(rows))


def sla_html():
    rows = []
    for x in E.SLA_LEADS:
        st = E.sla_state(x["remain"])
        cls = {"overdue": "overdue", "soon": "soon", "normal": "ok"}[st]
        mark = "超时" if st == "overdue" else "未超时"
        rows.append('<tr data-sla="%s" data-sla-state="%s">'
                    '<td>%s</td><td class="%s">%s</td><td class="%s">%s</td></tr>'
                    % (esc(x["id"]), st, esc(x["company"]), cls, esc(E.sla_text(x["remain"])),
                       cls, mark))
    return ('<table class="tbl" id="slaTable"><thead><tr><th>线索</th><th>首次响应</th>'
            '<th>状态</th></tr></thead><tbody>%s</tbody></table>' % "".join(rows))


def sea_html():
    rows = "".join('<tr data-sea="%s"><td>%s</td><td>%d 天</td></tr>'
                   % (esc(x["company"]), esc(x["company"]), x["days_left"]) for x in E.SEA_WARN)
    return ('<table class="tbl" id="seaTable"><thead><tr><th>企业</th><th>距回收</th></tr></thead>'
            '<tbody>%s</tbody></table>' % rows)


def ring_html():
    r = E.target_rate()
    return ('<div class="ring" id="targetRing" data-rate="%.1f" data-target="%.0f">'
            '<svg width="88" height="88" viewBox="0 0 88 88">'
            '<circle cx="44" cy="44" r="36" fill="none" stroke="#eceef1" stroke-width="10"/>'
            '<circle cx="44" cy="44" r="36" fill="none" stroke="#1668dc" stroke-width="10" '
            'stroke-dasharray="%.1f 226.2" transform="rotate(-90 44 44)"/></svg>'
            '<div><div class="num">%.1f%%</div><div class="lb">%s（目标 %.0f 平方米）</div></div></div>'
            % (r, E.TARGET_AREA, 226.2 * r / 100.0, r, esc(E.TARGET_LABEL), E.TARGET_AREA))


def frames():
    out = []
    # 1) 新入职业务员无数据空态
    out.append('<div class="frame" id="frame-newbie" data-frame="newbie">'
               '<h4>%s</h4><p class="empty">还没有属于你的线索与商机。可以先用右侧快捷按钮建一条线索。</p>'
               '<p>%s</p></div>'
               % (esc(E.STATE_FRAMES[0][1]),
                  " ".join('<button class="btn primary">%s</button>' % esc(a) for a in E.QUICK_ACTIONS[:1])))
    # 2) 指标加载骨架
    sk = "".join('<div class="card"><div class="sk" style="width:60%%"></div>'
                 '<div class="sk" style="width:80%%;height:22px"></div></div>' for _ in E.CARDS)
    out.append('<div class="frame" id="frame-loading" data-frame="loading">'
               '<h4>%s</h4><div class="cards">%s</div></div>'
               % (esc(E.STATE_FRAMES[1][1]), sk))
    # 3) 单张指标卡报错：其余 5 张必须正常
    out.append('<div class="frame" id="frame-card_error" data-frame="card_error">'
               '<h4>%s</h4><div class="cards">%s</div>'
               '<p class="lb">报错的是 %s，其余 5 张正常显示。</p></div>'
               % (esc(E.STATE_FRAMES[2][1]), cards_html(E.ERROR_CARD_KEY), esc(E.ERROR_CARD_KEY)))
    # 4) 整页报错
    out.append('<div class="frame" id="frame-page_error" data-frame="page_error">'
               '<h4>%s</h4><p class="err">看板加载失败：服务暂时不可用（错误码 BOARD_UNAVAILABLE）。</p>'
               '<p><button class="btn primary">重新加载</button></p></div>'
               % esc(E.STATE_FRAMES[3][1]))
    return "".join(out)


def render(range_=None):
    range_ = range_ or E.RANGE_DEFAULT
    pills = "".join('<button class="pill%s" data-range="%s">%s</button>'
                    % (" on" if r == range_ else "", r, esc(r)) for r in E.RANGES)
    quick = "".join('<button class="btn primary" data-quick="%s">%s</button>'
                    % (esc(a), esc(a)) for a in E.QUICK_ACTIONS)
    state_pills = "".join('<button class="pill" data-state="%s">%s</button>' % (sid, esc(lbl))
                          for sid, lbl in E.STATE_FRAMES)
    data = {
        "page_id": E.PAGE_ID, "path": E.PAGE_PATH,
        "card_links": {k: "/sales/%s" % k for k in E.CARD_KEYS},
        "ranges": E.RANGES, "range_default": E.RANGE_DEFAULT,
        "quick_actions": E.QUICK_ACTIONS,
    }
    body = """
<div class="wrap" id="board" data-page="%s" data-path="%s" data-range="%s">
  <div class="hd"><h1>业务看板</h1><div>%s</div></div>
  <div class="bar">时间范围：%s</div>
  <div class="cards" id="cardRow">%s</div>
  <div class="grid2">
    <div>
      <div class="panel"><h3>今日任务</h3>%s</div>
      <div class="panel"><h3>SLA 预警（首次响应）</h3>%s</div>
    </div>
    <div>
      <div class="panel"><h3>本月目标</h3>%s</div>
      <div class="panel"><h3>即将回收到公海</h3>%s</div>
      <div class="panel"><h3>快捷操作</h3>%s</div>
      <p id="placeholder" class="lb"></p>
    </div>
  </div>
  <div class="panel"><h3>状态帧</h3><div class="bar">%s</div>%s</div>
</div>
""" % (esc(E.PAGE_ID), esc(E.PAGE_PATH), esc(range_), quick, pills,
        cards_html(), tasks_html(), sla_html(), ring_html(), sea_html(), quick,
        state_pills, frames())
    return PAGE_TPL % (CSS, body, json.dumps(data, ensure_ascii=False), SCRIPT)


PAGE_TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>业务员首页看板原型 · SL-HOME</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>%s</style></head>
<body data-range="本月" data-tasks-done="0">
%s
<script>window.__DATA__ = %s;</script>
<script>%s</script>
</body></html>
"""
