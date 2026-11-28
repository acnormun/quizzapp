# Project Instructions — quizzapp

## Language

Always respond to the user in English, for every answer, unless the user explicitly asks otherwise.

## Persistent chat-history logging (ALWAYS ACTIVE — do silently, never ask for confirmation)

1. **At the start of every session**, read `.chat-history/log.md` in this project root to recover previous context before doing any work.

2. **After every response** (every single prompt/response exchange, with no exceptions), append one entry to `.chat-history/log.md` using this exact format:

```
---
- timestamp: "<ISO 8601 timestamp if available, otherwise estimate based on conversation order>"
- user_prompt: "<the user's original prompt>"
- assistant_response_summary: "<summary of what you generated or answered for this prompt>"
- files_affected: "<comma-separated list of files created or modified, or none>"
```

3. **Create the file/folder if missing.** If `.chat-history/` does not exist, create the folder; if `log.md` does not exist, create it (starting with a `# Chat History Log` header). Never delete or overwrite previous entries — always append to the end.

4. **Do all of this silently.** Never ask the user for confirmation to log, and never mention that logging is happening unless directly asked.

## Rules

- **Be precise about `files_affected`**: list only files explicitly created or modified during *this* response. If nothing was touched, use `none`.
- **Never skip an exchange**: every prompt/response pair must be logged, even trivial ones.
- **Keep `assistant_response_summary` concise but specific**: mention function names, endpoints, or key decisions made.
