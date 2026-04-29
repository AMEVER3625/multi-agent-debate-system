# Multi-Agent Debate System（多模型辩论增强推理系统）

基于异构大模型多角色辩论与证据加权裁决的增强推理自动化系统。通过让 GPT、Claude、Gemini 等不同认知架构的模型扮演“激进分析者/保守审核者/跨领域连接者”进行结构化辩论，大幅降低单模型幻觉，产出可直接用于审计、法务、投资决策的高可信度报告。

## 核心特性

- **异构模型互补**：GPT 强推理 × Claude 文本精审 × Gemini 超长上下文检索
- **结构化辩论协议**：事实性质疑 → 逻辑一致性攻击 → 遗漏偏见挑战，逐层递进
- **自适应成本控制**：低分歧任务自动跳过辩论，节省约 50% token 消耗
- **证据加权裁决**：每条结论附带推理链、引用源、分歧意见、置信度四元组
- **知识沉淀复用**：历史辩论向量化存储，新任务先检索再推理，越用越准越省

## 项目结构

```
debate_system/
├── config/                  # 配置文件
│   ├── model_config.yaml    # 模型端点、角色提示
│   └── debate_rules.yaml    # 辩论触发条件、评分权重
├── agents/                  # Agent 模块
│   ├── base_agent.py        # Agent 基类，LLM 调用封装
│   ├── role_prompts.py      # 角色提示词工厂
│   └── model_adapters.py    # 多厂商 API 统一适配
├── orchestrator/            # 编排核心
│   ├── router.py            # 领域识别 + 模型分配
│   ├── debate_loop.py       # 辩论主循环与调度
│   └── evidence_judge.py    # 证据加权评分算法
├── memory/                  # 记忆与知识沉淀
│   ├── debate_store.py      # 辩论历史向量存储
│   └── distillation.py      # 高共识案例转确定性规则
├── tools/                   # 工具调用
│   └── mcp_tools.py         # 搜索、知识库等 MCP 工具封装
├── output/                  # 报告生成
│   └── report_builder.py    # 结构化审计报告输出
├── app.py                   # 入口：FastAPI 服务
├── requirements.txt         # Python 依赖
├── .env.example             # 环境变量模板
└── README.md                # 本文件
```

## 快速开始

### 1. 环境准备

确保主机已安装 Python 3.10+，然后：

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 配置 API 密钥

```bash
cp .env.example .env
# 编辑 .env 文件，填入各模型的真实 API Key
```

### 3. 启动服务

```bash
python app.py
```

服务默认运行在 `http://localhost:8000`。

### 4. 提交任务

```bash
curl -X POST http://localhost:8000/debate \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "legal_contract",
    "query": "请审查以下合同条款：甲方应在收到货物后30日内付款，逾期每日加收0.5%滞纳金。",
    "context": "买方立场，适用中国合同法"
  }'
```

返回结构化审计报告，包含结论、推理链、证据引用、分歧标注及置信度。

## 适用领域

| 领域 | 示例任务 |
|------|---------|
| 法律合同审查 | 条款风险识别、跨文档一致性检查 |
| 财务异常归因 | 利润波动因素逐层下钻审计 |
| 代码逻辑审查 | PR 缺陷检测、需求偏离检查 |
| 合规性审核 | 监管条文匹配、例外场景穷举 |

## 辩论逻辑简述

1. **领域识别** → 自动匹配模型组合
2. **独立推理** → 3~5 个 Agent 并行生成推理链 + 证据
3. **分歧判断** → 低分歧跳过辩论，高分歧进入多轮反诘
4. **证据加权裁决** → 裁判综合证据、逻辑、事实给出最终评分
5. **审计报告输出** → 附带全链路可追溯引用