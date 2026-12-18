# 业务员首页看板原型：指标卡、今日任务与 SLA 预警（SL-HOME /sales/home）

本包为「业务员工作台首页业务看板 SL-HOME（/sales/home）」的可点击原型：1440 宽中保真线框、单文件静态 HTML（断网双击可用）。含 6 张指标卡（本月新增线索 / 待首次响应线索 / 本月带看次数 / 在谈报价单数 / 本月签约面积以平方米计 / 本月签约金额以元显示），每张带与上月对比的升降箭头，点击跳到各自列表占位页（6 个）；今日任务四类按时间排序可勾选完成；SLA 预警区已超时标红、未超时显示剩余分钟数，点击线索进线索详情占位页（3 个）；即将回收到公海的线索提醒；本月目标完成率环形图；三个快捷按钮；三种时间范围画板（本周 / 本月 / 本季度，各自一套数值与目标）；四种状态帧（新入职空态 / 加载骨架 / 单卡报错 / 整页报错）各带独立画板；docs/shots/ 下 7 张真实截图。

## 一条命令复跑

```
python tools/gen.py             # 重新生成 docs/ 下全部交付物
python tools/verify.py          # 逐条断言 AC（66 条），任何一条失败即非零退出
python -m pytest tests -q       # 用例逐条断言渲染后的 HTML 与 engine 规则（无 CSV 期望文件）
python tools/mutate.py          # 变异测试：改坏引擎 22 处，每处都必须让 verify 变红
python tools/shots.py           # 用真实无头浏览器重出 docs/shots/*.png（需 playwright + Edge/Chromium）
python tools/build_docs.py      # 由实跑结果重生成 README / DATA_PROVENANCE / ACCEPTANCE
python tools/make_zip.py        # 打包 + SHA256SUMS
```

## 环境依赖

- Python 3.11+（标准库即可跑 gen / verify / pytest / mutate / build_docs / make_zip）
- 不需要数据库；页面为纯静态 HTML，零外链零网络请求
- 断言读的是已落盘的 docs/shots/*.png 字节，不依赖浏览器；重出截图（tools/shots.py）才需要 playwright + Edge/Chromium，缺则打印 UNAVAILABLE 并如实标注未跑

## 目录

| 路径 | 内容 |
| --- | --- |
| `pkg/engine.py` | 业务规则引擎 + 示例定义 + 情形编号 |
| `pkg/page.py` | 渲染器：engine + 页面模板 → 服务端渲染 HTML（主画板/范围画板/状态画板/占位页）；docs/INTERACTION.md 与 ELEMENTS.md 由 pkg/render.py 渲染 |
| `docs/index.html` | 单文件可点击原型（6 指标卡 + 今日任务 + SLA 预警 + 公海提醒 + 目标环形图 + 4 状态帧），零外链，断网双击可用 |
| `docs/range_week.html / range_month.html / range_quarter.html` | 三种时间范围独立画板（各自一套数值、环比与目标） |
| `docs/state_empty.html / state_loading.html / state_card_error.html / state_page_error.html` | 四种状态的独立画板，打开即呈现对应状态 |
| `docs/list_*.html` | 6 个列表占位页（每张指标卡一张，点击指标卡跳转到此） |
| `docs/lead_L-0001.html / lead_L-0002.html / lead_L-0003.html` | 3 个线索详情占位页（点击 SLA 预警线索跳转到此） |
| `docs/shots/*.png` | 7 张真实截图：SLA 预警区、空态、加载骨架、单卡报错、整页报错、本周画板、本季度画板 |
| `docs/INTERACTION.md` | 交互说明（逐条「触发 → 效果」+ 6 张卡去哪一页 + 各画板清单） |
| `docs/ELEMENTS.md` | 元素清单与字段说明 |
| `pkg/ 与 tools/` | 渲染引擎与自检工具（gen/verify/shots/mutate/build_docs/pii_scan/make_zip/selfcheck） |
| `tools/verify.py` | AC 断言器（66 条，非零退出可接 CI） |
| `tools/mutate.py` | 变异测试（22 处） |
| `tools/pii_scan.py` | PII 扫描（手机 / 邮箱 / 身份证 / 银行卡） |
| `tools/shots.py` | 截图（真实无头浏览器渲染，缺浏览器时明说未跑） |
| `report/` | 实跑日志快照（verify/mutate/pytest/gen/pii；不进校验和） |

## 口径说明

- 页面编号 SL-HOME，路径 /sales/home，1440 宽画板，中保真线框。
- 6 张指标卡名称与工单逐字一致：本月新增线索、待首次响应线索、本月带看次数、在谈报价单数、本月签约面积、本月签约金额。
- 每张卡带与上月对比的升降箭头；本月签约面积以平方米计、本月签约金额以元显示。
- 今日任务四类：待回访、待带看、报价待提交、审批待处理，按时间排序、可勾选完成。
- SLA 预警：首次响应已超时标红，未超时显示剩余分钟数。
- 即将回收到公海的线索显示剩余天数。
- 本月目标完成率环形图，目标为虚构值 600 平方米。
- 快捷按钮三个：新建线索、新建报价、查看房态。
- 时间范围本周 / 本月 / 本季度三种。
- 状态帧四种：新入职业务员无数据空态、指标加载骨架、单张指标卡报错（其余 5 张正常）、整页报错。

## 复跑的两种模式

- 断言对象是渲染后的 HTML 与 engine 规则常量，不读数据层；且 AC1~AC4 只取主画板区块，不整页扫（单卡报错帧里也有 5 张正常卡，整页扫会重复计数）
- 工单字面量硬编码在 pkg/checks.py 的 WANT_* 里，与 engine 常量完全独立——拿 engine 当期望值，改坏常量时两边同变，断言必然全绿
