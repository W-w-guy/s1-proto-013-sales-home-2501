# -*- coding: utf-8 -*-
"""业务员首页看板的领域模型与规则常量。

★ 全部可被变异改动的行为收敛在本文件（spec.engine_rel 指向这里）：
  6 张指标卡、SLA 阈值、任务类型、快捷按钮、时间范围、状态帧、目标值。

工单点名的 6 张指标卡（名称逐字）：
  本月新增线索 / 待首次响应线索 / 本月带看次数 / 在谈报价单数 /
  本月签约面积以平方米计 / 本月签约金额以元显示
所有数值与企业名均为虚构，站点 SITE-DEMO。
"""

PAGE_ID = "SL-HOME"
PAGE_PATH = "/sales/home"

# ---- 6 张指标卡（key, 名称, 单位, 本月值, 上月值） ----
# 「本月签约面积以平方米计」「本月签约金额以元显示」—— 单位逐字断言，页面直接引用这两个常量
AREA_UNIT = "平方米"
AMOUNT_UNIT = "元"
# 金额以元显示（工单要求），内部不做分/元换算展示
AMOUNT_DISPLAY_UNIT = AMOUNT_UNIT

CARDS = [
    ("new_leads", "本月新增线索", "条", 48, 40),
    ("pending_first", "待首次响应线索", "条", 12, 9),
    ("visits", "本月带看次数", "次", 26, 31),
    ("quotes", "在谈报价单数", "单", 9, 7),
    ("signed_area", "本月签约面积", AREA_UNIT, 520.5, 610.0),
    ("signed_amount", "本月签约金额", AMOUNT_UNIT, 1846000, 2105000),
]
CARD_LABELS = [c[1] for c in CARDS]
CARD_KEYS = [c[0] for c in CARDS]
# 「本月签约面积以平方米计」「本月签约金额以元显示」—— 单位逐字断言
AREA_UNIT = "平方米"
AMOUNT_UNIT = "元"
# 金额以元显示（工单要求），内部不做分/元换算展示
AMOUNT_DISPLAY_UNIT = AMOUNT_UNIT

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
TARGET_AREA = 600.0             # 目标为虚构值（工单举例：签约 600 平方米）
TARGET_LABEL = "本月目标完成率"

# ---- 快捷按钮 ----
QUICK_ACTIONS = ["新建线索", "新建报价", "查看房态"]

# ---- 时间范围 ----
RANGES = ["本周", "本月", "本季度"]
RANGE_DEFAULT = "本月"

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


def target_rate(area=None, target=None):
    """目标完成率（百分比，保留 1 位）。"""
    area = (CARDS[4][3] if area is None else area)
    target = (TARGET_AREA if target is None else target)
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
