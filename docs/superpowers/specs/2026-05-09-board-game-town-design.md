# 桌游小镇社会模拟 - 大规模Agent系统 设计文档

> 日期: 2026-05-09
> 状态: 设计完成，待实现

## 1. 项目概述

构建一个桌游TRPG战役风格的社会模拟系统，包含8个Agent角色在冒险世界中互动。玩家可以选择其中一个角色扮演，通过对话和决策影响游戏进程。系统重点探索复杂社交网络建模与记忆机制。

### 1.1 核心能力

**算法线：**
- 社交网络建模（动态关系图谱）
- 记忆压缩与检索算法（Generative Agents风格）
- 行为预测与模拟（LLM驱动决策）
- 涌现行为分析（关系+记忆驱动的不可预测互动）

**工程线：**
- 自定义Agent框架设计（LangGraph决策图）
- Milvus记忆存储优化
- 事件驱动架构
- 大规模并发处理（8个Agent并发决策）

### 1.2 技术栈

| 层 | 技术 |
|---|------|
| 前端 | Vue3 + Vite + TypeScript |
| 图谱可视化 | D3.js 力导向图 |
| UI组件 | Element Plus |
| 状态管理 | Pinia |
| 通信 | WebSocket (实时) + REST (查询) |
| 后端 | FastAPI + WebSocket |
| Agent框架 | LangChain + LangGraph |
| 向量库 | Milvus (Docker部署) |
| 关系存储 | SQLite (MVP) |
| LLM | Qwen / DeepSeek (OpenAI兼容接口) |
| Embedding | text2vec / m3e-base 或 Qwen-embedding |

---

## 2. 整体架构

```
┌─────────────────────────────────────────────────────┐
│                    Vue3 前端                         │
│  角色选择 │ 游戏界面 │ 社交图谱 │ 记忆检索 │ 事件日志  │
└────────────────────┬────────────────────────────────┘
                     │ WebSocket + REST API
┌────────────────────┴────────────────────────────────┐
│                  FastAPI 后端                         │
│  ┌──────────┐ ┌──────────┐ ┌───────────────────┐   │
│  │模拟引擎   │ │ Agent    │ │ 记忆服务           │   │
│  │(事件循环) │ │ 管理器   │ │ (Milvus + 压缩)   │   │
│  └────┬─────┘ └────┬─────┘ └────────┬──────────┘   │
│       │            │                │               │
│  ┌────┴────────────┴────────────────┴──────────┐    │
│  │           事件总线 (EventBus)                 │    │
│  └─────────────────────────────────────────────┘    │
│  ┌──────────┐ ┌──────────┐                         │
│  │玩家控制   │ │ 冲突解决 │                          │
│  │器        │ │ 器       │                          │
│  └──────────┘ └──────────┘                         │
└─────────────────────────────────────────────────────┘
                     │
    ┌────────────────┼────────────────┐
    ▼                ▼                ▼
┌────────┐    ┌───────────┐    ┌──────────┐
│ Milvus │    │ SQLite    │    │ 国产LLM  │
│ 向量库 │    │(关系/状态)│    │ API      │
│(记忆)  │    │           │    │(Qwen等)  │
└────────┘    └───────────┘    └──────────┘
```

### 2.1 模块职责

| 模块 | 职责 |
|------|------|
| **模拟引擎** | 驱动游戏时钟，管理回合/阶段，广播事件，支持暂停等待玩家 |
| **事件总线** | 解耦所有模块，事件类型：对话、战斗、移动、交易等 |
| **Agent管理器** | 管理8个Agent实例，每个Agent含LangGraph决策图 |
| **玩家控制器** | 处理玩家输入，生成预设回复和内心独白 |
| **记忆服务** | Milvus存储记忆向量，提供检索、压缩、反思 |
| **关系服务** | 管理Agent间关系分数，存储在SQLite |
| **冲突解决器** | 处理多Agent行动冲突 |

---

## 3. 角色设计

### 3.1 八个角色

