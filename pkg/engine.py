# -*- coding: utf-8 -*-
"""业务员首页看板的领域模型与规则常量。

★ 全部可被变异改动的行为收敛在本文件（spec.engine_rel 指向这里）：
  6 张指标卡、三种时间范围的数值与目标、SLA 阈值、任务类型、快捷按钮、状态帧。

工单点名的 6 张指标卡（名称逐字）：
  本月新增线索 / 待首次响应线索 / 本月带看次数 / 在谈报价单数 /
  本月签约面积以平方米计 / 本月签约金额以元显示
所有数值与企业名均为虚构，站点 SITE-DEMO。
"""

PAGE_ID = "SL-HOME"
PAGE_PATH = "/sales/home"

# ---- 单位（工单逐字：面积以平方米计，金额以元显示） ----
AREA_UNIT = "平方米"
AMOUNT_UNIT = "元"
AMOUNT_DISPLAY_UNIT = AMOUNT_UNIT

# ---- 6 张指标卡定义（key, 名称, 单位） ----
CARD_DEFS = [
    ("new_leads", "本月新增线索", "条"),
    ("pending_first", "待首次响应线索", "条"),
    ("visits", "本月带看次数", "次"),
    ("quotes", "在谈报价单数", "单"),
    ("signed_area", "本月签约面积", AREA_UNIT),
    ("signed_amount", "本月签约金额", AMOUNT_UNIT),
]
CARD_LABELS = [c[1] for c in CARD_DEFS]
CARD_KEYS = [c[0] for c in CARD_DEFS]

# ---- 三种时间范围各自一套虚构数值（cur=本期值, prev=上期对比值） ----
# 三个范围画板必须真的不一样：数值、环比、目标面积与目标口径都随范围变化。
RANGES = ["本周", "本月", "本季度"]
RANGE_DEFAULT = "本月"
RANGE_TAGS = {"本周": "week", "本月": "month", "本季度": "quarter"}
RANGE_DATA = {
    "本周": {
        "cur": [12, 3, 6, 2, 126.0, 420000],
        "prev": [10, 4, 5, 1, 150.0, 380000],
        "target_area": 200.0,
        "target_label": "本周目标完成率",
    },
    "本月": {
        "cur": [48, 12, 26, 9, 520.5, 1846000],
        "prev": [40, 9, 31, 7, 610.0, 2105000],
        "target_area": 600.0,
        "target_label": "本月目标完成率",
    },
    "本季度": {
        "cur": [135, 30, 71, 24, 1485.0, 5210000],
        "prev": [120, 35, 68, 21, 1320.0, 4700000],
        "target_area": 1800.0,
        "target_label": "本季度目标完成率",
    },
}


def cards_for(range_=RANGE_DEFAULT):
    """某个时间范围下的 6 张指标卡（key, 名称, 单位, 本期值, 上期值）。"""
    d = RANGE_DATA[range_]
    out = []
    for i, (k, lbl, unit) in enumerate(CARD_DEFS):
        out.append((k, lbl, unit, d["cur"][i], d["prev"][i]))
    return out


CARDS = cards_for(RANGE_DEFAULT)

# ---- 指标卡跳转的列表占位页（每张卡一页） ----
LIST_PAGES = {
    "new_leads": ("docs/list_new_leads.html", "/sales/new_leads", "线索列表"),
    "pending_first": ("docs/list_pending_first.html", "/sales/pending-first", "待首次响应线索列表"),
    "visits": ("docs/list_visits.html", "/sales/visits", "带看记录列表"),
    "quotes": ("docs/list_quotes.html", "/sales/quotes", "报价单列表"),
    "signed_area": ("docs/list_signed_area.html", "/sales/signed-area", "签约面积明细"),
    "signed_amount": ("docs/list_signed_amount.html", "/sales/signed-amount", "签约金额明细"),
}


def list_file(card_key):
    """卡片对应的列表占位页文件名（与 docs/ 同目录，用相对 href）。"""
    return LIST_PAGES[card_key][0].split("/")[-1]


# ---- SLA 预警 ----
SLA_THRESHOLD_MIN = 60          # 首次响应剩<=60 分钟为「即将超时」
SLA_OVERDUE_MARK = "超时"
SLA_REMAIN_TEMPLATE = "剩余 %d 分钟"
# 一条已超时、两条未超时（用于 AC2 的标红与剩余分钟数两条判据）
SLA_LEADS = [
    {"id": "L-0001", "company": "示例智造一公司", "remain": -35},
    {"id": "L-0002", "company": "示例新材二公司", "remain": 25},
    {"id": "L-0003", "company": "示例物流三公司", "remain": 50},
]


def lead_file(lead_id):
    """线索详情占位页的文件名（与 docs/ 同目录）。"""
    return "lead_%s.html" % lead_id


