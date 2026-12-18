# -*- coding: utf-8 -*-
"""服务端渲染看板 HTML：6 张指标卡、今日任务、SLA 预警、公海提醒、环形图、快捷按钮、状态帧。

★ 全部服务端渲染：平台预检不跑 JS，只有写在 HTML 里的内容它读得到。
JS 只做交互（勾选任务、切状态帧、快捷按钮占位提示）。
导航类交互一律用真 <a href>：指标卡 → 各自列表占位页；SLA 线索 → 线索详情占位页；
时间范围胶囊 → 对应范围画板（三种范围各自一套数值，见 engine.RANGE_DATA）。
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
.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;align-items:center}
.pill{padding:3px 12px;border:1px solid #dcdfe6;border-radius:14px;font-size:12px;cursor:pointer;background:#fff;
text-decoration:none;color:#1f2329}
.pill.on{background:#e8f3ff;border-color:#1668dc;color:#1668dc}
.cards{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-bottom:14px}
.card{background:#fff;border:1px solid #eceef1;border-radius:8px;padding:12px;display:block;
text-decoration:none;color:inherit}
.card:hover{border-color:#1668dc}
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
a.link{color:#1668dc;text-decoration:none}
a.link:hover{text-decoration:underline}
"""

SCRIPT = """
(function(){
  var D = window.__DATA__ || {};
  // 勾选任务完成
  var boxes = Array.prototype.slice.call(document.querySelectorAll('[data-task-idx]'));
  boxes.forEach(function(c){ c.addEventListener('change', function(){
    var idx = c.getAttribute('data-task-idx');
    var row = document.querySelector('[data-task-row="'+idx+'"]');
    if(row){ row.setAttribute('data-done', c.checked ? '1':'0'); }
    var done = document.querySelectorAll('[data-task-row][data-done="1"]').length;
    document.body.setAttribute('data-tasks-done', String(done));
  });});
  // 状态帧切换
  Array.prototype.slice.call(document.querySelectorAll('[data-state]')).forEach(function(b){
    b.addEventListener('click', function(){
      Array.prototype.slice.call(document.querySelectorAll('[data-state]')).forEach(function(x){x.classList.remove('on');});
      b.classList.add('on');
      Array.prototype.slice.call(document.querySelectorAll('.frame')).forEach(function(f){f.classList.remove('on');});
      var t = document.getElementById('frame-'+b.getAttribute('data-state'));
      if(t) t.classList.add('on');
      document.body.setAttribute('data-frame-shown', b.getAttribute('data-state'));
    });
  });
  // 快捷按钮：原型内占位提示，不发起请求
  Array.prototype.slice.call(document.querySelectorAll('[data-quick]')).forEach(function(b){
    b.addEventListener('click', function(){
      var p = document.getElementById('placeholder');
      if(p){ p.textContent = '原型占位：' + b.getAttribute('data-quick') + '（不发起任何请求）'; }
      document.body.setAttribute('data-quick-clicked', b.getAttribute('data-quick'));
    });
  });
})();
"""


def card_html(card, state="normal", range_=None):
    key, label, unit, cur, prev = card
    if state == "error":
        return ('<div class="card err" data-card="%s" data-card-state="error">'
                '<div class="lb">%s</div><div class="vl">加载失败</div>'
                '<div class="err">该指标获取失败，其余指标不受影响</div></div>'
                % (esc(key), esc(label)))
    d, txt = E.pct(cur, prev)
    arrow = {"up": "↑", "down": "↓", "flat": "→"}[d]
    return ('<a class="card" href="%s" data-card="%s" data-card-state="normal">'
            '<div class="lb">%s</div>'
            '<div class="vl">%s<span class="un">%s</span></div>'
            '<div class="delta %s" data-delta="%s">%s %s</div></a>'
            % (esc(E.list_file(key)), esc(key), esc(label), esc(E.display_value(card)),
               esc(unit), d, d, arrow, esc(txt)))


def cards_html(err_key=None, range_=None):
    out = []
    for c in E.cards_for(range_ or E.RANGE_DEFAULT):
        out.append(card_html(c, "error" if c[0] == err_key else "normal", range_))
    return "".join(out)


def skeleton_cards():
    return "".join('<div class="card" data-skeleton="1">'
                   '<div class="sk" style="width:60%"></div>'
                   '<div class="sk" style="width:80%;height:22px"></div></div>'
                   for _ in E.CARDS)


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
                    '<td><a class="link" href="%s" data-sla-link="%s">%s</a></td>'
                    '<td>%s</td><td class="%s">%s</td><td class="%s">%s</td></tr>'
                    % (esc(x["id"]), st, esc(E.lead_file(x["id"])), esc(x["id"]), esc(x["id"]),
                       esc(x["company"]), cls, esc(E.sla_text(x["remain"])), cls, mark))
    return ('<table class="tbl" id="slaTable"><thead><tr><th>线索</th><th>企业</th><th>首次响应</th>'
            '<th>状态</th></tr></thead><tbody>%s</tbody></table>' % "".join(rows))


