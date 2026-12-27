# LLM evaluation from scratch in Python

In these four notebooks you build an evaluation (eval) suite for an application that uses a
language model: a set of test questions, a model that grades the answers, and a check that
blocks a change when quality drops. The system being tested answers questions from documents
(RAG). It's a free tutorial for developers who know Python and need a better answer than "it
looked right when I tried it".

## What it uses

- Python and raw API calls to a language model, without an eval framework.
- A free [Groq](https://console.groq.com/) API key, with no credit card, for notebooks 01 to 03.
- NumPy, and `sentence-transformers` to run the embedding model for the RAG system being
  tested. You don't need a GPU.

Notebook 04 needs no key and makes no model calls: it's arithmetic and simulations in NumPy.
Notebook 03 is the heaviest, with at least 64 model calls split between two models, so expect
it to pause on Groq's free plan.

To start, get a free key at [console.groq.com](https://console.groq.com/), then open a
notebook in Colab and add the key as a secret named `GROQ_API_KEY`. The
[setup notebook](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb)
walks through it, and the [main README](../README.md#quick-start) covers running locally and
the free plan's limits.

## Notebooks

| Notebook | What you do |
|---|---|
| [Golden sets](01-golden-sets.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/01-golden-sets.ipynb) | Write 16 test cases, including three the system should decline to answer, and score them with simple checks in code: retrieval hit rate, keyword coverage, and whether it declined |
| [LLM as judge](02-llm-as-judge.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/02-llm-as-judge.ipynb) | Write a judge prompt with a scoring rubric, test it for bias toward long answers and for bunched-up scores, and compare its grades with your own |
| [Regression evals](03-regression-evals.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/03-regression-evals.ipynb) | Save a baseline run, make a change that looks harmless, compare the two case by case, and set thresholds that decide whether it can ship. Includes an example GitHub Actions step |
| [Can you trust the number?](04-can-you-trust-the-number.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/04-evals/04-can-you-trust-the-number.ipynb) | Put a range on a score from a small test set, compare two versions fairly, check whether a stated confidence means anything, and spot an outdated test set |

## Before and after

**Know first:** Python, and the short first pass in
[Measuring outputs](../02-evals-basics/01-measuring-outputs.ipynb), which introduces test
cases and metrics on a small extraction task. Notebooks 01 to 03 include a compact copy of
the RAG system they test. To see how it was built, work through
[RAG from scratch](../03-rag/README.md) first.

**Do next:** [AI agents from scratch](../05-agents/README.md) applies the same idea to the
steps an agent takes. [Observability & LLMOps](../08-operations/01-observability-and-llmops.ipynb)
covers tracing and measuring a system in production.

For the written guide to this topic, read
[Measure Before You Tune](https://www.calm.rocks/resources/prepare-interview/ai-engineering/evals-framework/?utm_source=github&utm_medium=readme).
