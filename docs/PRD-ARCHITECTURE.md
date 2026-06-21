# ResearchFlow — PRD & 架构设计 v1.1

---

## 一、产品概述

### 1.1 定位

**ResearchFlow 是科研 Copilot，不是 ChatPDF。**

| | ChatPDF 类产品 | ResearchFlow |
|---|---|---|
| 交互模式 | 单篇论文 Q&A | 多步骤研究流程 |
| 输入 | PDF 文件 | 研究问题 |
| 输出 | 段落摘录 | 完整研究方案（中文） |
| 协同性 | 无 | 5 Agent 流水线 |
| 记忆 | 无 | 长期 + 短期双层记忆 |
| 用户系统 | 注册登录 | MVP 匿名（设备 ID） |

### 1.2 目标用户

- **主要**：硕士/博士研究生，需要快速进入新研究方向的科研人员
- **场景**：开题、课题申报、交叉学科探索、审稿前的方案自查

### 1.3 核心痛点

```
找论文 → 读论文 → 总结方法 → 设计实验 → 处理数据 → 写方案
  ↑                                                         │
  └──────────── 每个环节割裂，靠人工衔接 ─────────────────────┘
```

用户在一个研究问题上的典型路径：
1. 在 Google Scholar / arXiv 搜索关键词（30min-2h）
2. 精读 5-10 篇论文，手写笔记（2-5h）
3. 对比不同论文的方法和结论（1-2h）
4. 设计自己的实验方案（2-4h）
5. 反复修改、发现遗漏、补充文献（数天）

**核心价值**：把这 5 步压缩到一次对话（5-10 分钟），输出一份 80 分的研究方案初稿。

---

## 二、MVP 范围

### 2.1 输入

```
研究问题（自然语言）
例如："研究突然平流层增温期间多尺度能量演化机制"
```

### 2.2 输出

一份结构化研究方案，包含：

| 章节 | 内容 |
|------|------|
| 问题定义 | 研究问题的精炼表述、子问题拆解 |
| 关键变量 | 自变量 / 因变量 / 控制变量 / 尺度参数 |
| 相关工作 | 5-10 篇关键论文，含方法摘要和对比 |
| 实验设计 | 变量设计、数据来源、实验流程、评估指标 |
| 数据建议 | 推荐数据集（公开 / 自建）、数据量估算 |
| 风险分析 | 方法风险、数据风险、假设风险、时间风险 |
| 执行计划 | 分阶段时间线、里程碑、依赖关系 |

### 2.3 不包含（Phase 2）

- 实际代码执行（沙箱运行 Python）
- 多轮实验迭代
- 团队协作功能
- 论文写作辅助（从方案到初稿）
- 投稿建议（期刊匹配）

---

## 三、系统架构

### 3.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                    Frontend (Next.js 14)                          │
│                                                                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐ │
│  │ 问题输入  │  │ 进度流   │  │ 方案展示  │  │ 论文知识库管理   │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────┬───────────┘ │
│       │             │             │               │              │
│  ┌────┴─────────────┴─────────────┴───────────────┴───────────┐ │
│  │                   API Client (SSE Stream)                    │ │
│  └────────────────────────┬───────────────────────────────────┘ │
└───────────────────────────┼─────────────────────────────────────┘
                            │ HTTPS + SSE
