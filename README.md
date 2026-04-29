# 🧠 Multi-Agent Debate System  
**基于异构大模型的对抗性辩论增强推理引擎**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 让 Claude 的严谨、GPT 的逻辑、Gemini 的全局检索在结构化辩论中相互挑战，  
> 最终输出一份**带证据链、置信度和对立意见**的审计级报告。

---

## 🩺 核心痛点

- **长链幻觉**：单模型长推理易编造事实，错误层层累积，高风险场景不可信。
- **无对抗验证**：传统流程只“执行”不“质疑”，缺乏多视角的假设挑战与证据核对。
- **羊群效应**：简单多模型投票容易趋同，无法暴露根本性盲点。

---

## 🧩 系统逻辑流

```
用户输入 → 领域识别 → 分配 3 个异质 Agent 独立推理
                        ↓
                 低分歧？ ──────→ 跳过辩论，直接输出
                        │ 高分歧
                        ↓
              多轮对抗性辩论（事实/逻辑/遗漏三层攻击）
                        ↓
                  证据加权裁判（EWSC 评分）
                        ↓
              审计级报告（结论 + 推理链 + 证据源 + 分歧意见）
```

---

## ✨ 核心特性

| 特性 | 实现方案 |
|------|---------|
| **异构模型互补** | GPT‑5.4 (推理) × Claude Opus (文本精审) × Gemini 3.1 (2M 上下文检索) |
| **结构化辩论协议** | 苏格拉底式反诘：事实质疑 → 逻辑一致性攻击 → 遗漏偏见挑战 |
| **自适应成本控制** | 低分歧自动跳过，token 消耗降低 ≈50% |
| **证据加权裁决** | EWSC 算法：证据支持度 × 逻辑连贯性 × 事实准确性 |
| **记忆与蒸馏** | 历史辩论向量存储 + 高共识案例蒸馏为确定性规则 |
| **全本地 / 混合部署** | 支持 Ollama 本地模型 + 云端 API 任意组合 |

---

## 📁 项目结构

```
.
├── config/              # YAML 配置（模型端点、角色、辩论规则）
├── agents/              # Agent 封装（适配层、提示词工厂、基类）
├── orchestrator/        # 核心调度（路由、辩论循环、证据评分）
├── memory/              # 向量存储 & 知识蒸馏
├── tools/               # 外部工具（搜索、知识库等 MCP 接口）
├── output/              # 报告生成器（JSON / Markdown）
├── app.py               # FastAPI 主入口
├── requirements.txt
└── .env.example
```

---

## ⚡ 快速开始

### 1. 获取代码
```bash
git clone https://github.com/你的用户名/multi-agent-debate-system.git
cd multi-agent-debate-system
```
或直接下载 ZIP 解压。

### 2. 安装依赖
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 配置模型
```bash
cp .env.example .env        # 填入你的 API Key（可选一个或多个）
```
若使用**本地 Ollama**，修改 `config/model_config.yaml` 对应角色添加：
```yaml
base_url: http://localhost:11434/v1   # Ollama 地址
api_key: ollama
```

### 4. 启动服务
```bash
python app.py
```
访问 [http://localhost:8000/docs](http://localhost:8000/docs) 进入交互式 API 文档。

**快速测试：**
```bash
curl -X POST http://localhost:8000/debate \
  -H "Content-Type: application/json" \
  -d '{"domain":"legal_contract","query":"审查条款：逾期每日加收0.5%滞纳金是否合法？","output_format":"markdown"}'
```

---

## 🧪 适用场景

| 领域 | 示例任务 |
|------|---------|
| 🏛️ 法律合同 | 条款风险识别、跨文件一致性审查 |
| 📊 财务审计 | 利润波动归因、数据矛盾点定位 |
| 🐞 代码审查 | 逻辑缺陷、需求偏离检测 |
| 🛡️ 合规风控 | 监管条文匹配、例外场景穷举 |

---

## 🔬 辩论效果示例

**问题**：某合同中“逾期每日加收0.5%滞纳金”是否有效？

```
激进者 (GPT‑5.4)   ：年化182.5%，远超民间借贷四倍LPR上限，引用《民法典》§585。
保守者 (Claude)    ：需核对是否为格式条款，提醒注意未履行催告程序的风险。
连接者 (Gemini)    ：在附件五中发现已另行约定最高上限15%，与原条款冲突。
裁判               ：三方指出的冲突优先级为：附件五 > 主合同，建议修改主合同。
置信度             ：0.94
```

> 最终报告中你会得到完整的推理链、引用条款和分歧清单，可直接归档。

---

## 📚 技术栈

- **编排**：asyncio + 原生 Python 调度
- **接口**：FastAPI + Pydantic
- **存储**：ChromaDB (向量记忆) + JSON (规则)
- **模型适配**：openai / anthropic / google-generativeai SDK

---

## 🔮 路线图

- [ ] 实时分歧度计算 (embedding 比较)
- [ ] 前端可视化面板
- [ ] 工具链深度集成 (SQL、OA、ERP)
- [ ] Docker 一键部署

---

## 📄 开源协议

MIT License

---

💬 欢迎 Star ⭐ 和提 Issue 交流！
```
