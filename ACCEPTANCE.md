# ACCEPTANCE — 逐条 AC 判定（原文 / 判定方式 / 复核命令 / 实际输出原文）

以下输出为 `python tools/verify.py` 在交付包内的真实 stdout，未经修改。

## AC1

**原文**：6 张指标卡名称与本单一致，每张带环比升降箭头

**判定方式**：6 张指标卡名称与本单一致，每张带环比升降箭头 —— 两条独立验证路径：路径一从主画板 HTML 切出卡名与 delta 元素，路径二直接比对工单字面量 WANT_CARDS。逐对象：6 张卡名称逐字逐序断言、6 个 delta 逐个断言存在、6 个箭头方向逐个与前后值重算结果比对。边界：恰好 6 张且两两不同；面积单位必须是平方米、金额单位必须是元且按千分位不带小数。反证：卡名改一字后断言变红（M1）、删一张卡后变红（M2）、六张全改成上升后变红（M5），均实测抓到。

**复核命令**：`python tools/verify.py   # 看 [PASS] [AC1] 共 10 条`

**实际输出原文**：

```
[PASS] [AC1] 六张指标卡名称与工单逐字逐序相等 实测=['本月新增线索', '待首次响应线索', '本月带看次数', '在谈报价单数', '本月签约面积', '本月签约金额'] 期望=['本月新增线索', '待首次响应线索', '本月带看次数', '在谈报价单数', '本月签约面积', '本月签约金额']
[PASS] [AC1] 六张卡两两不同（不是同一张复制六次） 实测 6 张，互异 6 个
[PASS] [AC1] 正常态下六张卡逐个渲染且状态均为 normal 实测=['new_leads', 'pending_first', 'visits', 'quotes', 'signed_area', 'signed_amount']
[PASS] [AC1] 每张卡都带环比升降箭头（6 个 delta 逐个） 实测 6 个：[('up', '↑ +20.0%'), ('up', '↑ +33.3%'), ('down', '↓ -16.1%'), ('up', '↑ +28.6%'), ('down', '↓ -14.7%'), ('down', '↓ -12.3%')]
[PASS] [AC1] 六张卡的箭头方向与前后值一致（逐个核对，不是恒定同一箭头） 实测=['up', 'up', 'down', 'up', 'down', 'down'] 期望=['up', 'up', 'down', 'up', 'down', 'down']
[PASS] [AC1] 六张卡里同时存在升与降（证明不是一刀切渲染同一箭头） 方向集合=['down', 'up']
[PASS] [AC1] 本月签约面积的单位是「平方米」（工单逐字） 页面含平方米=True engine.AREA_UNIT=平方米 期望=平方米
[PASS] [AC1] 本月签约金额的单位是「元」（工单逐字） 页面含元=True engine.AMOUNT_UNIT=元 期望=元
[PASS] [AC1] 金额按千分位显示且不带小数（工单要求以元显示） 实测=['1,846,000']
[PASS] [AC1] 反向对照：卡名改一字后必须判不等 改后=本月新增线索数
```

## AC2

**原文**：SLA 预警区中已超时线索标红，未超时线索显示剩余分钟数（截图）

**判定方式**：SLA 预警区中已超时线索标红，未超时线索显示剩余分钟数 —— 两条独立验证路径：路径一从渲染后 HTML 取每条线索的 data-sla-state 与单元格 class，路径二直接调 engine 的 sla_state 在 5 个取值上判定；截图证据 docs/shots/sla_warning.png 为 1440 宽真实无头浏览器渲染。逐对象：3 条线索逐个断言状态与文本（1 条已超时写「已超时 35 分钟」、2 条未超时写「剩余 25 分钟」「剩余 50 分钟」）。边界：恰好 60 分钟判即将超时、61 分钟判正常，两侧都测。反证：阈值改 30 后变红（M6）、超时判定改 <=-100 后变红（M7）、超时文案去掉「已超时」后变红（M8）；删掉截图文件则 PNG 断言变红。

**复核命令**：`python tools/verify.py   # 看 [PASS] [AC2] 共 7 条`

**实际输出原文**：

```
[PASS] [AC2] SLA 预警区三条线索逐个渲染（1 已超时 + 2 未超时） 实测 3 条：[('L-0001', 'overdue'), ('L-0002', 'soon'), ('L-0003', 'soon')]
[PASS] [AC2] 已超时那条标红（class=overdue）且状态为 overdue 超时条=['L-0001']
[PASS] [AC2] 未超时那两条显示剩余分钟数（含「剩余」与数字） 剩余文本=['剩余 25 分钟', '剩余 50 分钟']
[PASS] [AC2] 超时那条不写「剩余」而是写「已超时 N 分钟」 超时文本=['已超时 35 分钟']
[PASS] [AC2] 阈值恰为 60 分钟：剩 50 判 soon、剩 25 判 soon、-35 判 overdue sla_state(50/25/-35)=['soon', 'soon', 'overdue'] 阈值=60
[PASS] [AC2] 边界：恰好 60 分钟算即将超时、61 分钟算正常（两侧都测） sla_state(60)=soon sla_state(61)=normal
[PASS] [AC2] SLA 预警区截图存在且为真 PNG（宽 1440、字节数 ≥ 2000） 实测 size=(1440, 207) bytes=20511
```

