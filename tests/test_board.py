# -*- coding: utf-8 -*-
"""pytest 用例：与 tools/verify.py 互为独立路径（这里用 pytest 断言，verify 用 kitlib.checks）。"""
import os
import re
import struct
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "pkg"))
import engine as E    # noqa: E402

DOCS = os.path.join(ROOT, "docs")


def rd(name):
    with open(os.path.join(DOCS, name), encoding="utf-8") as f:
        return f.read()


def h():
    return rd("index.html")


def board_of(text):
    """只取主画板：状态帧区块里有第二套卡（报错帧），整页扫会重复计数。"""
    i = text.find('<div class="panel"><h3>状态帧</h3>')
    return text[:i] if i > 0 else text


def board():
    return board_of(h())


CARD_RX = re.compile(
    r'<a class="card" href="([^"]+)" data-card="([^"]+)" data-card-state="normal">'
    r'\s*<div class="lb">([^<]+)</div>\s*<div class="vl">([^<]+)<span class="un">([^<]+)</span></div>'
    r'\s*<div class="delta (up|down|flat)" data-delta="[^"]+">([^<]+)</div>')


def cards_of(text):
    return CARD_RX.findall(board_of(text))


def test_six_cards_names():
    got = [c[2] for c in cards_of(h())]
    assert got == ["本月新增线索", "待首次响应线索", "本月带看次数", "在谈报价单数",
                   "本月签约面积", "本月签约金额"]


def test_every_card_has_delta():
    d = [c[5] for c in cards_of(h())]
    assert len(d) == 6
    assert len(set(d)) >= 2, "必须同时有升与降，否则箭头是假的"


def test_units_verbatim():
    assert '<span class="un">平方米</span>' in board()
    assert re.search(r'<span class="un">元</span>', board()) is not None


def test_card_links_go_to_six_distinct_pages():
    hrefs = [c[0] for c in cards_of(h())]
    assert hrefs == ["list_new_leads.html", "list_pending_first.html", "list_visits.html",
                     "list_quotes.html", "list_signed_area.html", "list_signed_amount.html"]
    for f in hrefs:
        assert os.path.exists(os.path.join(DOCS, f)), f
        assert "列表占位页" in rd(f) and "返回看板" in rd(f)


def test_sla_links_go_to_three_lead_pages():
    got = re.findall(r'data-sla-link="([^"]+)"', h())
    assert got == ["L-0001", "L-0002", "L-0003"]
    for lid in got:
        assert os.path.exists(os.path.join(DOCS, "lead_%s.html" % lid))
        assert "线索详情占位页" in rd("lead_%s.html" % lid) and lid in rd("lead_%s.html" % lid)


def test_range_pills_are_real_links():
    got = re.findall(r'<a class="pill[^"]*" data-range="[^"]+" href="([^"]+)">', h())
    assert got == ["range_week.html", "range_month.html", "range_quarter.html"]
    assert "querySelectorAll('[data-range]')" not in h()


def test_three_range_boards_have_different_numbers():
    vals = {f: [c[3] for c in cards_of(rd(f))] for f in
            ("range_week.html", "range_month.html", "range_quarter.html")}
    assert vals["range_week.html"] == ["12", "3", "6", "2", "126.0", "420,000"]
    assert vals["range_month.html"] == ["48", "12", "26", "9", "520.5", "1,846,000"]
    assert vals["range_quarter.html"] == ["135", "30", "71", "24", "1485.0", "5,210,000"]
    assert len({board_of(rd(f)) for f in
                ("range_week.html", "range_month.html", "range_quarter.html")}) == 3


@pytest.mark.parametrize("fn,rate,target,label", [
    ("range_week.html", "63.0", "200", "本周目标完成率"),
    ("range_month.html", "86.8", "600", "本月目标完成率"),
    ("range_quarter.html", "82.5", "1800", "本季度目标完成率"),
])
def test_target_ring_per_range(fn, rate, target, label):
    t = rd(fn)
    m = re.search(r'id="targetRing" data-rate="([\d.]+)" data-target="([\d.]+)"', t)
    assert m and m.group(1) == rate and m.group(2) == target
    assert label in t


@pytest.mark.parametrize("remain,expect", [(-35, "overdue"), (0, "soon"), (25, "soon"),
                                           (60, "soon"), (61, "normal")])
def test_sla_state_boundary(remain, expect):
    assert E.sla_state(remain) == expect


