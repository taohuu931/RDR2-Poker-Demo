# RD2_Demo — RDR2 Texas Hold'em Poker Demo (UE 5.8)

## 项目概述

在 Unreal Engine 5.8 中复刻 Red Dead Redemption 2 的德州扑克小游戏（Flatneck Station）。目标是交付一个可玩的 Demo，展示游戏玩法实现、UE 开发能力和 AI 辅助工程工作流。

> **核心原则**: 完成度和可玩性优先于图形 fidelity。Blueprint 优先。见 `docs/spec.md` 和 `docs/dev-design.md`。

---

## 项目状态

- **引擎**: UE 5.8 (EngineAssociation: "5.8")
- **模板**: 基于 ThirdPerson 模板创建
- **插件**: ModelingToolsEditorMode, GameplayStateTree, MCPClientToolset, ModelContextProtocol
- **渲染**: DX12, Lumen, RayTracing, Substrate, Virtual Shadow Maps
- **地图**: `/Game/ThirdPerson/Lvl_ThirdPerson`
- **MCP**: 已配置 `unreal-mcp` (http://127.0.0.1:8000/mcp)
- **UE 后端**: 当前未运行（连不上 UE-MCP 是正常的）

---

## 架构

```
Game
├── Scene                 — Flatneck Station 场景
├── Poker Table Interaction — 坐下/离开桌子交互
├── Poker Game Manager    — 回合状态机（Idle → StartRound → PreFlop → Flop → Turn → River → Showdown → Settlement）
├── Turn Manager          — 轮转顺序
├── Betting System        — Check/Call/Raise/Fold + Pot 管理
├── Card System           — 牌组/洗牌/发牌/公共牌
├── Hand Evaluation       — 手牌排名（High Card → Royal Flush）
├── AI Decision System    — 基于规则的 NPC 决策
├── UI                    — HUD（玩家牌/公共牌/Pot/按钮/赢家面板）
├── Camera                — 桌子/玩家/公共牌/赢家摄像机切换
└── Audio                 — 发牌/下注/筹码/赢牌/点击音效
```

### 核心 Blueprint 职责

| BP | 职责 |
|----|------|
| **PokerGameManager** | 回合状态、庄家、Pot、活跃玩家、轮转控制 |
| **PokerPlayer** | 筹码、手牌、当前下注、弃牌状态 |
| **PokerDeck** | 牌组、洗牌、抽牌 |
| **HandEvaluator** | 排名、赢家比较 |
| **PokerAI** | 决策生成（基于规则，不要 Behavior Tree） |
| **PokerUI** | 纯显示，不放游戏逻辑 |

---

## 推荐 Content 文件夹结构

```
Content/
├── Blueprint/
│   ├── Core/         — 游戏模式、玩家控制器、GameInstance
│   ├── Poker/        — PokerGameManager, PokerDeck, HandEvaluator, PokerAI
│   ├── Characters/   — 玩家角色、NPC
│   ├── UI/           — Widget 控件
│   └── Camera/       — 摄像机蓝图
├── Maps/              — 关卡地图
├── Art/               — 场景网格体、道具
├── Audio/             — 音效
├── Materials/         — 材质
├── Widgets/           — Widget Blueprint 文件
└── Data/              — 数据表格/枚举/结构体
```

---

## 开发阶段

| 阶段 | 内容 | 完成标准 |
|------|------|---------|
| 1 — 项目基础 | 创建项目、源码控制、文件夹结构、主关卡、输入映射、基本玩家控制器 | 项目成功启动 |
| 2 — 场景 | Flatneck Station blockout、牌桌、椅子、灯光、导航 | 玩家可走进车站 |
| 3 — 交互 | 坐下、摄像机切换、锁定移动、开始游戏 | 玩家进入扑克模式 |
| 4 — 牌系统 | Card 结构体、牌组生成、洗牌、发牌、公共牌 | 每轮正确发牌 |
| 5 — 游戏管理器 | 回合状态、庄家、Pot、下注顺序、回合切换 | 状态机完整运行 |
| 6 — 下注系统 | Check/Call/Raise/Fold + Pot/CurrentBet/Chips 追踪 | 完整下注轮次工作 |
| 7 — 手牌评估 | High Card → Royal Flush 所有排名 | 总能正确判定赢家 |
| 8 — NPC AI | 基于规则决策（手牌强度/随机权重/筹码） | AI 做出合法决定 |
| 9 — UI | HUD、玩家牌、公共牌、Pot、按钮、赢家面板 | 所有 UI 元素显示 |
| 10 — 摄像机 | 桌子/玩家/公共牌/赢家摄像机（Camera Blend） | 流畅切换 |
| 11 — 音效 | 发牌/下注/筹码/赢牌/点击 | 基本音效就位 |
| 12 — 打磨 | 动画、灯光、材质、粒子、修 Bug | 游戏完整可玩 |

---

## 开发规则

1. **永远保持项目可运行状态**
2. **不破坏已有游戏功能**
3. **不提前优化**
4. **先实现游戏玩法，最后打磨**
5. **不确定时，选择在剩余时间内成功概率最高的方案**
6. **Blueprint 优先** — 除非 Blueprint 无法实现，否则不用 C++
7. **UI Widget 不放游戏逻辑**
8. **AI 不用 Behavior Tree** — 保持基于规则、确定、简单

### 核心哲学：逻辑层与表现层分离

**原则：先跑通逻辑，再挂表现。**

所有功能按两层构建：

```
逻辑层 (Data/Logic Layer)
├── 数据（枚举、结构体、数组）
├── 状态机（回合流转、下注轮次）
├── 算法（洗牌、手牌评估、AI决策）
├── 纯逻辑输出（"谁赢了"、"该谁行动"、"加注多少"）
└── → 通过 Event Dispatcher 广播结果

表现层 (Presentation Layer) — 留空等资产补充
├── 动画（发牌动画、下注动画、筹码移动）
├── 声音（洗牌声、筹码声）  
├── 视觉特效（牌桌闪烁、赢家高亮）
└── → 监听 Event Dispatcher，在有资产时挂载
```

**具体做法：**
- 逻辑层当作纯函数式子系统来写，**不依赖任何 3D 资产**
- 逻辑层输出通过 **Event Dispatcher** / **Interface** 广播（例如 `OnPlayerRaise(int32 Amount)`）
- 表现层留空 **Event Dispatcher 的绑定**，不阻塞逻辑流
- 当 3D 资产（动画蓝图、骨骼网格、音效 Cue）就位后，直接挂到对应的 Dispatcher 上，**逻辑层一行不改**
- 例如：AI 决定加注 → `OnAIAction(Fold|Check|Call|Raise, Amount)` 广播 → 目前不绑定任何东西 → 逻辑继续执行 → 等有动画资产后再绑

**好处：** 可以在没有动画师、没有音效、没有美术资源的情况下，先把整个游戏循环调通、测稳。表现层是插件式的，随时插入不破坏核心。**等你补资产时，只需要挂 Dispatcher，不需要碰我的逻辑代码。**

---

## Claude Code 工作流

```
1. 读取当前项目状态
2. 规划最小实现
3. 只修改受影响的文件
4. 编译
5. 修复 Blueprint 错误
6. 手动验证功能
7. 提交 commit
```

### Unreal MCP 使用

- 优先用 Unreal MCP 创建/编辑资产，而非手动操作
- 用 MCP 创建 Blueprint、文件夹、Widget、放置 Actor、配置组件、编译
- 只有在 MCP 不支持时才手动创建资产

### Commit 规范

提交信息应描述完成的游戏功能而非实现细节：

```
feat: implement poker deck
feat: add betting system
fix: resolve showdown winner bug
```

---

## 许可证

MIT License
