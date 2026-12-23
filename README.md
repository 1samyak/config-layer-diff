# Config layer diff

Find out what changed between two JSON configuration documents without printing common secret-bearing values by default. Changes are ordered by path, so reports are easy to compare in code review.

```sh
python config_diff.py example-before.json example-after.json
```

The synthetic change list includes:

- `/auth/apiKey`: changed; both values shown as `[REDACTED]`
- `/feature/enabled`: added, true
- `/port`: changed, 8080 → 8081

Each record includes a JSON Pointer path, change type, and available before/after values. Arrays are compared as complete values. Nested sensitive keys in additions and removals are also masked, not just replacement values.

**This is not a full secret scanner.** It recognizes common key names such as password, API key, token, authorization, cookie and session ID (case/punctuation insensitive); unknown keys and paths can still carry sensitive information. Review the report before sharing it. The source documents are not changed, and no merge or reveal-secrets option is provided.

Requires Python 3.10+, standard library. `python -m unittest -v`. MIT.
