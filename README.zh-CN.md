# AI Engineer Notebooks

[English](README.md) | **简体中文**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb)
[![GitHub stars](https://img.shields.io/github/stars/calmrocks/ai-engineer-notebooks?style=social)](https://github.com/calmrocks/ai-engineer-notebooks)

**免费的 AI Engineering 实战课程：学会把大模型应用做到上线，内容包括评估、运维、RAG 和 agent。**

这是一套可以直接在 Colab 里运行的 notebook，面向想转 **AI Engineer / Forward Deployed
Engineer（FDE）** 的后端和全栈工程师。你会写生产代码就够了，这里补上大模型应用这一层。

> 本页是中文导览。notebook 正文和代码注释目前是英文；内容有出入时，以[英文 README](README.md) 为准。

**媒体收录：** KDnuggets [5 Free Courses to Learn AI Engineering](https://www.kdnuggets.com/5-free-courses-to-learn-ai-engineering)、[AlphaSignal](https://alphasignal.ai/news/free-open-source-curriculum-teaches-engineers-to-ship-real-ai-agent-systems)

## 特点

- **评估贯穿始终。** 先学会衡量，再谈调优。
- **讲 demo 之后的事。** 运维、安全、推理服务各有一节，[debug lab](05-agents/07-debug-lab/) 给你一个有问题的 agent 和六份 bug 报告，由你来修。
- **先懂原理，再选框架。** 框架会变，模型越来越强，今天需要的东西以后可能就不需要了。所以检索和 agent loop 都先用原生 API 写一遍，不用 LangChain，再去判断框架值不值得用。
- **免费运行。** 使用免费的 [Groq](https://console.groq.com/) API，不需要信用卡。LoRA 微调和自托管推理以概念为主，附可选的 Colab GPU 实操。
- **有完整案例。** 五个端到端案例，包括线上故障排查、红队测试和会退款的 agent。
- **接口兼容 OpenAI。** 换掉 base URL 就能用在 OpenAI 上，稍作修改也能用在 Anthropic 上。

## 快速开始

1. 在 [console.groq.com](https://console.groq.com/) 申请免费的 API key。
2. 打开 Colab，点左侧栏的钥匙图标，添加名为 `GROQ_API_KEY` 的 secret，并允许 notebook 访问。
3. 点下面任意一个 Colab 链接，从上往下运行。

**免费额度：** 每个模型每分钟 10 次、每天 100 次请求，另有每分钟 8,000、每天 200,000 token 的上限
（2026 年 12 月查询，以 [Groq 官方说明](https://console.groq.com/docs/rate-limits)为准）。遇到 `429` 就等一会儿，或换一个模型：
`setup(model="openai/gpt-oss-20b")`。案例 B 默认至少要 180 次请求，用免费额度时请把 `REPEATS` 设为 1。

本地运行：先执行 `pip install -r requirements.txt && pip install -e .`，再设置环境变量
`GROQ_API_KEY`，然后用 Jupyter 打开。

## 按目标选路线

| 你的目标 | 路线 |
|---|---|
| **看懂 agent** | [工具调用](01-model-apis/02-tool-calling.ipynb) → [从零写 agent loop](05-agents/01-agent-loop-from-scratch.ipynb) → [工具设计](05-agents/02-tool-design.ipynb) → [护栏与预算](05-agents/03-guardrails-and-budgets.ipynb) → [案例 E：退货 agent](12-case-studies-and-capstone/05-returns-agent.ipynb) |
| **做出好用的 RAG** | [什么是 RAG](03-rag/00-what-is-rag.ipynb) → [Embedding 与检索](03-rag/01-embeddings-retrieval.ipynb) → [混合检索与重排](03-rag/02-hybrid-and-reranking.ipynb) → [文档切块](03-rag/03-chunking.ipynb) → [RAG 为什么失败](03-rag/04-why-rag-fails.ipynb) → [黄金测试集](04-evals/01-golden-sets.ipynb) |
| **学会评估** | [衡量输出质量](02-evals-basics/01-measuring-outputs.ipynb) → [黄金测试集](04-evals/01-golden-sets.ipynb) → [用 LLM 当评委](04-evals/02-llm-as-judge.ipynb) → [回归评估](04-evals/03-regression-evals.ipynb) → [这个分数可信吗](04-evals/04-can-you-trust-the-number.ipynb) |
| **准备面试** | [Debug lab](05-agents/07-debug-lab/) → [为企业设计 agent](10-ml-system-design/02-designing-an-agent.ipynb) → [设计推理服务](10-ml-system-design/01-designing-an-inference-service.ipynb) → [需求界定](11-customer-craft/01-scoping-and-discovery.ipynb) → [客户角色扮演](11-customer-craft/02-role-plays-and-stories.ipynb) |
| **在 GPU 上部署模型** | [推理服务框架](09-serving-inference/01-serving-frameworks.ipynb) → [推理性能](09-serving-inference/02-inference-performance.ipynb) → [GPU 容量计算](09-serving-inference/03-gpu-capacity-math.ipynb) → [推理监控](09-serving-inference/04-monitoring-inference.ipynb) |

刚接触大模型 API 的话，建议从第 00 节开始按顺序学。

## 完整目录

### 00 环境准备

| Notebook | 内容 |
|---|---|
| [环境与成本控制](00-setup/00-environment.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb) | 用 Colab secrets 管理 API key、设置花费上限、选模型 |

### 01 模型 API

| Notebook | 内容 |
|---|---|
| [提示词基础](01-model-apis/00-prompting-basics.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/00-prompting-basics.ipynb) | 清晰指令、few-shot、输出格式、分步推理，每一项都用数字看效果 |
| [结构化输出](01-model-apis/01-structured-output.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/01-structured-output.ipynb) | 让模型稳定输出 JSON，以及它会在哪里出错 |
| [工具调用](01-model-apis/02-tool-calling.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/02-tool-calling.ipynb) | 工具调用（function calling）的完整流程，包括出错时的处理 |
| [流式输出](01-model-apis/03-streaming.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/03-streaming.ipynb) | 流式响应，以及前端需要什么 |
| [上下文与缓存](01-model-apis/04-context-and-caching.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/04-context-and-caching.ipynb) | 上下文窗口预算、prompt caching、批量与实时的价格差异 |

### 02 评估入门

| Notebook | 内容 |
|---|---|
| [衡量输出质量](02-evals-basics/01-measuring-outputs.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/02-evals-basics/01-measuring-outputs.ipynb) | 黄金测试集和指标，先学会衡量，再谈调优 |

### 03 RAG

本节概览（英文）：[RAG from scratch in Python](03-rag/README.md)

| Notebook | 内容 |
|---|---|
| [什么是 RAG](03-rag/00-what-is-rag.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/00-what-is-rag.ipynb) | 检索 → 增强 → 生成，附 15 行可运行的 demo |
| [Embedding 与检索](03-rag/01-embeddings-retrieval.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/01-embeddings-retrieval.ipynb) | 选 embedding、向量搜索、相似度的坑 |
| [混合检索与重排](03-rag/02-hybrid-and-reranking.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/02-hybrid-and-reranking.ipynb) | 关键词加向量检索、reranker，以及各自什么时候值得用 |
| [文档切块](03-rag/03-chunking.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/03-chunking.ipynb) | 在真实的杂乱语料上比较切块策略 |
| [RAG 为什么失败](03-rag/04-why-rag-fails.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/04-why-rag-fails.ipynb) | 诊断错误答案：瓶颈通常在检索，不在生成 |

### 04 评估进阶

本节概览（英文）：[LLM evaluation from scratch in Python](04-evals/README.md)

| Notebook | 内容 |
|---|---|
| [黄金测试集](04-evals/01-golden-sets.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/01-golden-sets.ipynb) | 为第 03 节的 RAG 系统建立测试集 |
| [用 LLM 当评委](04-evals/02-llm-as-judge.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/02-llm-as-judge.ipynb) | 评委提示词、与人工评分的一致性、评委自身的偏差 |
| [回归评估](04-evals/03-regression-evals.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/03-regression-evals.ipynb) | 把评估放进 CI，改提示词或换模型时及时发现质量下降 |
| [这个分数可信吗](04-evals/04-can-you-trust-the-number.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/04-can-you-trust-the-number.ipynb) | 小样本的误差范围、两个版本怎么比、过期的测试集。不需要 API key |

### 05 Agent

本节概览（英文）：[AI agents from scratch in Python](05-agents/README.md)

| Notebook | 内容 |
|---|---|
| [从零写 agent loop](05-agents/01-agent-loop-from-scratch.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/01-agent-loop-from-scratch.ipynb) | 只用原生 API 调用，不用框架 |
| [工具设计](05-agents/02-tool-design.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/02-tool-design.ipynb) | 设计模型真正用得好的工具 |
| [护栏与预算](05-agents/03-guardrails-and-budgets.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/03-guardrails-and-budgets.ipynb) | 停止条件、成本和延迟预算、什么时候 pipeline 更合适 |
| [MCP 与工具生态](05-agents/04-mcp-and-the-tool-ecosystem.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/04-mcp-and-the-tool-ecosystem.ipynb) | 概念篇：MCP 标准化了什么，什么时候该用 |
| [Skills 与渐进式加载](05-agents/05-skills-and-progressive-disclosure.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/05-skills-and-progressive-disclosure.ipynb) | 概念篇：`SKILL.md` 模式，按需加载知识 |
| [Harness engineering](05-agents/06-harness-engineering.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/06-harness-engineering.ipynb) | 模型调用之外的那层：上下文组装与压缩、工具结果整理、验证循环 |
| [Debug lab](05-agents/07-debug-lab/) | 修一个别人写的 agent：六份 bug 报告，再加一个新功能。纯 Python，不需要 API key |

### 06 模型适配

| Notebook | 内容 |
|---|---|
| [微调、RAG 还是提示词](06-adaptation/01-fine-tune-vs-rag-vs-prompt.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/06-adaptation/01-fine-tune-vs-rag-vs-prompt.ipynb) | 什么时候该改权重，什么时候该改输入；可选的 LoRA 微调实操 |

### 07 安全

| Notebook | 内容 |
|---|---|
| [提示词注入与信任边界](07-security/01-prompt-injection-and-trust.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/07-security/01-prompt-injection-and-trust.ipynb) | 直接和间接注入、输出处理、PII、权限过大，先攻破再防御 |

### 08 运维

| Notebook | 内容 |
|---|---|
| [可观测性与 LLMOps](08-operations/01-observability-and-llmops.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/08-operations/01-observability-and-llmops.ipynb) | 调用追踪、安全的日志、成本与延迟指标、漂移检测 |
| [可靠性与降级](08-operations/02-reliability-and-fallbacks.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/08-operations/02-reliability-and-fallbacks.ipynb) | 重试退避、超时、备用模型、熔断、优雅降级 |
| [实验追踪与模型注册](08-operations/03-experiment-tracking-and-registry.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/08-operations/03-experiment-tracking-and-registry.ipynb) | 用 MLflow 记录评估、管理模型版本 |

### 09 推理服务与性能

| Notebook | 内容 |
|---|---|
| [推理服务框架](09-serving-inference/01-serving-frameworks.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/09-serving-inference/01-serving-frameworks.ipynb) | vLLM、TGI、Triton、TensorRT-LLM 各自擅长什么 |
| [推理性能](09-serving-inference/02-inference-performance.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/09-serving-inference/02-inference-performance.ipynb) | continuous batching、KV cache、量化、吞吐与延迟的取舍 |
| [GPU 容量计算](09-serving-inference/03-gpu-capacity-math.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/09-serving-inference/03-gpu-capacity-math.ipynb) | 模型能不能放进 H100、H20、H200 或国产卡，每秒多少 token，需要几张卡 |
| [推理监控](09-serving-inference/04-monitoring-inference.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/09-serving-inference/04-monitoring-inference.ipynb) | 读懂 vLLM 的 `/metrics`，诊断三起线上事故 |

### 10 系统设计

| Notebook | 内容 |
|---|---|
| [设计推理服务](10-ml-system-design/01-designing-an-inference-service.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/10-ml-system-design/01-designing-an-inference-service.ipynb) | 完整走一遍 ML 系统设计面试：QPS、显存、延迟、成本 |
| [为企业设计 agent](10-ml-system-design/02-designing-an-agent.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/10-ml-system-design/02-designing-an-agent.ipynb) | 需求界定、第一版方案、按风险划分操作、权限与上线 |

### 11 客户沟通

| Notebook | 内容 |
|---|---|
| [需求界定](11-customer-craft/01-scoping-and-discovery.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/11-customer-craft/01-scoping-and-discovery.ipynb) | 把模糊的客户需求变成可评估的系统 |
| [客户角色扮演](11-customer-craft/02-role-plays-and-stories.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/11-customer-craft/02-role-plays-and-stories.ipynb) | 和会隐瞒信息的模拟客户练习，并准备面试常问的三个客户故事 |

### 12 案例与毕业项目

| Notebook | 内容 |
|---|---|
| [案例 A：客服助手](12-case-studies-and-capstone/01-customer-support-assistant.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/01-customer-support-assistant.ipynb) | 从需求到上线，再诊断并修复一次线上质量下降 |
| [案例 B：合同抽取](12-case-studies-and-capstone/02-contract-extraction-pipeline-vs-agent.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/02-contract-extraction-pipeline-vs-agent.ipynb) | 同一个任务用 pipeline 和 agent 各做一遍，比较准确率和 token 成本 |
| [案例 C：红队测试](12-case-studies-and-capstone/03-red-team-robustness-benchmark.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/03-red-team-robustness-benchmark.ipynb) | 攻击者 → 目标 → 评委的循环，衡量攻击成功率 |
| [案例 D：deepfake 检测](12-case-studies-and-capstone/04-deepfake-detection/01-walkthrough.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/04-deepfake-detection/01-walkthrough.ipynb) | 针对欧盟 AI 法案第 50(4) 条，比较检测器、VLM 和混合方案。未解决的问题：[为什么检测器抓不到自然衔接的 AI 局部修改](12-case-studies-and-capstone/04-deepfake-detection/03-evaluation/blending-control/) |
| [案例 E：退货 agent](12-case-studies-and-capstone/05-returns-agent.ipynb) · [Colab](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/05-returns-agent.ipynb) | 会真正退款的 agent：归属检查、退款政策、防止重复付款、人工审批 |
| [毕业项目](12-case-studies-and-capstone/CAPSTONE.md) | 一个能写进简历的已部署项目，附评估报告 |

## 中文延伸阅读

- [转型 FDE / AI Engineer 的学习计划](https://www.calm.rocks/resources/career-development/transition-fde-ai-engineer-zh/?utm_source=github&utm_medium=readme)
- [做一个能写进简历的 LLM 项目](https://www.calm.rocks/resources/career-development/real-llm-project-zh/?utm_source=github&utm_medium=readme)
- [RAG 系统设计](https://www.calm.rocks/resources/prepare-interview/system-design/rag-system-walkthrough-zh/?utm_source=github&utm_medium=readme)
- [Agent 编排系统设计](https://www.calm.rocks/resources/prepare-interview/system-design/agent-orchestration-walkthrough-zh/?utm_source=github&utm_medium=readme)

## 参与贡献

欢迎提 issue 和 PR，请先看 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

[MIT](LICENSE)。案例 D 的数据集[另有许可](12-case-studies-and-capstone/04-deepfake-detection/README.md#data-and-licenses)。
