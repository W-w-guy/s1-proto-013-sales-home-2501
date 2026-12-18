# -*- coding: utf-8 -*-
"""Markdown 交付物渲染：交互说明（触发 → 效果）与元素清单。"""
import engine as E


def interaction_md():
    L = []
    L.append("# 交互说明 · 业务员首页看板 %s（%s）" % (E.PAGE_ID, E.PAGE_PATH))
    L.append("")
    L.append("单文件静态 HTML，零外链，断网双击 `docs/index.html` 即可用。")
    L.append("")
    L.append("## 一、交互说明（触发 → 效果）")
    L.append("")
    L.append("### I1 点击指标卡 → 打开该指标的列表占位页")
    L.append("")
    L.append("| 指标卡 | 点击后打开 | 列表路径 |")
    L.append("| --- | --- | --- |")
    for k, lbl, unit in E.CARD_DEFS:
        path, route, title = E.LIST_PAGES[k]
        L.append("| %s | `%s` | `%s` |" % (lbl, E.list_file(k), route))
    L.append("")
    L.append("**触发**：点击任一指标卡（整张卡是 `<a href>`）。")
    L.append("**效果**：浏览器跳转到对应的列表占位页（`docs/list_*.html`），页面标题为该指标名、"
             "显示路径与来源卡片，并有「返回看板」链接回 `index.html`。")
    L.append("")
    L.append("### I2 点击 SLA 预警线索 → 打开线索详情占位页")
    L.append("")
    L.append("**触发**：点击 SLA 预警区任一条线索编号（`data-sla-link`）。")
    L.append("**效果**：跳转到该线索的详情占位页（`docs/lead_L-0001.html`、`lead_L-0002.html`、`lead_L-0003.html`），"
             "显示线索编号、企业、首次响应剩余/超时分钟数与状态，并有「返回 SLA 预警」链接。")
    L.append("")
    L.append("### I3 点击时间范围胶囊（本周 / 本月 / 本季度）→ 跳转到对应范围画板")
    L.append("")
    L.append("**触发**：点击顶部时间范围胶囊（`<a class=\"pill\" data-range=\"…\" href=\"range_*.html\">`）。")
    L.append("**效果**：跳转到该时间范围的独立画板（`range_week.html` / `range_month.html` / `range_quarter.html`）。")
    L.append("切换范围后随范围变化的区块：6 张指标卡的数值与环比、目标完成率环形图（目标面积、完成率、目标口径标签）。")
    L.append("不随范围变化的区块：今日任务、SLA 预警、公海回收提醒、快捷按钮——它们是「当下时刻」的数据。")
    L.append("")
    L.append("| 范围 | 画板 | 签约面积 | 目标面积 | 完成率 |")
    L.append("| --- | --- | --- | --- | --- |")
    for r in E.RANGES:
        L.append("| %s | `range_%s.html` | %.1f 平方米 | %.0f 平方米 | %.1f%% |"
                 % (r, E.RANGE_TAGS[r], E.cards_for(r)[4][3], E.target_area_for(r), E.target_rate(r)))
    L.append("")
    L.append("### I4 勾选今日任务的复选框 → 该行标记完成并计数")
    L.append("")
    L.append("**触发**：勾选今日任务表任一 checkbox（`data-task-idx`）。")
    L.append("**效果**：该行 `data-done` 由 0 变 1，`body` 的 `data-tasks-done` 计数增加；取消勾选则变回 0。")
    L.append("")
    L.append("### I5 点击状态帧胶囊 → 切换到对应状态帧区块")
    L.append("")
    L.append("**触发**：点击状态下拉的任一胶囊（`data-state`）。")
    L.append("**效果**：只显示对应的 `.frame` 区块（`newbie` / `loading` / `card_error` / `page_error`），"
             "`body` 记下 `data-frame-shown`。")
    L.append("")
    L.append("### I6 点击快捷按钮（新建线索 / 新建报价 / 查看房态）→ 原型内占位提示")
    L.append("")
    L.append("**触发**：点击任一快捷按钮（`data-quick`）。")
    L.append("**效果**：占位区显示「原型占位：<按钮名>（不发起任何请求）」，`body` 记下 `data-quick-clicked`；不发起任何请求。")
    L.append("")
    L.append("## 二、六张指标卡")
    for k, lbl, unit, cur, prev in E.cards_for(E.RANGE_DEFAULT):
        d, txt = E.pct(cur, prev)
        L.append("- **%s**（`data-card=%s`）：本月 %s %s，上月 %s，环比 %s %s"
                 % (lbl, k, E.display_value((k, lbl, unit, cur, prev)), unit, prev,
                    {"up": "↑", "down": "↓", "flat": "→"}[d], txt))
    L.append("")
    L.append("面积以**平方米**计、金额以**元**显示（工单点名）。")
    L.append("")
    L.append("## 三、今日任务")
    L.append("四类：%s，按时间升序排列，可勾选完成。" % " / ".join(E.TASK_KINDS))
    L.append("")
    L.append("## 四、SLA 预警")
    L.append("首次响应剩余分钟数 ≤ **%d** 判「即将超时」，小于 0 判「已超时」并标红；"
             "未超时显示「剩余 N 分钟」。" % E.SLA_THRESHOLD_MIN)
    L.append("")
    L.append("## 五、公海回收提醒")
    L.append("距回收 ≤ %d 天的线索列出剩余天数。" % E.SEA_WARN_DAYS)
    L.append("")
    L.append("## 六、目标完成率")
    L.append("环形图，目标为虚构值 **%.0f 平方米**，当前 %.1f 平方米，完成率 %.1f%%。"
             % (E.target_area_for(E.RANGE_DEFAULT), E.cards_for(E.RANGE_DEFAULT)[4][3],
                E.target_rate(E.RANGE_DEFAULT)))
    L.append("")
    L.append("## 七、快捷按钮与时间范围")
    L.append("快捷按钮：%s。" % " / ".join(E.QUICK_ACTIONS))
    L.append("时间范围：%s，默认 %s。" % (" / ".join(E.RANGES), E.RANGE_DEFAULT))
    L.append("")
    L.append("## 八、状态帧与独立状态画板")
    for sid, lbl in E.STATE_FRAMES:
        L.append("- **%s**（`data-frame=%s`）" % (lbl, sid))
    L.append("")
    L.append("| 状态 | 独立画板（打开即呈现该状态） |")
    L.append("| --- | --- |")
    for st, path, title in E.STATE_PAGES:
        L.append("| %s | `%s` |" % (title, path))
    L.append("")
    L.append("单卡报错帧里只有 `%s` 一张报错，其余 5 张仍带真实数值——"
             "这条是「一张坏不影响其他」的唯一证据，正向断言抓不到。" % E.ERROR_CARD_KEY)
    L.append("")
    L.append("## 九、独立画板文件")
    L.append("| 文件 | 内容 |")
    L.append("| --- | --- |")
    L.append("| `docs/index.html` | 主画板（默认本月） |")
    for r in E.RANGES:
        L.append("| `docs/range_%s.html` | 时间范围「%s」画板 |" % (E.RANGE_TAGS[r], r))
    for st, path, title in E.STATE_PAGES:
        L.append("| `%s` | %s |" % (path, title))
    for k, _lbl, _unit in E.CARD_DEFS:
        L.append("| `docs/%s` | 列表占位页（%s） |" % (E.list_file(k), _lbl))
    for lead in E.SLA_LEADS:
        L.append("| `docs/%s` | 线索详情占位页（%s） |" % (E.lead_file(lead["id"]), lead["id"]))
    L.append("")
    L.append("## 十、截图")
    L.append("| 截图 | 内容 |")
    L.append("| --- | --- |")
    L.append("| `docs/shots/sla_warning.png` | SLA 预警区：已超时标红 + 未超时剩余分钟数 |")
    L.append("| `docs/shots/state_empty.png` | 新入职业务员无数据空态画板 |")
    L.append("| `docs/shots/state_loading.png` | 指标加载骨架画板 |")
    L.append("| `docs/shots/state_card_error.png` | 单张指标卡报错画板（其余 5 张正常） |")
    L.append("| `docs/shots/state_page_error.png` | 整页报错画板 |")
    L.append("| `docs/shots/range_week.png` | 本周画板 |")
    L.append("| `docs/shots/range_quarter.png` | 本季度画板 |")
    L.append("")
    return "\n".join(L) + "\n"


