## Background

Prompt engineering centers on "template + context": fill variables into a fixed skeleton, include fragments conditionally, expand lists item by item. Mainstream template engines (Jinja, Mustache, the system-prompt renderers of agent frameworks) differ in syntax but share the abstraction. This problem (adapted from the "Prompts and Context Engineering" lecture of Nanjing University's Generative Software Engineering course, Fall 2026) asks you to implement a miniature template engine — the core component that renders prompts in Lab 1's "personal digital assistant".

## Task

Read a JSON object from standard input: `{"template": <string>, "context": <object>}`. Render the template and print the result. Syntax (tags hug the keyword, no inner spaces):

- `{{name}}`: take `context[name]` and stringify it — strings as-is; numbers in decimal (`str()`); `true` → `true`, `false` → `false`, `null` → empty string; lists/objects render as compact JSON (`json.dumps(..., separators=(",", ":"))`); a missing key renders as an empty string.
- `{{#if name}}fragment{{/if}}`: keep the fragment when `context[name]` is truthy (non-empty string, non-zero number, `true`, non-empty list; `null`/absent/empty string/zero are falsy), otherwise delete it. `{{#if}}` may nest another `{{#if}}` inside, but not `{{#each}}`.
- `{{#each list}}fragment{{/each}}`: when `context[list]` is a list, render the fragment once per element, concatenated in order; inside the fragment, `{{this}}` renders the current element itself (stringified by the rules above); other variables resolve through a scope stack — if the current element is an object holding the key, the element's value wins, otherwise lookup falls back to the outer context (Mustache's rule). An empty list renders empty. `{{#each}}` does not nest.
- All other characters pass through. Templates are guaranteed well-formed (tags paired, none unclosed).

## Input

A (possibly multi-line) JSON object with the keys `template` and `context`.

## Output

The rendered text followed by one trailing newline (a plain `print` of the result).

## Examples

Input:

```json
{"template": "你好，{{user}}！任务：{{#if urgent}}立即处理{{/if}}{{#each items}}- {{this}}；{{/each}}", "context": {"user": "小明", "urgent": true, "items": ["写代码", "写测试"]}}
```

Output:

```text
你好，小明！任务：立即处理- 写代码；- 写测试；
```

## Notes

- Start with a scanner that finds the next `{{` and extracts the tag name; the `#`/`/` prefixes distinguish block types — recursive descent handles nested ifs most comfortably;
- `{{this}}` is meaningful only inside an each block; ordinary variables inside the block consult the current element first (when it is an object), then the outer context;
- Locating tag boundaries with a regex and then pairing opens/closes by hand is more reliable than trying to do everything with one regex.

## Constraints

- Template ≤ 8 KB; context ≤ 100 keys, lists ≤ 100 items, strings ≤ 4 KB.
- Time limit 2000 ms, memory limit 256 MB.
