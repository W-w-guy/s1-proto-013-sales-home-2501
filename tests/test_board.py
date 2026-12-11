# -*- coding: utf-8 -*-
"""pytest 用例：与 tools/verify.py 互为独立路径（这里用 pytest 断言，verify 用 kitlib.checks）。"""
import os
import re
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "pkg"))
import engine as E    # noqa: E402
import page as P      # noqa: E402

HTML = os.path.join(ROOT, "docs", "index.html")


def h():
    return open(HTML, encoding="utf-8").read()


def board():
    """只取主画板：单卡报错帧里也有 5 张正常卡，整页扫会重复计数。"""
    return h().split('id="frame-newbie"')[0]


def test_six_cards_names():
    got = re.findall(r'<div class="lb">([^<]+)</div>\s*<div class="vl">', board())
    assert got == ["本月新增线索", "待首次响应线索", "本月带看次数", "在谈报价单数",
                   "本月签约面积", "本月签约金额"]


def test_every_card_has_delta():
    d = re.findall(r'<div class="delta (up|down|flat)"', board())
    assert len(d) == 6
    assert len(set(d)) >= 2, "必须同时有升与降，否则箭头是假的"


def test_units_verbatim():
    assert '<span class="un">平方米</span>' in board()
    assert re.search(r'<span class="un">元</span>', board()) is not None


@pytest.mark.parametrize("remain,expect", [(-35, "overdue"), (0, "soon"), (25, "soon"),
                                           (60, "soon"), (61, "normal")])
def test_sla_state_boundary(remain, expect):
    assert E.sla_state(remain) == expect


def test_sla_overdue_marked_red():
    s = h().split('id="slaTable"')[1].split("</table>")[0]
    assert 'class="overdue"' in s
    assert "已超时" in s


def test_card_error_keeps_other_five():
    seg = h().split('id="frame-card_error"')[1].split('id="frame-page_error"')[0]
    st = re.findall(r'data-card="([^"]+)" data-card-state="(error|normal)"', seg)
    assert len(st) == 6
    assert len([x for x in st if x[1] == "error"]) == 1
    assert len([x for x in st if x[1] == "normal"]) == 5


def test_four_frames():
    got = re.findall(r'<div class="frame" id="frame-([a-z_]+)" data-frame=', h())
    assert got == ["newbie", "loading", "card_error", "page_error"]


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
    assert E.target_rate(600.0, 600.0) == 100.0
    assert E.target_rate(0.0, 600.0) == 0.0


def test_quick_actions_and_ranges():
    assert E.QUICK_ACTIONS == ["新建线索", "新建报价", "查看房态"]
    assert E.RANGES == ["本周", "本月", "本季度"]


def test_no_real_pii():
    page = h()
    for rx in (r"\d{11}", r"[\w.]+@[\w.]+"):
        assert re.search(rx, page) is None, rx


def test_fiction_names():
    assert all(c["company"].startswith("示例") for c in E.SLA_LEADS)
    assert all(x["id"].startswith("L-") for x in E.SLA_LEADS)