def elements_md():
    M = []
    M.append("# 元素清单与字段说明 · %s" % E.PAGE_ID)
    M.append("")
    M.append("页面编号 %s，路径 %s，1440 宽画板。" % (E.PAGE_ID, E.PAGE_PATH))
    M.append("")
    M.append("| 区块 | data 属性 | 内容 |")
    M.append("| --- | --- | --- |")
    M.append("| 指标卡 | data-card（<a href>） | %d 张，每张带环比 delta，点击跳列表占位页 |" % len(E.CARD_DEFS))
    M.append("| 今日任务 | data-task-row | %d 类，按时间升序 |" % len(E.TASK_KINDS))
    M.append("| SLA 预警 | data-sla / data-sla-link | %d 条线索，1 超时 + 2 未超时，点击进线索详情占位页 |" % len(E.SLA_LEADS))
    M.append("| 公海提醒 | data-sea | %d 条 |" % len(E.SEA_WARN))
    M.append("| 目标环形图 | targetRing | data-rate + data-target + data-area |")
    M.append("| 快捷按钮 | data-quick | %d 个 |" % len(E.QUICK_ACTIONS))
    M.append("| 时间范围 | data-range（<a href>） | %d 种，点击跳对应范围画板 |" % len(E.RANGES))
    M.append("| 状态帧 | data-frame / data-state | %d 种，另 %d 个独立状态画板 |"
             % (len(E.STATE_FRAMES), len(E.STATE_PAGES)))
    M.append("| 列表占位页 | data-card-page | %d 个 |" % len(E.CARD_DEFS))
    M.append("| 线索详情占位页 | data-lead | %d 个 |" % len(E.SLA_LEADS))
    return "\n".join(M) + "\n"