┌───────────────────────────┼─────────────────────────────────────┐
│                  Backend (FastAPI + LangGraph)                    │
│                           │                                      │
│  ┌────────────────────────┴──────────────────────────────────┐  │
│  │                   API Router v1                             │  │
│  │  /research/start  /research/{id}/status  /research/history │  │
│  └────────────────────────┬──────────────────────────────────┘  │
│                           │                                      │
│  ┌────────────────────────┴──────────────────────────────────┐  │
│  │              LangGraph Agent Orchestrator                   │  │
│  │                                                             │  │
│  │   ① Planner ──→ ② Retriever ──→ ③ Knowledge                │  │
│  │       │              │              │ Synthesizer            │  │
│  │       │              │              │     │                  │  │
│  │       │              │              │     ↓                  │  │
│  │       │              │              │ ④ Experiment Designer   │  │
│  │       │              │              │     │                  │  │
│  │       │              │              │     ↓                  │  │
│  │       └──────────────┴──────────────┴──→ ⑤ Reviewer          │  │
│  │                                                │             │  │
│  │                              ┌─────────────────┘             │  │
│  │                              ↓                               │  │
│  │                    ⑥ Report Generator                        │  │
│  └────────────────────────┬──────────────────────────────────┘  │
│                           │                                      │
│  ┌──────────┐  ┌──────────┴──────┐  ┌──────────────────────┐   │
│  │  Memory   │  │   PostgreSQL     │  │    外部工具            │   │
│  │  Service  │  │                  │  │                      │   │
│  │           │  │  users           │  │  · LLM (Claude Sonnet 4.6)      │   │
│  │  long-term│  │  projects        │  │  · 向量检索 (Pinecone│   │
│  │  short-term│ │  sessions        │  │    或 pgvector)      │   │
│  │           │  │  papers          │  │  · Semantic Scholar  │   │
│  │           │  │  knowledge       │  │  · arXiv API         │   │
│  │           │  │  experiments     │  │  · PDF 解析           │   │
│  │           │  │  reviews         │  │  · 代码执行沙箱       │   │
│  │           │  │  observability   │  │                      │   │
│  │           │  │  eval_results    │  │                      │   │
│  └──────────┘  └──────────────────┘  └──────────────────────┘   │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │  Redis Cache: 论文嵌入 | 语义搜索结果 | session state     │    │
│  └──────────────────────────────────────────────────────────┘    │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │  LangSmith: 全链路 trace + token 计费 + latency 监控      │    │
│  └──────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

### 3.2 Agent 流水线（LangGraph StateGraph）

```
                    ┌──────────────┐
                    │   Question   │
                    └──────┬───────┘
                           ↓
              ┌────────────────────────┐
              │ ① Planner              │
              │ 模型: Claude Sonnet 4.6           │
              │ 温度: 0.2              │
              │ 输入: 研究问题          │
              │ 输出: 任务树            │
              │ 降级: 模板拆解          │
              └───────────┬────────────┘
                          ↓
              ┌────────────────────────┐
              │ ② Retriever            │
              │ 工具: Semantic Scholar  │
              │      + arXiv API       │
              │      + 向量检索         │
              │ 输入: 任务树的叶子节点   │
              │ 输出: 候选论文列表       │
              │ 降级: 关键词扩展重试     │
              └───────────┬────────────┘
                          ↓
              ┌────────────────────────┐
              │ ③ Knowledge Synthesizer│
              │ 模型: Claude Sonnet 4.6           │
              │ 温度: 0.1              │
              │ 输入: 论文全文/摘要     │
              │ 输出: 结构化知识卡片    │
              │ 降级: 仅摘要模式        │
              └───────────┬────────────┘
                          ↓
              ┌────────────────────────┐
              │ ④ Experiment Designer  │
              │ 模型: Claude Sonnet 4.6           │
              │ 温度: 0.3              │
              │ 输入: 知识卡片 + 问题   │
              │ 输出: 实验设计方案       │
              │ 降级: 模板填充          │
              └───────────┬────────────┘
                          ↓
              ┌────────────────────────┐
              │ ⑤ Reviewer             │
              │ 模型: Claude Sonnet 4.6           │
              │ 温度: 0.0              │
              │ 输入: 完整方案           │
              │ 输出: 修改建议 + 评分    │
              │ 低于 70 分 → 回退到     │
              │   Experiment Designer   │
              └───────────┬────────────┘
                          ↓
              ┌────────────────────────┐
              │ ⑥ Report Generator     │
              │ 合并所有输出            │
              │ 生成 Markdown 方案      │
              └────────────────────────┘
```

### 3.3 各 Agent 详细设计

#### Agent 1 — Planner（任务规划器）

| 属性 | 值 |
|------|-----|
| 模型 | Claude Sonnet 4.6 |
| 温度 | 0.2 |
| 超时 | 15s |
| 重试 | 2 |

**Prompt 设计要点**：
- 将研究问题拆解为 2-4 个子问题
- 每个子问题标注：关键词、需要什么类型论文（方法/综述/案例）、预期难度
- 输出结构化 JSON：`{ sub_questions: [{ id, question, keywords[], paper_types[], difficulty }] }`

