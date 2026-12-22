# Venture Frame: agent rules

Venture Frame is a decision-support app for early-stage venture screening, built on the
domain-neutral `mcda_studio` engine (CLI `mcda`). Python engine, thin FastAPI layer, React UI.

Never broken:
1. Python is the only source of maths. React never computes values, ranks, classes or groups.
2. Store judgements, not results. Looking never changes the project. Missing is not zero.
3. Ask the owner before changing method maths, the stored schema, reference fixtures, pinned
   digests or historical outputs.
4. Never weaken a test, oracle, tolerance, mutant or timeout to get a pass.
5. The engine stays domain-neutral. Venture content lives in examples, product configuration
   and wording.
6. The app never calls a model. Model output is a proposal until a person reviews it.
7. Real data stays outside the repository (in `$MCDA_DATA`).
8. Stay free: no accounts, trials, keys or paid services without the owner's say-so.
9. Work on a short-lived feature branch and merge into `main` by pull request. Never push, tag
   or release unless the owner says so in that session. Commit email ends in
   `@users.noreply.github.com`.
10. Report only what was run in the session, and say what was not verified.

Supported platforms: Linux and native Windows, both tested in CI (Python 3.12, Node 26). The app should also build on Node 20.19 or later, but the frontend tests need 22.22.2+, 24.15+ or 26+. macOS is expected to work but is not tested in CI.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