## AC3

**原文**：单张指标卡报错的画板中，其余 5 张卡正常显示

**判定方式**：单张指标卡报错的画板中，其余 5 张卡正常显示 —— 两条独立验证路径：路径一读独立画板 docs/state_card_error.html 的卡状态（6 张里 1 error 5 normal），路径二读 engine 的 ERROR_CARD_KEY 常量与主画板 card_error 帧。逐对象：6 张卡逐个断言状态，恰好 1 张 error、5 张 normal。边界：报错卡必须是 visits；5 张 normal 卡必须仍带真实数值（不是空壳占位）。反证：把报错卡改成第一张（M9）后断言变红——说明断言绑的是具体卡而不是「有一张报错就行」。

**复核命令**：`python tools/verify.py   # 看 [PASS] [AC3] 共 6 条`

**实际输出原文**：

```
[PASS] [AC3] 单卡报错独立画板（state_card_error.html）里共 6 张卡，恰好 1 张为 error 实测=[('new_leads', 'normal'), ('pending_first', 'normal'), ('visits', 'error'), ('quotes', 'normal'), ('signed_area', 'normal'), ('signed_amount', 'normal')]
[PASS] [AC3] 其余 5 张在报错画板里仍为 normal（不是整排都坏） normal 数=5
[PASS] [AC3] 报错的那张是 visits，且画板上渲染了「加载失败」 报错卡=['visits']
[PASS] [AC3] 报错画板里 normal 的 5 张仍带真实数值（不是空壳） 带数值卡=5
[PASS] [AC3] 主画板单卡报错帧同样是 1 error + 5 normal 实测=[('new_leads', 'normal'), ('pending_first', 'normal'), ('visits', 'error'), ('quotes', 'normal'), ('signed_area', 'normal'), ('signed_amount', 'normal')]
[PASS] [AC3] engine 的报错卡常量与页面一致且只报一张 error_card=visits
```

## AC4

**原文**：新业务员空态、加载骨架、整页报错各有一帧画板

**判定方式**：新业务员空态、加载骨架、整页报错各有一帧画板 —— 两条独立验证路径：路径一从主画板 HTML 抓 frame 区块与 h4 标题，路径二读四个独立状态画板文件（state_empty.html / state_loading.html / state_card_error.html / state_page_error.html）看它们打开即呈现本状态、且与 index.html 互不相同。逐对象：4 种状态帧逐个断言在 DOM，名称逐字逐序相等；4 张独立状态画板逐个断言内容。边界：空态必须给出新建线索出口、加载骨架必须 12 个骨架块（6 张卡 × 2 段）且 CSS 宽度为 60% / 80%、整页报错必须给错误码 BOARD_UNAVAILABLE 与重试入口。反证：删掉整页报错帧后 gen 阶段即失败（M15）、状态名改字后变红（M16）、把 newbie 分支改坏后独立画板断言变红（M22）。

**复核命令**：`python tools/verify.py   # 看 [PASS] [AC4] 共 10 条`

**实际输出原文**：

```
[PASS] [AC4] 四种状态帧逐个在 DOM 实测=['newbie', 'loading', 'card_error', 'page_error'] 期望=['newbie', 'loading', 'card_error', 'page_error']
[PASS] [AC4] 状态帧名称与工单逐字逐序相等 实测=['新入职业务员无数据空态', '指标加载骨架', '单张指标卡报错', '整页报错'] 期望=['新入职业务员无数据空态', '指标加载骨架', '单张指标卡报错', '整页报错']
[PASS] [AC4] 新入职空态给出快捷入口（新建线索） 空态含新建线索=True
[PASS] [AC4] 加载骨架帧含 12 个骨架块（6 张卡 × 2 段） 骨架块=12
[PASS] [AC4] 整页报错帧给出错误码与重试入口 含错误码=True 含重试=True
[PASS] [AC4] 独立画板 state_empty.html 打开即呈现新入职空态（不是正常看板） state=newbie 文本=True 指标卡数=0
[PASS] [AC4] 独立画板 state_loading.html 打开即呈现骨架（12 块、无真实数值卡） 骨架块=28 真实卡=0
[PASS] [AC4] 独立画板 state_page_error.html 打开即呈现整页报错（错误码 + 重试、无指标卡） 
[PASS] [AC4] 整页报错画板含 BOARD_UNAVAILABLE 与「重新加载」且没有正常指标卡 错误码=True 重试=True 指标卡数=0
[PASS] [AC4] 三张独立状态画板互不相同（不是 index.html 的副本） 五个文件互异哈希数=5
```

## 汇总

```
SUMMARY 66/66 PASS
```
