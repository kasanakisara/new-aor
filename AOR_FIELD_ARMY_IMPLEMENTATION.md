# 人民红军战区机制 · 多军区实现说明（11.28 等级版）

依据：`docs/red_army_warzone/人民红军战区机制_11.28.docx`（11.28 新版，旧版也归档在同目录）与策划确认：

- 四个军区：中央 **GER**（东+南）、北部 **HAN**、西部 **RHI**（含鲁尔）、西南 **WUR**；
- 野战军转换只扣军区武装人力；
- 内战怎么让 HAN/RHI/WUR 拿到州还没定，所以**只做“tag 存在就初始化”的 GUI/逻辑**，不写释放/转州。

## 1. 11.28 等级表（已实现）

| 等级 | 到达等级奖励 | 野战军上限 | 军区武装上限 | 月增长 |
|---|---|---|---|---|
| Lv.1 | 工人旅 4 支 | 12 | 150K | 30K |
| Lv.2 | 军区武装 +40K、工人旅 7 支 | 18 | 300K | 40K |
| Lv.3 | 军区武装 +50K、正规师 5 支 | 25 | 400K | 50K |
| Lv.4 | 军区武装 +60K、正规师 6 支 | 30 | 500K | 55K |

- 开局固定 **60K** 军区武装、Lv.1，并立刻拿 Lv.1 的 4 支工人旅。
- 建设度到 **100%** 升一级（扣 100 点，溢出保留）。
- **西南军区**建设度固定，不能扩建/升级。
- 野战军上限 = **存量 + 已下放**的总数；转换时检查。
- 已下放槽位仍是 8 个（引擎侧），与等级上限分开；等级上限 12–30 由“存量+已下放”凑。

## 2. 无产阶级组织度联动（已实现）

| 组织度 | 效果 |
|---|---|
| lv.1 | 每次扩建 +10 点建设度 → +13 |
| lv.2 | +10 → +15；初始建设度 +2 点 |
| lv.3 | +10 → +17；初始建设度 +3 点 |
| lv.4 | 初始建设度 +5 点；**直接升一级** |

- 初始建设度 2%。
- 组织度变化会在每日 tick 里更新扩建加成；到 lv.4 时若还没触发过“直接升一级”，会自动 +1 级并给到达奖励。
- 只有中央 GER 读 `GER_socialization_organization_level`；其他军区用基础值（初始 2%、扩建 +10）。

## 3. 开局数值

| 军区 | 开局 |
|---|---|
| GER 中央 | Lv.1、60K/150K、月 +30K、建设度 2%、野战军 4/12（4 工人） |
| HAN 北部 | 同上 |
| RHI 西部 | 同上 |
| WUR 西南 | 同上，但建设度固定，不能扩建 |

> 11.28 用“固定 60K + 月增长 + 等级上限”取代了旧稿的“人口×建设度×地块比例 + 每周增长”；旧公式和旧变量已删。

## 4. 内战划州接口（`MIL_setup_districts`）

策划确认：军区在地图上有自己的 tag，州在**内战时期**划给它们。实现成一个可被内战事件调用的效果：

```
effect GER MIL_setup_districts
```

- 对 HAN/RHI/WUR 分别：
  - 用**州作用域** `add_core_of = <TAG>` 补该军区的完整州范围（见生成器 `DISTRICT_FULL_STATES`；这样 landless tag 也能先拿 core）；
  - `release_puppet = <TAG>` 把它们释放成 GER 的**傀儡**（默认关系；doc 的“支援 tag”语义）；
  - `<TAG> = { MIL_init = yes }` 初始化它们的军区 GUI。
- **幂等**：每个 tag 一个 `MIL_setup_<TAG>` 旗标，重复调用不会重复给州。
- 内战事件里调用一次即可；如果内战里这三个 tag 是**对立 tag**、不该做傀儡，把 `release_puppet` 换成 `transfer_state` + 阵营/关系处理，州清单不用改。
- 控制台可直接测试：`effect GER MIL_setup_districts`（需要 HAN/RHI/WUR 已存在；landless tag 只要 `country_exists` 为真就能释放）。

## 5. 变量与流程

每个军区 tag 上各有一套同名变量：

```
MIL_level / MIL_construction / MIL_construction_gain / MIL_construction_fixed
MIL_mp / MIL_mpk / MIL_mp_cap / MIL_mp_cap_k / MIL_monthly
MIL_army_cap / MIL_army_total
MIL_regular / MIL_worker          储存的野战军师数
MIL_active_reg / MIL_active_worker / MIL_used
MIL_alive_<slot> / MIL_tpl_<slot> 槽位 1001-1008
```

流程：

```
军区武装人力 --转换--> 储存师数 --下放--> 地图上的原版师
地图上的师 --解散--> 引擎退国家池/库存 --脚本扣回--> 军区武装人力
建设度 --扩建--> 100% --> 等级 +1 --> 到达等级奖励/上限/月增长更新
```

- 转换：`MIL_convert_reg/_worker`，检查 `MIL_army_total < MIL_army_cap`。
- 下放：`MIL_deploy_<州>_reg/_worker`，要求 `controls_state`。
- 解散：`MIL_disband_reg/_worker`。
- 扩建：`MIL_build`，花 10K 人力 + 25 PP，建设度 +`MIL_construction_gain`。
- 升级：`MIL_apply_level` 设置上限/月增长并给到达奖励。
- 每日：`MIL_daily_tick`（初始化、同步、组织度更新）。
- 每月：`MIL_monthly_tick`（+月增长、封顶、AI）。

