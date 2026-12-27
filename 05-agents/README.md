# AI agents from scratch in Python

In this section you build an AI agent as a plain Python loop: the model asks for a tool, your
code runs it, and the result goes back until the task is done. You then improve its tools,
limit what it can spend and do, and check its work in code. It's a free tutorial for
developers who know Python and want to understand agents without starting from a framework.

## What it uses

- Python and raw API calls to a language model, without LangChain, LangGraph, or any other
  agent framework.
- A free [Groq](https://console.groq.com/) API key, with no credit card, for notebooks 01,
  02, 03, and 06.
- Fake files and orders held in memory, so the agent can't change anything real.

Notebooks 04 and 05 are concept-only: there's no code to run and no key needed. The debug lab
is plain Python with a scripted model, so it needs no key either.

To start, get a free key at [console.groq.com](https://console.groq.com/), then open a
notebook in Colab and add the key as a secret named `GROQ_API_KEY`. The
[setup notebook](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb)
walks through it, and the [main README](../README.md#quick-start) covers running locally and
the free plan's limits.

## Notebooks

| Notebook | What you do |
|---|---|
| [Agent loop from scratch](01-agent-loop-from-scratch.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/01-agent-loop-from-scratch.ipynb) | Write the loop, give it file and calculator tools, and read the trace as it adds up expenses and writes a summary file |
| [Tool design](02-tool-design.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/02-tool-design.ipynb) | Run the same tasks with a bad and a good version of a tool, comparing descriptions, scope, output size, and error messages |
| [Guardrails & budgets](03-guardrails-and-budgets.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/03-guardrails-and-budgets.ipynb) | Add limits on turns, cost, and time, a confirmation step for destructive tools, and loop detection. Test which tools the agent chose, and learn when a fixed pipeline is the better choice |
| [MCP & the tool ecosystem](04-mcp-and-the-tool-ecosystem.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/04-mcp-and-the-tool-ecosystem.ipynb) | Concept only: what the Model Context Protocol standardizes, how it maps to the loop you wrote, and when to use it |
| [Skills & progressive disclosure](05-skills-and-progressive-disclosure.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/05-skills-and-progressive-disclosure.ipynb) | Concept only: how a `SKILL.md` file gives an agent instructions it loads when needed, and how skills differ from tools and MCP |
| [Harness engineering](06-harness-engineering.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/05-agents/06-harness-engineering.ipynb) | Shorten a long history, trim large tool results, and add a check that sends wrong work back to the model. Ends with what LangChain and LangGraph add |
| [Debug lab](07-debug-lab/README.md)<br>(plain Python, runs on your machine) | Fix an ordering agent you didn't write: six bug reports, each with a failing test, then a token limit to add |

## Before and after

**Know first:** Python, and tool calling (also called function calling), which the agent loop
repeats. [Tool calling](../01-model-apis/02-tool-calling.ipynb) covers it. The debug lab also
uses `asyncio`.

**Do next:** [Prompt injection & the trust boundary](../07-security/01-prompt-injection-and-trust.ipynb)
covers what can go wrong when an agent reads text you don't control. Then
[the returns agent case study](../12-case-studies-and-capstone/05-returns-agent.ipynb) builds
an agent that issues refunds under a policy, with human approval.

For the written guide to this topic, read
[Build AI Agents from Scratch in Python](https://www.calm.rocks/resources/ai-agents-from-scratch/?utm_source=github&utm_medium=readme).
