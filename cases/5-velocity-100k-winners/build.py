"""Rebuild the Velocity case report from its checked-in public-source notes."""

import argparse
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

CASE_DIR = Path(__file__).resolve().parent
FIELDS = {
    "offering": "Offering",
    "audience": "Intended use",
    "demonstration": "Prototype or component test",
    "external_use": "Reported external use",
    "release": "Public release",
}


def dated_at_cutoff(published_on, observed_by, cutoff):
    """A dated source and a bounded observation must both clear the cutoff."""
    return (
        published_on is not None
        and date.fromisoformat(published_on) <= cutoff
        and date.fromisoformat(observed_by) <= cutoff
    )


def snapshot_claim(claim, source, cutoff):
    return "field" in claim and dated_at_cutoff(
        source["published_on"], claim["observed_by"], cutoff
    )


def validate(data):
    reviewed_on = date.fromisoformat(data["reviewed_on"])
    cohorts = {item["year"]: item for item in data["cohorts"]}
    sources = {source["id"]: source for source in data["sources"]}
    ventures = data["ventures"]
    if len({source["url"] for source in sources.values()}) != len(sources):
        raise ValueError("Repeated source URL")
    if len(cohorts) != len(data["cohorts"]) or len(sources) != len(data["sources"]):
        raise ValueError("Duplicate cohort or source")
    if len({item["id"] for item in ventures}) != len(ventures):
        raise ValueError("Duplicate venture ID")

    for source in sources.values():
        url = urlsplit(source["url"])
        if url.scheme != "https" or not url.netloc:
            raise ValueError(f"Invalid source URL: {source['id']}")
        if source["published_on"] and date.fromisoformat(source["published_on"]) > reviewed_on:
            raise ValueError(f"Publication after review: {source['id']}")
    for year, cohort in cohorts.items():
        cutoff = date.fromisoformat(cohort["snapshot_on"])
        award_on = date.fromisoformat(cohort["award_on"])
        award_source = sources[cohort["award_source"]]
        if (
            not award_on <= cutoff <= reviewed_on
            or award_source["published_on"] != cutoff.isoformat()
        ):
            raise ValueError(f"Invalid award or cutoff date: {year}")
        if sorted(venture["place"] for venture in ventures if venture["year"] == year) != [1, 2, 3]:
            raise ValueError(f"Expected exactly three podium teams for {year}")
    for venture in ventures:
        if venture["year"] not in cohorts:
            raise ValueError(f"Unknown cohort: {venture['id']}")
        for claim in venture["claims"]:
            sources[claim["source"]]
            if "field" in claim:
                observed_by = date.fromisoformat(claim["observed_by"])
                if claim["field"] not in FIELDS or observed_by > reviewed_on:
                    raise ValueError(f"Invalid dated observation: {venture['id']}")
    return cohorts, sources


def coverage(ventures, include):
    """Count ventures with a supported field once, regardless of how many sources repeat it."""
    covered_fields = [
        {
            claim["field"]
            for claim in venture["claims"]
            if "field" in claim and include(venture, claim)
        }
        for venture in ventures
    ]
    return {field: sum(field in fields for fields in covered_fields) for field in FIELDS}


