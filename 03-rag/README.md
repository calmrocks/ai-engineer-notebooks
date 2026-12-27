# RAG from scratch in Python

In these five notebooks you build a retrieval-augmented generation (RAG) system that answers
questions about ten internet standards (IETF RFCs) and cites its sources. You write the
chunking, vector search, hybrid search, and reranking steps yourself, then learn to find out
why an answer is wrong. It's a free tutorial for developers who know Python and want to
understand what a RAG framework does before choosing one.

## What it uses

- Python and raw API calls to a language model, without LangChain or LlamaIndex.
- A free [Groq](https://console.groq.com/) API key, with no credit card.
- NumPy for vector search. Two small libraries do the parts you don't write:
  `sentence-transformers` runs the embedding model on the notebook's own machine, and
  `rank-bm25` does the keyword scoring. You don't need a GPU or a vector database.

All five notebooks load the key in their setup cell. The chunking notebook makes no model
calls after that. The hybrid and reranking notebook makes the most, about 40, so expect it to
pause on Groq's free plan.

To start, get a free key at [console.groq.com](https://console.groq.com/), then open a
notebook in Colab and add the key as a secret named `GROQ_API_KEY`. The
[setup notebook](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/00-setup/00-environment.ipynb)
walks through it, and the [main README](../README.md#quick-start) covers running locally and
the free plan's limits.

## Notebooks

Work through them in order. Each one runs on its own, so you can also open just the one you need.

| Notebook | What you do |
|---|---|
| [What is RAG?](00-what-is-rag.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/00-what-is-rag.ipynb) | Build a complete RAG loop in about 15 lines, using word overlap instead of embeddings, and see where it misses |
| [Embeddings & retrieval](01-embeddings-retrieval.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/01-embeddings-retrieval.ipynb) | Embed the RFCs, search them with cosine similarity in NumPy, and answer with citations. Then look at three ways vector search goes wrong |
| [Hybrid & reranking](02-hybrid-and-reranking.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/02-hybrid-and-reranking.ipynb) | Add BM25 keyword search, merge the two rankings with reciprocal rank fusion, rerank with the model, and time each stage |
| [Chunking](03-chunking.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/03-chunking.ipynb) | Clean the documents, write three chunkers (fixed-size, paragraph, section-aware), and compare where each one cuts the same answer |
| [Why RAG fails](04-why-rag-fails.ipynb)<br>[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/03-rag/04-why-rag-fails.ipynb) | Measure hit rate on ten labeled questions, then diagnose four kinds of failure and try fixes. Ends with what LangChain and LlamaIndex add |

Chunking comes fourth even though it runs first in the pipeline, because it's easier to judge
once you've seen retrieval work and fail.

## Before and after

**Know first:** Python, and how to call a language model from code. If that second part is
new, start with [Prompting fundamentals](../01-model-apis/00-prompting-basics.ipynb). You
don't need a machine learning background.

**Do next:** [LLM evaluation from scratch](../04-evals/README.md) tests this same RAG system
with a golden set, an LLM judge, and regression checks. To decide between RAG, prompting, and
fine-tuning, see [Fine-tune vs RAG vs prompt](../06-adaptation/01-fine-tune-vs-rag-vs-prompt.ipynb).

For the written guide to this topic, read
[Build RAG from Scratch in Python](https://www.calm.rocks/resources/rag-from-scratch/?utm_source=github&utm_medium=readme).