**降级方案**：LLM 失败 → 用固定模板按"是什么/为什么/怎么做/怎么验证"四象限拆解

#### Agent 2 — Retriever（论文检索器）

| 属性 | 值 |
|------|-----|
| 工具 | Semantic Scholar → arXiv → PubMed → Scopus → 向量检索 |
| 超时 | 30s |
| 重试 | 关键词扩展后重试 1 次 |

**检索策略**（四级级联）：
1. **Semantic Scholar**：语义搜索，返回 top-20，按引用数 + 相关度排序
2. **arXiv API**：补充最新 preprint（Semantic Scholar 索引有延迟）
3. **PubMed**：生物医学 / 生命科学领域（Entrez API）
4. **Scopus**：综合学科，按引用数和影响力补充（ScienceDirect API）
5. **向量检索**：用论文嵌入在本地知识库中匹配（用户上传 / 历史项目）

**去重与排序**：
- 按 DOI / arXiv ID 去重
- 排序权重：引用数(30%) + 语义相似度(40%) + 时效性(30%)

**降级方案**：Semantic Scholar 不可用 → arXiv → PubMed → Scopus → 向量检索兜底

#### Agent 3 — Knowledge Synthesizer（知识合成器）

| 属性 | 值 |
|------|-----|
| 模型 | Claude Sonnet 4.6 |
| 温度 | 0.1 |
| 超时 | 20s/篇 |

**输入**：每篇候选论文的标题 + 摘要（MVP；Phase 2 加全文 PDF 解析）

**输出**（结构化知识卡片）：
```json
{
  "paper_id": "arxiv:2301.xxxxx",
  "title": "...",
  "method_summary": "一句话方法描述",
  "key_findings": ["发现1", "发现2"],
  "data_used": ["ERA5", "CMIP6"],
  "variables": { "independent": [...], "dependent": [...], "controlled": [...] },
  "limitations": ["局限1"],
  "relevance_score": 0.85,
  "relevance_rationale": "与本研究的关联说明"
}
```

**降级方案**：LLM 失败 → 仅输出标题 + 摘要原文 + 关键词

#### Agent 4 — Experiment Designer（实验设计器）

| 属性 | 值 |
|------|-----|
| 模型 | Claude Sonnet 4.6 |
| 温度 | 0.3 |
| 超时 | 25s |

**输入**：所有知识卡片 + 原始研究问题 + 任务树

**输出**：
```json
{
  "design": {
    "variables": { "independent": [], "dependent": [], "controlled": [] },
    "data_sources": [{ "name": "", "type": "public|simulation|field", "access": "" }],
    "procedure": [{ "step": 1, "action": "", "method": "", "expected_output": "" }],
    "metrics": [{ "name": "", "formula": "", "rationale": "" }]
  },
  "timeline": [{ "phase": "", "duration_days": 0, "tasks": [] }],
  "resource_estimate": { "compute_hours": 0, "storage_gb": 0, "data_cost": "" }
}
```

**降级方案**：LLM 失败 → 根据知识卡片中的方法自动组合为线性实验流程

#### Agent 5 — Reviewer（审稿器）

| 属性 | 值 |
|------|-----|
| 模型 | Claude Sonnet 4.6 |
| 温度 | 0.0 |
| 超时 | 20s |

**检查维度**（4 维评分，各 25 分）：

| 维度 | 检查内容 |
|------|---------|
| 可行性 | 数据源是否可获取？计算量是否合理？时间是否可行？ |
| 方法论严谨性 | 变量设计是否有因果基础？指标是否覆盖研究目标？ |
| 偏差与遗漏 | 是否有遗漏的控制变量？假设是否合理？ |
| 创新性与贡献 | 与现有工作的差异化是否明确？ |

**控制逻辑**：
```
总分 ≥ 80 → 通过，直接生成 Report
总分 60-79 → 返回修改建议给 Experiment Designer（1 次重试）
总分 < 60 → 返回修改建议给 Experiment Designer（2 次重试）
            → 若仍 < 60，标记为"低置信度"但仍输出方案（标注风险）
```

**降级方案**：LLM 失败 → 跳过 Review，直接输出，标记 `reviewed: false`

#### Agent 6 — Report Generator（方案生成器）

职责：合并所有 Agent 输出 → 生成 Markdown 格式的研究方案
不调用 LLM，纯模板渲染 + 数据组装

