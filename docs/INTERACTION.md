# 交互说明 · 业务员首页看板 SL-HOME（/sales/home）

单文件静态 HTML，零外链，断网双击 `docs/index.html` 即可用。

## 一、交互说明（触发 → 效果）

### I1 点击指标卡 → 打开该指标的列表占位页

| 指标卡 | 点击后打开 | 列表路径 |
| --- | --- | --- |
| 本月新增线索 | `list_new_leads.html` | `/sales/new_leads` |
| 待首次响应线索 | `list_pending_first.html` | `/sales/pending-first` |
| 本月带看次数 | `list_visits.html` | `/sales/visits` |
| 在谈报价单数 | `list_quotes.html` | `/sales/quotes` |
| 本月签约面积 | `list_signed_area.html` | `/sales/signed-area` |
| 本月签约金额 | `list_signed_amount.html` | `/sales/signed-amount` |

**触发**：点击任一指标卡（整张卡是 `<a href>`）。
**效果**：浏览器跳转到对应的列表占位页（`docs/list_*.html`），页面标题为该指标名、显示路径与来源卡片，并有「返回看板」链接回 `index.html`。

### I2 点击 SLA 预警线索 → 打开线索详情占位页

**触发**：点击 SLA 预警区任一条线索编号（`data-sla-link`）。
**效果**：跳转到该线索的详情占位页（`docs/lead_L-0001.html`、`lead_L-0002.html`、`lead_L-0003.html`），显示线索编号、企业、首次响应剩余/超时分钟数与状态，并有「返回 SLA 预警」链接。

### I3 点击时间范围胶囊（本周 / 本月 / 本季度）→ 跳转到对应范围画板

**触发**：点击顶部时间范围胶囊（`<a class="pill" data-range="…" href="range_*.html">`）。
**效果**：跳转到该时间范围的独立画板（`range_week.html` / `range_month.html` / `range_quarter.html`）。
切换范围后随范围变化的区块：6 张指标卡的数值与环比、目标完成率环形图（目标面积、完成率、目标口径标签）。
不随范围变化的区块：今日任务、SLA 预警、公海回收提醒、快捷按钮——它们是「当下时刻」的数据。

| 范围 | 画板 | 签约面积 | 目标面积 | 完成率 |
| --- | --- | --- | --- | --- |
| 本周 | `range_week.html` | 126.0 平方米 | 200 平方米 | 63.0% |
| 本月 | `range_month.html` | 520.5 平方米 | 600 平方米 | 86.8% |
| 本季度 | `range_quarter.html` | 1485.0 平方米 | 1800 平方米 | 82.5% |

### I4 勾选今日任务的复选框 → 该行标记完成并计数

**触发**：勾选今日任务表任一 checkbox（`data-task-idx`）。
**效果**：该行 `data-done` 由 0 变 1，`body` 的 `data-tasks-done` 计数增加；取消勾选则变回 0。

### I5 点击状态帧胶囊 → 切换到对应状态帧区块

**触发**：点击状态下拉的任一胶囊（`data-state`）。
**效果**：只显示对应的 `.frame` 区块（`newbie` / `loading` / `card_error` / `page_error`），`body` 记下 `data-frame-shown`。

### I6 点击快捷按钮（新建线索 / 新建报价 / 查看房态）→ 原型内占位提示

**触发**：点击任一快捷按钮（`data-quick`）。
**效果**：占位区显示「原型占位：<按钮名>（不发起任何请求）」，`body` 记下 `data-quick-clicked`；不发起任何请求。

