# Velocity winners: December 2026 snapshot — research notes

**Later review on 4 December:** [the analyst review](ANALYST-REVIEW.md) adds six commercial briefs,
competitor and downstream-customer research, the live KiwiNet observations, and readable TGA
guidance. Its [model audit](MODEL-AUDIT.md) diagnoses the reduced comparison. This file preserves
the earlier research/build record; statements below about unreadable pages describe those attempts,
not the result of the later review. The later review does not overwrite the numerical snapshot.

Snapshot date: **4 December 2026**. Research run on 4 December 2026. Sections R1–R3 are the Phase
R checkpoint as written before the owner's review. The [Phase B update](#phase-b-update) records
the owner's edits, the retried pages and the ratings the project uses, which are in
[inputs.json](../../../examples/velocity_100k_winners_december_2026/inputs.json).

> **Scope (#28).** Sector conditions describe the market a venture faces as of the snapshot date.
> They are not a forecast of the venture's performance, its chance of success or returns.

How to read this file:

- Every figure below was read on the source page in this session, unless it is marked
  **snippet only** (seen only in a search-result summary, not on the page) or **summary only**
  (seen only in a fetch tool's summary of a long page, not in its verbatim text). Neither of
  those two marks supports a rating.
- Quotes are verbatim and under 15 words. Dates are as shown on the page. "Undated" pages record
  the date observed.
- Market-research report pages do not disclose their methods. Under the brief's rules, they count
  only with an independent second source, and all are labelled **low quality**.
- Where sources put a sector in different bands, the **lower band** is used, as the brief says.
- Nothing is filled from memory. "Not found" is recorded as found.

## Phase B update

After the checkpoint the owner made these decisions: segment size is not scored (its figures stay
below as context); "prize-promotion or gambling rules" is added to the Moderate path-to-market
rung; the weights are as proposed, minus size; there is no single-source exception; and an open
cell stays open.

### Retried pages (4 December 2026)

| Page | Result | Used for |
| --- | --- | --- |
| [FDA, General Wellness: Policy for Low Risk Devices](https://www.fda.gov/media/90652/download) | Read. "Document issued on January 6, 2026." Sleep management is a general wellness claim: "Claims to promote sleep management, such as to track sleep trends" | Tango path: Moderate (wellness-claim rules) |
| [DIA, The rules for running a gambling activity](https://www.dia.govt.nz/Services-Casino-and-Non-Casino-Gaming-The-Rules-for-Running-a-Gambling-Activity) | Read; undated (observed 4 Dec 2026). "You will not need a licence from the Department of Internal Affairs unless" limits are exceeded | Pollsport path: Moderate (prize-promotion rules) |
| [DIA, Fact Sheet 9: Sales Promotions](https://www.dia.govt.nz/Gambling-Fact-Sheet-9---Sales-Promotions) | Read; undated. "Conditions cannot be changed once the competition has started." | Pollsport path (supporting) |
| [Medsafe, WAND notification](https://www.medsafe.govt.nz/regulatory/DevicesNew/3WAND.asp) | Read (revised 1 Jul 2014). Devices "must be notified to the WAND database"; no premarket approval mentioned. The 2011 sponsors page says 30 working days, the WAND page 30 calendar days | Context: New Zealand is notification-only, as the Ministry of Health briefing says |
| TGA, AI and medical device software; TGA clinical decision support software guidance | **Not read.** Every URL timed out ("No data for 30s"), in two separate attempts | IVF and Breast MRI path stay **open** |
| MBIE payload permits; FDA AI-enabled device list | Not retried (MBIE empty, legislation site refused). The FDA list does not state the rule for breast MRI reporting software | Optics and Breast MRI path stay **open** |
| [Verified Market Reports, scent marketing](https://www.verifiedmarketreports.com/product/scent-marketing-market/) | Read; last updated 28 Sep 2026. "growing at a CAGR of 9.3% from 2026-2033." Professional-grade scenting only | **Not counted** (owner's decision): its independence from Verified Market Research isn't established, so Scentsation growth is open |
| [Market Research Reports, scent marketing](https://www.marketresearchreports.com/reports/global-scent-marketing-market-strategic-research-report) | Read; undated. "expected to grow at a CAGR of 6.8% from 2026 to 2032" | Context only (undated) |
| EPA (New Zealand), labelling hazardous substances | Returned HTTP 200 with no page text, twice | Scentsation path keeps Consumer NZ, labelled as a secondary source |
| KiwiNet 2026 finalists, Internet Archive | The archive's API reports a capture dated 15 Aug 2026, but web.archive.org refused the fetch, so the capture's content was not read | Not used: Pollsport readiness comes from the app listing; customer validation stays open |

### Ratings the December project uses

| Criterion | IVF Decision Support Tool | Deployable Space Optics | Pollsport (NextPlay) | Scentsation | Tango | Automated Breast MRI Reporting |
| --- | --- | --- | --- | --- | --- | --- |
| Segment growth | 5–15% | 5–15% | 5–15% | open | 5–15% | Over 15% |
| Funding climate | Falling | Rising | Rising | open | open | Falling |
| Path-to-market burden | open | open | Moderate | Moderate (secondary source) | Moderate | open |
| Solution viability and readiness (venture) | award day | award day | **Prototype or component demonstrated** (app listing, observed 3 Dec 2026) | award day | award day (lowest rung) | award day |
| Customer validation (venture) | open | open | open | open | open | open |

Every other venture cell is the award-day rating. No sector criterion is rated for all six
ventures, so the December all-winners view keeps the four award-day criteria. Before the owner
set Scentsation growth to open, growth was rated for all six; in that build it was the only
sector criterion in the view, carrying the whole Sector conditions weight, and Automated Breast
MRI Reporting ranked first under Commercial (0.30 against 0.2722) on that one band.

The KiwiNet archive capture was still not read, so Pollsport's readiness stays at the app-listing
rung and customer validation stays open.

## R1. Sector conditions

### IVF Decision Support Tool — AI decision support for IVF clinics

| Metric | Source (publisher) | Date | Segment definition | Figure | Quote | Quality |
| --- | --- | --- | --- | --- | --- | --- |
| Size | [Intel Market Research](https://www.intelmarketresearch.com/ai-based-embryo-decision-support-tools-2025-2032-658-6008) | Published 3 Aug 2025 | AI-based embryo decision support tools (software; IVF clinics, hospitals) | US$42.7m (2025) | "projected to grow from USD 42.7 million in 2025" | Low |
| Size | [Mordor Intelligence](https://www.mordorintelligence.com/industry-reports/ai-powered-embryo-selection-market) | Last updated 27 Jul 2026 (summary only) | AI-powered embryo selection (software and services) | US$177.75m (2025) | "is expected to grow from USD 177.75 million in 2025" | Low |
| Size | [Future Market Insights](https://www.futuremarketinsights.com/reports/ai-powered-embryo-selection-market) | Updated 2 Dec 2025 | AI-powered embryo selection (platforms, software, analytics) | US$183.4m (2025) | "Market is valued at USD 183.4 million in 2025" | Low |
| Growth | Intel Market Research (as above) | 3 Aug 2025 | as above | 5.4% CAGR (period not stated in years) | "exhibiting a CAGR of 5.4% during the forecast period" | Low |
| Growth | Mordor Intelligence (as above) | as above | as above | 12.14% CAGR, 2026–2031 | "at 12.14% CAGR over 2026-2031" | Low |
| Growth | Future Market Insights (as above) | 2 Dec 2025 | as above | 11% CAGR, 2025–2035 | "set to rise at a CAGR of 11% during the forecast period" | Low |
| Funding | [BioPharma Dive, reporting an SVB report](https://www.biopharmadive.com/news/womens-health-startups-venture-investment-svb-report/828632/) | Published 25 Aug 2026 | Women's health companies (therapeutics, devices, health technologies) | US$3.2bn (2024) → about US$2bn (2025), about −37% (computed) | "plummeted from $3.2 billion in 2024 to around $2 billion in 2025" | Medium (bank report via trade press; broader than fertility) |
| Funding | [Rock Health H1 2026](https://rockhealth.com/insights/h1-2026-funding-and-market-overview/) | 13 Jul 2026 | US digital health startups (all areas) | US$7.4bn (H1 2026) vs US$6.4bn (H1 2025), about +16% (computed) | "U.S. digital health startups raised $7.4B across 244 deals in H1 2026" | Medium (no method stated; US only; much broader) |
| Path to market | [NZ Ministry of Health briefing H2026079100](https://www.health.govt.nz/system/files/2026-06/H2026079100-Briefing-Regulatory-settings-for-medical-devices.pdf) | 26 Feb 2026 | Medical devices in New Zealand | No premarket approval now; a future Medical Products Bill will add it | "There are currently no pre-market approvals required for medical devices." | High (government) |
| Path to market | Australia (TGA) and the US (FDA) | — | Software as a medical device | **Not established.** The TGA pages timed out twice. No page read in this session says whether embryo-selection decision support is a medical device in Australia or the US | — | — |

Bands: size **rung 1** (all three under US$1bn). Growth **rung 2** (5.4–12.14%, all in 5–15%).
Funding: women's health falling (rung 1) against US digital health rising (rung 3), so the lower
band gives **rung 1**. Path to market: **open**, because the export-market classification is not
established. Both funding sources are broader than the venture's segment. No fertility-only or
embryo-AI-only funding comparison was found. A PitchBook femtech snapshot was found but returned
HTTP 403.

### Deployable Space Optics — deployable optics for small satellites; space-debris monitoring

| Metric | Source (publisher) | Date | Segment definition | Figure | Quote | Quality |
| --- | --- | --- | --- | --- | --- | --- |
| Size | [MarketsandMarkets](https://www.marketsandmarkets.com/PressReleases/space-situational-awareness.asp) | Published 16 Feb 2026 | Space situational awareness (capabilities, solutions, object types, end users) | US$1.73bn (2025) | "projected to grow from USD 1.73 billion in 2025" | Low |
| Size | [Global Market Insights](https://www.gminsights.com/industry-analysis/space-situational-awareness-market) | Published Sep 2026 | SSA: detection, tracking, identification of orbital objects; sensors, analytics, services | US$1.8bn (2025) | "estimated at USD 1.8 billion in 2025" | Low |
| Size | [Fortune Business Insights](https://www.fortunebusinessinsights.com/space-situational-awareness-market-105446) | Last updated 16 Nov 2026 | SSA by offering, object (including debris types), end user | US$2.18bn (2025) | "valued at USD 2.18 billion in 2025" | Low |
| Growth | MarketsandMarkets (as above) | 16 Feb 2026 | as above | 10.0% CAGR, 2025–2030 | "to USD 2.79 billion by 2030, at a CAGR of 10.0%" | Low |
| Growth | Global Market Insights (as above) | Sep 2026 | as above | about 5.1% CAGR, 2026–2035 | "an approximate 5.1% CAGR from 2026 to 2035" | Low |
| Growth | Fortune Business Insights (as above) | 16 Nov 2026 | as above | 11.02% CAGR, 2026–2034 | "registering a CAGR of 11.02% over the forecast period" | Low |
| Funding | [Seraphim Space Index Q4 2025](https://seraphim.vc/wp-content/uploads/2026/01/Seraphim-Index-Q4-2025.pdf) | Undated in the document (upload path 2026/01); observed 4 Dec 2026 | Private SpaceTech investment, global | US$12.4bn trailing 12 months to Q4 2025 vs US$8.4bn to Q4 2024 | "Total investment in the TTM period to Q4 2025 rose by 48% year-on-year" | Medium (VC tracker; method not in this deck) |
| Funding | [New Space Economy, reporting Seraphim's Q3 2026 tracker](https://newspaceeconomy.ca/2026/10/14/seraphim-reports-20-8-billion-in-private-space-investment-3q-2026/) | 14 Oct 2026 (URL and text) | Private space investment | US$20.8bn in Q3 2026 vs US$7.4bn in Q2 2026. One US$10bn deal; US$10.8bn without it | "reports $20.8 billion in private space investment during the third quarter of 2026" | Medium (secondary; states Seraphim's method) |
| Path to market | NZ payload permit under the Outer Space and High-altitude Activities Act 2017 (MBIE) | — | Payloads launched from or by New Zealand | **Snippet only.** The MBIE pages returned empty bodies and legislation.govt.nz returned 403, so no regulator text was read in this session | — | — |

Bands: size **rung 2** (all US$1–10bn). Growth **rung 2** (5.1–11.02%). GMI's 5.1% is close to
the 5% boundary. Funding **rung 3** (rising). Path to market: **rung 1 (High), provisional**.
Space qualification and launch are the rubric's own example of High, but no regulator page was
read in this session. No source sizes space-debris monitoring on its own. A Market Research
Future page with a US$19.6bn figure was seen as a snippet only and is not used.

### Pollsport (NextPlay) — live-sports fan engagement, free to play, sponsor funded

| Metric | Source (publisher) | Date | Segment definition | Figure | Quote | Quality |
| --- | --- | --- | --- | --- | --- | --- |
| Size | [Global Market Insights, fan engagement platforms](https://www.gminsights.com/industry-analysis/fan-engagement-platform-market) | Published Nov 2026 | Fan engagement platform licences, SaaS and services; **sports application** segment | Sports application US$675.0m (2025); all platforms US$1.50bn (2025) | "was valued at USD 1.50 billion in 2025" | Low |
| Size | [The Business Research Company](https://www.thebusinessresearchcompany.com/report/fan-engagement-global-market-report) | Published Sep 2026 | Fan engagement generally (messages, live video calls; entertainment, music, social media) | US$8.09bn (2025) | "Fan Engagement market size has reached to $8.09 billion in 2025" | Low (has internal CAGR inconsistencies) |
| Size | [MarketsandMarkets, sports technology](https://www.marketsandmarkets.com/PressReleases/sports-technology.asp) | Published 25 Feb 2025 | Sports technology (wearables, smart stadium, analytics, cameras and more) | US$34.25bn (2025) | "expected to be valued at USD 34.25 billion in 2025" | Low (broad) |
| Growth | Global Market Insights (as above) | Nov 2026 | All fan engagement platforms | 15.08% CAGR, 2026–2035 | "expected to grow at a 15.08% CAGR (2026–2035)" | Low |
| Growth | The Business Research Company (as above) | Sep 2026 | as above | 20.9% CAGR, 2025–2030 | "compound annual growth rate (CAGR) of 20.9%" | Low |
| Growth | MarketsandMarkets (as above) | 25 Feb 2025 | Sports technology | 14.9% CAGR, 2025–2030 | "grow at a CAGR of 14.9% from 2025 to 2030" | Low |
| Funding | [Drake Star, Global Sports Tech 2025](https://www.drakestar.com/news/sports-tech-market-2025-landmark-year-for-sports-tech-200b-deal-value) | 29 Jan 2026 | Sports tech private financings | Record US$14.3bn across 500 placements in 2025. Count fell, value "more than doubled" (no 2024 figure on the page) | "A record $14.3B was raised across 500 private placements" | Medium (adviser report; no method on the page; full report not read) |
| Path to market | [DIA Gambling Fact Sheet 9, Sales Promotions](https://www.dia.govt.nz/Gambling-Fact-Sheet-9---Sales-Promotions) | Undated; observed 4 Dec 2026 | Sales promotions with prizes (NZ) | Conditions must be stated up front and cannot change once running | "All conditions, including the period of the promotion, must be made clear" | High (regulator) |
| Path to market | [DIA Prize Competition Game Rules](https://www.dia.govt.nz/diawebsite.nsf/wpg_URL/Services-Casino-and-Non-Casino-Gaming-Prize-Competition-Game-Rules) | In force 1 Jul 2004; undated page; observed 4 Dec 2026 | Prize competitions (skill and chance) under the Gambling Act 2003 | A licence is needed above NZ$5,000 in total prizes (class 3) | "must not be printed until a licence has been issued" | High (regulator) |

Bands: size **rung 1**. That is the lower band: the sports-application platform segment is under
US$1bn, while the broader definitions reach rungs 2 and 3. Growth **rung 2** (lower band:
sports technology 14.9%, while the platform sources are above 15%). Funding **rung 3** (rising
by value). Path to market: **rung 2 (Moderate), with a rubric question**. Prize-promotion and
gambling rules apply, but no product clearance is needed. The rubric's Moderate rung names
"consumer-device, wellness-claim or certification rules" and does not name promotion rules. No
Australian or first-export-market rule was read. The NextPlay link to Pollsport is now confirmed
by a dated source (R2).

### Scentsation — in-store scent marketing

| Metric | Source (publisher) | Date | Segment definition | Figure | Quote | Quality |
| --- | --- | --- | --- | --- | --- | --- |
| Size | [PW Consulting](https://pmarketresearch.com/?p=2322151) | Updated 4 Jun 2026 | Scent marketing: consumables and delivery systems; hospitality, retail and others | US$1.80bn (2025); retail application US$547.36m | "USD 1800.0 Million" | Low |
| Size | [Verified Market Research](https://www.verifiedmarketresearch.com/product/scent-marketing-market/) | Unresolved | Scent marketing | US$3.38bn (summary only, with conflicting years) | — | Not usable |
| Growth | PW Consulting (as above) | 4 Jun 2026 | as above | 10.25% CAGR, 2025–2032 | "Projected CAGR (2025-2032): 10.25%" | Low |
| Growth | Verified Market Research; LP Information | — | Scent marketing | 6.6% and 6.8% (summary or snippet only) | — | Not usable |
| Funding | — | — | — | **Not found.** No sector funding report for scent marketing or in-store sensory marketing. Deal news covers AI fragrance design (for example Osmo's US$70m Series B, February 2026), which is a different segment | — | — |
| Path to market | [Consumer NZ](https://consumer.org.nz/consumer-rights-and-campaigns/product-safety/600-calls-to-poison-centre-about-reed-diffusers) | 24 Jul 2024 | Fragrance liquids as hazardous substances under HSNO (NZ) | Suppliers must meet HSNO labelling rules; no product approval described for scent systems | "ensure that their products comply with the HSNO labelling rules" | Medium (consumer body citing the Act; regulator page not read) |

Bands: size and growth **open**, because only one market source was read on its page and the
brief requires an independent second one. Both values would sit at rung 2 if a second source
confirmed them. Funding **open** (not found). Path to market: **rung 2 (Moderate),
provisional**. Labelling and HSNO rules apply, and no product clearance was found; the brief's
lower-band rule gives Moderate over Low. A regulator page (EPA) was not read.

### Tango — consumer sleep wearable for snoring couples

| Metric | Source (publisher) | Date | Segment definition | Figure | Quote | Quality |
| --- | --- | --- | --- | --- | --- | --- |
| Size | [MarketsandMarkets, anti-snoring devices](https://www.marketsandmarkets.com/PressReleases/anti-snoring-devices.asp) | Published 22 Jan 2025 | Anti-snoring devices (oral appliances, nasal devices, position control) | about US$0.91bn (2024) | "Size is estimated to be about USD 0.91 billion in 2024" | Low |
| Size | [SNS Insider via GlobeNewswire](https://rss.globenewswire.com/news-release/2026/01/20/3221818/0/en/Anti-snoring-Devices-Market-Projected-to-Reach-USD-2-16-Billion-by-2033-Driven-by-Rising-Sleep-Disorder-Prevalence-SNS-Insider.html) | 20 Jan 2026 | Anti-snoring devices (MADs, tongue devices) | US$1.08bn (2025E) | "estimated to be USD 1.08 billion in 2025E" | Low |
| Size | [Global Market Insights, sleep tech devices](https://www.gminsights.com/industry-analysis/sleep-tracker-market) | Published Jul 2026 | Sleep tech devices; wearables 75.3% share | US$29.3bn (2025) | "estimated at USD 29.3 billion in 2025" | Low (broad) |
| Growth | MarketsandMarkets (as above) | 22 Jan 2025 | as above | 9.8% CAGR to 2029 | "at a growth rate of CAGR of 9.8% during the forecasted period" | Low |
| Growth | SNS Insider (as above) | 20 Jan 2026 | as above | 9.06% CAGR, 2026–2033 | "at a CAGR of 9.06% during the forecast period of 2026-2033" | Low |
| Growth | Global Market Insights (as above) | Jul 2026 | Sleep tech devices | 18.6% CAGR, 2026–2035 | "to USD 160.6 billion in 2035, at a CAGR of 18.6%" | Low (broad) |
| Funding | — | — | — | **Not found.** Only single-company rounds (for example Eight Sleep US$50m, March 2026). No sector comparison for sleep or snoring devices | — | — |
| Path to market | NZ Ministry of Health briefing (as above) | 26 Feb 2026 | Medical devices in NZ | No premarket approval in NZ today | "There are currently no pre-market approvals required for medical devices." | High |
| Path to market | FDA general wellness guidance | — | Low-risk wellness devices (US) | **Snippet only.** The guidance page returned 404 and the PDF was unreadable | — | — |

Bands: size **rung 1**. That is the lower band: MarketsandMarkets gives US$0.91bn for 2024,
against SNS Insider's US$1.08bn for 2025E. This is borderline and depends on the year. Growth
**rung 2** (lower band: 9.06–9.8%). Funding **open** (not found). Path to market: **rung 2
(Moderate), provisional**. Whether Tango is a wellness product or a medical device turns on its
claims, and the US guidance was not read.

### Automated Breast MRI Reporting — radiology AI for breast MRI

| Metric | Source (publisher) | Date | Segment definition | Figure | Quote | Quality |
| --- | --- | --- | --- | --- | --- | --- |
| Size | [Grand View Research](https://www.grandviewresearch.com/industry-analysis/artificial-intelligence-ai-breast-imaging-market-report) | October 2026 (summary only) | AI in breast imaging (mammography, breast MRI) | US$305.9m (2025) | "was valued at USD 305.9 million in 2025" | Low |
| Size | [Fortune Business Insights](https://www.fortunebusinessinsights.com/ai-in-breast-imaging-market-117578) | Last updated 16 Nov 2026 | AI in breast imaging (all modalities incl. breast MRI) | US$842.5m (2025) | "was valued at USD 842.5 million in 2025" | Low |
| Size | [MarketsandMarkets, radiology AI](https://www.marketsandmarkets.com/PressReleases/radiology-ai.asp) | Published 20 Nov 2025 | All radiology AI (includes women's health) | US$0.76bn (2025) | "from USD 0.76 billion in 2025" | Low (broader) |
| Growth | Grand View Research (as above) | as above | as above | 24.6% CAGR, 2026–2033 | "at a CAGR of 24.6% from 2026 to 2033" | Low |
| Growth | Fortune Business Insights (as above) | 16 Nov 2026 | as above | 29.45% CAGR, 2026–2034 | "CAGR of 29.45% from 2026 to 2034" | Low |
| Growth | MarketsandMarkets (as above) | 20 Nov 2025 | as above | 24.5% CAGR (period implied 2025–2030) | "at a CAGR of 24.5%" | Low |
| Funding | [New Market Pitch](https://newmarketpitch.com/blogs/news/medical-imaging-ai-funding-deals) | Last updated 17 Nov 2026 | Medical imaging AI private equity rounds of US$300k or more | At least US$716m YTD 2026 vs at least US$1.0bn same period 2025 (−31%) | "We tracked 43 deals raising at least $716M year to date" | Low (aggregator; method only in summary; internal inconsistencies) |
| Funding | [Signify Research](https://www.signifyresearch.net/?p=6726) | 25 Apr 2024 | Medical imaging AI | Deal volumes falling since 2023; no dollar comparison | "Over $5.3 billion has been raised by medical imaging AI companies since 2015" | Medium, but too old for the 12–24 month window |
| Path to market | [FDA list of AI-enabled medical devices](https://www.fda.gov/medical-devices/artificial-intelligence-enabled-medical-devices/list-artificial-intelligence-enabled-medical-devices) | Undated (latest decision shown 29 Jun 2026); observed 4 Dec 2026 | AI-enabled devices authorised in the US | Devices listed met premarket requirements | "The devices in this list have met the FDA's applicable premarket requirements" | High (regulator), but indirect |
| Path to market | NZ Ministry of Health briefing (as above) | 26 Feb 2026 | Medical devices in NZ | No premarket approval in NZ today | (as above) | High |

Bands: size **rung 1** (all under US$1bn). Growth **rung 3** (24.5–29.45%). An unnamed report
at 5.47% appeared as a snippet only and is not used. Funding **rung 1** (falling, from a low-
quality source). Path to market: **rung 1 (High), provisional**. The FDA page shows that AI
devices go through premarket review, but no page read in this session states the rule for
reporting software specifically, and the TGA pages did not load.

## R2. Later venture evidence (after each award date, through 4 December 2026)

All rows are from the case ledger ([evidence.json](../evidence.json)) unless marked **new**.

| Venture | Source | Date | What it shows | Could support | Status |
| --- | --- | --- | --- | --- | --- |
| IVF Decision Support Tool | Research to Innovation Hatchery wins award (UoA) | 25 Aug 2026 | Names Misaghi and Cree as winners with the IVF decision tool | Team identity only | No rung change |
| IVF Decision Support Tool | WyldBloom product and team; CIE internship page | Undated | Clinic software in the same area, overlapping people; intern tasks list IVF clinics | Buyer route, customer discovery | **Lead**: entity link not confirmed by a dated source |
| Deployable Space Optics | SmallSat Europe 2026 abstract | 28 May 2026 | Second-generation baffle for Vyoma's microsatellites, Vyoma COO co-author | Partnerships rung 1 (already held). Rung 2 would need a committed delivery pathway | No rung change |
| Deployable Space Optics | Deployable Dynamics site | Undated | Overlapping people, related baffle offering | Team, readiness | **Lead** |
| Deployable Space Optics | **New:** "Satellite 'duck' will help to track crowded skies" (UoA) | 16 Jul 2026 | Space Institute tracking satellite | None assigned | **Lead**: not linked to this venture by the page as summarised; not read in full |
| Pollsport (NextPlay) | Innovation recognised at UoA Blues Awards | 14 Oct 2026 | **Explicitly links NextPlay to Pollsport**, the 2025 prize and Venture Lab | Name continuity | **Confirmed** for the December snapshot. The rename is no longer a lead |
| Pollsport (NextPlay) | KiwiNet 2026 finalists (team member profile) | Undated (observed by the ledger) | Reports 2025 live-streamer trials | Readiness rung 3 "Product tested in intended setting"; customer validation rung 2 "Outside users tested the product" | **Weak**: team's own account on an undated page; no dates or metrics |
| Pollsport (NextPlay) | NextPlay app listing (Google Play) | Undated; observed 3 Dec 2026 | Public app listed | Readiness rung 2 at least | Usable as an observed, undated page |
| Pollsport (NextPlay) | NextPlay product site | Undated | Current product description | Possibly differentiation rung 1 | **Not read this session**; follow-up |
| Scentsation | Supermarket News | 27 Oct 2026 | Repeats the award story | Nothing new | No rung change |
| Scentsation | **New:** AUT "Dollars and Scents" study | Repository date June 2024 | Herbal scent field test in NZ supermarkets | Problem significance for the category, not for this venture | **Lead**: no source links it to Scentsation |
| Tango | Snoring solution leads ABI awards success (UoA) | 28 Oct 2026 | Team reports ongoing prototype iteration | Readiness rung 2 is possible, but the page reports iteration, not a demonstration | Kept at rung 1; owner question |
| Automated Breast MRI Reporting | Registration study (arXiv) | 24 Sep 2023 | Related component, overlapping researchers | Not product-level | No rung change |
| Automated Breast MRI Reporting | Breast GPS research grant (UoA) | 30 Sep 2026 | Related project, different name | None | Not assigned |

Searched and not found (4 Dec 2026): a dated page naming NextPlay or Pollsport outside the
university and KiwiNet; a Scentsation store pilot or sales result; a Tango performance or trial
result; a Deployable Dynamics qualification campaign or contract; a WyldBloom clinic adoption;
any product launch for Automated Breast MRI Reporting.

## R3. Proposed ratings for the December project

Venture criteria: award-day ratings carry forward, because their sources are still dated before
the snapshot. Changes come only from R2. Sector criteria use the R1 bands. "P" marks a
provisional rung that rests on a source not read on its page in this session. Rungs count from
1, the lowest.

| Criterion | IVF Decision Support Tool | Deployable Space Optics | Pollsport (NextPlay) | Scentsation | Tango | Automated Breast MRI Reporting |
| --- | --- | --- | --- | --- | --- | --- |
| Founder–problem expertise | 2 (award day) | 2 (award day) | open | 2 (award day) | 1 (award day) | 2 (award day) |
| Team coverage | 2 | 2 | 2 | 1 | 1 | 1 |
| Problem significance | 1 | 1 | 1 | 1 | 1 | 1 |
| Solution viability and readiness | 2 | 2 | **3** (KiwiNet, weak) | 1 | 1 | 1 |
| Differentiation and defensibility | 1 | 1 | open | 1 | 1 | 1 |
| Buyer and route to market | 1 | 1 | 1 | 1 | 1 | 1 |
| Addressable market and growth | open | open | open | open | open | open |
| Customer validation | open | open | **2** (KiwiNet, weak) | open | open | open |
| Milestone delivery | open | open | open | open | open | open |
| Strategic partnerships | 1 | 1 | open | open | open | open |
| **Segment size** | 1 | 2 | 1 | open | 1 | 1 |
| **Segment growth** | 2 | 2 | 2 | open | 2 | 3 |
| **Funding climate** | 1 | 3 | 3 | open | open | 1 |
| **Path-to-market burden** | open | 1 P | 2 | 2 P | 2 P | 1 P |

Consequences to note before Phase B:

1. **No sector criterion survives the all-winners rule as proposed.** Size and growth are open for
   Scentsation (one verified source), funding is open for Scentsation and Tango (no report), and
   path to market is open for IVF Decision Support Tool (classification not established). Under
   the PR #35 rule, the December all-winners view would keep only the same four venture criteria.
2. The **lower-band rule plus narrow segments** pushes size to rung 1 for four of the six. Size then
   mostly reflects how narrowly a segment is defined, not how large the opportunity is.
3. "Addressable market and growth" (a venture criterion: did the team quantify its segment) stays
   open. Filling it from R1 would count the same evidence twice.

## Source quality notes by sector

- **IVF:** size and growth rest on three market-research pages that agree on the band (low
  quality, but consistent). Funding rests on proxies broader than fertility AI, and they disagree.
  No regulator page on embryo-AI classification was read.
- **Space:** strongest sector. Three sizing pages agree, and Seraphim's VC tracker gives a clear
  rising signal. The regulator text (MBIE, the Act) could not be fetched.
- **Pollsport:** sizing varies tenfold with the definition (US$0.68bn to US$34bn). The regulator
  pages (DIA) were read, but the rubric does not clearly place promotion rules.
- **Scentsation:** weakest. One verified sizing page, no funding report, no regulator page read.
- **Tango:** two anti-snoring sources straddle the US$1bn line, depending on the year. No funding
  report. US wellness guidance not read.
- **Breast MRI:** sizing and growth consistent. The funding source is an aggregator with
  inconsistencies. FDA evidence is indirect, and the TGA pages did not load.

## Five weakest sources

1. **New Market Pitch** (medical imaging AI funding): an aggregator whose method was seen only in
   a summary, with internal inconsistencies. It alone sets the Breast MRI funding rung.
2. **KiwiNet finalist profile** (Pollsport trials): undated, the team's own account, no dates or
   metrics. It drives two proposed rung increases.
3. **PW Consulting** (scent marketing size and growth): a single verified market-research page
   with undisclosed methods. Not enough on its own under the brief.
4. **SVB women's health via BioPharma Dive** (IVF funding): much broader than fertility AI, and it
   decides the lower band against a rising digital-health signal.
5. **Regulator pages not read in session** (TGA, MBIE and FDA wellness guidance): three path-to-
   market rungs are provisional because their primary text did not load.

## Not found

- Funding comparisons for scent marketing and for sleep or snoring devices.
- A fertility-only or embryo-AI-only funding comparison. The PitchBook femtech snapshot returned
  HTTP 403.
- A breast-MRI-only market size, and a space-debris-monitoring-only market size.
- A regulator statement on whether embryo-selection decision support is a medical device in
  Australia or the US.
- Australian or first-export-market rules for prize promotions and for scent products.
