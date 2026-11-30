## 19.4 Frontend checklist

Record Result as Pass / Fail / N-A (N-A needs justification) and cite
evidence per `checklists/README.md`.

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | The framework auto-escaping is used. No unsanitized raw HTML. | | |
| 2 | The CSP is enforced (no `unsafe-inline` or `unsafe-eval`) | | |
| 3 | The CSRF protection and the `SameSite` cookies | | |
| 4 | No tokens in `localStorage` (or an ADR-justified exception) | | |
| 5 | No secrets in the bundle or in the source maps in production | | |
| 6 | The security headers are set | | |
| 7 | SRI for the third-party assets | | |
| 8 | WCAG 2.2 AA (automated and manual) | | |
| 9 | The error, the loading, and the empty states | | |
| 10 | The performance budgets | | |
| 11 | The browser matrix tested | | |
| 12 | The server re-validates all the inputs | | |
