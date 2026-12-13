# Security Audit Report — CA2 Portfolio Application

## 1. Static Analysis Triage (Bandit & Semgrep)

| ID | Severity | File:line | What it means | Real? | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| B201 (Bandit) / `python.flask.security.audit.debug-enabled.debug-enabled` (Semgrep) | HIGH / Blocking | `app.py:264` | `debug=True` hardcoded in `app.run()`, exposing the Werkzeug interactive debugger (remote code execution risk if exposed in production) | Yes | Read debug mode from `FLASK_DEBUG` environment variable (default off) |
| B608 (Bandit) | MEDIUM | `db.py:373` | Possible SQL injection flagged due to f-string building `NOT IN ({placeholders})` in `UPDATE projects` | No (justified) | `placeholders` only contains `"?"` characters (`",".join("?" for _ in valid_slugs)`) and all values are safely passed via bound SQL parameters (`[first_slug, portfolio_id, *valid_slugs]`) |
| B101 (Bandit) | LOW | `week07/lab2/test_from_spec.py` & `test_validators.py` (8 occurrences) | `assert` used in test files | No | Standard `pytest` assertions in Week 7 lab files, not production code |

---

## 2. Dependency Audit (`pip-audit`)

*(To be completed in Step 3)*

| Package | Version | CVE / Advisory | Severity | Fixed Version | Action / Compensating Control |
| :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | |

---

## 3. Before / After Summary

*(To be completed in Step 5)*

| Tool | Before | After |
| :--- | :--- | :--- |
| Bandit HIGH | 1 | |
| Bandit MEDIUM | 1 | |
| Semgrep | 1 | |
| pip-audit | | |