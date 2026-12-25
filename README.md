# AI Engineer Notebooks

**English** | [简体中文](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb)
[![GitHub stars](https://img.shields.io/github/stars/calmrocks/ai-engineer-notebooks?style=social)](https://github.com/calmrocks/ai-engineer-notebooks/stargazers)

**Learn the applied-LLM stack the way you'll actually be interviewed on it:
framework-free, on a free API, from prompting all the way to serving, fine-tuning,
and a red-team benchmark.**

Runnable Colab notebooks for the **AI Engineer / Forward Deployed Engineer (FDE)**
skill set. You build working systems on top of foundation models (model APIs, RAG,
evals, agents, adaptation, serving) using raw APIs, not frameworks.

**Featured in** KDnuggets, [5 Free Courses to Learn AI Engineering](https://www.kdnuggets.com/5-free-courses-to-learn-ai-engineering),
and [AlphaSignal](https://alphasignal.ai/news/free-open-source-curriculum-teaches-engineers-to-ship-real-ai-agent-systems).

**Start here:** [pick a path by goal](#pick-a-path) · [full learning order](#learning-order) · [setup](#setup)

### What makes this different

- **Framework-free, on purpose.** You write the agent loop, RAG, and evals from
  raw API calls first, so you understand what LangChain/LlamaIndex actually do
  before you reach for them (and can judge when *not* to). Patterns are durable;
  wrappers churn.
- **Evals are the spine.** "Measure before you tune" is installed early and
  returns in every section. It's the habit that separates an engineer who shipped
  a system from one who built a demo.
- **Free to run, end to end.** Everything runs on the **free
  [Groq](https://console.groq.com/) API** (no credit card). The two topics Groq
  can't host, LoRA fine-tuning (06) and self-hosted serving (09), are
  concept-first with optional, fenced Colab-GPU appendices that were **verified on
  a real Colab T4**.
- **Real case studies, not toy demos.** Five end-to-end
  [case studies](12-case-studies-and-capstone/) show the skills combined under
  real constraints: a support assistant *debugged in production*, a
  pipeline-vs-agent cost showdown, a red-team robustness benchmark, a
  deepfake-compliance test system comparing a detector, a VLM, and a hybrid, and
  a returns agent that issues refunds under a policy, with human approval.
- **OpenAI-compatible throughout**, so every pattern transfers directly to OpenAI
  and (with small changes) Anthropic. Swap the base URL and the skills carry over.

Built as the hands-on companion to
[Plan: Transitioning to Forward Deployed Engineer / AI Engineer](https://www.calm.rocks/resources/career-development/transition-fde-ai-engineer/).
The plan explains what to learn and why; these notebooks are where you run it.

## Who this is for

Backend or full-stack engineers moving into AI Engineer, FDE, Applied AI,
or Solutions Engineer (AI) roles. Different titles, largely the same job.
You can ship production code; you want the applied-model layer on top.

## Pick a path

Short on time? Start from your goal. New to LLM APIs? Take the full
[learning order](#learning-order) instead. Do the [setup](#setup) first: most
notebooks need the free API key.

| Your goal | Path |
|---|---|
| **Understand agents** | [Tool calling](01-model-apis/02-tool-calling.ipynb) → [Agent loop from scratch](05-agents/01-agent-loop-from-scratch.ipynb) → [Tool design](05-agents/02-tool-design.ipynb) → [Guardrails & budgets](05-agents/03-guardrails-and-budgets.ipynb) → [Case study E: returns agent](12-case-studies-and-capstone/05-returns-agent.ipynb) |
| **Build RAG that works** | [What is RAG?](03-rag/00-what-is-rag.ipynb) → [Embeddings & retrieval](03-rag/01-embeddings-retrieval.ipynb) → [Hybrid & reranking](03-rag/02-hybrid-and-reranking.ipynb) → [Chunking](03-rag/03-chunking.ipynb) → [Why RAG fails](03-rag/04-why-rag-fails.ipynb) → [Golden sets](04-evals/01-golden-sets.ipynb) |
| **Learn evals** | [Measuring outputs](02-evals-basics/01-measuring-outputs.ipynb) → [Golden sets](04-evals/01-golden-sets.ipynb) → [LLM as judge](04-evals/02-llm-as-judge.ipynb) → [Regression evals](04-evals/03-regression-evals.ipynb) → [Can you trust the number?](04-evals/04-can-you-trust-the-number.ipynb) |
| **Prepare for interviews** | [Debug lab](05-agents/07-debug-lab/) → [Designing an agent for a business](10-ml-system-design/02-designing-an-agent.ipynb) → [Designing an inference service](10-ml-system-design/01-designing-an-inference-service.ipynb) → [Scoping & discovery](11-customer-craft/01-scoping-and-discovery.ipynb) → [Customer role-plays & stories](11-customer-craft/02-role-plays-and-stories.ipynb) |
| **Serve models on GPUs** | [Serving frameworks](09-serving-inference/01-serving-frameworks.ipynb) → [Inference performance](09-serving-inference/02-inference-performance.ipynb) → [GPU capacity math](09-serving-inference/03-gpu-capacity-math.ipynb) → [Monitoring inference](09-serving-inference/04-monitoring-inference.ipynb) |

## Learning order

For the full track, work top to bottom. Each notebook is self-contained (installs its own
dependencies, reads API keys from Colab secrets) and ends with exercises.

### 00 — Setup

| Notebook | What you'll learn |
|---|---|
| [Environment & cost hygiene](00-setup/00-environment.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb) | API keys via Colab secrets, spend guards, model picking |

### 01 — Model APIs

| Notebook | What you'll learn |
|---|---|
| [Prompting fundamentals](01-model-apis/00-prompting-basics.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/00-prompting-basics.ipynb) | Clear instructions, few-shot, output-format specs, step-by-step reasoning: the cheapest lever, each shown moving a number |
| [Structured output](01-model-apis/01-structured-output.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/01-structured-output.ipynb) | Getting reliable JSON out of a model, and where it breaks |
| [Tool calling](01-model-apis/02-tool-calling.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/02-tool-calling.ipynb) | Function/tool calling end to end, error paths included |
| [Streaming](01-model-apis/03-streaming.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/03-streaming.ipynb) | Streaming responses and what UIs need from them |
| [Context & caching](01-model-apis/04-context-and-caching.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/01-model-apis/04-context-and-caching.ipynb) | Context-window budgeting, prompt caching, batch vs real-time pricing |

### 02 — Evals I: measuring outputs

| Notebook | What you'll learn |
|---|---|
| [Measuring outputs](02-evals-basics/01-measuring-outputs.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/02-evals-basics/01-measuring-outputs.ipynb) | Golden sets and metrics on the section-01 task; install the "measure before you tune" habit *before* building anything you'd need to tune. Evals is the spine; it returns in every section after this |

### 03 — RAG

| Notebook | What you'll learn |
|---|---|
| [What is RAG?](03-rag/00-what-is-rag.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/00-what-is-rag.ipynb) | The retrieve → augment → generate loop, why RAG beats a plain LLM, and why RAG isn't the same as embeddings, with a 15-line working demo |
| [Embeddings & retrieval](03-rag/01-embeddings-retrieval.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/01-embeddings-retrieval.ipynb) | Embedding choice, vector search, similarity pitfalls. Get retrieval working first |
| [Hybrid & reranking](03-rag/02-hybrid-and-reranking.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/02-hybrid-and-reranking.ipynb) | Keyword + vector hybrid retrieval, rerankers, when each earns its cost |
| [Chunking](03-rag/03-chunking.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/03-chunking.ipynb) | Chunking strategies on a real messy corpus, revisited last once you can judge them against retrieval |
| [Why RAG fails](03-rag/04-why-rag-fails.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/04-why-rag-fails.ipynb) | Diagnosing bad answers: retrieval quality, not generation, is usually the bottleneck |

### 04 — Evals II: the differentiator

| Notebook | What you'll learn |
|---|---|
| [Golden sets](04-evals/01-golden-sets.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/01-golden-sets.ipynb) | Building a golden set for the RAG system from section 03 |
| [LLM as judge](04-evals/02-llm-as-judge.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/02-llm-as-judge.ipynb) | Judge prompts, agreement with humans, and the judge's own failure modes |
| [Regression evals](04-evals/03-regression-evals.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/03-regression-evals.ipynb) | Evals as CI: catching quality regressions when you change a prompt or model |
| [Can you trust the number?](04-evals/04-can-you-trust-the-number.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/04-can-you-trust-the-number.ipynb) | How much an eval score can tell you: ranges for small sets, comparing two versions by their flips, checking whether "confidence: 0.9" means anything, and spotting a stale test set. No API key needed |

### 05 — Agents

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
| [Case study D — Deepfake detection for EU AI Act Art. 50(4)](12-case-studies-and-capstone/04-deepfake-detection/01-walkthrough.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/04-deepfake-detection/01-walkthrough.ipynb) | Compares three designs for flagging *undisclosed* deepfakes: an off-the-shelf detector (SwinV2 and CLIP trained on recent generators vs the classic 2020 CNNDetection ResNet-50), a VLM end to end, and a hybrid that adds a provenance check, on hand-picked cases and then on any image URL you give it. Shows why "is it AI-generated" and "does it break Art. 50(4)" need different tools |
| [Case study E — A returns agent that moves real money](12-case-studies-and-capstone/05-returns-agent.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/05-returns-agent.ipynb) | An agent that issues refunds, with everything that protects money kept in code: ownership checks, a policy function, retries that can't pay twice, and approvals that pause a run and resume it later. Graded on what changed in the shop, not on what the model said |

**Capstone:** [the brief](12-case-studies-and-capstone/CAPSTONE.md) for the deployed
project that goes on your resume, a real repo with a serving component and an
eval report. Case studies are for learning; the capstone is for hiring.

## Conventions

- **Raw model APIs, no frameworks.** Patterns are durable; wrappers churn.
- **One shared corpus** (`data/`) across RAG and eval sections, so evals
  measure the retrieval you actually built.
- **Self-contained notebooks.** First cell installs, second cell calls
  `from aien import setup; client, MODEL = setup()` to load your key from
  Colab secrets (or a local env var). No hidden state between notebooks.
  `aien` is the tiny shared-setup package in this repo (one place to change
  credential loading), installed automatically by the first cell.
- **Every notebook ends with exercises.** Do them before moving on.

## Setup

1. Get a free API key at [console.groq.com](https://console.groq.com/), no
   credit card required.
2. In Colab: the key icon in the left sidebar → add `GROQ_API_KEY` as a secret,
   and toggle notebook access on.
3. Open any notebook via its badge and run top to bottom.

Running locally instead: `pip install -r requirements.txt && pip install -e .`
(the second installs the `aien` setup helper), `export GROQ_API_KEY=...`,
open with Jupyter.

## Related reading

- [Plan: Transitioning to FDE / AI Engineer](https://www.calm.rocks/resources/career-development/transition-fde-ai-engineer/) is the roadmap these notebooks implement
- [Guide: Building a Real LLM Project for Your Resume](https://www.calm.rocks/resources/career-development/real-llm-project/) sets the capstone's requirements bar
- [Walkthrough: Designing a RAG System](https://www.calm.rocks/resources/prepare-interview/system-design/rag-system-walkthrough/) covers the systems view of section 03
- [Walkthrough: Designing an AI Agent Orchestration System](https://www.calm.rocks/resources/prepare-interview/system-design/agent-orchestration-walkthrough/) covers the systems view of section 05
