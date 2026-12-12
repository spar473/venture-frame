# Case 1: The original deep-tech study

**The question.** Which of four early-stage New Zealand deep-tech startups (Hyades, Forever
Harvest, Kura Dynamics and Outlier Space) should a hypothetical seed fund prioritise for further
due diligence?

**Open:** [the screening report](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html)
([file](screening-report.html)) · [the full study](../../examples/nz_deeptech_vc/README.md) ·
[the original report's citation and summary](../../docs/reference/original-study/).

[![The top of the screening report](report-preview.png)](https://spar473.github.io/venture-frame/cases/1-original-deep-tech-study/screening-report.html)

> Real companies, public and partly promotional sources, and the author's own judgements made in
> September 2026. Not investment advice and not a statement about any company's quality or
> prospects. The companies did not take part.

## Where this project started

This is the author's September 2026 study, first carried out in the decision-analysis software
DECERNS. Venture Frame was built to reproduce it from scratch and then go further. The model is
transcribed from the report: four objectives (Team, Problem & Solution, Market, Traction), eight
criteria, a concave value function for market size and swing weights. Its numbers match the
report's, and it is the engine's main regression test.

## Results

| Company | Overall value | Two largest contributions |
| --- | --- | --- |
| Forever Harvest | 0.7227 | Founder expertise, market growth |
| Outlier Space | 0.6599 | Founder expertise, team coverage |
| Kura Dynamics | 0.5986 | Founder expertise, problem significance |
| Hyades | 0.5734 | Market size, problem significance |

- **The order depends on how market size is valued.** With a linear instead of a concave market-size
  function, Kura Dynamics and Hyades swap third and fourth.
- **What it takes to change the leader.** Raising Team's local weight to 0.569 makes Outlier
  Space first; raising Market's to 0.674 makes Hyades first.
- **The study had no mandate, classes or evidence dossier.** Comparing this report with case 2's
  shows what those additions bring: requirements beside the ranking, classes with margins, and a
  sourced claim behind every rating.

## December 2026 evidence review (notes only)

In December 2026 each of the 24 rubric ratings was read again against the original report's stated
reasons and its public sources, plus later public coverage. **No rating, weight or result
changed.** The numbers stay pinned as the engine's reference fixture; the review adds notes only.

- **14** ratings match the sources, **6** are judgements that no public source can settle
  (all four Problem Significance ratings, and Forever Harvest's Solution Viability and Execution
  Maturity, where sources differ on whether pilot-scale production has started), and the **8**
  market proxies were not re-checked.
- None is out of line with the study's rubric. **Four rest on claims that name no customer or
  person:**

| Company | Criterion | Rating | Note |
| --- | --- | --- | --- |
| Outlier Space | Customer Validation | High | Rests on a paywalled news report of US and European demand and a commercial collaboration ([The Australian, 29 Jul 2026](https://www.theaustralian.com.au/business/technology/airtree-backs-nz-startup-building-orbital-factories-for-lifesaving-drugs/news-story/d8bff505649aecba6e902a163e7168b4)). The company's own release says "strong demand" and names no customer, collaborator or letter of intent ([Outlier Space](https://www.outlier.space/articles/outlier-space-record-pre-seed-funding); [Payload](https://payloadspace.com/outlier-space-raises-7-3m-to-build-new-zealands-first-reentry-vehicle/)). On named evidence alone it would be Low to Moderate. |
| Outlier Space | Team Coverage | Very High | Only the founder is named. Very High needs essentially all major capabilities with cross-functional evidence; the release describes an unnamed engineering team and names no commercial lead. |
| Forever Harvest | Customer Validation | High | The High anchor is a formal collaboration. Two sources report a collaboration with a global food brand, but the brand is unnamed and the multinational engagement is self-reported ([BSI](https://www.bioeconomyscience.co.nz/news-and-events/news/2026-news/cellular-horticulture-startup-forever-harvest-raises-$1.2m-to-secure-future-fruit-and-nut-supply-for-global-food-companies); [KiwiNet](https://kiwinet.org.nz/SuccessStories/ForeverHarvest)). |
| Hyades | Customer Validation | Moderate | Rests on a single unnamed use: the platform helped one agricultural organisation replicate a crop-trait workflow ([Spatial Source, 16 Jul 2026](https://www.spatialsource.com.au/new-zealand-ai-spatial-start-up-raises-1-25m/)). |

**What the notes mean for the order.** Engine runs on scratch copies, nothing stored:

- With each of the four cells one level lower, the order is unchanged (Forever Harvest 0.6924,
  Outlier Space 0.6007, Kura Dynamics 0.5986, Hyades 0.5431), but Outlier's lead over Kura falls
  from 6.1 points to 0.2.
- With Outlier on named evidence only (Customer Validation Low, Team Coverage High), Outlier falls
  from second to fourth (0.5704). Its second place rests on these two cells.

This is the gap the later cases close: Case 2 and the Velocity case attach a sourced claim, with its
source class, to every rating.

## Limits

- Four companies, one rater, and public information as of September 2026.
- A rating such as "low customer validation" means only that little was publicly visible then.
- Four ratings rest on unnamed claims; see the December 2026 evidence review above.
