# User Investment Framework

Bobby's long/short framework, copied from the idea-generator skill (references/framework.md) on 2026-12-12. Use it to set the implied rating, frame the variant view and judge whether the deep dive found a rate of change the market is missing.

## Refresh

When Bobby says "refresh my framework": read the current idea-generator framework with `skills_manager` (action `view`, owner `private:bobby-ashkenazi`, name `idea-generator`, file `references/framework.md`), read any framework toggles on the feedback page (OpenClaw Agent Feedback `576c595f491082d689e581151461103e`: the "Idea Generator Agent" toggle and any Initiation or Deep dive toggle), and save the merged text over this file with `skills_manager_edit` (`save_skill`, name `initiation-optimized`, with the `revision` from a fresh `view` of initiation-optimized). Tell Bobby what changed. Do nothing else in that run.

---


This is Bobby's own thinking on what makes a long or a short. Classify every candidate against it. The
"Test" lines turn each tier into questions you can answer from the source material and the numbers check.
When an idea fits more than one tier, place it in the highest one it clearly earns.

## Investment criteria (apply to every idea)

- **Liquidity (hard gate):** at least **$75mm average daily traded value** (3-month average, USD). Ideas below
  this are cut from the tiers. A cut idea that is otherwise strong can appear once in Callouts, labeled
  "Below liquidity".
- **Catalysts:** ideal, not required. Always name them when they exist; say "No near-term catalyst" when not.
- **Competitive advantage:** Bobby prefers to own businesses with a durable advantage and to short businesses
  without one. It is not required. Tag every idea `Moat: durable / weak / none / unclear`.

## Longs

### Amazing Long
The core is a **big rate of change**: a meaningful positive inflection in an important business driver, large
enough to move the whole company. Steady execution does not qualify.

Qualifying patterns:
- Revenue growth accelerating meaningfully: a new product launch, a segment inflecting, or an S-curve.
- A business-model change for the better.
- A segment becoming material enough to move the whole company.
- A sudden, significant increase in relevance to customers. The product is becoming more necessary, harder to
  replace, or more valuable, and that shows up as share, content, pricing power or margins.
- Significant consolidation or thinning of the competition, giving the industry pricing power and margin upside.

**Test:** What is the driver, how big is the change, and is the exciting piece large enough to move company-level
revenue or EPS? Why is the company becoming more relevant and more valuable to its customers?

### Good Long
Either of:
1. **Identifiable earnings upside the market underestimates:**
   - A mechanism: units × content × share × ASP, plus operating leverage.
   - A change the market underestimates. Explain what expectations miss about the **magnitude, duration or
     profitability** of the opportunity, not merely why the industry is attractive.
   - Asymmetric valuation: attractive upside relative to downside, with specific developments that confirm or
     invalidate the thesis.
2. **A great business with recent weak performance** for identifiable, transient issues, at an attractive
   multiple.

**Test:** Can you write the mechanism in one line, name what consensus misses, and give the developments that
would confirm or break it? If the answer is only "the industry is attractive," it is not an idea.

### Contrarian Long
A stock that is down a lot and hated, where Bobby can see the narrative changing for the positive. It does not
have to go from bad to great. Bad to good is enough if it is hated and very cheap.

**Test:** How far is it down, how hated is it (ratings, positioning, tone of coverage), how cheap is it versus its
history and peers, and what specifically is starting to turn?

## Shorts

### Amazing Short
A **big negative rate of change**, from any of:
- Rising competitive intensity, with significant pricing and margin pressure.
- Disintermediation.
- Becoming less relevant to customers.
- Substitutes becoming available.
- Fraud.

**Test:** What is breaking, how fast, and how much of revenue or profit is exposed?

### Good Short
Any of:
- Investors think business quality is much better than it is because they are not looking at the business
  correctly.
- Earnings estimates are too high: analysts are extrapolating good times or do not understand the headwinds.
- Comps are getting much harder and the valuation has gone up a lot.

**Test:** Which number or perception is wrong, and what event will expose it?

### Contrarian Short
A business that is **absolutely loved but is not that great**.

- Loved: premium multiple versus its own history and peers, near-unanimous Buy ratings, strong momentum, crowded
  ownership.
- Not that great: mediocre returns on capital, cyclical or borrowed growth, weak or no moat, or quality the market
  misperceives.

**Test:** What makes it loved (with evidence), and what does the business actually earn or defend once you look
past the narrative?
