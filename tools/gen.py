# -*- coding: utf-8 -*-
"""生成交付物：docs/index.html（主画板）+ 时间范围/状态画板 + 列表与线索占位页
+ INTERACTION.md + ELEMENTS.md。

产品全部由 pkg/ 渲染，本脚本只负责落盘；重复执行产出逐字节一致
（无随机、无当前时间、基准日固定，写文件统一 newline="\n"）。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "pkg"))
import engine as E                                    # noqa: E402
import page as P                                      # noqa: E402
import render as R                                    # noqa: E402

DOCS = os.path.join(ROOT, "docs")


def w(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("WROTE %s %d bytes" % (os.path.relpath(path, ROOT).replace(os.sep, "/"),
                                 os.path.getsize(path)))


def main():
    os.makedirs(DOCS, exist_ok=True)
    # 主画板（默认本月）
    w(os.path.join(DOCS, "index.html"), P.render(range_=E.RANGE_DEFAULT))
    # 三种时间范围各一份独立画板（各自一套数值与目标）
    for r in E.RANGES:
        w(os.path.join(DOCS, "range_%s.html" % E.RANGE_TAGS[r]), P.render(range_=r))
    # 四种状态各一份独立画板（打开即呈现该状态，不用点状态胶囊）
    for state, rel, _title in E.STATE_PAGES:
        w(os.path.join(DOCS, os.path.basename(rel)), P.render(range_=E.RANGE_DEFAULT, state=state))
    # 6 个列表占位页（指标卡跳转目标）
    for k in E.CARD_KEYS:
        w(os.path.join(DOCS, E.list_file(k)), P.render_list(k))
    # 3 个线索详情占位页（SLA 预警跳转目标）
    for lead in E.SLA_LEADS:
        w(os.path.join(DOCS, E.lead_file(lead["id"])), P.render_lead(lead))

    w(os.path.join(DOCS, "INTERACTION.md"), R.interaction_md())
    w(os.path.join(DOCS, "ELEMENTS.md"), R.elements_md())
    print("cards=%d tasks=%d sla=%d frames=%d ranges=%d"
          % (len(E.CARD_DEFS), len(E.TASK_KINDS), len(E.SLA_LEADS),
             len(E.STATE_FRAMES), len(E.RANGES)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
