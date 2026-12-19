## What changed

<!-- One or two sentences. -->

## Type

- [ ] feat
- [ ] fix
- [ ] sync (new app build: stamp `…`)
- [ ] docs
- [ ] chore

## Checklist

- [ ] Every commit is a clean Conventional Commit (it lands on `main` as-is and drives the version and changelog)
- [ ] Branch is rebased on `main`, no merge commits
- [ ] Screenshots retaken with `tools/screenshots/` if anything on screen changed, every changed image committed, and a shot added for any new view
- [ ] Docs updated for any change in behaviour (README, ARCHITECTURE, VAULT-CONVENTIONS, SETUP: see the table in `docs/WORKFLOW.md`)
- [ ] A new view has a step in `tools/smoke/smoke.py`, and the smoke test passes
- [ ] No personal details: CI personal-details check passes
