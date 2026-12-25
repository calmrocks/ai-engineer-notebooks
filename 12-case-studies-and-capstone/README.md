# Case Studies & Capstone

The teaching notebooks (00–11) each cover one skill. This final section is where
they come together into **projects**: first by watching a worked one, then by
building your own.

## Case studies: see it done, end to end

A **case study** takes one realistic scenario all the way through: a vague
customer ask, scoped, measured, built, served, and then **debugged in
production**. They're runnable where that teaches something a description can't,
so you can watch a quality score drop when an index goes stale, and recover when
you re-index.

| Case | Use case | Application type | The angle it teaches |
|---|---|---|---|
| [01 — Customer-support assistant](01-customer-support-assistant.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/01-customer-support-assistant.ipynb) | Customer support | RAG + agent, **build → debug** | Scoping a fuzzy ask into a deployed, evaluated system, then diagnosing it when quality collapses after launch |
| [02 — Contract extraction: pipeline vs agent](02-contract-extraction-pipeline-vs-agent.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/02-contract-extraction-pipeline-vs-agent.ipynb) | Document processing | **Pipeline vs agent** | The judgment call: build both on one task, prove with eval + token cost that a pipeline wins when the steps are known |
| [03 — Red-team robustness benchmark](03-red-team-robustness-benchmark.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/03-red-team-robustness-benchmark.ipynb) | Security / evaluation | **Adversarial harness** | A different *kind* of system: attacker→target→judge PAIR loop that measures a model's robustness (ASR), not a service you serve |
| [04 — Deepfake detection for EU AI Act Art. 50(4)](04-deepfake-detection/) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/04-deepfake-detection/01-walkthrough.ipynb) | Trust & safety / compliance | **Classifier + VLM + provenance, compared** | Detection isn't compliance: off-the-shelf detectors, a VLM, a provenance check and a hybrid, walked through hand-picked OpenFake cases (deepfakes of a celebrity, an athlete, a club and a protest; an anonymous fake, satire, anime, real photos), then pointed at any image URL you give it |
| [05 — A returns agent that moves real money](05-returns-agent.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/calmrocks/ai-engineer-notebooks/blob/main/12-case-studies-and-capstone/05-returns-agent.ipynb) | E-commerce returns | **Agent that takes actions** | Rules in code, not in the prompt: ownership, refund policy, idempotent payments, approval that pauses and resumes a run, and an eval on the final state |

> **⭐ Key takeaway —** interviews and real work never hand you "implement a RAG
> pipeline." They hand you "our support team is drowning, help." The gap between
> those two sentences is the job. Case studies live in that gap.

## Capstone: now build your own

The case studies show *a* project. The **[capstone](CAPSTONE.md)** is *yours*,
the deployed repo that goes on your resume. It is deliberately **not** a
notebook: a notebook project signals "weekend hacker" in a loop that screens for
production judgment. A case study can be a notebook because it's a worked
example; your capstone must be a real, deployed repo.

**→ [Read the capstone brief](CAPSTONE.md)** for the non-negotiables, the modern
stack to reach for, the systems-thinking numbers to show, the Agile/Scrum role
story, and the interview-readiness checklist.
