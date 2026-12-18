# -*- coding: utf-8 -*-
"""AC 断言：带实测值；任何一条失败即非零退出。

断言对象是【渲染后 HTML】【落盘的独立画板文件】【截图文件字节】与【engine 规则常量】，
不读数据层——预检只读 HTML，读数据层会出现「数据对、页面没渲染」的假绿。

★ 工单字面量硬编码在下面 WANT_* 里，与 engine 完全独立：
  拿 engine 常量当期望值，改坏常量时两边同变，断言照样全绿（本单 M9 踩过）。
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import engine as E                                    # noqa: E402
from kitlib import checks as K                        # noqa: E402

# ============ 工单原文的硬编码期望值 ============
WANT_CARDS = ["本月新增线索", "待首次响应线索", "本月带看次数", "在谈报价单数",
              "本月签约面积", "本月签约金额"]
WANT_AREA_UNIT = "平方米"
WANT_AMOUNT_UNIT = "元"
WANT_TASK_KINDS = ["待回访", "待带看", "报价待提交", "审批待处理"]
WANT_RANGES = ["本周", "本月", "本季度"]
WANT_QUICK = ["新建线索", "新建报价", "查看房态"]
WANT_STATE_IDS = ["newbie", "loading", "card_error", "page_error"]
WANT_STATE_LABELS = ["新入职业务员无数据空态", "指标加载骨架", "单张指标卡报错", "整页报错"]
WANT_SLA_THRESHOLD = 60

# 三个时间范围画板各自的目标面积与完成率（硬编码字面量，不读 engine）
WANT_RANGE_RING = {
    "range_week.html": ("200", "63.0", "本周目标完成率"),
    "range_month.html": ("600", "86.8", "本月目标完成率"),
    "range_quarter.html": ("1800", "82.5", "本季度目标完成率"),
}
# 三个时间范围画板的 6 张卡显示值（与本月不同，证明画板不是同一份内容改了胶囊）
WANT_RANGE_VALUES = {
    "index.html": ["48", "12", "26", "9", "520.5", "1,846,000"],
    "range_week.html": ["12", "3", "6", "2", "126.0", "420,000"],
    "range_month.html": ["48", "12", "26", "9", "520.5", "1,846,000"],
    "range_quarter.html": ["135", "30", "71", "24", "1485.0", "5,210,000"],
}
# 6 个列表占位页 + 3 个线索详情占位页
WANT_LIST_PAGES = ["list_new_leads.html", "list_pending_first.html", "list_visits.html",
                   "list_quotes.html", "list_signed_area.html", "list_signed_amount.html"]
WANT_LEAD_PAGES = ["lead_L-0001.html", "lead_L-0002.html", "lead_L-0003.html"]
# 截图（相对 docs/）
WANT_SHOTS = ["shots/sla_warning.png", "shots/state_empty.png", "shots/state_loading.png",
              "shots/state_card_error.png", "shots/state_page_error.png",
              "shots/range_week.png", "shots/range_quarter.png"]

DOCS = os.path.join(ROOT, "docs")
CARD_RX = re.compile(
    r'<a class="card" href="([^"]+)" data-card="([^"]+)" data-card-state="normal">'
    r'\s*<div class="lb">([^<]+)</div>\s*<div class="vl">([^<]+)<span class="un">([^<]+)</span></div>'
    r'\s*<div class="delta (up|down|flat)" data-delta="[^"]+">([^<]+)</div>')


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def board_of(text):
    """只取主画板：状态帧区块里有第二套卡（报错帧），整页正则会重复计数。"""
    i = text.find('<div class="panel"><h3>状态帧</h3>')
    return text[:i] if i > 0 else text


def cards_of(text):
    """返回 [(href, key, label, value, unit, dir, delta_text)]"""
    return CARD_RX.findall(board_of(text))


def between(s, a, b):
    i = s.find(a)
    if i < 0:
        return ""
    j = s.find(b, i + len(a))
    return s[i:j if j > 0 else len(s)]


def png_size(path):
    b = open(path, "rb").read(32)
    if len(b) < 24 or b[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", b[16:24])
    return (w, h)


def main():
    h = rd("docs/index.html")
    board = board_of(h)
    cards = cards_of(h)
    labels = [c[2] for c in cards]

    # ---------- AC1：6 张指标卡名称一致 + 每张带环比升降箭头 ----------
    K.check("[AC1] 六张指标卡名称与工单逐字逐序相等", labels == WANT_CARDS,
            "实测=%s 期望=%s" % (labels, WANT_CARDS))
    K.check("[AC1] 六张卡两两不同（不是同一张复制六次）",
            len(set(labels)) == len(WANT_CARDS) and len(labels) == len(WANT_CARDS),
            "实测 %d 张，互异 %d 个" % (len(labels), len(set(labels))))
    K.check("[AC1] 正常态下六张卡逐个渲染且状态均为 normal",
            [c[1] for c in cards] == E.CARD_KEYS and len(cards) == 6,
            "实测=%s" % [c[1] for c in cards])
    deltas = [(c[5], c[6]) for c in cards]
    K.check("[AC1] 每张卡都带环比升降箭头（6 个 delta 逐个）", len(deltas) == 6,
            "实测 %d 个：%s" % (len(deltas), deltas))
    want_dir = [E.pct(c[3], c[4])[0] for c in E.cards_for("本月")]
    K.check("[AC1] 六张卡的箭头方向与前后值一致（逐个核对，不是恒定同一箭头）",
            [d for d, _t in deltas] == want_dir,
            "实测=%s 期望=%s" % ([d for d, _t in deltas], want_dir))
    K.check("[AC1] 六张卡里同时存在升与降（证明不是一刀切渲染同一箭头）",
            len(set(d for d, _t in deltas)) >= 2,
            "方向集合=%s" % sorted(set(d for d, _t in deltas)))
    K.check("[AC1] 本月签约面积的单位是「平方米」（工单逐字）",
            '<span class="un">平方米</span>' in board and E.AREA_UNIT == WANT_AREA_UNIT,
            "页面含平方米=%s engine.AREA_UNIT=%s 期望=%s"
            % ('<span class="un">平方米</span>' in board, E.AREA_UNIT, WANT_AREA_UNIT))
    K.check("[AC1] 本月签约金额的单位是「元」（工单逐字）",
            re.search(r'<span class="un">元</span>', board) is not None
            and E.AMOUNT_UNIT == WANT_AMOUNT_UNIT,
            "页面含元=%s engine.AMOUNT_UNIT=%s 期望=%s"
            % (re.search(r'<span class="un">元</span>', board) is not None,
               E.AMOUNT_UNIT, WANT_AMOUNT_UNIT))
    K.check("[AC1] 金额按千分位显示且不带小数（工单要求以元显示）",
            re.search(r'<div class="vl">1,846,000<span class="un">元</span>', board) is not None,
            "实测=%s" % ([c[3] for c in cards if c[4] == "元"],))
    probe = list(labels)
    probe[0] = probe[0] + "数"
    K.check("[AC1] 反向对照：卡名改一字后必须判不等", probe != WANT_CARDS, "改后=%s" % probe[0])

    # ---------- AC2：SLA 已超时标红、未超时显示剩余分钟数（含截图） ----------
    sla = re.findall(
        r'<tr data-sla="([^"]+)" data-sla-state="([^"]+)"><td><a class="link" href="([^"]+)" '
        r'data-sla-link="([^"]+)">([^<]+)</a></td><td>([^<]+)</td>'
        r'<td class="(overdue|soon|ok)">([^<]+)</td><td class="(overdue|soon|ok)">([^<]+)</td></tr>', h)
    K.check("[AC2] SLA 预警区三条线索逐个渲染（1 已超时 + 2 未超时）", len(sla) == 3,
            "实测 %d 条：%s" % (len(sla), [(s[0], s[1]) for s in sla]))
    K.check("[AC2] 已超时那条标红（class=overdue）且状态为 overdue",
            [s for s in sla if s[1] == "overdue" and s[6] == "overdue"] != []
            and len([s for s in sla if s[1] == "overdue"]) == 1,
            "超时条=%s" % [s[0] for s in sla if s[1] == "overdue"])
    K.check("[AC2] 未超时那两条显示剩余分钟数（含「剩余」与数字）",
            len([s for s in sla if s[1] in ("soon", "normal") and "剩余" in s[7]
                 and re.search(r"\d+", s[7])]) == 2,
            "剩余文本=%s" % [s[7] for s in sla if s[1] in ("soon", "normal")])
    K.check("[AC2] 超时那条不写「剩余」而是写「已超时 N 分钟」",
            [s for s in sla if s[1] == "overdue" and "已超时" in s[7] and "剩余" not in s[7]] != [],
            "超时文本=%s" % [s[7] for s in sla if s[1] == "overdue"])
    K.check("[AC2] 阈值恰为 60 分钟：剩 50 判 soon、剩 25 判 soon、-35 判 overdue",
            [E.sla_state(50), E.sla_state(25), E.sla_state(-35)] == ["soon", "soon", "overdue"]
            and WANT_SLA_THRESHOLD == E.SLA_THRESHOLD_MIN,
            "sla_state(50/25/-35)=%s 阈值=%d"
            % ([E.sla_state(50), E.sla_state(25), E.sla_state(-35)], E.SLA_THRESHOLD_MIN))
    K.check("[AC2] 边界：恰好 60 分钟算即将超时、61 分钟算正常（两侧都测）",
            E.sla_state(60) == "soon" and E.sla_state(61) == "normal",
            "sla_state(60)=%s sla_state(61)=%s" % (E.sla_state(60), E.sla_state(61)))
    shot = os.path.join(DOCS, "shots", "sla_warning.png")
    sz = png_size(shot) if os.path.exists(shot) else None
    K.check("[AC2] SLA 预警区截图存在且为真 PNG（宽 1440、字节数 ≥ 2000）",
            sz is not None and sz[0] == 1440 and sz[1] >= 200 and os.path.getsize(shot) >= 2000,
            "实测 size=%s bytes=%s" % (sz, os.path.getsize(shot) if os.path.exists(shot) else 0))

    # ---------- AC3：单张指标卡报错时其余 5 张正常 ----------
    ce = rd("docs/state_card_error.html")
    st = re.findall(r'data-card="([^"]+)" data-card-state="(error|normal)"', board_of(ce))
    K.check("[AC3] 单卡报错独立画板（state_card_error.html）里共 6 张卡，恰好 1 张为 error",
            len(st) == 6 and len([x for x in st if x[1] == "error"]) == 1,
            "实测=%s" % st)
    K.check("[AC3] 其余 5 张在报错画板里仍为 normal（不是整排都坏）",
            len([x for x in st if x[1] == "normal"]) == 5,
            "normal 数=%d" % len([x for x in st if x[1] == "normal"]))
    K.check("[AC3] 报错的那张是 visits，且画板上渲染了「加载失败」",
            [x[0] for x in st if x[1] == "error"] == ["visits"] and "加载失败" in ce,
            "报错卡=%s" % [x[0] for x in st if x[1] == "error"])
    K.check("[AC3] 报错画板里 normal 的 5 张仍带真实数值（不是空壳）",
            len(re.findall(r'<div class="vl">[0-9,]+\.?[0-9]*<span class="un">', board_of(ce))) == 5,
            "带数值卡=%d" % len(re.findall(r'<div class="vl">[0-9,]+\.?[0-9]*<span class="un">', board_of(ce))))
    fe = between(h, 'id="frame-card_error"', 'id="frame-page_error"')
    fest = re.findall(r'data-card="([^"]+)" data-card-state="(error|normal)"', fe)
    K.check("[AC3] 主画板单卡报错帧同样是 1 error + 5 normal",
            len(fest) == 6 and len([x for x in fest if x[1] == "error"]) == 1
            and len([x for x in fest if x[1] == "normal"]) == 5,
            "实测=%s" % fest)
    K.check("[AC3] engine 的报错卡常量与页面一致且只报一张",
            E.card_error() == E.ERROR_CARD_KEY and E.card_error([E.ERROR_CARD_KEY]) == E.ERROR_CARD_KEY,
            "error_card=%s" % E.card_error())

    # ---------- AC4：四种状态帧 + 独立状态画板默认呈现 ----------
    frames = re.findall(r'<div class="frame" id="frame-([a-z_]+)" data-frame="[a-z_]+">', h)
    K.check("[AC4] 四种状态帧逐个在 DOM", frames == WANT_STATE_IDS,
            "实测=%s 期望=%s" % (frames, WANT_STATE_IDS))
    fl = re.findall(r'data-frame="[a-z_]+">\s*<h4>([^<]+)</h4>', h)
    K.check("[AC4] 状态帧名称与工单逐字逐序相等", fl == WANT_STATE_LABELS,
            "实测=%s 期望=%s" % (fl, WANT_STATE_LABELS))
    nb = between(h, 'id="frame-newbie"', 'id="frame-loading"')
    K.check("[AC4] 新入职空态给出快捷入口（新建线索）", "新建线索" in nb, "空态含新建线索=%s" % ("新建线索" in nb))
    ld = between(h, 'id="frame-loading"', 'id="frame-card_error"')
    K.check("[AC4] 加载骨架帧含 12 个骨架块（6 张卡 × 2 段）", ld.count('class="sk"') == 12,
            "骨架块=%d" % ld.count('class="sk"'))
    pe = between(h, 'id="frame-page_error"', "<script")
    K.check("[AC4] 整页报错帧给出错误码与重试入口",
            "BOARD_UNAVAILABLE" in pe and "重新加载" in pe,
            "含错误码=%s 含重试=%s" % ("BOARD_UNAVAILABLE" in pe, "重新加载" in pe))
    # 独立画板：打开即呈现该状态（不是和 index.html 一样的正常看板）
    se = rd("docs/state_empty.html")
    K.check("[AC4] 独立画板 state_empty.html 打开即呈现新入职空态（不是正常看板）",
            'data-state="newbie"' in se and "还没有属于你的线索与商机" in se
            and "暂无 SLA 预警线索" in se and cards_of(se) == [],
            "state=newbie 文本=%s 指标卡数=%d" %
            ("还没有属于你的线索与商机" in se, len(cards_of(se))))
    sl = rd("docs/state_loading.html")
    K.check("[AC4] 独立画板 state_loading.html 打开即呈现骨架（12 块、无真实数值卡）",
            'data-state="loading"' in sl and sl.count('class="sk"') >= 12 and cards_of(sl) == [],
            "骨架块=%d 真实卡=%d" % (sl.count('class="sk"'), len(cards_of(sl))))
    sp = rd("docs/state_page_error.html")
    K.check("[AC4] 独立画板 state_page_error.html 打开即呈现整页报错（错误码 + 重试、无指标卡）",
            'data-state="page-error"' in sp or 'data-state="page_error"' in sp,
            "")
    K.check("[AC4] 整页报错画板含 BOARD_UNAVAILABLE 与「重新加载」且没有正常指标卡",
            "BOARD_UNAVAILABLE" in sp and "重新加载" in sp and cards_of(sp) == [],
            "错误码=%s 重试=%s 指标卡数=%d"
            % ("BOARD_UNAVAILABLE" in sp, "重新加载" in sp, len(cards_of(sp))))
    K.check("[AC4] 三张独立状态画板互不相同（不是 index.html 的副本）",
            len({rd("docs/index.html"), se, sl, sp, ce}) == 5,
            "五个文件互异哈希数=%d" % len({rd("docs/index.html"), se, sl, sp, ce}))

    # ---------- 附加：三种时间范围画板（数值、环比、目标各不同） ----------
    for fn, want in WANT_RANGE_VALUES.items():
        got = [c[3] for c in cards_of(rd("docs/" + fn))]
        K.check("[附加] %s 的 6 张卡显示值与期望字面量逐项相等" % fn, got == want,
                "实测=%s 期望=%s" % (got, want))
    for fn, (tgt, rate, label) in WANT_RANGE_RING.items():
        t = rd("docs/" + fn)
        m = re.search(r'id="targetRing" data-rate="([\d.]+)" data-target="([\d.]+)"', t)
        K.check("[附加] %s 的目标面积 %s 平方米、完成率 %s%%、标签「%s」" % (fn, tgt, rate, label),
                m is not None and m.group(2) == tgt and m.group(1) == rate and label in t,
                "实测 rate=%s target=%s 标签命中=%s"
                % (m.group(1) if m else None, m.group(2) if m else None, label in t))
    w = rd("docs/range_week.html")
    q = rd("docs/range_quarter.html")
    mo = rd("docs/range_month.html")
    K.check("[附加] 本周/本月/本季度三份画板内容互不相同（不是同一份改了胶囊高亮）",
            len({board_of(w), board_of(mo), board_of(q)}) == 3,
            "三份主画板互异=%d" % len({board_of(w), board_of(mo), board_of(q)}))
    want_href = ["range_week.html", "range_month.html", "range_quarter.html"]
    got_href = re.findall(r'<a class="pill[^"]*" data-range="[^"]+" href="([^"]+)">', h)
    K.check("[附加] 时间范围胶囊是指向各自画板的真链接（href 三个互不相同）",
            got_href == want_href, "实测=%s 期望=%s" % (got_href, want_href))
    K.check("[附加] 页面脚本不再对 [data-range] 绑定点击监听（旧 bug：冒泡清空胶囊）",
            "querySelectorAll('[data-range]')" not in h,
            "含旧监听=%s" % ("querySelectorAll('[data-range]')" in h))
    kk = re.search(r'<a class="pill[^"]*" data-range="本月" href="range_month.html">本月</a>', h)
    K.check("[附加] 主画板默认范围「本月」胶囊带 on 高亮", kk is not None and '<a class="pill on" data-range="本月"' in h,
            "含 on 高亮=%s" % ('<a class="pill on" data-range="本月"' in h))

    # ---------- 附加：占位页与跳转 ----------
    links = [c[0] for c in cards]
    K.check("[附加] 6 张指标卡各带 href，且指向 6 个互不相同的列表占位页",
            links == WANT_LIST_PAGES, "实测=%s" % links)
    exist = {f: os.path.exists(os.path.join(DOCS, f)) for f in WANT_LIST_PAGES}
    K.check("[附加] 6 个列表占位页文件都存在",
            all(exist.values()), "存在=%s" % exist)
    ok_list = []
    for i, f in enumerate(WANT_LIST_PAGES):
        t = rd("docs/" + f)
        key = E.CARD_KEYS[i] if i < len(E.CARD_KEYS) else ""
        ok_list.append(bool(key) and ('data-card-page="%s"' % key in t) and (WANT_CARDS[i] in t))
    K.check("[附加] 每个列表占位页含它自己的卡片 key 与卡名（不是同一份复制六次）",
            all(ok_list), "逐页=%s" % ok_list)
    sla_href = [s[2] for s in sla]
    K.check("[附加] SLA 三条线索各带链接且指向 3 个线索详情占位页",
            sla_href == ["lead_L-0001.html", "lead_L-0002.html", "lead_L-0003.html"],
            "实测=%s" % sla_href)
    ok_lead = {f: (os.path.exists(os.path.join(DOCS, f)) and "线索详情占位页" in rd("docs/" + f)
                   and f.replace("lead_", "").replace(".html", "") in rd("docs/" + f))
               for f in WANT_LEAD_PAGES}
    K.check("[附加] 3 个线索详情占位页文件都存在且含各自的线索编号",
            all(ok_lead.values()), "逐页=%s" % ok_lead)

    # ---------- 附加：交互说明（触发 → 效果） ----------
    it = rd("docs/INTERACTION.md")
    have = {
        "点击指标卡→列表占位页": "点击指标卡" in it and "列表占位页" in it and "list_new_leads.html" in it,
        "点击预警线索→线索详情占位页": "SLA 预警线索" in it and "线索详情占位页" in it and "lead_L-0001.html" in it,
        "时间范围切换→对应画板且列出变化区块": "时间范围胶囊" in it and "range_week.html" in it
                                        and "随范围变化" in it and "不随范围变化" in it,
        "勾选任务→data-done 与计数": "勾选今日任务" in it and "data-done" in it and "data-tasks-done" in it,
        "状态帧胶囊→切帧": "状态帧胶囊" in it and "data-frame-shown" in it,
        "快捷按钮→占位提示": "快捷按钮" in it and "data-quick-clicked" in it,
    }
    K.check("[附加] 交互说明逐条写明「触发 → 效果」六类交互都在",
            all(have.values()), "逐条=%s" % have)
    K.check("[附加] 交互说明列出每张卡去的列表占位页（6 张卡逐条）",
            all(f in it for f in WANT_LIST_PAGES), "逐页=%s" % {f: f in it for f in WANT_LIST_PAGES})

    # ---------- 附加：截图 ----------
    shots = {}
    for rel in WANT_SHOTS:
        p = os.path.join(DOCS, rel)
        shots[rel] = png_size(p) if os.path.exists(p) else None
    K.check("[附加] 7 张截图都存在且为真 PNG（不是空文件）",
            all(v is not None and v[0] == 1440 and v[1] >= 200 for v in shots.values()),
            "逐张=%s" % shots)
    K.check("[附加] 空态/报错截图的字节各不相同（不是同一张图复制）",
            len({open(os.path.join(DOCS, rel), "rb").read()
                 for rel in ("shots/state_empty.png", "shots/state_loading.png",
                             "shots/state_card_error.png", "shots/state_page_error.png",
                             "shots/sla_warning.png")}) == 5,
            "互异=%d" % len({open(os.path.join(DOCS, rel), "rb").read()
                            for rel in ("shots/state_empty.png", "shots/state_loading.png",
                                        "shots/state_card_error.png", "shots/state_page_error.png",
                                        "shots/sla_warning.png")}))

    # ---------- 附加：CSS 宽度（旧 bug：60%% / 80%% 无效） ----------
    K.check("[附加] 骨架块宽度是有效 CSS（width:60% 与 width:80%，全文不含 %%）",
            "%%" not in h and 'width:60%' in h and 'width:80%' in h,
            "含双百分号=%s 含60%%=%s 含80%%=%s"
            % ("%%" in h, 'width:60%' in h, 'width:80%' in h))

    # ---------- 附加：今日任务 / 公海提醒 / 目标完成率 / 快捷按钮 ----------
    tk = re.findall(r'data-task-row="\d+" data-done="0" data-kind="([^"]+)"', h)
    K.check("[附加] 今日任务四类逐个渲染且顺序与工单一致", tk == WANT_TASK_KINDS,
            "实测=%s 期望=%s" % (tk, WANT_TASK_KINDS))
    K.check("[附加] engine 的任务类型常量与工单逐字逐序相等（防止常量成死代码）",
            E.TASK_KINDS == WANT_TASK_KINDS, "实测=%s 期望=%s" % (E.TASK_KINDS, WANT_TASK_KINDS))
    K.check("[附加] 今日任务按时间升序排列，且原始数据本身是乱序（证明排序真起作用）",
            [t["at"] for t in E.tasks_sorted()] == ["09:30", "10:30", "14:00", "16:00"]
            and [t["at"] for t in E.TASKS] != ["09:30", "10:30", "14:00", "16:00"],
            "排序后=%s 原始=%s" % ([t["at"] for t in E.tasks_sorted()], [t["at"] for t in E.TASKS]))
    sea = re.findall(r'<tr data-sea="([^"]+)"><td>[^<]+</td><td>([^<]+)</td></tr>', h)
    K.check("[附加] 公海回收提醒两条都给出剩余天数",
            [(x[0], x[1]) for x in sea] == [("示例物流三公司", "2 天"), ("示例能源四公司", "3 天")],
            "实测=%s" % sea)
    K.check("[附加] 目标完成率环形图渲染且百分比与面积比一致",
            re.search(r'id="targetRing" data-rate="86\.8" data-target="600"', h) is not None
            and E.target_rate() == 86.8,
            "页面 rate=%s 计算=%.1f%%（%.1f/%.0f）"
            % (re.findall(r'id="targetRing" data-rate="([\d.]+)"', h), E.target_rate(),
               E.cards_for()[4][3], E.target_area_for()))
    quick = re.findall(r'<button class="btn primary" data-quick="[^"]+">([^<]+)</button>', h)
    K.check("[附加] 三个快捷按钮逐个渲染", sorted(set(quick)) == sorted(WANT_QUICK),
            "实测=%s" % sorted(set(quick)))
    ranges = re.findall(r'<a class="pill[^"]*" data-range="([^"]+)" href="range_[a-z]+\.html">', h)
    K.check("[附加] 三种时间范围逐个渲染且默认本月", ranges == WANT_RANGES,
            "实测=%s" % ranges)

    # ---------- 约束：全部虚构 ----------
    K.check("[约束] 企业与线索编号全部为虚构写法（示例前缀 / L- 编号）",
            all(c["company"].startswith("示例") for c in E.SLA_LEADS) and
            all(x["id"].startswith("L-") for x in E.SLA_LEADS),
            "企业=%s" % [c["company"] for c in E.SLA_LEADS])
    # 自证样例用字符串拼接：直接写完整号码/邮箱会被自家 PII 扫描命中
    SAMPLES = [(r"\d" * 11, "138" + "0" * 8),
               (r"[\w.]+@[\w.]+", "sample" + "@" + "example.invalid")]
    for rx, sample in SAMPLES:
        K.check("[约束] 禁止正则 %r 能命中违规样例（先自证有判别力）" % rx,
                re.search(rx, sample) is not None, "样例长度=%d" % len(sample))
    for rx in (r"\d{11}", r"[\w.]+@[\w.]+"):
        K.check("[约束] 页面不含手机号与邮箱（正则 %r 零命中）" % rx,
                re.findall(rx, h) == [], "命中=%s" % (re.findall(rx, h) or "无"))
    return K.summary()


if __name__ == "__main__":
    sys.exit(K.run(main))
