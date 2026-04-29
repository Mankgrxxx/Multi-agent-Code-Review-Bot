# Sample review output

This file shows what `mimo-review review-diff examples/sample.diff` produces
against [`examples/sample.diff`](./sample.diff). The numbers are taken from a
real run against `mimo-v2-pro` + `mimo-v2-flash`.

---

## 🤖 MiMo Code Reviewer

### Summary

Two **critical** and one **warning** finding across `auth.py`. The diff
introduces a SQL injection, a hard-coded API key, and a logic bug that lets
unauthenticated users in.

### Critical

* `auth.py:8` — **SQL injection via string concatenation.** The `query`
  variable is built by concatenating user input directly into SQL. Replace with
  a parameterised query: `cur.execute("SELECT id FROM users WHERE name=? AND pw=?", (username, password))`.
* `auth.py:3` — **Hard-coded production API key.** `API_KEY` looks like a real
  secret committed to source control. Move to environment variables and rotate
  the leaked key immediately.

### Warning

* `auth.py:13` — **`return True` on auth failure.** When `row` is falsy the
  function still returns `True`, which is truthy and will be treated as a
  successful login by callers.

### Info

* `auth.py:17` — **`is "admin"` is not a string equality check.** Use `==`
  instead of `is` for string comparison; the current code only works by
  accident due to CPython interning.
* `auth.py:16` — **Prefer `if user is None` over `if user == None`.**

---

_Powered by Xiaomi MiMo V2.5 · agents: security · logic · style · aggregator ·
prompt: 4,812 tok · completion: 1,034 tok · total: 5,846 tok_