def test_sla_overdue_marked_red():
    s = h().split('id="slaTable"')[1].split("</table>")[0]
    assert 'class="overdue"' in s
    assert "已超时 35 分钟" in s
    assert "剩余 25 分钟" in s and "剩余 50 分钟" in s


def test_card_error_keeps_other_five():
    seg = h().split('id="frame-card_error"')[1].split('id="frame-page_error"')[0]
    st = re.findall(r'data-card="([^"]+)" data-card-state="(error|normal)"', seg)
    assert len(st) == 6
    assert len([x for x in st if x[1] == "error"]) == 1
    assert len([x for x in st if x[1] == "normal"]) == 5


def test_state_boards_render_their_own_state():
    se = rd("state_empty.html")
    assert 'data-state="newbie"' in se and "还没有属于你的线索与商机" in se
    assert cards_of(se) == []
    sl = rd("state_loading.html")
    assert 'data-state="loading"' in sl and sl.count('class="sk"') >= 12 and cards_of(sl) == []
    sc = rd("state_card_error.html")
    st = re.findall(r'data-card="([^"]+)" data-card-state="(error|normal)"', board_of(sc))
    assert len([x for x in st if x[1] == "error"]) == 1 and "加载失败" in sc
    sp = rd("state_page_error.html")
    assert "BOARD_UNAVAILABLE" in sp and "重新加载" in sp and cards_of(sp) == []
    assert len({h(), se, sl, sc, sp}) == 5


def test_four_frames():
    got = re.findall(r'<div class="frame" id="frame-([a-z_]+)" data-frame=', h())
    assert got == ["newbie", "loading", "card_error", "page_error"]


def test_skeleton_width_is_valid_css():
    assert "%%" not in h()
    assert "width:60%" in h() and "width:80%" in h()


def test_tasks_sorted_and_kinds():
    assert [t["at"] for t in E.tasks_sorted()] == sorted(t["at"] for t in E.TASKS)
    assert [t["at"] for t in E.TASKS] != sorted(t["at"] for t in E.TASKS), "原始数据须乱序，否则排序没被测"
    assert sorted(set(t["kind"] for t in E.TASKS)) == sorted(E.TASK_KINDS)


def test_toggle_task():
    out = E.toggle_task(E.TASKS, 0)
    assert out[0]["done"] is True
    assert E.TASKS[0]["done"] is False, "不能改原对象"


def test_target_rate():
    assert E.target_rate() == 86.8
    assert E.target_rate("本月", 600.0, 600.0) == 100.0
    assert E.target_rate("本月", 0.0, 600.0) == 0.0
    assert E.target_rate("本周") == 63.0 and E.target_rate("本季度") == 82.5


def test_quick_actions_and_ranges():
    assert E.QUICK_ACTIONS == ["新建线索", "新建报价", "查看房态"]
    assert E.RANGES == ["本周", "本月", "本季度"]


def test_interaction_md_covers_triggers_and_effects():
    it = rd("INTERACTION.md")
    for kw in ("点击指标卡", "列表占位页", "SLA 预警线索", "线索详情占位页",
               "时间范围胶囊", "随范围变化", "不随范围变化", "勾选今日任务",
               "data-done", "data-tasks-done", "状态帧胶囊", "快捷按钮", "data-quick-clicked"):
        assert kw in it, kw
    for f in ("list_new_leads.html", "list_signed_amount.html", "lead_L-0001.html", "range_week.html"):
        assert f in it, f


def test_screenshots_are_real_png():
    names = ["sla_warning.png", "state_empty.png", "state_loading.png", "state_card_error.png",
             "state_page_error.png", "range_week.png", "range_quarter.png"]
    blobs = set()
    for n in names:
        p = os.path.join(DOCS, "shots", n)
        assert os.path.exists(p), n
        b = open(p, "rb").read()
        assert b[:8] == b"\x89PNG\r\n\x1a\n" and len(b) >= 2000, n
        w, hh = struct.unpack(">II", b[16:24])
        assert w == 1440 and hh >= 200, (n, w, hh)
        blobs.add(b)
    assert len(blobs) == len(names), "截图不能是同一张复制"


def test_no_real_pii():
    page = h()
    for rx in (r"\d{11}", r"[\w.]+@[\w.]+"):
        assert re.search(rx, page) is None, rx


def test_fiction_names():
    assert all(c["company"].startswith("示例") for c in E.SLA_LEADS)
    assert all(x["id"].startswith("L-") for x in E.SLA_LEADS)