| # | 角色名 | 职业 | 性格特征 | 社交定位 |
|---|--------|------|----------|----------|
| 1 | **艾拉 (Aera)** | 游侠/队长 | 冷静、有责任感、偶尔独断 | 领导者，决策者 |
| 2 | **凯恩 (Kane)** | 战士 | 暴躁、忠诚、直来直去 | 艾拉的副手，潜在挑战者 |
| 3 | **莉娜 (Lina)** | 法师 | 聪明、傲慢、有秘密 | 知识权威，容易引发嫉妒 |
| 4 | **汤姆 (Tom)** | 盗贼 | 幽默、机灵、不可完全信任 | 气氛调节者，信任变量 |
| 5 | **塞拉 (Sera)** | 牧师/治疗者 | 善良、优柔寡断、讨好型 | 调解者，情感纽带 |
| 6 | **格隆 (Gron)** | 野蛮人 | 单纯、暴躁、重视荣誉 | 凯恩的对手/朋友 |
| 7 | **薇拉 (Vela)** | 吟游诗人 | 浪漫、八卦、观察力强 | 信息掮客，关系催化剂 |
| 8 | **达尔 (Darl)** | 圣骑士 | 正直、固执、道德洁癖 | 道德标杆，与汤姆天然冲突 |

### 3.2 社交张力设计

- **凯恩 vs 艾拉**：领导权之争
- **汤姆 vs 达尔**：道德观冲突
- **莉娜 vs 塞拉**：傲慢 vs 善良的碰撞
- **格隆 vs 凯恩**：武力较量的友谊
- **薇拉**作为信息中枢连接所有人

### 3.3 角色数据模型

```python
class Character:
    id: str
    name: str
    name_en: str
    character_class: str       # 职业
    personality: str           # 性格描述（用于prompt）
    backstory: str             # 背景故事
    traits: list[str]          # 性格标签
    social_role: str           # 社交定位
    stats: dict                # HP, MP, 力量, 敏捷等
    current_mood: str          # 当前心情
    goals: list[str]           # 当前目标
    system_prompt: str         # Agent的系统提示词
```

---

## 4. 记忆系统（Generative Agents 风格）

### 4.1 三层记忆结构

```
┌─────────────────────────────────────────────┐
│              记忆流 (Memory Stream)           │
│  所有事件的原始记录，带时间戳和重要性分数        │
│  存储：Milvus (向量) + SQLite (元数据)        │
└────────────────────┬────────────────────────┘
                     │ 当记忆积累到阈值
                     ▼
┌─────────────────────────────────────────────┐
│              反思 (Reflection)               │
│  LLM 对近期记忆进行总结和抽象推理              │
│  例："艾拉最近总是独断，可能是因为上次任务失败"  │
│  反思本身也是记忆，重要性更高                   │
└────────────────────┬────────────────────────┘
                     │ 检索时
                     ▼
┌─────────────────────────────────────────────┐
│              检索 (Retrieval)                │
│  三种因素加权：                               │
│  - 时效性 (Recency): 越近越重要               │
│  - 重要性 (Importance): LLM评分 1-10         │
│  - 相关性 (Relevance): 向量相似度             │
│  最终分数 = w1*时效 + w2*重要性 + w3*相关性   │
└─────────────────────────────────────────────┘
```

### 4.2 记忆数据模型

```python
class Memory:
    id: str
    agent_id: str              # 谁的记忆
    content: str               # 记忆内容
    memory_type: str           # event / reflection / conversation
    timestamp: datetime        # 发生时间
    importance: float          # 1-10, LLM评分
    embedding: list[float]     # Milvus向量
    related_agents: list[str]  # 涉及哪些Agent
    event_type: str            # combat / dialogue / trade / movement
    accessed_count: int        # 被检索次数
    last_accessed: datetime    # 最近检索时间
    reflection_group: str      # 属于哪次反思的分组（可选）
```

### 4.3 反思触发机制

当Agent的记忆条数超过阈值（默认50条），触发反思：

1. 取最近N条未反思的记忆
2. 让LLM生成反思问题（如"这些事件说明了什么？"）
3. LLM回答后作为新记忆写入，类型为`reflection`
4. 反思记忆的重要性默认更高（7-10）
5. 反思可以递归：高层次反思可以基于低层次反思

### 4.4 检索算法

```python
def retrieve_memories(agent_id: str, query: str, 
                       current_time: datetime, top_k: int = 10) -> list[Memory]:
    # 1. 向量检索（Milvus）
    query_embedding = embed(query)
    candidates = milvus.search(
        collection=agent_id,
        vector=query_embedding,
        limit=top_k * 3  # 多取一些，后续重排序
    )
    
    # 2. 三因素加权重排序
    for mem in candidates:
        recency = exp(-(current_time - mem.timestamp).hours / RECENCY_DECAY)
        importance = mem.importance / 10.0
        relevance = cosine_similarity(query_embedding, mem.embedding)
        
        mem.score = (W_RECENCY * recency + 
                     W_IMPORTANCE * importance + 
                     W_RELEVANCE * relevance)
    
    # 3. 返回 top_k
    candidates.sort(key=lambda m: m.score, reverse=True)
    return candidates[:top_k]
```