def render(data):
    cohorts, sources = validate(data)
    ventures = sorted(data["ventures"], key=lambda venture: (venture["year"], venture["place"]))
    source_numbers = {source_id: index for index, source_id in enumerate(sources, start=1)}
    award_sources = {cohort["award_source"] for cohort in cohorts.values()}

    def citation(source_id):
        return f"[{source_numbers[source_id]}]({sources[source_id]['url']})"

    def at_snapshot(venture, claim):
        cutoff = date.fromisoformat(cohorts[venture["year"]]["snapshot_on"])
        return snapshot_claim(claim, sources[claim["source"]], cutoff)

    original = coverage(ventures, at_snapshot)
    without_award = coverage(
        ventures,
        lambda venture, claim: claim["source"] not in award_sources and at_snapshot(venture, claim),
    )
    follow_up = coverage(ventures, lambda _venture, _claim: True)
    n = len(ventures)

    lines = [
        "# Case 5: Velocity $100k Challenge winners",
        "",
        f"Public-source research reviewed {data['reviewed_on']}.",
        "",
        "## Executive summary",
        "",
        (
            "> The author was CEO of the 2026 Velocity Student Leadership Committee, which "
            "presented the 2026 Velocity $100k Challenge with the University of Auckland's "
            f"Centre for Innovation and Entrepreneurship {citation('velocity-2026')}. This case "
            "uses public sources only and no information from running the programme. The "
            "ventures were not contacted."
        ),
        "",
        (
            "What could an analyst have established about each podium team when its prize was "
            "reported, and what evidence should they ask for next?"
        ),
        "",
        (
            "At the two cutoffs, public sources described an offering for "
            f"{original['offering']} of {n} teams and documented a prototype or component test "
            f"for {original['demonstration']}. "
            f"With the two prizegiving stories omitted, offering coverage falls to "
            f"{without_award['offering']} of {n}. The organiser describes the products, while the "
            "research papers answer narrower questions about technical progress. "
            "[Evidence coverage](#evidence-coverage)"
        ),
        "",
        (
            "Pollsport is a useful walkthrough. The university later confirmed its NextPlay name, "
            "KiwiNet reported trials, and a public app listing was visible during the review. "
            "The diligence discussion moves to repeat engagement and paid renewals. The case keeps "
            f"the original Pollsport snapshot fixed. {citation('nextplay-uoa')} · "
            f"{citation('nextplay-kiwinet')} · {citation('nextplay-play')}"
        ),
        "",
        (
            "Selection was by podium placement. This case describes evidence coverage "
            "and diligence questions. Funding forecasts, comparisons with other finalists and "
            "estimating the effect of an award require a different study."
        ),
        "",
        (
            "IVF Decision Support Tool and Deployable Space Optics have the same draft rung on "
            "all seven rated criteria, so their score bounds are identical. Award-date public "
            "evidence is too coarse for this rubric to separate the two teams. This is a finding "
            "about the evidence, not an error."
        ),
        "",
        "[Screening report](screening-report.html) · "
        "[Worked example](../../examples/velocity_100k_winners/README.md) · "
        "[Draft rubric and assessment](../../examples/velocity_100k_winners/assessment.md)",
        "",
        "## Evidence-only view",
        "",
        (
            "**Velocity winners: evidence-only view** is a second project built only from "
            "ratings that exist. It keeps the criteria rated for more than half the ventures, then "
            "the ventures rated on every kept criterion: six criteria (no Traction, and Market "
            "keeps only buyer and route to market) and five ventures (IVF Decision Support Tool, "
            "Deployable Space Optics, Scentsation, Tango, Automated Breast MRI Reporting). "
            "Pollsport (later NextPlay; the rename is a follow-up lead) is **not ranked yet**: no "
            "public source dated by its snapshot supports a rating for founder–problem expertise "
            "or for differentiation and defensibility, and the view does not fill an open cell. "
            "Its weights are the two profiles' swing ratings for the kept criteria, so "
            "Traction's share moves to the remaining groups. It is a demonstration of the "
            "workflow, not a ranking of the six winners. It leaves out traction and market size, "
            "and award placement is not investment merit. IVF Decision Support Tool and "
            "Deployable Space Optics tie, and so do Scentsation and Automated Breast MRI "
            "Reporting, because their ratings are identical. Tango ranks last with a value of "
            "0: each of its six entered ratings is the lowest rung."
        ),
        "",
        "[Evidence-only report](evidence-only-report.html) · "
        "[Evidence-only example](../../examples/velocity_100k_winners_evidence_only/README.md)",
        "",
        "## Award records",
        "",
        "| Cohort | Prizegiving | Public snapshot | Organiser |",
        "| --- | --- | --- | --- |",
    ]
    for year, cohort in sorted(cohorts.items()):
        lines.append(
            f"| {year} | {cohort['award_on']} | {cohort['snapshot_on']} | "
            f"{citation(cohort['award_source'])} |"
        )
    lines.extend(
        [
            "",
            (
                "Amounts are NZ dollars. The 2026 prize schedule gives the amounts by placement. "
                f"{citation('velocity-2026-prizes')}"
            ),
            "",
            "## Evidence coverage",
            "",
            (
                "A team contributes at most once to each row. A blank field in its evidence record "
                "marks an open question. The withdrawal check removes both "
                "prizegiving articles while holding the six-team roster fixed. Later reporting and "
                "undated current pages are excluded from the original snapshot."
            ),
            "",
            (
                "| Public evidence | At original snapshots | Without prizegiving articles | "
                "Through follow-up |"
            ),
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for field, label in FIELDS.items():
        lines.append(
            f"| {label} | {original[field]}/{n} | {without_award[field]}/{n} "
            f"| {follow_up[field]}/{n} |"
        )
    lines.extend(
        [
            "",
            (
                "A prototype or component test includes a published test or a reported prototype. "
                "External use requires a described deployment or trial involving outside users. "
                "A release record may establish availability by the review date. "
                "The counts describe the evidence available for diligence."
            ),
            "",
            "## Names and continuity",
            "",
            "| Award name | Later name | Public evidence |",
            "| --- | --- | --- |",
        ]
    )
    for venture in ventures:
        for claim in venture["claims"]:
            if "later_name" in claim:
                lines.append(
                    f"| {venture['name']} | {claim['later_name']} | "
                    f"{claim['identity_status']} {citation(claim['source'])} |"
                )
    lines.extend(
        [
            "",
            "The project ID follows the award entry. A related name stays a lead until a dated "
            "source links it to that entry. The confirmed Pollsport name link leaves its 2025 "
            "snapshot under the award name.",
            "",
            "## Venture dossiers",
        ]
    )
    for venture in ventures:
        cohort = cohorts[venture["year"]]
        prize_source = cohort.get("prize_source", cohort["award_source"])
        prize_citation = (
            f" {citation(prize_source)}" if prize_source != cohort["award_source"] else ""
        )
        lines.extend(
            [
                "",
                f"### {venture['year']} · {venture['name']}",
                "",
                (
                    f"Place {venture['place']} · NZ${venture['prize_nzd']:,}{prize_citation} · "
                    f"Snapshot {cohort['snapshot_on']} {citation(cohort['award_source'])}"
                ),
                "",
                "**At the snapshot**",
                "",
            ]
        )
        for claim in venture["claims"]:
            if at_snapshot(venture, claim):
                lines.append(f"- {claim['text']} {citation(claim['source'])}")
        extra_claims = [claim for claim in venture["claims"] if not at_snapshot(venture, claim)]
        if extra_claims:
            lines.extend(["", "**Follow-up and related evidence**", ""])
            lines.extend(f"- {claim['text']} {citation(claim['source'])}" for claim in extra_claims)
        lines.extend(
            [
                "",
                f"**Diligence question.** {venture['question']}",
                "",
                f"**Evidence to request.** {venture['request']}",
            ]
        )
    lines.extend(
        [
            "",
            "## Source register",
            "",
            "| Ref | Source | Publisher | Public date | What it supports |",
            "| ---: | --- | --- | --- | --- |",
        ]
    )
    for source_id, source in sources.items():
        published = source["published_on"] or "Undated"
        lines.append(
            f"| {source_numbers[source_id]} | [{source['title']}]({source['url']}) | "
            f"{source['publisher']} | {published} | {source['scope']} |"
        )
    lines.extend(
        [
            "",
            "## Reproduce the case",
            "",
            (
                "The [evidence ledger](evidence.json) records public citations, observation date "
                "bounds, and stable venture IDs. It preserves the award name and records brand "
                "continuity in sourced claims. Research leads and possible successors stay in the "
                "notes until the link is verified. The ledger holds paraphrases and public links."
            ),
            "",
            "From the repository root, run:",
            "",
            "```sh",
            "python cases/5-velocity-100k-winners/build.py --check",
            "python examples/velocity_100k_winners/build.py --check",
            "```",
            "",
            (
                "Run the commands without the flag to rebuild the brief and screening files. The "
                "source date and latest observation date must fall on or before the snapshot. "
                "Context-only claims stay out of the coverage calculation."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the report without writing it.")
    args = parser.parse_args()
    report = render(json.loads((CASE_DIR / "evidence.json").read_text(encoding="utf-8")))
    destination = CASE_DIR / "README.md"
    if args.check:
        if destination.read_bytes() != report.encode("utf-8"):
            parser.exit(1, "Velocity case brief is stale. Run build.py to regenerate it.\n")
        print("Velocity case brief matches the evidence ledger.")
    else:
        destination.write_text(report, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
