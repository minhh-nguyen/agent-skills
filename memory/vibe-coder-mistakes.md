# Vibe Coder Mistakes

Append-only log of **the builder's own mistakes**, written by `[role: code.build]`. Read it at the
start of every task so the same mistake is not repeated.

This file lives only in the knowledge-base repository and is reached as
`~/.agents/AGENTS.md` from any project.

## Entry format

```markdown
## <language> / <title stating the lesson>

- **Mistake:** what was done wrong, in one sentence.
- **Correct:** what to do instead.
- **Caught by:** user | build | test | linter.
```

Rules:

- No date. The heading carries only the language and the title.
- Append only; never rewrite or delete an earlier entry, except when merging duplicates (last rule).
- One mistake per entry. Do not bundle unrelated errors.
- At around 30 entries, merge entries that teach the same rule:
  keep one concise canonical entry, combine only duplicate/repeated lessons, and preserve the
  distinct language when relevant. Do not merge unrelated mistakes.

## Log
