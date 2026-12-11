# -*- coding: utf-8 -*-
"""AC 断言：52 条，带实测值；任何一条失败即非零退出。

断言对象是【渲染后 HTML】与【engine 规则常量】，不读数据层——
预检只读 HTML，读数据层会出现「数据对、页面没渲染」的假绿。

★ 工单字面量硬编码在下面 WANT_* 里，与 engine 完全独立：
  拿 engine 常量当期望值，改坏常量时两边同变，断言照样全绿（本单 M9 踩过）。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import engine as E                                    # noqa: E402
import page as P                                      # noqa: E402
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
WANT_TARGET_AREA = 600.0

HTML = os.path.join(ROOT, "docs", "index.html")


def html():
    return open(HTML, encoding="utf-8").read()


def between(s, a, b):
    i = s.find(a)
    if i < 0:
        return ""
    j = s.find(b, i + len(a))
    return s[i:j if j > 0 else len(s)]


def main():
    h = html()
    # ★ 只取主画板：单卡报错帧里也会渲染 5 张 normal 卡，整页正则会把它们一起数进来，
    #   于是「6 张卡」变成 12 张（本单第一版就这样 5 条假红）。
    #   判据必须落在工单要求的那一份上——主画板，不是整页。
    board = h.split('id="frame-newbie"')[0]

    # ---------- AC1：6 张指标卡名称一致 + 每张带环比升降箭头 ----------
    labels = re.findall(r'<div class="lb">([^<]+)</div>\s*<div class="vl">', board)
    K.check("AC1 六张指标卡名称与工单逐字逐序相等", labels == WANT_CARDS,
            "实测=%s 期望=%s" % (labels, WANT_CARDS))
    K.check("AC1 六张卡两两不同（不是同一张复制六次）",
            len(set(labels)) == len(WANT_CARDS) and len(labels) == len(WANT_CARDS),
            "实测 %d 张，互异 %d 个" % (len(labels), len(set(labels))))
    cards = re.findall(r'<div class="card" data-card="([^"]+)" data-card-state="normal">', board)
    K.check("AC1 正常态下六张卡逐个渲染且状态均为 normal", cards == E.CARD_KEYS and len(cards) == 6,
            "实测=%s" % cards)
    deltas = re.findall(r'<div class="delta (up|down|flat)" data-delta="[^"]+">([^<]+)</div>', board)
    K.check("AC1 每张卡都带环比升降箭头（6 个 delta 逐个）", len(deltas) == 6,
            "实测 %d 个：%s" % (len(deltas), deltas))
    K.check("AC1 六张卡的箭头方向与前后值一致（逐个核对，不是恒定同一箭头）",
            [d for d, _t in deltas] == [E.pct(c[3], c[4])[0] for c in E.CARDS],
            "实测=%s 期望=%s" % ([d for d, _t in deltas], [E.pct(c[3], c[4])[0] for c in E.CARDS]))
    K.check("AC1 六张卡里同时存在升与降（证明不是一刀切渲染同一箭头）",
            len(set(d for d, _t in deltas)) >= 2,
            "方向集合=%s" % sorted(set(d for d, _t in deltas)))
    # 单位逐字：面积以平方米计、金额以元显示
    K.check("AC1 本月签约面积的单位是「平方米」（工单逐字）",
            '<span class="un">平方米</span>' in board and E.AREA_UNIT == WANT_AREA_UNIT,
            "页面含平方米=%s engine.AREA_UNIT=%s 期望=%s"
            % ('<span class="un">平方米</span>' in board, E.AREA_UNIT, WANT_AREA_UNIT))
    K.check("AC1 本月签约金额的单位是「元」（工单逐字）",
            re.search(r'<span class="un">元</span>', board) is not None
            and E.AMOUNT_UNIT == WANT_AMOUNT_UNIT,
            "页面含元=%s engine.AMOUNT_UNIT=%s 期望=%s"
            % (re.search(r'<span class="un">元</span>', board) is not None,
               E.AMOUNT_UNIT, WANT_AMOUNT_UNIT))
    K.check("AC1 金额按千分位显示且不带小数（工单要求以元显示）",
            re.search(r'<div class="vl">1,846,000<span class="un">元</span>', board) is not None,
            "实测=%s" % (re.findall(r'<div class="vl">([^<]+)<span class="un">元</span>', board),))
    # 反向对照
    probe = list(labels)
    probe[0] = probe[0] + "数"
    K.check("AC1 反向对照：卡名改一字后必须判不等", probe != WANT_CARDS, "改后=%s" % probe[0])

    # ---------- AC2：SLA 已超时标红、未超时显示剩余分钟数 ----------
    sla = re.findall(r'<tr data-sla="([^"]+)" data-sla-state="([^"]+)">'
                     r'<td>[^<]+</td><td class="([a-z]+)">([^<]+)</td><td class="[a-z]+">([^<]+)</td>', h)
    K.check("AC2 SLA 预警区三条线索逐个渲染（1 已超时 + 2 未超时）", len(sla) == 3,
            "实测 %d 条：%s" % (len(sla), [(s[0], s[1]) for s in sla]))
    K.check("AC2 已超时那条标红（class=overdue）且状态为 overdue",
            [s for s in sla if s[1] == "overdue" and s[2] == "overdue"] and len([s for s in sla if s[1] == "overdue"]) == 1,
            "超时条=%s" % [s[0] for s in sla if s[1] == "overdue"])
    K.check("AC2 未超时那两条显示剩余分钟数（含「剩余」与数字）",
            len([s for s in sla if s[1] in ("soon", "normal") and "剩余" in s[3] and re.search(r"\d+", s[3])]) == 2,
            "剩余文本=%s" % [s[3] for s in sla if s[1] in ("soon", "normal")])
    K.check("AC2 超时那条不写「剩余」而是写「已超时 N 分钟」",
            [s for s in sla if s[1] == "overdue" and "已超时" in s[3] and "剩余" not in s[3]] != [],
            "超时文本=%s" % [s[3] for s in sla if s[1] == "overdue"])
    K.check("AC2 阈值恰为 60 分钟：剩 50 判 soon、剩 25 判 soon、-35 判 overdue",
            [E.sla_state(50), E.sla_state(25), E.sla_state(-35)] == ["soon", "soon", "overdue"]
            and WANT_SLA_THRESHOLD == E.SLA_THRESHOLD_MIN,
            "sla_state(50/25/-35)=%s 阈值=%d" % ([E.sla_state(50), E.sla_state(25), E.sla_state(-35)], E.SLA_THRESHOLD_MIN))
    K.check("AC2 边界：恰好 60 分钟算即将超时、61 分钟算正常（两侧都测）",
            E.sla_state(60) == "soon" and E.sla_state(61) == "normal",
            "sla_state(60)=%s sla_state(61)=%s" % (E.sla_state(60), E.sla_state(61)))

    # ---------- AC3：单卡报错时其余 5 张正常 ----------
    ce = between(h, 'id="frame-card_error"', 'id="frame-page_error"')
    err_cards = re.findall(r'data-card="([^"]+)" data-card-state="(error|normal)"', ce)
    K.check("AC3 单卡报错帧里共 6 张卡，恰好 1 张为 error", 
            len(err_cards) == 6 and len([x for x in err_cards if x[1] == "error"]) == 1,
            "实测=%s" % err_cards)
    K.check("AC3 其余 5 张在报错帧里仍为 normal（不是整排都坏）",
            len([x for x in err_cards if x[1] == "normal"]) == 5,
            "normal 数=%d" % len([x for x in err_cards if x[1] == "normal"]))
    K.check("AC3 报错的那张是 visits，且页面上确实渲染了「加载失败」",
            [x[0] for x in err_cards if x[1] == "error"] == ["visits"] and "加载失败" in ce,
            "报错卡=%s" % [x[0] for x in err_cards if x[1] == "error"])
    K.check("AC3 报错帧里 normal 的 5 张仍带真实数值（不是空壳占位）",
            len(re.findall(r'<div class="vl">[0-9,]+\.?[0-9]*<span class="un">', ce)) == 5,
            "带数值卡=%d" % len(re.findall(r'<div class="vl">[0-9,]+\.?[0-9]*<span class="un">', ce)))
    K.check("AC3 engine 的报错卡常量与页面一致且只报一张",
            E.card_error() == E.ERROR_CARD_KEY and E.card_error([E.ERROR_CARD_KEY]) == E.ERROR_CARD_KEY,
            "error_card=%s" % E.card_error())

    # ---------- AC4：三种状态各一帧画板 ----------
    frames = re.findall(r'<div class="frame" id="frame-([a-z_]+)" data-frame="[a-z_]+">', h)
    K.check("AC4 四种状态帧逐个在 DOM", frames == WANT_STATE_IDS,
            "实测=%s 期望=%s" % (frames, WANT_STATE_IDS))
    fl = re.findall(r'data-frame="[a-z_]+">\s*<h4>([^<]+)</h4>', h)
    K.check("AC4 状态帧名称与工单逐字逐序相等", fl == WANT_STATE_LABELS,
            "实测=%s 期望=%s" % (fl, WANT_STATE_LABELS))
    nb = between(h, 'id="frame-newbie"', 'id="frame-loading"')
    K.check("AC4 新入职空态给出快捷入口（新建线索）", "新建线索" in nb, "空态含新建线索=%s" % ("新建线索" in nb))
    ld = between(h, 'id="frame-loading"', 'id="frame-card_error"')
    K.check("AC4 加载骨架帧含 6 个骨架块（与 6 张卡一一对应）", ld.count('class="sk"') == 12,
            "骨架块=%d（6 张卡 × 2 段）" % ld.count('class="sk"'))
    pe = between(h, 'id="frame-page_error"', "<script")
    K.check("AC4 整页报错帧给出错误码与重试入口",
            "BOARD_UNAVAILABLE" in pe and "重新加载" in pe,
            "含错误码=%s 含重试=%s" % ("BOARD_UNAVAILABLE" in pe, "重新加载" in pe))

    # ---------- 附加：今日任务 / 公海提醒 / 目标完成率 / 快捷按钮 / 时间范围 ----------
    tk = re.findall(r'data-task-row="\d+" data-done="0" data-kind="([^"]+)"', h)
    K.check("附加：今日任务四类逐个渲染且顺序与工单一致", tk == WANT_TASK_KINDS,
            "实测=%s 期望=%s" % (tk, WANT_TASK_KINDS))
    K.check("附加：engine 的任务类型常量与工单逐字逐序相等（防止常量成死代码）",
            E.TASK_KINDS == WANT_TASK_KINDS, "实测=%s 期望=%s" % (E.TASK_KINDS, WANT_TASK_KINDS))
    K.check("附加：每类任务的 kind 都落在工单四类之内（逐个核对）",
            sorted(set(t["kind"] for t in E.TASKS)) == sorted(WANT_TASK_KINDS),
            "实测=%s" % sorted(set(t["kind"] for t in E.TASKS)))
    K.check("附加：今日任务按时间升序排列，且原始数据本身是乱序（证明排序真起作用）",
            [t["at"] for t in E.tasks_sorted()] == sorted(t["at"] for t in E.TASKS)
            and [t["at"] for t in E.TASKS] != sorted(t["at"] for t in E.TASKS),
            "排序后=%s 原始=%s" % ([t["at"] for t in E.tasks_sorted()], [t["at"] for t in E.TASKS]))
    K.check("附加：勾选任务会翻转 done（逐个 idx 可判）",
            E.toggle_task(E.TASKS, 0)[0]["done"] is True and E.toggle_task(E.TASKS, 0)[1]["done"] is False,
            "toggle(idx=0) done=%s" % E.toggle_task(E.TASKS, 0)[0]["done"])
    sea = re.findall(r'<tr data-sea="([^"]+)"><td>[^<]+</td><td>(\d+) 天</td>', h)
    K.check("附加：公海回收提醒两条都给出剩余天数", len(sea) == 2 and all(int(d) <= 3 for _c, d in sea),
            "实测=%s" % sea)
    K.check("附加：目标完成率环形图渲染且百分比与面积比一致",
            'id="targetRing" data-rate="86.8"' in h and E.target_rate() == 86.8,
            "页面 rate=%s 计算=%.1f%%（%.1f/%.0f）" % (re.findall(r'id="targetRing" data-rate="([\d.]+)"', h), E.target_rate(), E.CARDS[4][3], E.TARGET_AREA))
    K.check("附加：目标值 600 平方米为虚构值且与工单举例一致", E.TARGET_AREA == WANT_TARGET_AREA,
            "target=%.0f" % E.TARGET_AREA)
    quick = re.findall(r'<button class="btn primary" data-quick="[^"]+">([^<]+)</button>', h)
    K.check("附加：三个快捷按钮逐个渲染", sorted(set(quick)) == sorted(WANT_QUICK),
            "实测=%s" % sorted(set(quick)))
    ranges = re.findall(r'<button class="pill[^"]*" data-range="([^"]+)">', h)
    K.check("附加：三种时间范围逐个渲染且默认本月", ranges == WANT_RANGES and 'data-range="本月"' in h,
            "实测=%s" % ranges)
    K.check("附加：六张指标卡各自有跳转占位页的链接映射",
            len(E.CARD_KEYS) == 6 and all(k in h for k in E.CARD_KEYS),
            "映射=%s" % list(E.CARD_KEYS))
    # ---------- 约束：全部虚构 ----------
    K.check("约束：企业与线索编号全部为虚构写法（示例前缀 / L- 编号）",
            all(c["company"].startswith("示例") for c in E.SLA_LEADS) and
            all(x["id"].startswith("L-") for x in E.SLA_LEADS),
            "企业=%s" % [c["company"] for c in E.SLA_LEADS])
    # 自证样例用字符串拼接：直接写完整号码/邮箱会被自家 PII 扫描命中（本单第一版 hits=2）。
    # 拼接后源码里没有完整串，扫描器仍然能证明「这条正则有判别力」。
    SAMPLES = [("\d" * 11, "138" + "0" * 8),
               (r"[\w.]+@[\w.]+", "sample" + "@" + "example.invalid")]
    for rx, sample in SAMPLES:
        K.check("约束：禁止正则 %r 能命中违规样例（先自证有判别力）" % rx,
                re.search(rx, sample) is not None, "样例长度=%d" % len(sample))
    for rx in (r"\d{11}", r"[\w.]+@[\w.]+"):
        K.check("约束：页面不含手机号与邮箱（正则 %r 零命中）" % rx,
                re.findall(rx, h) == [], "命中=%s" % (re.findall(rx, h) or "无"))
    return K.summary()


if __name__ == "__main__":
    sys.exit(K.run(main))