## 二、六张指标卡
- **本月新增线索**（`data-card=new_leads`）：本月 48 条，上月 40，环比 ↑ +20.0%
- **待首次响应线索**（`data-card=pending_first`）：本月 12 条，上月 9，环比 ↑ +33.3%
- **本月带看次数**（`data-card=visits`）：本月 26 次，上月 31，环比 ↓ -16.1%
- **在谈报价单数**（`data-card=quotes`）：本月 9 单，上月 7，环比 ↑ +28.6%
- **本月签约面积**（`data-card=signed_area`）：本月 520.5 平方米，上月 610.0，环比 ↓ -14.7%
- **本月签约金额**（`data-card=signed_amount`）：本月 1,846,000 元，上月 2105000，环比 ↓ -12.3%

面积以**平方米**计、金额以**元**显示（工单点名）。

## 三、今日任务
四类：待回访 / 待带看 / 报价待提交 / 审批待处理，按时间升序排列，可勾选完成。

## 四、SLA 预警
首次响应剩余分钟数 ≤ **60** 判「即将超时」，小于 0 判「已超时」并标红；未超时显示「剩余 N 分钟」。

## 五、公海回收提醒
距回收 ≤ 3 天的线索列出剩余天数。

## 六、目标完成率
环形图，目标为虚构值 **600 平方米**，当前 520.5 平方米，完成率 86.8%。

## 七、快捷按钮与时间范围
快捷按钮：新建线索 / 新建报价 / 查看房态。
时间范围：本周 / 本月 / 本季度，默认 本月。

## 八、状态帧与独立状态画板
- **新入职业务员无数据空态**（`data-frame=newbie`）
- **指标加载骨架**（`data-frame=loading`）
- **单张指标卡报错**（`data-frame=card_error`）
- **整页报错**（`data-frame=page_error`）

| 状态 | 独立画板（打开即呈现该状态） |
| --- | --- |
| 新入职业务员无数据空态 | `docs/state_empty.html` |
| 指标加载骨架 | `docs/state_loading.html` |
| 单张指标卡报错 | `docs/state_card_error.html` |
| 整页报错 | `docs/state_page_error.html` |

单卡报错帧里只有 `visits` 一张报错，其余 5 张仍带真实数值——这条是「一张坏不影响其他」的唯一证据，正向断言抓不到。

## 九、独立画板文件
| 文件 | 内容 |
| --- | --- |
| `docs/index.html` | 主画板（默认本月） |
| `docs/range_week.html` | 时间范围「本周」画板 |
| `docs/range_month.html` | 时间范围「本月」画板 |
| `docs/range_quarter.html` | 时间范围「本季度」画板 |
| `docs/state_empty.html` | 新入职业务员无数据空态 |
| `docs/state_loading.html` | 指标加载骨架 |
| `docs/state_card_error.html` | 单张指标卡报错 |
| `docs/state_page_error.html` | 整页报错 |
| `docs/list_new_leads.html` | 列表占位页（本月新增线索） |
| `docs/list_pending_first.html` | 列表占位页（待首次响应线索） |
| `docs/list_visits.html` | 列表占位页（本月带看次数） |
| `docs/list_quotes.html` | 列表占位页（在谈报价单数） |
| `docs/list_signed_area.html` | 列表占位页（本月签约面积） |
| `docs/list_signed_amount.html` | 列表占位页（本月签约金额） |
| `docs/lead_L-0001.html` | 线索详情占位页（L-0001） |
| `docs/lead_L-0002.html` | 线索详情占位页（L-0002） |
| `docs/lead_L-0003.html` | 线索详情占位页（L-0003） |

## 十、截图
| 截图 | 内容 |
| --- | --- |
| `docs/shots/sla_warning.png` | SLA 预警区：已超时标红 + 未超时剩余分钟数 |
| `docs/shots/state_empty.png` | 新入职业务员无数据空态画板 |
| `docs/shots/state_loading.png` | 指标加载骨架画板 |
| `docs/shots/state_card_error.png` | 单张指标卡报错画板（其余 5 张正常） |
| `docs/shots/state_page_error.png` | 整页报错画板 |
| `docs/shots/range_week.png` | 本周画板 |
| `docs/shots/range_quarter.png` | 本季度画板 |