### 4.5 Milvus 存储策略

- 每个Agent一个Collection（隔离记忆）
- 向量维度：768或1024（取决于embedding模型）
- 元数据过滤：按`event_type`、`related_agents`、`time_range`预筛选
- 定期清理：重要性低 + 长时间未访问的记忆降权或归档
- 索引类型：IVF_FLAT 或 HNSW（根据数据量选择）

---

## 5. 社交网络

### 5.1 关系数据模型

```python
class Relationship:
    agent_from: str       # 关系发起方
    agent_to: str         # 关系目标方
    score: float          # -100 到 100 (敌对 → 友好)
    interactions: list[dict]  # 互动历史摘要（最近N条）
    last_updated: datetime
```

### 5.2 关系变化规则

| 互动类型 | 关系变化 | 示例 |
|---------|---------|------|
| 正面互动 | +5 ~ +15 | 帮助、赞美、分享战利品 |
| 负面互动 | -10 ~ -25 | 争吵、背叛、抢夺 |
| 中性互动 | +1 ~ +3 | 共同战斗、同行 |
| 长时间无互动 | -1/天 | 自然衰减 |

### 5.3 关系对决策的影响

- 高关系（>60）：更愿意组队、分享信息、信任判断
- 中性关系（-20 ~ 60）：正常互动，按情境判断
- 低关系（<-20）：可能拒绝合作、背后说坏话
- 极低关系（<-60）：可能敌对、破坏、甚至攻击

关系分数会作为Agent决策prompt的一部分，影响LLM的输出。

### 5.4 社交图谱查询

```python
class SocialGraph:
    def get_relationship(self, agent_a: str, agent_b: str) -> float
    def get_all_relationships(self, agent_id: str) -> dict[str, float]
    def get_allies(self, agent_id: str, threshold: float = 50) -> list[str]
    def get_enemies(self, agent_id: str, threshold: float = -30) -> list[str]
    def get_social_cluster(self) -> list[list[str]]  # 社交圈检测
    def update_relationship(self, agent_a: str, agent_b: str, delta: float, reason: str)
```

---

## 6. 模拟引擎

### 6.1 回合制事件循环

```python
class SimulationEngine:
    def __init__(self):
        self.event_bus = EventBus()
        self.agents: list[BaseAgent] = []
        self.player_agent: BaseAgent | None = None  # 玩家控制的角色
        self.world = WorldGenerator()
        self.state = SimulationState.STOPPED
        self.turn = 0
    
    async def run_turn(self):
        self.turn += 1
        
        # 1. 生成世界事件
        world_events = self.world.generate(self.turn)
        
        # 2. 广播事件给所有Agent
        for event in world_events:
            await self.event_bus.emit(event)
        
        # 3. 每个Agent独立决策（并发执行）
        actions = []
        for agent in self.agents:
            if agent == self.player_agent:
                # 玩家控制的角色：等待玩家输入
                action = await self.wait_for_player_input(agent)
            else:
                # LLM控制的角色：自动决策
                action = await agent.decide(context)
            actions.append(action)
        
        # 4. 解决行动冲突
        resolved = self.conflict_resolver.resolve(actions)
        
        # 5. 执行行动，产生新事件
        for action in resolved:
            new_events = action.execute()
            for agent in self.agents:
                agent.remember(new_events)
            self.relationship_service.update(new_events)
        
        # 6. 广播结果给前端
        await self.websocket_manager.broadcast({
            "type": "turn_result",
            "turn": self.turn,
            "actions": resolved,
            "events": new_events
        })
```

### 6.2 事件类型

```python
class EventType(str, Enum):
    DIALOGUE = "dialogue"       # 对话
    COMBAT = "combat"           # 战斗
    MOVEMENT = "movement"       # 移动
    TRADE = "trade"             # 交易
    DISCOVERY = "discovery"     # 发现
    WEATHER = "weather"         # 天气变化
    CONFLICT = "conflict"       # 人际冲突
    QUEST = "quest"             # 任务事件
    REST = "rest"               # 休息
    DEATH = "death"             # 死亡（严重事件）

class GameEvent:
    id: str
    type: EventType
    turn: int
    participants: list[str]     # 参与的Agent ID
    content: str                # 事件描述
    location: str               # 发生地点
    consequences: dict          # 后果（关系变化、状态变化等）
    timestamp: datetime
```