### 3.4 Memory 系统

```
┌─────────────────────────────────────────────────────────┐
│                    Memory System                          │
│                                                           │
│  ┌─────────────────────┐    ┌──────────────────────────┐ │
│  │   Long-term Memory   │    │    Short-term Memory      │ │
│  ├─────────────────────┤    ├──────────────────────────┤ │
│  │ · 研究方向偏好       │    │ · 当前会话任务树          │ │
│  │ · 领域关键词         │    │ · 最近 5 次 Agent 交互    │ │
│  │ · 常用数据源         │    │ · 当前实验上下文           │ │
│  │ · 历史方案风格       │    │ · 用户纠正记录             │ │
│  │ · 上次检索论文列表   │    │                            │ │
│  └─────────────────────┘    └──────────────────────────┘ │
│                                                           │
│  存储：PostgreSQL (JSONB)    存储：Redis (TTL: 24h)       │
└─────────────────────────────────────────────────────────┘
```

**Long-term Memory 更新策略**：
- 每次完成研究方案后，异步更新：方向偏好向量、常用关键词、数据源偏好
- 合并策略：指数移动平均，新数据权重 0.3，旧数据权重 0.7

**Short-term Memory 用途**：
- Planner 读取：当前任务是否与上次相关？可复用部分任务树
- Retriever 读取：上次检索了哪些论文？避免重复
- Experiment Designer 读取：上次用户纠正了什么？避免重复错误

---

## 四、容错策略

```
┌──────────────────────────────────────────────────────────────┐
│                    容错决策树                                  │
│                                                               │
│  Planner ── 失败 ──→ 模板拆解（100% 可用）                     │
│     │                                                         │
│     ↓                                                         │
│  Retriever ── 失败 ──→ 关键词扩展 ──→ 重试                      │
│     │                   │                                     │
│     │                   └── 失败 ──→ 向量检索兜底              │
│     │                                                          │
│     ↓                                                          │
│  Knowledge Synthesizer ── 失败 ──→ 仅摘要模式                  │
│     │                         │                               │
│     │                         └── 失败 ──→ 跳过该论文           │
│     ↓                                                          │
│  Experiment Designer ── 失败 ──→ 模板填充                      │
│     │                                                          │
│     ↓                                                          │
│  Reviewer ── 失败 ──→ 跳过 Review（标记 unreviewed）            │
│     │                                                          │
│     ↓                                                          │
│  Report Generator —— 永远可用（纯模板）                         │
│                                                               │
│  全局超时：120s（fast mode: 45s）                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 五、数据模型

### 5.1 ER 图

```
┌──────────────┐       ┌──────────────────┐       ┌──────────────────┐
│    users      │       │    projects       │       │   paper_cache     │
├──────────────┤       ├──────────────────┤       ├──────────────────┤
│ id       UUID│──┐    │ id           UUID │       │ id           UUID │
│ email    TEXT │  │    │ user_id      FK ─┘       │ arxiv_id    TEXT  │
│ name     TEXT │  │    │ question     TEXT │       │ doi         TEXT  │
│ created_at    │  │    │ status       ENUM │       │ title       TEXT  │
│ updated_at    │  │    │ created_at        │       │ authors     JSONB │
└──────────────┘  │    │ updated_at        │       │ year        INT   │
                   │    │ completed_at      │       │ abstract    TEXT  │
                   │    └────────┬─────────┘       │ citation_count INT │
                   │             │                  │ source      TEXT  │
                   │             │ 1:N              │ embedding   VECTOR│
                   │             │                  │ cached_at        │
                   │    ┌────────┴─────────┐       └──────────────────┘
                   │    │    sessions       │                │
                   │    ├──────────────────┤                │
                   │    │ id           UUID │                │
                   │    │ project_id   FK ──┘                │ N:M via
                   │    │ agent_name  TEXT  │                │ project_papers
                   │    │ agent_step  INT   │                │
                   │    │ input_data  JSONB │       ┌──────────────────┐
                   │    │ output_data JSONB │       │  project_papers   │
                   │    │ status      ENUM  │       ├──────────────────┤
                   │    │ error_msg   TEXT  │       │ project_id   FK  │
                   │    │ retry_count INT   │       │ paper_id     FK  │
                   │    │ latency_ms  INT   │       │ relevance    FLOAT│
                   │    │ tokens_in   INT   │       │ notes        TEXT │
                   │    │ tokens_out  INT   │       └──────────────────┘
                   │    │ created_at        │
                   │    └──────────────────┘       ┌──────────────────┐
                   │                               │   knowledge_cards │
                   │    ┌──────────────────┐       ├──────────────────┤
                   │    │   experiments     │       │ id           UUID │
                   │    ├──────────────────┤       │ session_id   FK  │
                   │    │ id           UUID │       │ paper_id     FK  │
                   │    │ project_id   FK ──┘       │ method_summary    │
                   │    │ session_id  FK  │        │ key_findings JSONB│
                   │    │ variables    JSONB│       │ data_used    JSONB│
                   │    │ data_sources JSONB│       │ limitations  JSONB│
                   │    │ procedure    JSONB│       │ relevance    FLOAT│
                   │    │ metrics      JSONB│       │ created_at        │
                   │    │ created_at       │       └──────────────────┘
                   │    └──────────────────┘
                   │                               ┌──────────────────┐
                   │    ┌──────────────────┐       │    reviews        │
                   │    │  user_memory      │       ├──────────────────┤
                   │    ├──────────────────┤       │ id           UUID │
                   │    │ user_id  FK ─────┘       │ project_id   FK  │
                   │    │ type   ENUM      │       │ scores    JSONB   │
                   │    │ key    TEXT      │       │ conflicts JSONB    │
                   │    │ value   JSONB    │       │ suggestion TEXT   │
                   │    │ weight  FLOAT    │       │ overall_score INT │
                   │    │ updated_at       │       │ retry_round INT   │
                   │    └──────────────────┘       │ passed     BOOL   │
                   │                               │ created_at        │
                   │                               └──────────────────┘
                   │
                   │    ┌──────────────────┐       ┌──────────────────┐
                   └────┤    feedbacks      │       │  eval_results     │
                        ├──────────────────┤       ├──────────────────┤
                        │ id           UUID │       │ id           UUID │
                        │ user_id  FK ─────┘       │ test_case    TEXT │
                        │ project_id  FK  │       │ project_id   NULL  │
                        │ rating      INT  │       │ expected     JSONB │
                        │ comment     TEXT │       │ actual       JSONB │
                        │ created_at       │       │ scores       JSONB │
                        └──────────────────┘       │ passed       BOOL │
                                                   │ created_at        │
                                                   └──────────────────┘
