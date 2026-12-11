## Background

The context window of a large language model is a scarce resource: the system prompt must stay, recent messages matter most, and when the budget runs out something must go. Every agent framework's "context manager" answers the same question: under a fixed budget, which messages do we keep? This problem (adapted from the "Prompts and Context Engineering" lecture of Nanjing University's Generative Software Engineering course, Fall 2026) has you implement one precise trimming policy.

## Task

Read a JSON object from standard input:

```json
{"system": <integer tokens>, "budget": <integer B>, "messages": [{"id": <positive integer>, "tokens": <non-negative integer>}, ...]}
```

Decide which messages to keep (messages are in array order; ids are strictly increasing) by these rules:

1. `system` is always kept and counts toward the budget;
2. Walk **from the last message backwards**: if the running total plus this message's tokens is ≤ B, keep it and add; if it exceeds the budget, **skip this message** (do not keep it) and continue with the previous one;
3. Continue until the first message.

Output a JSON object: `{"kept": [kept ids in ascending order], "total": <final total tokens including system>}`, compact (`json.dumps(..., separators=(",", ":"))`, with a trailing newline).

## Input

The JSON above; at most 1000 messages, total tokens ≤ 10^7.

## Output

One line of compact JSON.

## Examples

Input:

```json
{"system": 100, "budget": 300, "messages": [{"id": 1, "tokens": 80}, {"id": 2, "tokens": 150}, {"id": 3, "tokens": 40}, {"id": 4, "tokens": 60}]}
```

Walking backwards: id 4 (60, total 160) → id 3 (40, total 200) → id 2 (150, total 350 > 300, skip) → id 1 (80, total 280 ≤ 300, keep). Output:

```text
{"kept":[1,3,4],"total":280}
```

## Notes

- "Skip an oversized message and keep looking earlier for ones that fit" is the defining detail of this problem — not "stop as soon as one does not fit";
- A message whose own tokens exceed B (system alone would not fit) is necessarily skipped; emit ids with sorted;
- Real systems use varied strategies — dropping whole turns, summarizing older messages — this problem fixes one policy for deterministic judging; the forum is a good place to debate your favorite strategy.

## Constraints

- At most 1000 messages; time limit 2000 ms, memory limit 256 MB.
