# Debug lab: solutions

Spoilers. Try the [lab](README.md) first. The fixed code is in [solution/agent.py](solution/agent.py).

| # | Cause | Fix |
|---|---|---|
| 1 | `as_completed` returns results in the order they **finish**, and `zip` pairs them with calls in the order they were **asked**. A slow lookup shifts every ID | `asyncio.gather`, which keeps the order |
| 2 | Two orders both read "1 left" before either writes "0". Every `await` in between is a chance for the other to run | Put the read and the write under one lock |
| 3 | The order was created but the response was lost, so the retry created another | Send the same idempotency key on every attempt. The tool call's ID works: same call, same order |
| 4 | Everything except `tool_calls` counts as finished, including `length`, which means the answer was cut off | Give `length` its own status |
| 5 | `history=[]` in the signature is created once and shared by every call that doesn't pass its own | Default to `None` and create the list inside |
| 6 | Cutting to the last 5 messages can keep a tool result and drop the call that asked for it. The API rejects that | Move the cut back until it no longer starts on a tool result |

Bugs 1, 2 and 3 only show up with bad timing. That's why they reach production, and why
the tests force the timing instead of hoping for it.

## Follow-ups to expect

- **"Does your lock work with two servers?"** No. It lives in one process, and here it even belongs to one `Tools` object, so two customers' chats don't share it. In production the database does this in one step: `UPDATE stock SET count = count - 1 WHERE sku = ? AND count > 0`, then check that a row changed.
- **"Is the tool call's ID a good key?"** For retries inside one run, yes. If the customer sends the message again, or you restart the run, the model makes a new ID. Then you need a key built from the request itself.
- **"What if creating the order fails for good?"** The stock was already reduced, so you now have one item nobody can buy. Either put it back, or reserve it with an expiry. This code doesn't handle it; saying so unprompted is a good sign.
- **"What if one tool raises an exception?"** `gather` passes it on and the whole run fails. Catch it per tool and return it to the model as an error, as in [05/03](../03-guardrails-and-budgets.ipynb).
- **"How would you have caught these earlier?"** A test that slows one call down, a test that loses a response, and an alert on orders per tool call.

## Part 2

Check the budget after the model answers and before its tools run. Checking at the top of
the loop is the usual first try, and it lets one more action through after the money is gone.