```

### 5.2 核心表说明

#### users
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID PK | MVP 阶段用设备 ID 生成 |
| device_id | VARCHAR(64) UNIQUE | 浏览器指纹 / localStorage UUID |
| research_domain | JSONB | 研究方向偏好（自动学习） |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

#### projects（一次研究问题 = 一个 project）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID PK | |
| user_id | UUID FK → users | |
| question | TEXT | 原始研究问题 |
| task_tree | JSONB | Planner 输出的任务树 |
| status | ENUM | `drafting / retrieving / synthesizing / designing / reviewing / complete / failed` |
| final_report | TEXT | Markdown 格式的最终方案 |
| degraded | BOOL | 是否有 Agent 降级 |
| overall_score | INT | Reviewer 总分（可 null） |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |
| completed_at | TIMESTAMP | |

#### sessions（每次 Agent 调用 = 一条记录）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID PK | |
| project_id | UUID FK → projects | |
| agent_name | VARCHAR(50) | planner / retriever / synthesizer / designer / reviewer |
| agent_step | INT | 0-based step in the pipeline |
| input_data | JSONB | Agent 输入 |
| output_data | JSONB | Agent 输出 |
| status | ENUM | `running / success / failed / degraded` |
| error_msg | TEXT | |
| retry_count | INT | |
| latency_ms | INT | |
| tokens_in | INT | |
| tokens_out | INT | |
| created_at | TIMESTAMP | |

#### paper_cache（论文元数据缓存）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID PK | |
| arxiv_id | VARCHAR(50) UNIQUE | |
| doi | VARCHAR(100) | |
| title | TEXT | |
| authors | JSONB | `[{name, affiliation}]` |
| year | INT | |
| abstract | TEXT | |
| citation_count | INT | |
| source | VARCHAR(30) | `semantic_scholar / arxiv / pubmed / scopus / user_upload` |
| embedding | VECTOR(1536) | pgvector，OpenAI embedding |
| cached_at | TIMESTAMP | |

#### knowledge_cards（结构化知识抽取结果）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID PK | |
| session_id | UUID FK → sessions | |
| paper_id | UUID FK → paper_cache | |
| method_summary | TEXT | 一句话方法描述 |
| key_findings | JSONB | `["发现1", "发现2"]` |
| data_used | JSONB | `["ERA5", "CMIP6"]` |
| variables | JSONB | `{independent, dependent, controlled}` |
| limitations | JSONB | `["局限1"]` |
| relevance_score | FLOAT | 0-1 对研究问题的相关度 |
| created_at | TIMESTAMP | |

#### experiments（实验设计）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID PK | |
| project_id | UUID FK → projects | |
| session_id | UUID FK → sessions | 关联 Experiment Designer 的 session |
| variables | JSONB | 变量设计 |
| data_sources | JSONB | 推荐数据源 |
| procedure | JSONB | 实验步骤 [{step, action, method, expected_output}] |
| metrics | JSONB | 评估指标 |
| timeline | JSONB | [{phase, duration_days, tasks}] |
| resource_estimate | JSONB | {compute_hours, storage_gb, data_cost} |
| created_at | TIMESTAMP | |

#### reviews（审稿结果）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID PK | |
| project_id | UUID FK → projects | |
| scores | JSONB | `{feasibility, rigor, completeness, novelty}` |
| conflicts | JSONB | `[{type, description, severity}]` |
| suggestion | TEXT | 修改建议全文 |
| overall_score | INT | 0-100 |
| retry_round | INT | 第几轮 Review |
| passed | BOOL | score >= 80 |
| created_at | TIMESTAMP | |

#### user_memory
| 字段 | 类型 | 说明 |
|------|------|------|
| user_id | UUID FK → users | |
| type | ENUM | `domain / keyword / datasource / style` |
| key | TEXT | 记忆键（如 `domain:atmospheric_science`） |
| value | JSONB | 记忆值 |
| weight | FLOAT | 0-1，指数衰减 |
| updated_at | TIMESTAMP | |

**复合主键**: `(user_id, type, key)`

### 5.3 索引策略

| 表 | 索引 | 用途 |
|----|------|------|
| projects | `(user_id, created_at DESC)` | 用户历史列表 |
| projects | `(status)` | 查询进行中的任务 |
| sessions | `(project_id, agent_step)` | 查看项目流水线 |
| paper_cache | `(arxiv_id)` UNIQUE | 去重 |
| paper_cache | `(embedding)` IVFFlat | 向量检索（>1000篇后建） |
| knowledge_cards | `(paper_id)` | 按论文查知识卡片 |
| user_memory | `(user_id, type)` | 按类型查记忆 |
| eval_results | `(test_case, created_at)` | Eval 趋势 |

### 5.4 Redis 缓存策略

| Key | Value | TTL | 用途 |
|-----|-------|-----|------|
| `session:{id}:state` | LangGraph StateGraph 序列化 | 24h | 断点续传 |
| `paper:{arxiv_id}:embedding` | 向量 | 7d | 嵌入缓存 |
| `search:{query_hash}` | 搜索结果 | 1h | 检索去重 |
| `user:{id}:short_term` | 短期记忆 JSON | 24h | 上下文 |
| `rate_limit:{ip}` | 计数器 | 1min | 限流 |

---

## 六、API 设计

### Base: `/api/v1`

### 6.1 开始研究

```
POST /api/v1/research/start
Content-Type: application/json

