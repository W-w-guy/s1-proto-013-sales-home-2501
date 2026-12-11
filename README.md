# 业务员首页看板原型：指标卡、今日任务与 SLA 预警（SL-HOME /sales/home）

本包为「业务员工作台首页业务看板 SL-HOME（/sales/home）」的可点击原型：1440 宽中保真线框、单文件静态 HTML（断网双击可用）。含 6 张指标卡（本月新增线索 / 待首次响应线索 / 本月带看次数 / 在谈报价单数 / 本月签约面积以平方米计 / 本月签约金额以元显示），每张带与上月对比的升降箭头；今日任务四类按时间排序可勾选完成；SLA 预警区已超时标红、未超时显示剩余分钟数；即将回收到公海的线索提醒；本月目标完成率环形图；三个快捷按钮；三种时间范围画板；四种状态帧（新入职空态 / 加载骨架 / 单卡报错 / 整页报错）。

## 一条命令复跑

```
python tools/gen.py             # 重新生成 docs/ 下全部交付物
python tools/verify.py          # 逐条断言 AC（42 条），任何一条失败即非零退出
python -m pytest tests -q       # 用例逐条比对 CSV 期望值
python tools/mutate.py          # 变异测试：改坏引擎 16 处，每处都必须让 verify 变红
python tools/build_docs.py      # 由实跑结果重生成 README / DATA_PROVENANCE / ACCEPTANCE
python tools/make_zip.py        # 打包 + SHA256SUMS
```

## 环境依赖

- Python 3.11+（标准库即可跑 gen / verify / pytest / mutate）
- 无需浏览器、无需数据库；页面为纯静态 HTML

## 目录

| 路径 | 内容 |
| --- | --- |
| `pkg/engine.py` | 业务规则引擎 + 示例定义 + 情形编号 |
| `pkg/page.py` | 逐例 Markdown 渲染 |
| `docs/index.html` | 单文件可点击原型（6 指标卡 + 今日任务 + SLA 预警 + 公海提醒 + 目标环形图 + 4 状态帧），零外链，断网双击可用 |
| `docs/range_week.html / range_month.html / range_quarter.html` | 三种时间范围独立画板 |
| `docs/state_empty.html / state_card_error.html` | 空态与单卡报错独立画板 |
| `docs/INTERACTION.md` | 交互说明（6 卡与环比、任务、SLA 阈值、公海、目标、快捷按钮、状态帧、画板清单） |
| `docs/ELEMENTS.md` | 元素清单与字段说明 |
| `pkg/ 与 tools/` | 渲染引擎与 7 个自检工具（gen/verify/pytest/mutate/build_docs/pii_scan/make_zip） |
| `tools/verify.py` | AC 断言器（42 条，非零退出可接 CI） |
| `tools/mutate.py` | 变异测试（16 处） |
| `tools/pii_scan.py` | PII 扫描（手机 / 邮箱 / 身份证 / 银行卡） |
| `report/` | 本次双平台实跑日志（打包时快照，不参与校验和） |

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
