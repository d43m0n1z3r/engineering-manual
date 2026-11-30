# Supply Chain and CI Security Checklist

Use for dependencies, build pipelines, artifacts, SBOM/provenance, and agent
tooling supply chain. Used by `em-supply-chain`. Record Result as Pass /
Fail / N-A (N-A needs justification) and cite evidence per
`checklists/README.md`.

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Dependencies pinned; lockfiles used; no floating `latest`/`*` in release paths | | |
| 2 | New dependencies reviewed for maintenance, permissions, license, and risk | | |
| 3 | SBOM generated for release artifacts where required | | |
| 4 | Build provenance/attestation present where required (SLSA/in-toto class) | | |
| 5 | Artifacts immutable, versioned, digest-addressed, and signed where policy requires | | |
| 6 | CI uses OIDC/federation and short-lived credentials; no long-lived secrets in variables | | |
| 7 | Runners ephemeral/isolated; production deploy separated from build | | |
| 8 | Third-party CI actions/components pinned to SHA/digest and reviewed | | |
| 9 | Secret scanning, SCA, IaC scanning, and container scanning run in CI | | |
| 10 | Agent skills/MCP/plugins/hooks inventoried and vetted per agent ecosystem checklist | | |
| 11 | Rollback artifact retained and rehearsal evidence available | | |