Request:
{
  "question": "研究突然平流层增温期间多尺度能量演化机制",
  "user_id": "uuid (optional)",
  "preferences": {
    "paper_count": 10,           // 检索论文数，默认 10
    "focus": "methodology",      // methodology | data | theory | balanced
    "data_sources": ["ERA5"],    // 偏好数据源
    "time_range": "2020-2025"    // 论文时间范围
  }
}

Response (200):
{
  "project_id": "uuid",
  "status": "drafting",
  "stream_url": "/api/v1/research/{project_id}/stream"
}
```

### 6.2 SSE 流式进度

```
GET /api/v1/research/{project_id}/stream

事件流：
event: planner
data: {"status": "running", "task_tree": null}

event: planner
data: {"status": "done", "task_tree": {...}}

event: retriever
data: {"status": "running", "query": "sudden stratospheric warming energy..."}

event: retriever
data: {"status": "done", "papers_found": 12}

event: synthesizer
data: {"status": "running", "paper_index": 1, "total": 12}

event: synthesizer
data: {"status": "done", "cards_generated": 10}

event: designer
data: {"status": "running"}

event: designer
data: {"status": "done", "experiment": {...}}

event: reviewer
data: {"status": "running", "round": 1}

event: reviewer
data: {"status": "done", "score": 82, "passed": true}

