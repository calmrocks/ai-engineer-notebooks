# AI Engineer Notebooks

**English** | [简体中文](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb)
[![GitHub stars](https://img.shields.io/github/stars/calmrocks/ai-engineer-notebooks?style=social)](https://github.com/calmrocks/ai-engineer-notebooks)

**A free, hands-on course in taking LLM apps to production. Learn evals, operations, RAG
and AI agents in Python notebooks.**

You build each part, measure whether it works, and practice what comes after the demo:
regression tests, tracing, fallbacks, prompt-injection defenses and model serving. Every
notebook opens in Google Colab, and the core course runs on a free API key with no credit
card.

**Start now:** [run the setup notebook](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb)
· [quick start](#quick-start) · [pick a path by goal](#pick-a-path) · [see the roadmap](#roadmap)

**Featured in** KDnuggets, [5 Free Courses to Learn AI Engineering](https://www.kdnuggets.com/5-free-courses-to-learn-ai-engineering),
and [AlphaSignal](https://alphasignal.ai/news/free-open-source-curriculum-teaches-engineers-to-ship-real-ai-agent-systems).

## What you'll build

- **Evals you can trust:** golden sets, an LLM judge checked against human labels, and
  regression tests that block a bad change.
- **The production side:** tracing, retries and fallbacks, prompt-injection defenses,
  and the arithmetic for serving a model on GPUs.
- **RAG you can debug:** embeddings and vector search in NumPy, BM25 hybrid search,
  reranking, chunking, and a way to diagnose wrong answers.
- **AI agents with limits:** the tool-calling loop, tool design, budgets, human
  approval, and an agent that issues refunds under a policy.
- **Five [case studies](12-case-studies-and-capstone/)** that combine these, then a
  [capstone](12-case-studies-and-capstone/CAPSTONE.md) you build and deploy yourself.

## Who this is for

- **Software and backend engineers** moving into AI engineering.
- **Developers who want to understand RAG and agents** without depending on a framework.
- **Anyone preparing for interviews** for AI Engineer, Forward Deployed Engineer (FDE),
  Applied AI, or Solutions Engineer roles.

**Prerequisites:** you can read and write Python, and you've called a web API before.
You don't need a machine learning background or a GPU.

## Why it's different

- **Evals run through the whole course.** You learn to measure in section 02, before
  there is anything to tune, and you keep measuring after that.
- **It covers what happens after the demo.** Operations, security and serving each have
  their own section, and the [debug lab](05-agents/07-debug-lab/) gives you a broken agent
  and six bug reports to fix.
- **Principles before frameworks.** Frameworks change, and as models improve you may no
  longer need some of what they add. So you write the retrieval and the agent loop from raw
  API calls, without LangChain, and can then judge what a framework gives you.
  [A few notebooks do use libraries](#where-libraries-do-appear), and they say so.
- **The API format transfers.** The notebooks use [Groq](https://console.groq.com/)
  through an OpenAI-compatible API, so the same patterns work with OpenAI and, with
  small changes, Anthropic.

These notebooks are the hands-on companion to
[Plan: Transitioning to Forward Deployed Engineer / AI Engineer](https://www.calm.rocks/resources/career-development/transition-fde-ai-engineer/?utm_source=github&utm_medium=readme),
which explains what to learn and why.

## Quick start

**In Google Colab** (nothing to install):

1. Get a free API key at [console.groq.com](https://console.groq.com/).
2. Open the [setup notebook](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb).
   Click the key icon in the left sidebar, add a secret named `GROQ_API_KEY`, and turn on
   notebook access.
3. Run the cells from top to bottom. Colab keeps the secret, but asks you to allow access
   in each new notebook.

**On your own machine:**

```bash
git clone https://github.com/calmrocks/ai-engineer-notebooks.git
cd ai-engineer-notebooks
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
export GROQ_API_KEY=your-key
jupyter notebook
```

The second `pip install` adds `aien`, the small helper in this repo that loads your key.
Keep the key in a Colab secret or an environment variable, never in a notebook cell.

### API key and cost

| | |
|---|---|
| **Cost** | $0 on Groq's free plan, with no credit card |
| **Free limits** | 10 requests a minute and 100 a day for each model, plus 8,000 tokens a minute and 200,000 a day. Checked December 2026; see [Groq's current limits](https://console.groq.com/docs/rate-limits) |
| **If you get a `429`** | Wait, or switch model with `setup(model="openai/gpt-oss-20b")`. Each model has its own limits |
| **Heaviest notebook** | [Case study B](12-case-studies-and-capstone/02-contract-extraction-pipeline-vs-agent.ipynb) makes at least 180 requests by default. Set `REPEATS = 1` on the free plan |
| **No API key needed** | [Can you trust the number?](04-evals/04-can-you-trust-the-number.ipynb), the [debug lab](05-agents/07-debug-lab/), [MLflow](08-operations/03-experiment-tracking-and-registry.ipynb), and sections 09 and 10 |
| **GPU** | Only for optional parts: the appendices in sections 06 and 09, and one evaluation in case study D. They were built for a free Colab T4 |

## Roadmap

| Section | What you'll learn |
|---|---|
| [00 Setup](#00--setup) | API keys, spend limits, choosing a model |
| [01 Model APIs](#01--model-apis) | Prompting, structured output, tool calling, streaming, caching |
| [02 Evals I](#02--evals-i-measuring-outputs) | Measuring output before you tune anything |
| [03 RAG](#03--rag) | Embeddings, hybrid search, reranking, chunking, failure diagnosis |
| [04 Evals II](#04--evals-ii-the-differentiator) | Golden sets, LLM as judge, regression evals, statistics |
| [05 Agents](#05--agents) | The agent loop, tool design, guardrails, MCP, skills, harness engineering |
| [06 Adapting the model](#06--adapting-the-model) | Prompting, RAG, or fine-tuning, and what LoRA does |
| [07 Security](#07--security) | Prompt injection and the trust boundary |
| [08 Operations](#08--operations) | Observability, reliability, experiment tracking |
| [09 Serving](#09--serving--inference-performance) | vLLM, batching, KV cache, GPU sizing, monitoring |
| [10 System design](#10--ml-system-design--performance) | Two design interviews, worked end to end |
| [11 Customer craft](#11--customer-craft-the-fde-differentiator) | Scoping vague requests, customer role-plays |
| [12 Case studies & capstone](#12--case-studies--capstone) | Five worked projects, then your own |

## Pick a path

Short on time? Start from your goal. New to LLM APIs? Take the full
[learning order](#learning-order) instead. Do the [quick start](#quick-start) first:
most notebooks need the free API key.

| Your goal | Path |
|---|---|
| **Understand agents** | [Tool calling](01-model-apis/02-tool-calling.ipynb) → [Agent loop from scratch](05-agents/01-agent-loop-from-scratch.ipynb) → [Tool design](05-agents/02-tool-design.ipynb) → [Guardrails & budgets](05-agents/03-guardrails-and-budgets.ipynb) → [Case study E: returns agent](12-case-studies-and-capstone/05-returns-agent.ipynb) |
| **Build RAG that works** | [What is RAG?](03-rag/00-what-is-rag.ipynb) → [Embeddings & retrieval](03-rag/01-embeddings-retrieval.ipynb) → [Hybrid & reranking](03-rag/02-hybrid-and-reranking.ipynb) → [Chunking](03-rag/03-chunking.ipynb) → [Why RAG fails](03-rag/04-why-rag-fails.ipynb) → [Golden sets](04-evals/01-golden-sets.ipynb) |
| **Learn evals** | [Measuring outputs](02-evals-basics/01-measuring-outputs.ipynb) → [Golden sets](04-evals/01-golden-sets.ipynb) → [LLM as judge](04-evals/02-llm-as-judge.ipynb) → [Regression evals](04-evals/03-regression-evals.ipynb) → [Can you trust the number?](04-evals/04-can-you-trust-the-number.ipynb) |
| **Prepare for interviews** | [Debug lab](05-agents/07-debug-lab/) → [Designing an agent for a business](10-ml-system-design/02-designing-an-agent.ipynb) → [Designing an inference service](10-ml-system-design/01-designing-an-inference-service.ipynb) → [Scoping & discovery](11-customer-craft/01-scoping-and-discovery.ipynb) → [Customer role-plays & stories](11-customer-craft/02-role-plays-and-stories.ipynb) |
| **Serve models on GPUs** | [Serving frameworks](09-serving-inference/01-serving-frameworks.ipynb) → [Inference performance](09-serving-inference/02-inference-performance.ipynb) → [GPU capacity math](09-serving-inference/03-gpu-capacity-math.ipynb) → [Monitoring inference](09-serving-inference/04-monitoring-inference.ipynb) |

## Learning order

For the full track, work top to bottom. Each notebook lists what you'll learn and what you
need, installs its own dependencies, and ends with exercises and a link to the next one.

### 00 — Setup

| Notebook | What you'll learn |
|---|---|
| [Environment & cost hygiene](00-setup/00-environment.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb) | API keys via Colab secrets, spend guards, model picking |

### 01 — Model APIs

| Notebook | What you'll learn |
|---|---|
| [Prompting fundamentals](01-model-apis/00-prompting-basics.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/00-prompting-basics.ipynb) | Clear instructions, few-shot, output-format specs, step-by-step reasoning: the cheapest lever, each shown moving a number |
| [Structured output](01-model-apis/01-structured-output.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/01-structured-output.ipynb) | Getting reliable JSON out of a model, and where it breaks |
| [Tool calling](01-model-apis/02-tool-calling.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/02-tool-calling.ipynb) | Tool calling, also known as function calling, end to end, error paths included |
| [Streaming](01-model-apis/03-streaming.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/03-streaming.ipynb) | Streaming responses and what UIs need from them |
| [Context & caching](01-model-apis/04-context-and-caching.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/04-context-and-caching.ipynb) | Context-window budgeting, prompt caching, batch vs real-time pricing |

### 02 — Evals I: measuring outputs

| Notebook | What you'll learn |
|---|---|
| [Measuring outputs](02-evals-basics/01-measuring-outputs.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/02-evals-basics/01-measuring-outputs.ipynb) | Golden sets and metrics on the section-01 task; install the "measure before you tune" habit *before* building anything you'd need to tune. Evals is the spine; it returns in every section after this |

### 03 — RAG

Section overview: [RAG from scratch in Python](03-rag/README.md).

| Notebook | What you'll learn |
|---|---|
| [What is RAG?](03-rag/00-what-is-rag.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/00-what-is-rag.ipynb) | The retrieve → augment → generate loop, why RAG beats a plain LLM, and why RAG isn't the same as embeddings, with a 15-line working demo |
| [Embeddings & retrieval](03-rag/01-embeddings-retrieval.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/01-embeddings-retrieval.ipynb) | Embedding choice, vector search, similarity pitfalls. Get retrieval working first |
| [Hybrid & reranking](03-rag/02-hybrid-and-reranking.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/02-hybrid-and-reranking.ipynb) | Keyword + vector hybrid retrieval, rerankers, when each earns its cost |
| [Chunking](03-rag/03-chunking.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/03-chunking.ipynb) | Chunking strategies on a real messy corpus, revisited last once you can judge them against retrieval |
| [Why RAG fails](03-rag/04-why-rag-fails.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/04-why-rag-fails.ipynb) | Diagnosing bad answers: retrieval quality, not generation, is usually the bottleneck |

### 04 — Evals II: the differentiator

Section overview: [LLM evaluation from scratch in Python](04-evals/README.md).

| Notebook | What you'll learn |
|---|---|
| [Golden sets](04-evals/01-golden-sets.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/01-golden-sets.ipynb) | Building a golden set for the RAG system from section 03 |
| [LLM as judge](04-evals/02-llm-as-judge.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/02-llm-as-judge.ipynb) | Judge prompts, agreement with humans, and the judge's own failure modes |
| [Regression evals](04-evals/03-regression-evals.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/03-regression-evals.ipynb) | Evals as CI: catching quality regressions when you change a prompt or model |
| [Can you trust the number?](04-evals/04-can-you-trust-the-number.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/04-can-you-trust-the-number.ipynb) | How much an eval score can tell you: ranges for small sets, comparing two versions by their flips, checking whether "confidence: 0.9" means anything, and spotting a stale test set. No API key needed |

### 05 — Agents

Section overview: [AI agents from scratch in Python](05-agents/README.md).

| Notebook | What you'll learn |
|---|---|
| [Agent loop from scratch](05-agents/01-agent-loop-from-scratch.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/01-agent-loop-from-scratch.ipynb) | A working agent loop in raw API calls, no framework |
| [Tool design](05-agents/02-tool-design.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/02-tool-design.ipynb) | Designing tools the model can actually use well |
| [Guardrails & budgets](05-agents/03-guardrails-and-budgets.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/03-guardrails-and-budgets.ipynb) | Stopping conditions, cost/latency budgets, when a pipeline beats an agent |
| [MCP & the tool ecosystem](05-agents/04-mcp-and-the-tool-ecosystem.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/04-mcp-and-the-tool-ecosystem.ipynb) | Concept: what the Model Context Protocol standardizes, how it maps to the raw tool loop, and when to reach for it |
| [Skills & progressive disclosure](05-agents/05-skills-and-progressive-disclosure.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/05-skills-and-progressive-disclosure.ipynb) | Concept: packaging reusable know-how an agent loads on demand. The `SKILL.md` pattern, the context-budget payoff, and Tools/MCP/Skills as one story |
| [Harness engineering](05-agents/06-harness-engineering.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/06-harness-engineering.ipynb) | Synthesis: the scaffold *around* the call: context assembly & compaction, tool-result shaping, and verification loops. Names the discipline the section has been teaching piece by piece |
| [Debug lab](05-agents/07-debug-lab/) (plain Python, no API key) | Fix an agent you didn't write: six bug reports with failing tests (swapped results, races, double orders, lost context), then a feature to add. Practice for the "work in existing code" round |

### 06 — Adapting the model

| Notebook | What you'll learn |
|---|---|
| [Fine-tune vs RAG vs prompt](06-adaptation/01-fine-tune-vs-rag-vs-prompt.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/06-adaptation/01-fine-tune-vs-rag-vs-prompt.ipynb) | When to change the model's weights vs its inputs; what LoRA/QLoRA are and cost; the argument you'll have in the room, plus an optional real LoRA fine-tune on a free GPU |

### 07 — Security

| Notebook | What you'll learn |
|---|---|
| [Prompt injection & the trust boundary](07-security/01-prompt-injection-and-trust.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/07-security/01-prompt-injection-and-trust.ipynb) | Direct & indirect prompt injection, output handling, PII, excessive agency. The OWASP LLM Top 10 risks, failing live then defended |

### 08 — Operations

| Notebook | What you'll learn |
|---|---|
| [Observability & LLMOps](08-operations/01-observability-and-llmops.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/08-operations/01-observability-and-llmops.ipynb) | Tracing every call, safe prompt logging, cost/latency/error metrics, drift detection, and the observe→eval feedback loop |
| [Reliability & fallbacks](08-operations/02-reliability-and-fallbacks.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/08-operations/02-reliability-and-fallbacks.ipynb) | Retries with backoff, timeouts, fallback models, output validation, circuit breakers, graceful degradation |
| [Experiment tracking & registry](08-operations/03-experiment-tracking-and-registry.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/08-operations/03-experiment-tracking-and-registry.ipynb) | MLflow end to end: log runs/params/metrics from the section-04 eval harness, register and version a model, and promote by stage: the tooling that turns "I ran an eval" into a tracked, reproducible workflow |

### 09 — Serving & inference performance

Where the free Groq API can't run the topic (these frameworks need a GPU),
the notebook teaches it **concept-first** and fences an optional Colab-GPU
appendix, the same pattern as the section-06 LoRA appendix.

| Notebook | What you'll learn |
|---|---|
| [Serving frameworks](09-serving-inference/01-serving-frameworks.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/09-serving-inference/01-serving-frameworks.ipynb) | The serving stack an AI engineer actually picks between (vLLM, TGI, Triton, TensorRT-LLM): what each optimizes, how they map onto the raw API you've been calling, and when to reach for which |
| [Inference performance](09-serving-inference/02-inference-performance.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/09-serving-inference/02-inference-performance.ipynb) | The levers behind throughput and latency: continuous batching, the KV cache, quantization, and the throughput-vs-latency trade, with the napkin math to size a deployment |
| [GPU capacity math](09-serving-inference/03-gpu-capacity-math.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/09-serving-inference/03-gpu-capacity-math.ipynb) | Does a model fit on an H100, H20, H200, or a domestic part, how many tokens/s it produces, and how many cards a load needs: a spec-sheet calculator, then measuring bandwidth and FLOP/s on a real GPU |
| [Monitoring inference](09-serving-inference/04-monitoring-inference.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/09-serving-inference/04-monitoring-inference.ipynb) | Read vLLM's `/metrics` like on-call: percentiles and goodput from histogram buckets, why GPU utilization misleads, diagnosing three incidents, then watching a live server and a prefix-cache regression |

### 10 — ML system design & performance

| Notebook | What you'll learn |
|---|---|
| [Designing an inference service](10-ml-system-design/01-designing-an-inference-service.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/10-ml-system-design/01-designing-an-inference-service.ipynb) | Concept: the ML system design interview, worked end to end: QPS/VRAM/latency/cost estimation, replica scaling, queueing, caching, and the SLA trade-offs, on a realistic LLM-serving prompt |
| [Designing an agent for a business](10-ml-system-design/02-designing-an-agent.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/10-ml-system-design/02-designing-an-agent.ipynb) | Concept: the "design an agent for this company" round, worked end to end: scoping, a version 1 with depth, sorting actions by risk, permissions, rollout, and the follow-ups |

### 11 — Customer craft (the FDE differentiator)

| Notebook | What you'll learn |
|---|---|
| [Scoping & discovery](11-customer-craft/01-scoping-and-discovery.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/11-customer-craft/01-scoping-and-discovery.ipynb) | Turn a vague customer ask into a scoped, evaluable system: discovery questions, a one-page scoping doc, the demo discipline: the customer-scenario interview round most engineers can't evidence |
| [Customer role-plays & stories](11-customer-craft/02-role-plays-and-stories.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/11-customer-craft/02-role-plays-and-stories.ipynb) | Practice with a simulated customer who holds facts back ("20% of the answers are wrong"; a CEO who wants a proposal), then prepare the three customer stories interviewers ask for |

### 12 — Case Studies & Capstone

Where the skills come together into projects. First a **case study** (one
realistic scenario worked end to end, runnable), then the **capstone**: the
deployed repo you build yourself. ([Section overview](12-case-studies-and-capstone/README.md).)

| Notebook | What you'll learn |
|---|---|
| [Case study A — Customer-support assistant](12-case-studies-and-capstone/01-customer-support-assistant.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/01-customer-support-assistant.ipynb) | One scenario scoped → built → served → **debugged in production**: a vague ask becomes a deployed, evaluated RAG+agent assistant, then a live quality regression (a stale index after a corpus migration) that you diagnose and fix. A build-to-debug arc threading sections 02–11 |
| [Case study B — Contract extraction: pipeline vs agent](12-case-studies-and-capstone/02-contract-extraction-pipeline-vs-agent.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/02-contract-extraction-pipeline-vs-agent.ipynb) | The judgment call interviewers love: build the *same* extraction task as both an agent and a pipeline, then prove with accuracy + token cost that the pipeline wins when the steps are known |
| [Case study C — Red-team robustness benchmark](12-case-studies-and-capstone/03-red-team-robustness-benchmark.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/03-red-team-robustness-benchmark.ipynb) | A different *kind* of system, a harness that evaluates a model instead of serving one: an attacker→target→judge (PAIR) loop that measures attack success rate, composing the agent loop, LLM-judge, security, and evals |
| [Case study D — Deepfake detection for EU AI Act Art. 50(4)](12-case-studies-and-capstone/04-deepfake-detection/01-walkthrough.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/04-deepfake-detection/01-walkthrough.ipynb) | Compares three designs for flagging *undisclosed* deepfakes: an off-the-shelf detector (SwinV2 and CLIP trained on recent generators vs the classic 2020 CNNDetection ResNet-50), a VLM end to end, and a hybrid that adds a provenance check, on hand-picked cases and then on any image URL you give it. Shows why "is it AI-generated" and "does it break Art. 50(4)" need different tools. Open question: [why detectors miss AI edits that blend in](12-case-studies-and-capstone/04-deepfake-detection/03-evaluation/blending-control/) |
| [Case study E — A returns agent that moves real money](12-case-studies-and-capstone/05-returns-agent.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/05-returns-agent.ipynb) | An agent that issues refunds, with everything that protects money kept in code: ownership checks, a policy function, retries that can't pay twice, and approvals that pause a run and resume it later. Graded on what changed in the shop, not on what the model said |

**Capstone:** [the brief](12-case-studies-and-capstone/CAPSTONE.md) for the deployed
project that goes on your resume, a real repo with a serving component and an
eval report. Case studies are for learning; the capstone is for hiring.

## Conventions

- **One shared corpus** (ten IETF RFCs, downloaded to `data/`) across the RAG and evals
  sections, so the evals measure the retrieval you built.
- **Self-contained notebooks.** Where a notebook calls a model, the first code cell
  installs what it needs and the second runs
  `from aien import setup; client, MODEL = setup()`. Nothing carries over between notebooks.
- **Exercises at the end.** Do them before moving on.

### Where libraries do appear

No notebook imports LangChain, LlamaIndex, or an agent framework. Some use a library where
the library is the subject, or where writing it yourself would teach something else:

- `sentence-transformers` for the embedding model (03, 04, case study A), and `rank-bm25`
  for keyword search (03)
- MLflow for [experiment tracking](08-operations/03-experiment-tracking-and-registry.ipynb) (08)
- `transformers`, PEFT, and vLLM in the optional GPU appendices (06, 09)
- Pretrained image detectors in [case study D](12-case-studies-and-capstone/04-deepfake-detection/)

## Related reading

- [Plan: Transitioning to FDE / AI Engineer](https://www.calm.rocks/resources/career-development/transition-fde-ai-engineer/?utm_source=github&utm_medium=readme) is the roadmap these notebooks implement
- [Guide: Building a Real LLM Project for Your Resume](https://www.calm.rocks/resources/career-development/real-llm-project/?utm_source=github&utm_medium=readme) sets the capstone's requirements bar
- [Walkthrough: Designing a RAG System](https://www.calm.rocks/resources/prepare-interview/system-design/rag-system-walkthrough/?utm_source=github&utm_medium=readme) covers the systems view of section 03
- [Walkthrough: Designing an AI Agent Orchestration System](https://www.calm.rocks/resources/prepare-interview/system-design/agent-orchestration-walkthrough/?utm_source=github&utm_medium=readme) covers the systems view of section 05
- [Best practices and anti-patterns](docs/best-practices-and-anti-patterns.md) is a review sheet for the whole course

## Contributing

Did a notebook break, or run cleanly? Both are useful to know, because models and
libraries change often. Open an [issue](https://github.com/calmrocks/ai-engineer-notebooks/issues)
or a [discussion](https://github.com/calmrocks/ai-engineer-notebooks/discussions), and read
[CONTRIBUTING.md](CONTRIBUTING.md) before sending a pull request.

## License

[MIT](LICENSE). The case study D datasets have [their own licenses](12-case-studies-and-capstone/04-deepfake-detection/README.md#data-and-licenses).
