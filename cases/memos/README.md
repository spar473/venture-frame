# Screening memos

One memo per company, for [case 2](../2-venture-screening/README.md) (eight NZ startups, seed to
Series A) and the [Velocity analyst assessment](../5-velocity-100k-winners/README.md) (six
pre-seed ventures). Each is a printable page in the order an investment committee reads: a snapshot
under each partner profile, the recorded decision, the main contributions, every rating with its
evidence tag, source and weight reason, what could change the reading, open diligence questions,
evidence quality, and the topics the project does not assess.

- **A recommendation appears only from a recorded decision.** Case 2 has an illustrative decision
  record ([`decision.json`](../../examples/nz_venture_screening/decision.json)), verified before it
  is shown; its memos name the selected company. The Velocity case has none, so its memos say
  "No decision recorded".
- **Nothing is estimated for the page.** Every number comes from the engine's own analyses, the
  same as the screening reports. Some Velocity ratings are unknown, so those memos have no ranking
  or main contributions and say so. Financials, terms, exit scenarios and portfolio fit are listed
  as **Not assessed**: Venture Frame screens before a term sheet.
- **Wording:** the engine writes a domain-neutral "alternative brief"; Venture Frame's words
  (title, framing, Not assessed topics) are in [`wording.json`](wording.json) and in the app's
  product configuration, which a test keeps equal.
- **A thesis is a person's, signed and dated.** Theses live in [`theses.json`](theses.json), outside
  the project, so adding one never changes a project's fingerprint or its decision record. Only
  Upstock has one today (Kevin Park, owner, 14 December 2026). A memo without one has no Thesis
  line.

| Case 2 | Velocity analyst assessment |
| --- | --- |
| [Upstock](case-2/upstock.html) (selected in the illustrative decision) | [Deployable Space Optics](velocity/deployable-space-optics.html) |
| [Wych](case-2/wych.html) | [Automated Breast MRI Reporting](velocity/automated-breast-mri-reporting.html) |
| [Wellumio](case-2/wellumio.html) | [IVF Decision Support Tool](velocity/ivf-decision-support-tool.html) |
| [Hectre](case-2/hectre.html) | [NextPlay (Pollsport)](velocity/pollsport.html) |
| [Captivate Technology](case-2/captivate.html) | [Tango](velocity/tango.html) |
| [Scentian Bio](case-2/scentian_bio.html) | [Scentsation](velocity/scentsation.html) |
| [Kea Aerospace](case-2/kea_aerospace.html) | |
| [Hnry](case-2/hnry.html) | |

In the app: **Analyst view → Results → Memo for** a company, then **Download screening memo**,
optionally with a decision record file. From the command line:

```sh
.venv/bin/mcda report brief examples/nz_venture_screening/project.json --alternative upstock \
  --evidence examples/nz_venture_screening/evidence.json \
  --decision examples/nz_venture_screening/decision.json \
  --wording cases/memos/wording.json --thesis upstock-thesis.json \
  --generated-on 2026-12-13 -o upstock.html
```

`--thesis` takes one signed thesis as JSON (`text`, `author`, `recorded_on`), such as Upstock's
entry in `theses.json`. Rebuild every memo here with `python scripts/build_memos.py` (`--check` reports stale ones).