event: result
data: {"project_id": "uuid", "report_markdown": "...", "score": 82, "degraded": false}
```

### 6.3 历史记录

```
GET /api/v1/research/history?user_id={uuid}&limit=10&offset=0

Response:
{
  "items": [{ "project_id", "question", "status", "overall_score", "created_at" }],
  "total": 25,
  "limit": 10,
  "offset": 0
}
```

### 6.4 方案详情

```
GET /api/v1/research/{project_id}

Response:
{
  "project_id": "uuid",
  "question": "...",
  "status": "complete",
  "task_tree": {...},
  "papers": [{...}],
  "knowledge_cards": [{...}],
  "experiment": {...},
  "reviews": [{...}],
  "report": "Markdown string",
  "overall_score": 82,
  "degraded": false,
  "created_at": "...",
  "completed_at": "..."
}
```

### 6.5 反馈

```
POST /api/v1/research/{project_id}/feedback

Request:
{
  "rating": 4,              // 1-5
  "comment": "实验设计部分很详细，但缺少关于数据分辨率限制的讨论",
  "section": "experiment"   // 评价的具体章节
}
```

---

## 七、Eval 评估系统

### 7.1 测试用例构成

```
test_cases/
├── smoke/          # 5 个基础用例（每次提交跑）
│   ├── climate_simple.yaml
│   ├── ml_simple.yaml
│   ├── materials_simple.yaml
│   ├── biology_simple.yaml
│   └── social_science_simple.yaml
├── full/           # 20 个跨学科用例（每日跑）
└── edge/           # 5 个边界用例（每次发布跑）
```

### 7.2 用例结构

```yaml
name: "climate_SSW_energy"
domain: "atmospheric_science"
question: "研究突然平流层增温期间多尺度能量演化机制"
expected:
  task_tree:
    min_sub_questions: 2
    max_sub_questions: 6
  papers:
    min_count: 5
    must_include_keywords: ["SSW", "energy", "scale"]
  experiment:
    variables_not_empty: true
    data_sources_not_empty: true
    procedure_steps_gte: 3
  review:
    overall_score_gte: 60
  report:
    sections_all_present:  # 7 个必需章节
      - "问题定义"
      - "关键变量"
      - "相关工作"
      - "实验设计"
      - "数据建议"
      - "风险分析"
      - "执行计划"
```

### 7.3 评分维度（5 维）

| 维度 | 权重 | 评分方式 |
|------|------|---------|
| 任务完成率 | 25% | 规则：是否生成了所有 7 个章节 |
| 引用准确率 | 25% | 规则 + LLM：论文是否真实存在、信息是否正确 |
| 方案可执行性 | 25% | LLM-as-Judge：一个研究生能否按此方案执行 |
| 一致性 | 15% | 规则：变量 ↔ 实验 ↔ 风险之间是否矛盾 |
| 用户满意度 | 10% | 需要人工标注（MVP 阶段用模拟评分） |

### 7.4 评分器设计

```python
def score_result(expected: dict, actual: dict) -> dict:
    return {
        "completion": score_completion(actual.report),       # 规则
        "citation_accuracy": score_citations(actual.papers), # 规则 + Semantic Scholar 交叉验证
        "executability": score_executability(actual),        # LLM-as-Judge (Claude Haiku 4.5)
        "consistency": score_consistency(actual),            # 规则
        "satisfaction": actual.user_rating or 0,             # 人工（或模拟）
        "overall": weighted_average(...)
    }
