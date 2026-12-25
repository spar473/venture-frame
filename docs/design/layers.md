# Read, Workings and Edit: the three layers of a project

A new visitor should meet an answer, not an engineering tool. A project therefore has three layers.

| Layer | Question it answers | What is never in it |
| --- | --- | --- |
| **Read** | What should we do? | Method names, long decimals, file uploads, fold-out panels |
| **Workings** | Why does it say that? | Anything that changes the saved project |
| **Edit** | How do I change it? | Nothing is held back here |

The two start-page examples open in Read. Every other project opens in Edit, or in the layer last used in
the session. A project moves between layers without closing, so unsaved edits stay and nothing is asked.

## Addresses

`#/p/<project>/<layer>/<page>/<item>?partner=<weight profile>&from=<place>`

- The plain `#/p/<project>` still works and opens the layer last used.
- `partner` is the weight profile to look through. A link from Read into Workings carries it, and Workings
  then shows the saved method and base model under that profile, so its numbers match the page left.
- `item` is a company. `rating`, a query field, is the rating of it that a link points at.
- `from` is where Workings leads back to. Pages inside Workings share one history entry, so the browser's
  Back leaves it in one step.

## What each link opens

| In Read | In Workings |
| --- | --- |
| "See how the 66 was worked out" | **Points**: what each rating earned out of the points available |
| "See what the re-runs change" | **Re-runs**: first place, top three and usual places, for each reading and partner |
| "See that change" | **Sensitivity** on that rating, set to the weight where the change happens |
| A rating's name | **Evidence**, at that company's claims for that rating |

| "See every open question" | **Open Questions** |
| "Record or open a decision" | **Decision** |

Points and Re-runs also open for the whole shortlist. They are links of their own, not analysis tabs, and
follow the partner and scenario being viewed. A link to a rating's sources opens the example's own evidence
when none is open. It never replaces evidence already open and changes no project.

## Where the numbers come from

Python works out every value, order, group, class and count. Read uses:

- the [screening summary](screening-summary.md): order, values, classes, must-haves, the closest change, and
  attainable ranges when ratings are unknown;
- its [rank ranges](robustness-bands.md): the groups that are too close to call, and how often a company is
  first;
- `readings`, an optional part of the summary (`include_readings`): the evidence tag of every rating that
  carries weight, what it earned and what its weight allows, the same added up for each part of the
  model, how many rest on a claim marked outdated, how many are unknown, and what to ask first.

React says these in words. Its number format has one rule of its own: a value shows as a whole number out
of 100, and with one decimal when rounding would carry it over a boundary of the class Python gave it. So
0.5991 reads 59.9, not 60, below the 60 of "Look first". More decimals never separate two companies that
show one number: they are too close to call.

### What to ask first

At most three ratings per company, from two orders that already existed, one after the other:

1. ratings that would change the leader, the company's class or a rank if they were wrong, in
   [decision impact](decision-impact.md) order. When evidence is attached, only ratings with an open reason
   count (judgement only, disputed, outdated or unsupported);
2. then the Open Questions order, for its questions about a rating. Questions about a weight are for the
   partner, not the company.

Decision impact cannot run while ratings are unknown. Open Questions then puts the unknown ratings first.

### How firm is first place

The main case holds company claims fixed, which flatters the company in first place. Two sibling examples
hold the same case under other assumptions: company claims and older sources one level out
(`claims_shaken`), and every one of them one level too kind (`claims_haircut`). The page runs the ordinary
re-run service on each and shows the three shares side by side. Nothing is combined. The product
configuration says which examples belong together, and the three show only for an unchanged copy of the
case. A changed copy shows its own figure and says that company claims are held fixed.

### The recorded decision

A decision record is a file its owner keeps, not part of the project. The Decision page therefore shows
only the record opened or exported last in this session, after Python has verified it, and says so when
there is none. It gives the choice, the date, the owner, and how many assumptions and review triggers the
record lists. In a venture case the heading also says what the company was chosen for, due diligence, so
that it cannot read as an investment; the words are product configuration, and any other project says only
that the alternative was chosen. The rationale stays in the full record, in its author's words. If the model
has changed since, the page says the decision rests on an earlier version.

The main case is the exception, because it ships its own illustrative record. While its model is
unchanged, both the page and the Decision tab in Workings show that record, marked as the example's,
until another is opened or exported. The page says at once that it is an illustration, not a real decision
or investment advice.

### On other projects

- Two companies that show the same number are too close to call in the headline too, whatever the re-runs
  say.
- An unknown rating that carries no points still stops the order, because the engine does not rank an
  unfinished model. The headline counts it apart, and known values and known must-have failures stay.
- A failed re-run says so and offers to try again. It is never read as "no uncertainty is stated".

## Words

Short names, one line on each company, question wording and plain class names are product configuration
(`frontend/src/productRead.ts`). A project without them reads in its own names. Saved files, reports and
memos keep their own words.

## Checks

`frontend/e2e/read.spec.ts` opens every Read page of both start-page examples under every partner, 390 px
wide. It fails on more than 300 words, a method name or engine term, a number with three or more
decimals, a sideways scroll, a file upload or a fold-out panel.