### 6.3 冲突解决

当多个Agent的行动冲突时（如都想拿同一个宝物）：

1. **优先级**：关系分数高的组合更容易协商
2. **性格匹配**：固执的达尔不会让步，善良的塞拉可能主动退让
3. **无法协商时**：由LLM裁决，考虑各方论点和性格

---

## 7. Agent LangGraph 决策图

### 7.1 决策流程

```
START
  │
  ▼
[感知] ── 接收当前事件 + 环境状态
  │
  ▼
[记忆检索] ── 从Milvus检索相关记忆（时效+重要+相关）
  │
  ▼
[关系评估] ── 查看涉及的其他Agent的关系分数
  │
  ▼
[思考] ── LLM生成内心独白（基于记忆+关系+性格）
  │
  ▼
[决策] ── LLM输出结构化行动（JSON）
  │
  ▼
[反思检查] ── 记忆是否需要触发反思？
  │         ├─ 是 → 执行反思，写入新记忆
  │         └─ 否 → 继续
  ▼
END ── 输出行动
```

### 7.2 Agent 基类

```python
class BaseAgent:
    def __init__(self, character: Character):
        self.character = character
        self.memory_store = MemoryStore(character.id)
        self.relationship_service = RelationshipService(character.id)
        self.graph = self._build_decision_graph()
    
    async def perceive(self, event: GameEvent) -> AgentContext:
        """感知事件，准备决策上下文"""
        pass
    
    async def retrieve_memories(self, context: AgentContext) -> list[Memory]:
        """检索相关记忆"""
        pass
    
    async def think(self, context: AgentContext, memories: list[Memory]) -> str:
        """生成内心独白"""
        pass
    
    async def decide(self, context: AgentContext) -> Action:
        """决策行动（LangGraph驱动）"""
        pass
    
    async def remember(self, events: list[GameEvent]):
        """写入记忆"""
        pass
    
    async def reflect(self):
        """触发反思"""
        pass
```

---

## 8. 玩家扮演系统

### 8.1 游戏流程

```
游戏开始
  → 玩家选择扮演角色（8选1）
  → 模拟引擎开始运行
  → 遇到需要玩家参与的事件
  → 暂停自动推进
  → 前端显示对话/决策界面 + 内心独白
  → 玩家输入回复或选择预设选项
  → 玩家输入作为该Agent的行动
  → 其他7个Agent根据玩家行动做出反应
  → 更新记忆、关系，继续推进
```

### 8.2 玩家输入方式

1. **自由输入**：直接打字回复（最自由）
2. **预设选项**：系统生成3-4个符合角色性格的回复选项（降低门槛）
3. **行动选择**：除了对话，还可以选择行动（探索、攻击、休息等）

### 8.3 内心独白系统

玩家扮演时，系统基于该角色的记忆和关系生成"内心独白"作为提示：

```python
async def generate_inner_monologue(agent: BaseAgent, 
                                     context: AgentContext) -> str:
    memories = await agent.retrieve_memories(context)
    relationships = agent.relationship_service.get_all()
    
    prompt = f"""你是{agent.character.name}，一个{agent.character.character_class}。
你的性格：{agent.character.personality}

当前情境：{context.description}

你的记忆：
{format_memories(memories)}

你对他人的关系：
{format_relationships(relationships)}

请用第一人称简短描述你此刻内心的想法（2-3句话）。"""
    
    return await llm.generate(prompt)
```

### 8.4 预设回复生成

```python
async def generate_preset_choices(agent: BaseAgent,
                                    context: AgentContext,
                                    num_choices: int = 4) -> list[str]:
    prompt = f"""你是{agent.character.name}，性格：{agent.character.personality}

当前对话情境：{context.description}

请生成{num_choices}个你可能的回复选项，用JSON数组格式返回。
每个选项应该反映你性格的不同方面。"""
    
    return await llm.generate_json(prompt)
```

---

## 9. 前端设计

### 9.1 页面结构

1. **角色选择页** (`/select`)：选择扮演的角色
2. **游戏主界面** (`/game`)：核心游戏体验
3. **社交图谱页** (`/social`)：关系网络可视化
4. **记忆检索页** (`/memory`)：查看Agent记忆

