## Background

An agent is, at heart, a loop: hand the context to the model → the model emits a Thought/Action → call a tool → append the Observation to the context, until the model produces a Final Answer. The ReAct paper named the loop; today's coding agents and the DeepSeek Harness are engineering refinements of the same skeleton. This problem (adapted from the "Agent-Native Development" and "DeepSeek Harness" lectures of Nanjing University's Generative Software Engineering course, Fall 2026) asks you to implement the loop's executor (the harness) — driven by a scripted "model output" that probes every constraint of the protocol.

## Task

Read a JSON object from standard input:

```json
{"tools": [{"name": "<tool name>", "outputs": {"<argument string>": "<result string>", ...}}, ...],
 "script": ["<first assistant message>", "<second>", ...],
 "max_steps": <positive integer>}
```

The executor processes each assistant message in `script` in order (message k is step k, counting from 1) by these rules:

1. A message must be **exactly** one of two shapes:
   - `Thought: <any text>\nAction: <tool name>[<argument string>]` (`Thought: ` runs to end of line; after `Action:` comes `tool[argument]` with the brackets paired literally);
   - `Final Answer: <answer text>`.
   Any other shape → print `INVALID at <k>` immediately and stop (k is this message's step number).
2. For an Action: the tool name must be registered in `tools`, otherwise print `ERROR unknown-tool` and stop; look up the **argument string** in `outputs` — on a hit, the next script message must be **byte-for-byte equal** to `Observation: <result>`, otherwise print `INVALID at <k+1>` and stop; on a miss, the next message must be `Observation: ERROR: tool returned nothing`, likewise byte-for-byte.
3. `Final Answer` → print `OK <step count> <answer text>` (the step count is the number of assistant messages processed) and stop.
4. If the script runs out without a Final Answer → print `BUDGET <step count>`. A `max_steps` larger than the script length has no effect on judging (the executor only advances along the script); it carries semantics only.

## Input

The JSON above; at most 20 tools, at most 50 script messages, each at most 4 KB.

## Output

One result line (`OK ...` / `INVALID at ...` / `ERROR unknown-tool` / `BUDGET ...`).

## Examples

Input:

```json
{"tools": [{"name": "search", "outputs": {"南京 天气": "晴，12 度"}}],
 "script": ["Thought: 查天气\nAction: search[南京 天气]", "Observation: 晴，12 度", "Final Answer: 南京今天晴"],
 "max_steps": 8}
```

The executor processes message 1 (an Action), message 2 matches as the Observation, message 3 is the Final Answer. Output:

```text
OK 3 南京今天晴
```

If message 2 were written `Observation: 晴, 12 度` (different comma), the output is `INVALID at 2`.

## Notes

- "Byte-for-byte equality" is the point of the protocol check — spaces, punctuation, and full/half-width forms all count as differences; the harness does no fuzzy matching, just as a real harness must not tolerate off-spec model output;
- The lookup table is a "deterministic simulated tool" — in a real system tools have side effects; the table makes judging reproducible;
- Order of checks: shape first, then registration, then the result lookup, then the following Observation — a wrong order gives different verdicts on different inputs.

## Constraints

- As in the input format; time limit 2000 ms, memory limit 256 MB.
