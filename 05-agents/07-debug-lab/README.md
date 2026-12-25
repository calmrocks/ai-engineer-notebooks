# Debug lab: fix an agent you didn't write

**Goal:** practice the interview round where you get someone else's code, a list of
complaints, and an hour. It's one of the most common FDE rounds, and reading more
notebooks doesn't train it.

The project is a small async agent that takes orders for a shop. The code runs and looks
reasonable. Customers disagree. No API key and nothing to install: the model is scripted,
so every run gives the same result. You need Python 3.9 or newer.

```bash
git clone https://github.com/calmrocks/ai-engineer-notebooks.git
cd ai-engineer-notebooks/05-agents/07-debug-lab
python -m unittest test_agent -v
```

Six tests fail. Each is a bug report:

| Test | What the customer says |
|---|---|
| 1 | "It told me the mug costs what the lamp costs." It only happens sometimes. |
| 2 | "You had one rug left and sold it to me twice." |
| 3 | "I ordered one lamp and got two." The logs show a timeout that day. |
| 4 | "The answer stopped mid-sentence, and the dashboard says the chat went fine." |
| 5 | "I'm Ben. Why does it think I'm Ana?" |
| 6 | "Long chats end in an error." The API returns a 400. |

## Part 1: fix the bugs (40 minutes)

Work in `agent.py`. Leave `shop.py` and the tests alone: the shop is another team's
service, and you can only call it. The two `StillWorks` tests must keep passing.

For each bug, before you touch the code, **say the cause in one sentence out loud**. If you
can't, you're guessing. Interviewers listen for this more than for the fix.

## Part 2: extend it (20 minutes)

Finance wants a limit on tokens per run. Add `max_tokens_total` to `run_agent`. Each model
answer carries its usage in `answer["tokens"]`.

- Once the total reaches the limit, stop **before** running any more tools, and return
  the status `"budget"` with the history so far.
- If the model has already given its final answer, return it. It's paid for.
- No limit given means no limit.

```bash
python -m unittest test_extension -v
```

## If the round lets you use an AI assistant

Then how you use it is what's being graded. Pasting the whole repo and accepting the
result looks like not understanding it; refusing to use it at all has also failed people.

1. **Read first.** Trace one request through `run_agent` yourself and say what each part does.
2. **Plan.** Say which bug you're taking and what you think causes it.
3. **Ask for one thing at a time.** "Here's `run_tools`. Results come back under the wrong ID when one lookup is slow. Why?"
4. **Review the change like a colleague's.** What else does it touch? Would it hold with two servers?
5. **Check it yourself.** Run the tests, then name one case they don't cover.

## When you're done

Compare with [SOLUTIONS.md](SOLUTIONS.md), which also has the follow-up questions. To run
the tests against the reference code:

```bash
LAB=solution python -m unittest test_agent test_extension
```