### 9.2 游戏主界面布局

```
┌─────────────────────────────────────────────────────┐
│  🎲 桌游小镇 - 你正在扮演：[角色名]     [暂停] [加速]  │
├──────────────────┬──────────────────────────────────┤
│                  │                                    │
│  队友状态面板     │     当前场景 / 对话区域             │
│  ┌────────────┐  │                                    │
│  │ 凯恩 ⚔️    │  │     [场景描述]                      │
│  │ 好感: 75   │  │                                    │
│  │ 心情: 烦躁  │  │     凯恩: "我们应该进去还是..."      │
│  ├────────────┤  │     莉娜: "我感应到洞里有..."        │
│  │ 莉娜 📖    │  │     塞拉: "我...我有点害怕..."       │
│  │ 好感: 45   │  │                                    │
│  │ 心情: 平静  │  │     ┌─────────────────────────┐    │
│  ├────────────┤  │     │ 你的回复：               │    │
│  │ ...        │  │     │ [                    ]  │    │
│  └────────────┘  │     │ [发送]  [预设选项▼]       │    │
│                  │     └─────────────────────────┘    │
├──────────────────┴──────────────────────────────────┤
│  💭 内心独白                                          │
│  "上次在类似的情况下，凯恩的判断是对的。但莉娜的         │
│   魔法感应通常很准确。塞拉看起来很紧张..."              │
├─────────────────────────────────────────────────────┤
│  📜 事件日志                                          │
│  [回合42] ⚔️ 凯恩对艾拉的关系 -5 (决策冲突)            │
│  [回合43] 🌧️ 天气变为暴风雨                           │
└─────────────────────────────────────────────────────┘
```

### 9.3 社交图谱可视化

- D3.js 力导向图
- 节点大小 = 活跃度
- 连线粗细 = 关系强度
- 红色 = 敌对，绿色 = 友好
- 点击节点查看详情
- 实时更新

---

## 10. API 设计

### 10.1 REST API

```
# 模拟控制
POST   /api/simulation/start          # 开始模拟
POST   /api/simulation/pause          # 暂停
POST   /api/simulation/resume         # 继续
POST   /api/simulation/reset          # 重置
GET    /api/simulation/status         # 获取状态
POST   /api/simulation/speed          # 设置速度

# Agent 查询
GET    /api/agents                    # 所有Agent列表
GET    /api/agents/{id}               # Agent详情
GET    /api/agents/{id}/memories      # Agent记忆列表
GET    /api/agents/{id}/relationships # Agent关系

# 社交图谱
GET    /api/social/graph              # 完整社交图谱
GET    /api/social/relationship/{a}/{b}  # 两个Agent的关系

# 记忆检索
POST   /api/memory/search             # 语义搜索记忆

# 玩家操作
POST   /api/player/action             # 玩家提交行动
GET    /api/player/choices            # 获取预设选项
GET    /api/player/monologue          # 获取内心独白
```

### 10.2 WebSocket 消息

```python
# 服务端 → 客户端
{
    "type": "turn_start",        # 回合开始
    "turn": 42,
    "events": [...]
}
{
    "type": "agent_action",      # Agent行动
    "agent_id": "kane",
    "action": {...}
}
{
    "type": "player_input_required",  # 需要玩家输入
    "agent_id": "aera",
    "context": {...},
    "choices": [...]
}
{
    "type": "turn_result",       # 回合结果
    "turn": 42,
    "results": [...]
}

# 客户端 → 服务端
{
    "type": "player_action",     # 玩家行动
    "action": {
        "type": "dialogue",
        "content": "我们进去看看"
    }
}
```

---

## 11. 项目结构