def sea_html():
    rows = "".join('<tr data-sea="%s"><td>%s</td><td>%d 天</td></tr>'
                   % (esc(x["company"]), esc(x["company"]), x["days_left"]) for x in E.SEA_WARN)
    return ('<table class="tbl" id="seaTable"><thead><tr><th>企业</th><th>距回收</th></tr></thead>'
            '<tbody>%s</tbody></table>' % rows)


def ring_html(range_=None):
    range_ = range_ or E.RANGE_DEFAULT
    r = E.target_rate(range_)
    area = E.target_area_for(range_)
    return ('<div class="ring" id="targetRing" data-rate="%.1f" data-target="%.0f" data-area="%.1f" '
            'data-range-label="%s">'
            '<svg width="88" height="88" viewBox="0 0 88 88">'
            '<circle cx="44" cy="44" r="36" fill="none" stroke="#eceef1" stroke-width="10"/>'
            '<circle cx="44" cy="44" r="36" fill="none" stroke="#1668dc" stroke-width="10" '
            'stroke-dasharray="%.1f 226.2" transform="rotate(-90 44 44)"/></svg>'
            '<div><div class="num">%.1f%%</div><div class="lb">%s（目标 %.0f 平方米）</div></div></div>'
            % (r, area, E.cards_for(range_)[4][3], esc(E.target_label_for(range_)),
              226.2 * r / 100.0, r, esc(E.target_label_for(range_)), area))


def frames():
    out = []
    # 1) 新入职业务员无数据空态
    out.append('<div class="frame" id="frame-newbie" data-frame="newbie">'
               '<h4>%s</h4><p class="empty">还没有属于你的线索与商机。可以先用右侧快捷按钮建一条线索。</p>'
               '<p>%s</p></div>'
               % (esc(E.STATE_FRAMES[0][1]),
                  " ".join('<button class="btn primary">%s</button>' % esc(a) for a in E.QUICK_ACTIONS[:1])))
    # 2) 指标加载骨架（宽度写成 60% / 80%，不是 60%%）
    sk = skeleton_cards()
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


def pills_html(range_):
    out = []
    for r in E.RANGES:
        on = " on" if r == range_ else ""
        out.append('<a class="pill%s" data-range="%s" href="range_%s.html">%s</a>'
                   % (on, r, E.RANGE_TAGS[r], esc(r)))
    return "".join(out)


def render(range_=None, state="normal"):
    """渲染一整页。state ∈ normal / newbie / loading / card_error / page_error。"""
    range_ = range_ or E.RANGE_DEFAULT
    pills = pills_html(range_)
    quick = "".join('<button class="btn primary" data-quick="%s">%s</button>'
                    % (esc(a), esc(a)) for a in E.QUICK_ACTIONS)
    state_pills = "".join('<button class="pill" data-state="%s">%s</button>' % (sid, esc(lbl))
                          for sid, lbl in E.STATE_FRAMES)
    data = {
        "page_id": E.PAGE_ID, "path": E.PAGE_PATH, "range": range_, "state": state,
        "card_links": {k: E.list_file(k) for k in E.CARD_KEYS},
        "ranges": E.RANGES, "range_default": E.RANGE_DEFAULT,
        "quick_actions": E.QUICK_ACTIONS,
    }

    if state == "page_error":
        main = ('<div class="panel" id="pageErr" data-state-block="page_error">'
                '<h3>看板加载失败</h3>'
                '<p class="err">看板加载失败：服务暂时不可用（错误码 BOARD_UNAVAILABLE）。</p>'
                '<p><button class="btn primary">重新加载</button></p></div>')
    elif state == "newbie":
        main = (
            '<div class="panel empty" id="emptyBoard" data-state-block="newbie">'
            '<h3>还没有属于你的线索与商机</h3>'
            '<p>新入职业务员当前没有指标、任务与预警数据。可以先用快捷操作「新建线索」建一条线索。</p>'
            '<p><button class="btn primary" data-quick="新建线索">新建线索</button></p></div>'
            '<div class="grid2"><div>'
            '<div class="panel"><h3>今日任务</h3><p class="empty">今日暂无待办任务</p></div>'
            '<div class="panel"><h3>SLA 预警（首次响应）</h3><p class="empty">暂无 SLA 预警线索</p></div>'
            '</div><div>'
            '<div class="panel"><h3>目标完成率</h3><p class="empty">暂无目标数据</p></div>'
            '<div class="panel"><h3>即将回收到公海</h3><p class="empty">暂无即将回收到公海的线索</p></div>'
            '<div class="panel"><h3>快捷操作</h3>%s</div>'
            '<p id="placeholder" class="lb"></p></div></div>' % quick)
    elif state == "loading":
        main = (
            '<div class="cards" id="cardRow">%s</div>'
            '<div class="grid2"><div>'
            '<div class="panel"><h3>今日任务</h3><div class="sk" style="width:80%%"></div>'
            '<div class="sk" style="width:60%%"></div></div>'
            '<div class="panel"><h3>SLA 预警（首次响应）</h3><div class="sk" style="width:70%%"></div></div>'
            '</div><div>'
            '<div class="panel"><h3>目标完成率</h3><div class="sk" style="width:60%%"></div></div>'
            '<div class="panel"><h3>快捷操作</h3>%s</div>'
            '<p id="placeholder" class="lb"></p></div></div>' % (skeleton_cards(), quick))
    else:
        err_key = E.ERROR_CARD_KEY if state == "card_error" else None
        main = (
            '<div class="cards" id="cardRow">%s</div>'
            '<div class="grid2"><div>'
            '<div class="panel"><h3>今日任务</h3>%s</div>'
            '<div class="panel"><h3>SLA 预警（首次响应）</h3>%s</div>'
            '</div><div>'
            '<div class="panel"><h3>目标完成率</h3>%s</div>'
            '<div class="panel"><h3>即将回收到公海</h3>%s</div>'
            '<div class="panel"><h3>快捷操作</h3>%s</div>'
            '<p id="placeholder" class="lb"></p></div></div>'
            % (cards_html(err_key, range_), tasks_html(), sla_html(), ring_html(range_),
               sea_html(), quick))

    body = """
<div class="wrap" id="board" data-page="%s" data-path="%s" data-range="%s" data-state="%s">
  <div class="hd"><h1>业务看板</h1><div>%s</div></div>
  <div class="bar">时间范围：%s</div>
  %s
  <div class="panel"><h3>状态帧</h3><div class="bar">%s</div>%s</div>
</div>
""" % (esc(E.PAGE_ID), esc(E.PAGE_PATH), esc(range_), esc(state), quick, pills, main,
        state_pills, frames())
    return PAGE_TPL % (CSS, body, json.dumps(data, ensure_ascii=False), SCRIPT)


