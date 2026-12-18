# -*- coding: utf-8 -*-
"""真实浏览器截图：docs/shots/*.png（1440 宽，无头 Edge/Chromium 渲染，不是画图冒充）。

需要 playwright 与 Edge/Chromium；缺任一项打印 UNAVAILABLE 并退出 0（如实说明没跑）。
产出：
  shots/state_empty.png     新入职业务员无数据空态画板
  shots/state_loading.png   指标加载骨架画板
  shots/state_card_error.png 单张指标卡报错画板（其余 5 张正常）
  shots/state_page_error.png 整页报错画板
  shots/sla_warning.png     SLA 预警区（已超时标红 + 剩余分钟数，1440 宽切片）
  shots/range_week.png      本周画板
  shots/range_quarter.png   本季度画板
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SHOTS = os.path.join(DOCS, "shots")
W, H = 1440, 900


def url(name):
    return "file:///" + os.path.join(DOCS, name).replace("\\", "/")


def main():
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        print("UNAVAILABLE: 未安装 playwright（%s）——未跑，不算通过" % e)
        return 0
    os.makedirs(SHOTS, exist_ok=True)
    pw = sync_playwright().start()
    try:
        b = pw.chromium.launch(channel="msedge", headless=True)
    except Exception as e:
        print("UNAVAILABLE: 本机起不了 Edge/Chromium 无头浏览器（%s）——未跑" % str(e)[:200])
        pw.stop()
        return 0
    out = []
    try:
        pg = b.new_page(viewport={"width": W, "height": H})
        for html, png in (("state_empty.html", "state_empty.png"),
                          ("state_loading.html", "state_loading.png"),
                          ("state_card_error.html", "state_card_error.png"),
                          ("state_page_error.html", "state_page_error.png"),
                          ("range_week.html", "range_week.png"),
                          ("range_quarter.html", "range_quarter.png")):
            pg.goto(url(html))
            pg.wait_for_timeout(150)
            dst = os.path.join(SHOTS, png)
            pg.screenshot(path=dst, full_page=True)
            out.append((png, os.path.getsize(dst)))
        # SLA 预警区：1440 宽切片，把已超时标红与两条剩余分钟数都裁进来
        pg.goto(url("index.html"))
        pg.wait_for_timeout(150)
        box = pg.locator("#slaTable").bounding_box()
        clip = {"x": 0, "y": max(0, box["y"] - 40), "width": W, "height": box["height"] + 70}
        dst = os.path.join(SHOTS, "sla_warning.png")
        pg.screenshot(path=dst, clip=clip, full_page=True)
        out.append(("sla_warning.png", os.path.getsize(dst)))
        b.close()
    finally:
        pw.stop()
    for name, size in out:
        print("[ OK ] shot %-24s %d bytes" % (name, size))
    print("SHOTS %d/7" % len(out))
    return 0 if len(out) == 7 else 1


if __name__ == "__main__":
    sys.exit(main())