## 6. GUI

- 右下角「军区」按钮，点一次开/关；没有右上角叉。
- 四个窗口布局相同：顶部标题 + 左面板（等级/建设度、军区武装/上限、月增长、野战军/上限、存量、已下放、转换/扩建/解散/整编）+ 右面板（该军区下放州列表）。
- 窗口可拖动（窗口背景/标题条是拖动面，面板容器鼠标穿透）。
- **只有玩家所在 tag 对应的窗口会显示**：你玩 GER，所以只看到中央军区的窗口；HAN/RHI/WUR 是独立 tag，它们的窗口只在玩家是那个 tag 时显示（正常情况下是 AI）。
- 为了在中央军区里查看/支援其他军区，新增了右下角「**军区总览**」按钮（在「军区」按钮上方）：
  - 列出 HAN/RHI/WUR 的等级、军区武装/上限、野战军/上限；
  - 每行三个按钮：「支援10K」（把 GER 的 10K 人力划给对方）、「划拨正规」「划拨工人」（把 GER 的存量师划 1 个给对方）；
  - 对方没初始化、或已到等级上限时按钮灰掉。
  - 这不是“操作对方的面板”，而是 doc 里的“支援 tag”：对方仍是独立 tag（AI），中央只负责支援/划拨。

## 7. 怎么测试

**中央 GER（1919 开局）**

1. 开局右下角「军区」→ 中央军区窗口。
2. 应显示：Lv.1、建设度 2.0%、60.0K / 150.0K、月增长 +30000、野战军 4/12、存量正规 0 / 工人 4。
3. 点「转换正规师」→ 人力 -11.35K，存量正规 1，野战军 5/12。
4. 点「勃兰登堡 · 正规师」→ 375 省出 1 个师，存量 -1，已下放 1/8。
5. 点「扩建 +10%」→ 人力 -10K、PP -25，建设度 2%→12%（组织度 0 时）。
6. 连续扩建到 100% → 等级 Lv.2，人力 +40K、工人旅 +7，上限变 18/300K，月增长 +40K。
7. 每月看月增长（封顶 150K/300K/...）。
8. 组织度到 lv.4 时：初始建设度 +5，且直接升一级（每日 tick 检查）。

**其他军区（HAN/RHI/WUR）**

- 1919 开局 GER 拥有全部德国州，HAN/RHI/WUR 是无地 tag；窗口已存在，但下放按钮会因 `controls_state` 不满足而灰掉。
- 划州测试：控制台 `effect GER MIL_setup_districts` → 把北/西/西南的完整州范围划给 HAN/RHI/WUR（默认释放为 GER 傀儡），并初始化它们的 GUI；之后再 `tag HAN` 切过去，按钮应可用。
- 总览测试：右下角「军区总览」→ 应看到 HAN/RHI/WUR 的等级/人力/野战军；点「支援10K」看中央人力 -10K、对方 +10K（封顶）；点「划拨正规/工人」看中央存量 -1、对方 +1。
- 控制台 `tag HAN` 切过去可以看窗口（等级/人力/存量会初始化）。
- 控制台：`effect HAN MIL_reset`、`effect HAN MIL_test_status`。
- WUR 的「扩建」按钮应当始终不可用（建设度固定）。

## 8. 已知限制 / 待定

1. **内战触发事件**：军区 tag 和州范围已确认，`MIL_setup_districts` 也写好了；但“内战哪一刻调用它”还没有具体事件，目前靠控制台/内战脚本调用。
2. **三个军区和 GER 的关系**：默认 `release_puppet`（傀儡）；如果内战里它们是对立 tag，需要改成 `transfer_state` + 阵营设置。
3. **战争任务、临时/自走决议**：doc 说后续具体写。
4. **社会化三结局→工人旅数量**：没有结局变量。
5. **模板编制**：doc 写正规师 2 团机枪、工人旅战斗工兵；本模组 `assault_engineer` 与 `engineer` 同 `support_type` 互斥且需要 1919 年没有的装甲支援车，所以正规师用 1 机枪 + 战地医院、工人旅用军警（见 `docs/red_army_warzone/README.md` 注）。
6. **阵亡残留**：用「整编清点」硬清。
7. **旧存档**：变量体系已换（`GER_fa_*` → `MIL_*`），请开新局或 `MIL_reset`。

## 9. 生成 / 校验

```powershell
python tools/GER_field_army/gen_field_army.py
python tools/GER_field_army/validate_field_army.py
```

生成器是唯一数据源；不要手改生成出来的 `.txt/.gui/.yml`。

## 10. 文件

| 文件 | 内容 |
|---|---|
| `interface/MIL_warzone.gui` | 入口按钮 + 四个军区窗口 |
| `common/scripted_guis/MIL_warzone.txt` | 入口按钮、四个窗口的 effects/triggers |
| `common/scripted_effects/MIL_warzone_effects.txt` | 通用 MIL_* 逻辑、等级/上限/月增长、36 个州下放效果 |
| `localisation/simp_chinese/gui/MIL_warzone_l_simp_chinese.yml` | 全部文本 |
| `common/on_actions/MIL_warzone_on_actions.txt` | on_startup + 四个 on_daily + 四个 on_monthly |
| `history/units/MIL_warzone_templates.txt` | 两个师模板 |
| `tools/GER_field_army/gen_field_army.py` | 生成器（唯一数据源） |
| `tools/GER_field_army/validate_field_army.py` | 静态校验 |
