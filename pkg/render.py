# -*- coding: utf-8 -*-
"""Markdown 交付物渲染：交互说明与元素清单。"""
import engine as E


def interaction_md():
    L = []
    L.append("# 交互说明 · 业务员首页看板 %s（%s）" % (E.PAGE_ID, E.PAGE_PATH))
    L.append("")
    L.append("单文件静态 HTML，零外链，断网双击 `docs/index.html` 即可用。")
    L.append("")
    L.append("## 一、六张指标卡")
    for k, lbl, unit, cur, prev in E.CARDS:
        d, txt = E.pct(cur, prev)
        L.append("- **%s**（`data-card=%s`）：本月 %s %s，上月 %s，环比 %s %s"
                 % (lbl, k, E.display_value((k, lbl, unit, cur, prev)), unit, prev,
                    {"up": "↑", "down": "↓", "flat": "→"}[d], txt))
    L.append("")
    L.append("面积以**平方米**计、金额以**元**显示（工单点名）。")
    L.append("")
    L.append("## 二、今日任务")
    L.append("四类：%s，按时间升序排列，可勾选完成。" % " / ".join(E.TASK_KINDS))
    L.append("")
    L.append("## 三、SLA 预警")
    L.append("首次响应剩余分钟数 ≤ **%d** 判「即将超时」，小于 0 判「已超时」并标红；"
             "未超时显示「剩余 N 分钟」。" % E.SLA_THRESHOLD_MIN)
    L.append("")
    L.append("## 四、公海回收提醒")
    L.append("距回收 ≤ %d 天的线索列出剩余天数。" % E.SEA_WARN_DAYS)
    L.append("")
    L.append("## 五、目标完成率")
    L.append("环形图，目标为虚构值 **%.0f 平方米**，当前 %.1f 平方米，完成率 %.1f%%。"
             % (E.TARGET_AREA, E.CARDS[4][3], E.target_rate()))
    L.append("")
    L.append("## 六、快捷按钮与时间范围")
    L.append("快捷按钮：%s。" % " / ".join(E.QUICK_ACTIONS))
    L.append("时间范围：%s，默认 %s。" % (" / ".join(E.RANGES), E.RANGE_DEFAULT))
    L.append("")
    L.append("## 七、状态帧")
    for sid, lbl in E.STATE_FRAMES:
        L.append("- **%s**（`data-frame=%s`）" % (lbl, sid))
    L.append("")
    L.append("单卡报错帧里只有 `%s` 一张报错，其余 5 张仍带真实数值——"
             "这条是「一张坏不影响其他」的唯一证据，正向断言抓不到。" % E.ERROR_CARD_KEY)
    L.append("")
    L.append("## 八、独立画板文件")
    L.append("| 文件 | 内容 |")
    L.append("| --- | --- |")
    L.append("| `docs/index.html` | 主画板（默认本月） |")
    for r in E.RANGES:
        L.append("| `docs/range_%s.html` | 时间范围「%s」画板 |" % ({"本周": "week", "本月": "month", "本季度": "quarter"}[r], r))
    L.append("| `docs/state_empty.html` | 新入职业务员无数据空态 |")
    L.append("| `docs/state_card_error.html` | 单张指标卡报错（其余 5 张正常） |")
    return "\n".join(L) + "\n"


def elements_md():
    M = []
    M.append("# 元素清单与字段说明 · %s" % E.PAGE_ID)
    M.append("")
    M.append("页面编号 %s，路径 %s，1440 宽画板。" % (E.PAGE_ID, E.PAGE_PATH))
    M.append("")
    M.append("| 区块 | data 属性 | 内容 |")
    M.append("| --- | --- | --- |")
    M.append("| 指标卡 | data-card | %d 张，每张带环比 delta |" % len(E.CARDS))
    M.append("| 今日任务 | data-task-row | %d 类，按时间升序 |" % len(E.TASK_KINDS))
    M.append("| SLA 预警 | data-sla | %d 条线索，1 超时 + 2 未超时 |" % len(E.SLA_LEADS))
    M.append("| 公海提醒 | data-sea | %d 条 |" % len(E.SEA_WARN))
    M.append("| 目标环形图 | targetRing | data-rate + data-target |")
    M.append("| 快捷按钮 | data-quick | %d 个 |" % len(E.QUICK_ACTIONS))
    M.append("| 时间范围 | data-range | %d 种 |" % len(E.RANGES))
    M.append("| 状态帧 | data-frame | %d 种 |" % len(E.STATE_FRAMES))
    return "\n".join(M) + "\n"