# ---- 今日任务（四类，按时间排序） ----
TASK_KINDS = ["待回访", "待带看", "报价待提交", "审批待处理"]
# ★ 故意乱序存放：若按时间写死，tasks_sorted() 与 list() 结果相同，
#   「不再按时间排序」这个变异就永远抓不到（本单第一版 M11 就是这样 MISSED 的）。
TASKS = [
    {"kind": "审批待处理", "at": "16:00", "text": "折扣审批 1 单", "done": False},
    {"kind": "待回访", "at": "09:30", "text": "回访示例智造一公司", "done": False},
    {"kind": "报价待提交", "at": "14:00", "text": "示例新材二公司报价单", "done": False},
    {"kind": "待带看", "at": "10:30", "text": "带看 A 座 301 单元", "done": False},
]

# ---- 公海回收提醒 ----
SEA_WARN_DAYS = 3
SEA_WARN = [{"company": "示例物流三公司", "days_left": 2},
            {"company": "示例能源四公司", "days_left": 3}]

# ---- 目标完成率 ----
TARGET_AREA = RANGE_DATA[RANGE_DEFAULT]["target_area"]
TARGET_LABEL = RANGE_DATA[RANGE_DEFAULT]["target_label"]

# ---- 快捷按钮 ----
QUICK_ACTIONS = ["新建线索", "新建报价", "查看房态"]

# ---- 状态帧 ----
STATE_FRAMES = [
    ("newbie", "新入职业务员无数据空态"),
    ("loading", "指标加载骨架"),
    ("card_error", "单张指标卡报错"),
    ("page_error", "整页报错"),
]
STATE_IDS = [s[0] for s in STATE_FRAMES]
# 单卡报错时，其余 5 张必须正常显示 —— 报错的是哪一张写死在常量里
ERROR_CARD_KEY = "visits"

# 独立状态画板：(state, 文件名, 标题)
STATE_PAGES = [
    ("newbie", "docs/state_empty.html", "新入职业务员无数据空态"),
    ("loading", "docs/state_loading.html", "指标加载骨架"),
    ("card_error", "docs/state_card_error.html", "单张指标卡报错"),
    ("page_error", "docs/state_page_error.html", "整页报错"),
]


def pct(cur, prev):
    """环比：返回 (方向, 百分点字符串)。prev<=0 时不给百分比。"""
    if prev is None or prev <= 0:
        return ("flat", "—")
    diff = (cur - prev) / float(prev) * 100.0
    if diff > 0:
        return ("up", "+%.1f%%" % diff)
    if diff < 0:
        return ("down", "%.1f%%" % diff)
    return ("flat", "0.0%")


def display_value(card):
    """数值显示：面积保留 1 位小数，金额按千分位，整数原样。"""
    key, _label, unit, cur, _prev = card
    if key == "signed_area":
        return "%.1f" % cur
    if key == "signed_amount":
        return "{:,}".format(int(cur))
    return str(cur)


def sla_state(remain):
    """SLA 三态：已超时 / 即将超时 / 正常。"""
    if remain < 0:
        return "overdue"
    if remain <= SLA_THRESHOLD_MIN:
        return "soon"
    return "normal"


def sla_text(remain):
    if remain < 0:
        return "已%s %d 分钟" % (SLA_OVERDUE_MARK, -remain)
    return SLA_REMAIN_TEMPLATE % remain


def overdue_count(leads=None):
    leads = SLA_LEADS if leads is None else leads
    return len([x for x in leads if x["remain"] < 0])


def target_area_for(range_=RANGE_DEFAULT):
    return RANGE_DATA[range_]["target_area"]


def target_label_for(range_=RANGE_DEFAULT):
    return RANGE_DATA[range_]["target_label"]


def target_rate(range_=RANGE_DEFAULT, area=None, target=None):
    """目标完成率（百分比，保留 1 位）。area/target 不给就取该范围的虚构值。"""
    d = RANGE_DATA[range_]
    if area is None:
        area = d["cur"][4]
    if target is None:
        target = d["target_area"]
    if not target:
        return 0.0
    return round(area / float(target) * 100.0, 1)


def tasks_sorted():
    return sorted(TASKS, key=lambda t: t["at"])


def toggle_task(tasks, idx):
    """勾选完成：就地翻转。返回新列表（不改原对象）。"""
    out = [dict(t) for t in tasks]
    out[idx]["done"] = not out[idx]["done"]
    return out


def card_error(keys=None):
    """单张指标卡报错：返回报错的 key，其余必须正常。"""
    keys = CARD_KEYS if keys is None else keys
    return ERROR_CARD_KEY if ERROR_CARD_KEY in keys else None