```
board-game-town/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI入口
│   │   ├── config.py                # 配置管理
│   │   ├── simulation/
│   │   │   ├── engine.py            # 模拟引擎（事件循环）
│   │   │   ├── event_bus.py         # 事件总线
│   │   │   ├── world.py             # 世界事件生成器
│   │   │   └── conflict.py          # 冲突解决器
│   │   ├── agents/
│   │   │   ├── base_agent.py        # Agent基类
│   │   │   ├── graph.py             # LangGraph决策图
│   │   │   ├── player_agent.py      # 玩家控制的Agent
│   │   │   └── characters/          # 8个角色定义
│   │   │       ├── aera.py
│   │   │       ├── kane.py
│   │   │       ├── lina.py
│   │   │       ├── tom.py
│   │   │       ├── sera.py
│   │   │       ├── gron.py
│   │   │       ├── vela.py
│   │   │       └── darl.py
│   │   ├── memory/
│   │   │   ├── store.py             # Milvus记忆存储
│   │   │   ├── reflection.py        # 反思机制
│   │   │   └── retrieval.py         # 检索算法
│   │   ├── social/
│   │   │   ├── relationship.py      # 关系管理
│   │   │   └── graph.py             # 图谱查询
│   │   ├── player/
│   │   │   ├── controller.py        # 玩家输入处理
│   │   │   └── prompts.py           # 预设回复 + 内心独白
│   │   ├── api/
│   │   │   ├── simulation.py        # 模拟控制API
│   │   │   ├── agents.py            # Agent查询API
│   │   │   ├── social.py            # 社交图谱API
│   │   │   ├── memory.py            # 记忆检索API
│   │   │   ├── player.py            # 玩家操作API
│   │   │   └── websocket.py         # WebSocket
│   │   ├── models/                  # Pydantic数据模型
│   │   │   ├── character.py
│   │   │   ├── memory.py
│   │   │   ├── relationship.py
│   │   │   ├── event.py
│   │   │   └── action.py
│   │   └── llm/
│   │       ├── client.py            # LLM客户端（OpenAI兼容）
│   │       └── embeddings.py        # Embedding服务
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── views/
│   │   │   ├── CharacterSelect.vue  # 角色选择
│   │   │   ├── GameView.vue         # 游戏主界面
│   │   │   ├── SocialGraph.vue      # 社交图谱
│   │   │   └── MemoryViewer.vue     # 记忆检索
│   │   ├── components/
│   │   │   ├── AgentPanel.vue       # Agent状态面板
│   │   │   ├── DialogueArea.vue     # 对话区域
│   │   │   ├── ChatInput.vue        # 对话输入
│   │   │   ├── PresetChoices.vue    # 预设选项
│   │   │   ├── InnerMonologue.vue   # 内心独白
│   │   │   ├── EventStream.vue      # 事件流
│   │   │   ├── GraphChart.vue       # D3图谱
│   │   │   └── MemoryList.vue       # 记忆列表
│   │   ├── stores/
│   │   │   ├── simulation.ts        # 模拟状态
│   │   │   ├── agents.ts            # Agent数据
│   │   │   └── social.ts            # 社交关系
│   │   ├── composables/
│   │   │   └── useWebSocket.ts      # WebSocket
│   │   ├── router/
│   │   │   └── index.ts
│   │   ├── types/
│   │   ├── App.vue
│   │   └── main.ts
│   ├── package.json
│   └── vite.config.ts
├── docker-compose.yml               # Milvus + backend
└── README.md
```

---

## 12. 部署方案

### 12.1 Docker Compose

```yaml
version: '3.8'
services:
  milvus:
    image: milvusdb/milvus:latest
    ports:
      - "19530:19530"
    volumes:
      - milvus_data:/var/lib/milvus
  
  etcd:
    image: quay.io/coreos/etcd:latest
    # Milvus依赖etcd
  
  minio:
    image: minio/minio:latest
    # Milvus依赖minio存储
  
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - milvus
    environment:
      - MILVUS_HOST=milvus
      - LLM_API_KEY=${LLM_API_KEY}
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

volumes:
  milvus_data:
```

### 12.2 开发环境

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# 前端
cd frontend
npm install
npm run dev

# Milvus (Docker)
docker-compose up milvus etcd minio
```

---

## 13. 开发阶段

### Phase 1: 基础框架
- FastAPI项目搭建
- Milvus连接和基础CRUD
- LangChain/LangGraph集成
- 基础Agent决策图

### Phase 2: 记忆系统
- Milvus记忆存储
- 记忆检索算法（三因素加权）
- 反思机制
- Embedding集成

### Phase 3: 社交网络
- 关系图谱数据模型
- 关系变化引擎
- 社交图谱API

### Phase 4: 模拟引擎
- 事件循环
- 事件总线
- 8个角色实现
- 冲突解决

### Phase 5: 玩家系统
- 玩家控制器
- 预设回复生成
- 内心独白系统
- 暂停/恢复机制

### Phase 6: 前端
- Vue3项目搭建
- 角色选择页
- 游戏主界面
- 社交图谱可视化
- 记忆检索界面

### Phase 7: 集成与优化
- 端到端测试
- 性能优化（并发Agent决策）
- Docker部署