def render_list(card_key, range_=None):
    """指标卡对应的列表占位页。"""
    range_ = range_ or E.RANGE_DEFAULT
    path, route, title = E.LIST_PAGES[card_key]
    label = [c[1] for c in E.CARD_DEFS if c[0] == card_key][0]
    return LIST_TPL % (esc(label), esc(card_key), esc(range_), esc(label), esc(route),
                       esc(E.PAGE_PATH), esc(label), esc(E.list_file(card_key)))


def render_lead(lead):
    """SLA 预警线索对应的详情占位页。"""
    st = E.sla_state(lead["remain"])
    return LEAD_TPL % (esc(lead["id"]), esc(lead["id"]), esc(lead["id"]), esc(E.PAGE_ID),
                       esc(lead["id"]), esc(lead["company"]), esc(E.sla_text(lead["remain"])),
                       esc(st), esc(lead["id"]))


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

LIST_TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>列表占位页 · %s</title>
<style>body{margin:0;font:13px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;
color:#1f2329;background:#f3f4f6}.wrap{padding:16px;width:1440px}
.panel{background:#fff;border:1px solid #eceef1;border-radius:8px;padding:14px;margin-bottom:14px}
a.link{color:#1668dc;text-decoration:none}.lb{color:#646a73;font-size:12px}</style></head>
<body data-page="LIST-PLACEHOLDER" data-card-page="%s" data-range="%s">
<div class="wrap">
  <div class="panel">
    <h1>列表占位页 · %s</h1>
    <p class="lb">路径 %s ｜ 由看板页面 %s 的指标卡「%s」跳入 ｜ 返回：<a class="link" href="index.html">业务看板</a></p>
    <p>本页为列表占位页（原型）。真实列表、筛选、排序与分页由后续工单实现。</p>
    <p class="lb">来源卡片：<a class="link" href="index.html" data-back-card="%s">返回看板</a></p>
  </div>
</div>
</body></html>
"""

LEAD_TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>线索详情占位页 · %s</title>
<style>body{margin:0;font:13px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;
color:#1f2329;background:#f3f4f6}.wrap{padding:16px;width:1440px}
.panel{background:#fff;border:1px solid #eceef1;border-radius:8px;padding:14px;margin-bottom:14px}
a.link{color:#1668dc;text-decoration:none}.lb{color:#646a73;font-size:12px}</style></head>
<body data-page="LEAD-PLACEHOLDER" data-lead="%s">
<div class="wrap">
  <div class="panel">
    <h1>线索详情占位页 · %s</h1>
    <p class="lb">由看板页面 %s 的 SLA 预警线索「%s」打开 ｜ 返回：<a class="link" href="index.html">业务看板</a></p>
    <p>企业：%s ｜ 首次响应：%s ｜ 状态：%s</p>
    <p>本页为线索详情占位页（原型）。真实线索详情与跟进时间线由后续工单实现。</p>
    <p class="lb"><a class="link" href="index.html" data-back-sla="%s">返回 SLA 预警</a></p>
  </div>
</div>
</body></html>
"""