```

---

## 八、可观测性

### 8.1 LangSmith 追踪

每个 Agent 调用记录为一个 Trace：

```json
{
  "trace_id": "uuid",
  "project_id": "uuid",
  "agent_name": "retriever",
  "start_time": "2026-06-20T10:00:00Z",
  "end_time": "2026-06-20T10:00:03Z",
  "latency_ms": 3200,
  "input_tokens": 450,
  "output_tokens": 120,
  "model": "claude-sonnet-4-6",
  "success": true,
  "error": null,
  "metadata": {
    "papers_retrieved": 12,
    "query_expansions": 2,
    "source": "semantic_scholar"
  }
}
```

### 8.2 关键指标

| 指标 | 计算方式 | 告警 |
|------|----------|------|
| P50/P95 端到端延迟 | 按 project 统计 | P95 > 120s |
| Agent 成功率 | success / total per agent | < 90% |
| 降级率 | degraded sessions / total | > 15% |
| Reviewer 通过率 | passed / total reviews | < 60% |
| 引用准确率 | 通过 eval 的引用正确率 | < 80% |
| Token 消耗 | 按日/按 Agent 汇总 | 单日 > 500K |
| 用户满意度 | avg(rating) | < 3.5 |

### 8.3 Dashboard

MVP 阶段用 LangSmith 自带 Dashboard。
Phase 2：Grafana + Prometheus（自建）

---

## 九、技术栈

| 层 | 技术 | 版本 |
|----|------|------|
| 前端 | Next.js | 14.x App Router |
| 样式 | Tailwind CSS | 4.x |
| 后端 | FastAPI | 0.115.x |
| Agent 框架 | LangGraph | 0.2.x |
| LLM | Claude Sonnet 4.6 (主) / Claude Haiku 4.5 (Eval) | - |
| 向量数据库 | pgvector (PostgreSQL 扩展) | 0.7.x |
| 关系数据库 | PostgreSQL | 16 |
| 缓存 | Redis | 7.x |
| 向量嵌入 | OpenAI text-embedding-3-small | - |
| 论文检索 | Semantic Scholar API + arXiv API | - |
| PDF 解析 | PyMuPDF + Marker (Phase 2) | - |
| 可观测性 | LangSmith | - |
| 部署 | Vercel (前端) + Railway (后端) → 待定（海外平台不可用） | - |
| 备选部署 | Zeabur / 国内云（阿里云 SAE / 腾讯云 CloudBase） | - |
| CI/CD | GitHub Actions | - |

---

## 十、开发阶段

### Phase 1（本次 MVP）

| 任务 | 周期 |
|------|------|
| 项目骨架搭建（前后端目录 + 配置） | 1d |
| 数据模型实现（PostgreSQL + pgvector） | 1d |
| 5 Agent 核心实现（LangGraph pipeline） | 3d |
| 论文检索集成（Semantic Scholar + arXiv） | 1d |
| SSE 流式 API | 1d |
| 前端页面（问题输入 + 实时进度 + 方案展示） | 2d |
| Memory 系统（短期 + 长期） | 1d |
| Eval 系统（20 用例 + 自动评分） | 1d |
| 容错与降级 | 1d |
| 联调 + Bug 修复 | 1d |
| **合计** | **~13d** |

### Phase 2（后续）

- PDF 全文解析 + OCR
- 代码执行沙箱（E2B / Docker）
- 多轮实验迭代（反馈 → 重新设计 → 重新评审）
- 团队协作
- 自建 Grafana Dashboard

---

## 十一、已确认决策

| # | 问题 | 决策 |
|---|------|------|
| 1 | LLM 选型 | **Claude Sonnet 4.6**（主模型），Eval 用 Claude Haiku 4.5 |
| 2 | 论文检索 | Semantic Scholar + arXiv + **PubMed** + **Scopus** 四级级联 |
| 3 | 用户系统 | MVP **匿名（设备 ID）**，不建注册登录 |
| 4 | PDF 全文 | Phase 1 **仅摘要级分析**，Phase 2 加全文 PDF + OCR |
| 5 | 输出语言 | **中文**（论文元信息保留英文，分析/方案/建议用中文） |
| 6 | 部署 | Vercel / Railway 均不可用 → 待定（Zeabur 或国内云如阿里云 SAE） |
