# Adapters — the general pattern

Six data points now: [Adria](adria.md), [Morelo](morelo.md), [Swift](swift.md),
[Sunlight](sunlight.md), [Rimor](rimor.md) and [Auto-Trail](auto-trail.md). They differ
enough that the ordering of the questions below matters more than any of the individual
answers.

## Data rules that apply to every manufacturer

These are **domain decisions, not technical ones.** They come from the NCC side, they hold
for every adapter present and future, and they were previously scattered across individual
brand surveys where the next person would not find them. Do not re-decide them per
manufacturer — if one genuinely does not fit, raise it rather than quietly diverging.

### One column, so record the base vehicle

FMLV has a single column per spec. Where a manufacturer publishes two figures for the same
measurement, record the vehicle **as standard** — not the variant with optional or bolt-on
equipment. The base figure is the honest one, and it is how vehicle specs are
conventionally quoted.

| Spec | Rule | Example |
|---|---|---|
| **Width** | **Exclude wing/door mirrors, and exclude awnings.** Where both figures are given, take the narrower body width. | Auto-Trail `Width (excl. door mirrors) 2373mm` with `(2408mm with awning)` → **2373** |
| **Berths** | **The lower figure of a range.** The higher figure is usually reached only with options. | `Sleeps 4-6` → **4**; Rimor's `4 (+1 opt)` → **4**; Sunlight's `2 - 3 OPT` → **2** |
| **Seats** | The standard figure, on the same reasoning | `Seatbelts 4-6 (inc. driver)` → **4** |
| **Dual height / weight values** | Base figure by default, but confirm per case — a *no-cost* uprate is arguably not an "extra" | `Height 3030/3106mm` → 3030; `Max. gross weight … 3500/3650kg` → 3500 |

Whenever a single number cannot express the whole truth, carry the manufacturer's **raw
published wording into the `Provenance` snippet** — a reviewer needs to see `4-6` even
though `berths` records `4`. Sunlight and Rimor already do this.

### What a manufacturer says about their own range outranks their website — until they publish again

**Two rules, and the second one bites the first.**

**A maker's word about their own range beats their site.** A site is evidence of what a
maker publishes, not of what they sell. Catalogues outlive the models in them, a page costs
nothing to leave up, and the person who told you is the person who decides.

**But a later published document outranks an earlier private word.** The requester,
9 November 2026: *"We should go with the most recent information, and if the website's
changed, then we should go with that."*

**Mini Freestyle's 442 is the worked example of both.** On 9 October 2026 they told the
requester the 442 had left the range, while it sat in their website and their catalogue.
Their word settled it and the model was held back, with the reason and the date written
into `WITHDRAWN` and narrated on every run. A month later they published a **2027 catalogue
specifying the 442 in full** and listed it on the site as `Silver 442`. That is not the
stale page the first rule is about — it is the maker publishing again, more recently and
more specifically than the email. So the 442 is collected, and `WITHDRAWN` is empty.

So when an exclusion rests on something a maker *said*, **date it, and re-read it whenever
they publish**. The email was not wrong; it was overtaken. An exclusion with a date on it
can be reviewed; one without becomes permanent by accident.

Two consequences for how an exclusion is written:

* **Write it into the adapter, with the reason and the date, and narrate it every run.**
  The evidence for dropping a model is a sentence in an email; the evidence against it is
  right there in the source. Left as a silent exclusion, the next person sees a model being
  thrown away for no visible cause and puts it back — see `malibu`'s Van Charming note for
  the same shape of problem.
* **Keep parsing it while it is held back.** Mini Freestyle's 442 was read, reconciled and
  logged with its figures on every run it was excluded from, so releasing it was deleting
  one dict entry rather than rebuilding a parse. An exclusion should cost one line to undo.

**This is not the same as recency beating arithmetic.** Where two *published figures* for
the same spec disagree, the standing rule is to take the set that **adds up** — the masses
that reconcile — rather than whichever document is newer. That still holds. This rule is
about something else: whether a model is in the range at all, which is not a figure to
check against anything and is a fact only the maker holds, so their most recent statement
of it is the best evidence there is.

The reverse case needs the same care and is more dangerous: a model **absent** from the
site that the maker still sells. That is `rolling_homes`' empty pages, where collecting
nothing would read as a withdrawal.

### An asterisked bed is not a berth

**Rule from the NCC side, 9 October 2026, found on Malibu's Relax 640 LE XR.** Where a
specification gives a bed's *dimensions* but marks the figure with an asterisk the page's
own footnote ties to optional equipment, that bed is **not part of the vehicle as standard
and does not count towards `berths`**.

Malibu's table states both:

| row | value | counts? |
|---|---|---|
| `Rear bed dimensions (mm)` | `2020 x 900 / 1890 x 1020` | **yes** — a fixed double, two berths |
| `Dimensions bed conversion seating group (mm)` | `1600 x 1145***` | **no** — the footnote reads *"in conjunction with special equipment"* |

So the Relax is a **two**-berth van, not a four. The requester: *"if you get dimensions of
a bed, but it requires with an asterisk that requires extra equipment, it's not standard...
a fixed double bed means two berths."*

This is the berth-range rule arriving by another route — the lower figure is the vehicle as
built — and it is **better evidence than a range hero**, which is marketing. Malibu's van
pages say `up to 4` sleeping berths beside `Optional: Pop-up roof family-for-4`, so the
hero and the beds agree; the beds say it in the manufacturer's own technical data.

Two things to carry to the next adapter. **Count a bed, not a row**: one fixed double is
two berths. And **the asterisk count varies by page** — Malibu use `**` on the Genius and
`***` on the Relax for the same caveat — so match a run of them rather than a particular
number.

### The summary tile is marketing; the technical table is the data

**Rule from the NCC side, 4 November 2026, found on Pilote's V630J Evidence.** Where a
page states the same quantity twice — once in the headline strip a visitor sees first, and
once in the specification table behind a click — **take the table**. The strip is written
to sell the vehicle at its best and quietly counts beds that have to be bought.

Pilote print both on the same page:

| where | says |
|---|---|
| headline tile, above the fold | `3 Sleeping berths` |
| technical table, behind `Technical information` | `Sleeping berths 2`, then `Optional sleeping places 1+2` |

The requester, seeing the tile: *"a consumer coming to this site is immediately going to
think there are 3 standard sleeping berths."* They will — and FMLV still records **2**,
because the third is the lounge bed the same table lists as optional. This is the
asterisked-bed rule and the berth-range rule arriving a third time: the vehicle as built,
not the vehicle as configured.

Checked across thirteen Pilote layouts, the tile matched the table on nine and overstated
four, every one of them an A-class, because an A-class leans on a drop-down bed sold as an
option. **An agreement on most of the range is not evidence the tile is the right source**
— it is why the disagreement is so easy to miss.

Two things to carry to the next adapter. The tile is still worth reading, because it needs
no click and a page whose popup fails to open is otherwise blank — but record *which*
source answered, so a reviewer can see when the weaker one was used. And where a technical
table splits a quantity across several rows, **the split is the answer**: Pilote's
coachbuilts give `Permanent sleeping space` and `Extra sleeping spaces` against three rows
beginning `Optional`, and summing the first two is the whole rule.

### The model page beats the standing page, because only one of them is maintained

**Rule from the NCC side, 13 November 2026, on Project Yonder.** Where a manufacturer's
own site states the same figure in two places and they disagree, **take the model page**.
The requester: *"the precedent is the model pages over FAQs, which often get left and go
out of date and stale."*

A model page sells a vehicle, so somebody revises it when the vehicle changes. An FAQ, an
"about us" page or a general terms page is written once and left, and nothing about it
announces its age. Project Yonder's three disagreements all run the same way:

| | model pages | FAQ |
|---|---|---|
| gross weight | 4.1T | 4.4T |
| price, LWB AWD | £194,775 | £169,725 OTR |
| the 140" van's name | `NOMAD` | `Freedom 4X 140" (MWB)` |

The name is what proves the direction rather than merely asserting it: Project Yonder
renamed that model in September and the FAQ still used the old name in November. Once one
figure on a page is known stale, the others on it are suspect by the same mechanism.

**This does not make a standing page worthless — it ranks it.** Where the model pages say
nothing at all, the FAQ is still the source: Project Yonder's width and height are
published only there, and are recorded from there. The rule applies where both speak.

Two consequences for an adapter. Record the conflict in the provenance so a reviewer can
see the rule being applied rather than a figure appearing from nowhere; and narrate it as
**settled by the rule**, not as an open question, or every run asks a reviewer to decide
something that was decided once.

### "Mirrors folded" is recorded; "including mirrors" never is

A common label, and it does not mean the same thing on the two body shapes:

* on a **coachbuilt**, the habitation body is around 2300 mm and overhangs the folded
  mirrors, so the figure measures the body;
* on a **panel van** it does not. A Ducato's body is about 2050 mm and its folded mirrors
  reach about 2260 mm; a Ford Tourneo Custom's is about 1986 mm against a folded 2150 mm.

**Record the mirrors-folded figure anyway, on both.** The requester's decision, 15 September
2026: *"I'm happy with a width stated on the website which also says width wing mirrors
folded as being aligned and fairly consistent with everything else. We are reflecting what
the website says about width. I don't feel comfortable with showing some measures where the
width is with wing mirrors open and some not."*

So the line that matters is **folded against extended**, not body against mirrors. Where a
source prints both — Panama give `Overall Width (inc mirrors) 2275mm` and `Overall Width
(mirrors folded) 2150mm` — take the folded one and never the other.

This reverses a shorter-lived rule that blanked a van's width when only a mirrors figure was
published. That kept FMLV's handful of body widths intact but left the column meaning two
different things, and left new vans with no width at all. Consistency with what the
manufacturer publishes won. **Expect the existing body widths to be corrected upward** —
Benimar's Benivan and Mobilvetta's Admiral are both 2050 mm in FMLV against a published
2260 mm.

> **Auto-Trail currently diverges and needs changing.** `auto_trail.py` takes the *upper*
> `Sleeps` figure, on the evidence that Auto-Trail's own `Max. No. of berths` row agrees
> with it on all 21 motorhome models. That establishes the true *maximum*, which is a
> different question from what the vehicle sleeps as standard, and the rule above governs.
> Note the upper figure is also load-bearing in that adapter's `_reconciles` self-check
> (it drops any product where `berths != stated_max_berths`), so the check must be rewired
> to compare the two published maxima with each other rather than against the recorded
> `berths`. Sunlight and Rimor already comply.

### Campervans are ordinary products with a different set of body types

A campervan needs **no special handling anywhere in the pipeline**. It is a `Motorhome`
record with the same fields, the same validation and the same required columns; FMLV's
specification criteria are identical. The only thing that differs is `body_type`, which
draws from the campervan half of `BodyType` rather than the motorhome half.

**The rule, from the NCC side, 16 August 2026.** Two independent questions, giving a 2×2:

| | No elevating roof | Elevating roof (pop-top) |
|---|---|---|
| **Standard / low roof height** | `campervan` | `campervan_elevating_roof` |
| **High top (extended roof)** | `campervan_high_top` | `campervan_high_top_elevating_roof` |

- **High top** means the roof line is *materially higher than the side windows* — visible at
  a glance in a photograph. A published height around **2680 mm** is characteristically an
  extended high top.
- **An elevating roof can sit on either body height**, which is why the fourth combination
  exists and why "has a pop-top" is not by itself enough to classify a van.

**Read it together with the base-vehicle rule above.** An elevating roof offered as a *cost
option* does not change what the vehicle is — Auto-Trail's Expedition Van lists
`Colour coded elevating pop-top roof … Cost option`, so it stays `campervan_high_top`,
while the Adventure lists the same line as `Included` and is therefore
`campervan_high_top_elevating_roof`. The word after the feature decides it.

**And silence means "option", not "standard".** Rule from the NCC side, 21 August 2026: if a
model's page does not state that the elevating roof is *included*, assume it is an option and
therefore not part of the standard specification. A pop-top is a headline selling feature —
a manufacturer fitting one as standard says so, and usually more than once — so an
unmentioned roof is a missing feature, not an undocumented one.

This is the opposite default to the missing-data rule below, and deliberately so. The
question is not "what is this vehicle's roof height?", which is unknown when unstated; it is
"does the standard specification include an elevating roof?", and *that* has a safe default,
because the base vehicle is the vehicle without the extras. Elddis is the worked example:
the CV20, CV40 and CV60 layouts mention a pop-top **zero** times and are plain high tops,
while the three CV80s say "comes with a pop-top" and get the elevating variant. FMLV held
Autoquest CV60 as `campervan_high_top_elevating_roof`; that was wrong, and the absence of
any mention is sufficient grounds to correct it.

Note the corollary: a model that prices the pop-top as an *alternative configuration* — its
own weights, its own berth count — is also offering an option, however prominently. The
three Whirlwind GTVs mention a pop-top six to eleven times each and still take the
fixed-roof body type and the fixed-roof berth count. The GTV 554 puts it in the label:

```
Overall Height Excluding Aerial: 2.61m
Overall Height Including Pop Top (If option is selected): 2.81m
```

**Which is also the rule for the height itself:** record 2610, not 2810. Where a
manufacturer publishes a second, taller figure conditional on an option, the base vehicle's
figure is the one FMLV holds — the same reasoning that takes the mirrors-excluded width and
the lower berth count. A raised pop-top is not the vehicle's height any more than an
extended awning is its width. Confirmed for Elddis on 21 August 2026, where the requester
also settled the classification: 2610 mm on a Peugeot Boxer **is** a high top, so the shared
`HIGH_TOP_ABOVE_MM = 2300` needed no adjustment — worth knowing, because 2610 sits below the
"around 2680 mm" figure quoted above and the temptation was to treat it as a plain campervan.

**Where the body height cannot be established, leave `body_type` unset** rather than
assuming a high top. The missing-data rule applies here as it does to any other field.

**And how the body is *built* is not the test — how it looks and what it measures are.**
Rule from the NCC side, 26 August 2026, on Wingamm's City Pro. That vehicle's own catalogue
says the bodywork "is not the sheet metal of the van, but a fiberglass monocoque", which by
construction makes it a coachbuilt exactly like the Oasi it sits beside; the requester
classified it `campervan_high_top` from the photograph and the copy, which calls it "a
camper live in, a van to drive" and says "the van" throughout. It is van-shaped, on van
external measures, and 2050 mm wide against the coachbuilts' 2240 mm.

So a moulded or composite body does not promote a van-shaped vehicle to a coachbuilt, and
the practical division of labour is: **whether it is a campervan is a judgement about shape
and proportions that an adapter should take as declared, while high top and elevating roof
stay derived** from the published height and the standard-fit wording. `wingamm.py`'s
`WingammProduct.body_type` is the worked example. Read the manufacturer's photograph before
reasoning from its construction paragraph — they can point opposite ways, and the picture
wins.

### Campervan or coachbuilt is decided by the body, not the silhouette

The 2×2 above answers *which* campervan. It assumes the prior question is settled, and that
question has caught this project out twice: **is it a van conversion at all?**

A campervan is a **converted van** — the donor vehicle's own body, cut about inside. A
coachbuilt has a habitation body **built onto a chassis**, whatever shape that body ends up.
So the test is what the walls are, and a manufacturer who builds them says so, because
sandwich panel is a selling point:

> *"54 mm fibreglass sandwich panels: 50 mm insulation foam core and approximately 2 mm
> fibreglass skin per side"* — Kaktus Mojave, on a Mercedes-Benz Sprinter **chassis**

That is a coachbuilt, and it stays one however van-like it looks and whatever the maker
calls it. Two places this goes wrong:

- **Expedition vehicles.** Boxy, van-proportioned, sold beside van conversions and often
  named like them. Kaktus sell the Mojave under `/vans/`, alongside two genuine conversions.
  Requester's ruling, 29 October 2026: *"technically an off-road expedition motorhome,
  rather than a panel van"* — `coach_built_low_profile`.
- **A range whose name says van.** Auto-Trail's Adventure reads as a campervan and is a
  Luton over-cab coachbuilt.

Having established it is a coachbuilt, **low profile against over-cab is a floorplan
question and never a dimension** — see the Imala, which holds both at 3060 mm. The Mojave's
two layouts both bed at the rear with no over-cab bed mentioned, which is what makes it low
profile. Its 5,000 kg plays no part: a weight no more decides coachbuilt-or-campervan than a
height decides low-profile-or-over-cab.

### Price is a guide price, so a consistent basis is preferred but not required

`rrp_pounds` is the **on-the-road price** where a manufacturer publishes one — the figure a
buyer sees and pays. Auto-Trail's price list makes this explicit, breaking out ex works
excluding VAT, VAT, ex works including VAT, and on the road; the last is what FMLV records.

**Where the basis is not published, record the price anyway.** FMLV presents this as a
*Guide Price*, not a factual RRP, so a basis that varies between manufacturers is tolerable
— and often unavoidable, since many manufacturers never state whether a figure is ex works
or on the road. Leaving the field blank because the basis is unstated serves a reader worse
than an approximate figure does. Decision from the NCC side, 16 August 2026.

The scale supports it: Auto-Trail's on-the-road premium is a flat £635, which is 0.9% of a
£69,005 motorhome, while the fixed EUR→GBP rate in `morelo.py` can drift several percent in
a year. The inconsistency being accepted here is far smaller than one already accepted.

**But record the basis in the survey document and the registry `notes` wherever it is
known.** It costs nothing, it documents the inconsistency rather than hiding it, and it
guards against a failure the guide-price framing does not cover: if a manufacturer changes
basis between runs, every one of its products shows a price change that is not a price
change. Auto-Trail moving from on-the-road to ex works would look like £635 off all 37
layouts. With the basis recorded that is diagnosable in seconds; without it, it reads as a
real price move.

**Whatever the manufacturer publishes on the page is the guide price, and it goes into
`rrp_pounds`.** Rule restated from the NCC side, 20 August 2026: the field is *labelled*
RRP, but what FMLV offers a reader is a guide price, so the published figure is taken as-is
rather than adjusted towards some notional recommended retail price.

**FMLV carries that one price in two columns, and no adapter should read the second.**
The column headings are not meaningful — the figure is neither strictly an RRP nor
strictly a minimum — and `price_min_range_pounds` holds the same figure as `rrp_pounds`
on **every product in every real export**: 179 of 179 active rows across six
manufacturers on 20 August 2026, never differing, never one blank. Its companion
`price_max_range_pounds` is blank throughout, so there is no genuine price *range* being
expressed at all.

So `price_min_range_pounds` is deliberately **out of scope** in
`config/field_guide_motorhome.csv`, and `output.build._mirror_guide_price` copies
`rrp_pounds` into it when the upload row is built. Deriving it at *output* rather than at
*collect* is the whole point: an in-scope field no adapter populates prompts the reviewer
to confirm it by hand on every matched product, and collecting it instead just replaces
that with a second, always-identical price row to accept. Neither is worth a reviewer's
attention. Mirroring at the end keeps both columns in step with whatever price they
actually approved.

**A brand with no published price gets no mirrored value.** Swift, Chausson and
Le Voyageur publish none, so both columns stay blank rather than being filled with a
figure nobody read.

**A manufacturer publishing none does not settle it — check the UK importer.** Rimor
publishes no price anywhere in the world, and its products still carry one, because its
exclusive UK importer prices every layout it sells. See [Rimor](rimor.md), which reads the
importer for the price and the range and the factory for the specifications.

### A sterling price is taken as displayed, even where it is plainly the euro figure

Settled by the requester on 15 October 2026, when Beauer forced the question.

River Motorhomes sell Beauer in the UK at **£39,990 / £74,990 / £109,990**. Beauer
themselves publish **39.990 € / 74.990 € / 109.990 €** — the same digits with the symbol
changed. Converted at the house rate the X4 would be about £34,800, so the sterling figure
is either a 15% import uplift or a number carried across without conversion.

**Record what the seller displays.** The requester: *"if that's the price they're
displaying, in pounds, even though it's actually the euros price and not converted, let's
use their pounds price. That's defendable — that's what's on their website."*

This follows from the guide-price rule above rather than competing with it: FMLV shows a
reader the figure they will meet on the seller's own site, and a converted price would
match nothing the buyer can see. **The house conversion rate applies only where there is no
sterling price at all** — it is a last resort for a brand sold from a euro price list, not
a correction to be applied to a sterling one.

**Say so in the adapter, and say it as a ruling.** A digit-for-digit coincidence looks like
a fault to anyone meeting it for the first time, so the run should put the two figures side
by side — but phrased as settled, not as a query. A note that asks a question already
answered reappears on every run forever, which is the same failure as a re-proposed figure
that was rejected once. `beauer.price_note` is the worked example.

### The house conversion rate is 1.15 euros per pound, so a euro price is divided

The rule above names "the house conversion rate" without giving it. It is **1.15 euros to
the pound**, chosen by the requester, and the unit is the thing to be careful about: the
figure is *euros per pound*, so a euro price is **divided** by it. Multiplying produces a
number about a third too large, and nothing downstream would catch it — an inflated price
is as plausible as a correct one.

It is deliberately a round, stale figure rather than a live rate. A price that moved every
time the markets did would propose a change on every run forever.

**Say what the figure is in the provenance.** A converted price is not a UK on-the-road
price: it is the manufacturer's **domestic, VAT-inclusive** price expressed in pounds, and
it excludes whatever a UK importer adds. Word it that way wherever it is emitted.

Three adapters each hold their own constant — `beauer.EUROS_PER_POUND`,
`frankia.EUR_PER_GBP_RATE` and `tab.py` — which is three places to change if the requester
ever moves it. Use the same value and the same direction, and say in the adapter that the
rate is the house one rather than this brand's.

### A side-by-side PDF table may still yield the one row you need

The standing warning about brochure spec tables is that columns cannot be recovered:
pypdf returns each row as a single text run, a row prints a value once where it spans
several columns, and every run starts at the same x so the coordinates give nothing. That
is why Rimor's catalogue was rejected for dimensions in August 2026, and it is still
right.

But the rule is per **row**, not per document. A row whose value differs for every column
carries exactly as many values as the page has columns, and position is then enough.
Rimor's `MRO (kg) 2770 2866 2714` is that row, on a page whose `Outside length (mm) 5998
5413` is not.

So where a document is the only source for a field, it is worth asking whether *that
field's* row is attributable, rather than dismissing the table. The safe shape is three
cases and no fourth:

* **values == columns** — read positionally;
* **exactly one value** — applies to every column (Rimor's Kilig 669 and 695 really do
  share an MRO);
* **anything else** — skip it, because that is the only case that can misattribute.

**Prove it against a second source before trusting it.** Rimor's catalogue was checked
against the 30 MROs the website itself had published before withdrawing the field: 30
agreed, none differed. Without that the attribution would have been plausible rather than
established, and a silently transposed column is the failure this whole warning exists
about.

### A cardinality failure is not proof that cells are missing

A row with fewer values than the page has columns is the standing signal that cells are
blank and unattributable — the reason Rimor's catalogue gives only MRO, and the reason
Eriba's bed-dimension rows are never parsed. But it has a second cause that looks
identical to a line-based reader, and the two have opposite consequences.

Eriba's `Heating type` on page 6 reported two values against five models, read as three
layouts stating no heating. They state a *longer* value, which pypdf wraps:

```
Heating type Gas heating, 3.5 kW Gas heating, 3.5 kW
Gas heating,
integrated boiler, 4
kW                              <- one cell over three lines, three times
```

Five cells, five models, perfectly attributable — just not one line at a time. So read a
cardinality failure as *"this row cannot be read the way I am reading it"* before
concluding *"this row is incomplete"*. Reading to the next known label instead of to the
end of the line distinguishes them, and it is the same technique the surrounding parser
already uses for labels that wrap.

Worth checking a neighbouring row when you suspect it: Eriba's `Warm water tank` splits
15/3 exactly as the heating row does, which confirmed the split before any of it was
trusted.

### Where a self-check cannot separate two columns, FMLV's own figures can

A cross-document self-check only distinguishes two columns when the value it checks
*differs* between them. Roller Team's check is the external length, published by the
roster, the price list and the brochure and agreeing on all twenty — but four pairs share
a chassis length within their range (T-Line 740 and 750 both 7.43m, Pegaso 740 and 745
both 7.41m, Zefiro 746 and 747 both 7.24m, Zefiro 685 and 696 both 7.45m). For those the
check passes whichever way round the two columns are read, so it proves nothing about
them.

**The baseline is the tie-breaker, and it is a good one.** FMLV's held mass in running
order matched the assigned column exactly on every ambiguous pair — 2,895/2,875,
2,935/2,925, 3,040/3,010 — which is a figure recorded from a different document in a
different season agreeing to the kilogram.

Where the masses moved this season and that confirmation is not available, look for a
**pattern** rather than a value. Roller Team's price list gives the T-Line 700 and 750 the
same on-the-road figure and the 740 a different one; FMLV independently holds the 700 and
750 at an identical price and the 740 apart. Two documents a season apart agreeing on
*which* members of a range are priced alike is the same class of evidence as a matching
mass, and it survives a price rise that would defeat a straight comparison.

This is the same instinct as the rename rule below — the baseline is evidence, not just
the thing being corrected — applied to the column assignment rather than the identity.

### The Erwin Hymer Group brands share one configurator API

Eriba, Dethleffs, Bürstner and Carado are all EHG, and all run the same configurator —
backed by a public, unauthenticated JSON API. `adapters/ehg_configurator.py` is the shared
client; a brand adapter supplies only the interpretation. Laika and Niesmann+Bischoff are
also EHG and worth checking against it when their turn comes, though neither answered on
the domain guessed for them.

```
/gb/configurator/<slug>                     -> data-config (base64) -> seriesId, brandKey
/configurator-api/brand/<brandKey>/series   -> every series the brand has ever had
/configurator-api/series/<seriesId>/models  -> layouts, drawings, technical data
```

Two things will bite anyone using it:

* **Filter the series index by `modelYear`.** It is cumulative — Bürstner's carries 44
  series back to 2023, with names reused across years — so taking a series by name alone
  collects last season's roster.
* **The series name is not the UK range.** The API is the German product structure and the
  UK sites rename freely: Bürstner's `B66 644 TD` is published as `Lyseo TD 644 G` under a
  series called `Lyseo TD`, and its `B66 644 C` under one called `Eliseo C`. Join on the
  layout, never the series.
* **Filter the index by `vehicleType` too** — see the next section for what it costs not
  to. `motorhome` and `van` are FMLV's motorhome product area; `caravan` is not.
* **`lengthOverall` is the SHIPPING length**, and the API publishes it in **centimetres**.
  Settled 26 November 2026 by matching Eriba's eighteen 2027 layouts to FMLV's own rows on
  their two masses: `lengthOverall` agrees with `shipping_length_mm` on 17 of 18,
  `heightOverall` with `height_mm` on 17 of 18, and `headroomLivingArea` with
  `headroom_mm` on all 18 — the odd one out being a layout whose masses collide with an
  earlier model year's row, not a mapping failure. Eriba's API says 506cm for a Touring
  310 where FMLV holds `shipping_length_mm=5060, internal_length_mm=3660`, so reading it
  as the internal length would overstate the habitable space by 1.4m on that one product
  alone. There is no internal or body length in the payload at all.

### One catalogue can carry two product areas, and only one field says which

**Elddis, 26 November 2026.** The motorhome adapter drives its roster off the brand's
configurator series index. Elddis added a **touring caravan** range, `Riviera`, to that
index, and five caravans were collected as motorhomes.

**Nothing in the series itself gives it away.** A caravan's `bodyType` is `null`, which is
also what an unrecognised motorhome body would be, so the adapter's "unknown body type,
left blank and narrated" path absorbed it. The API's `vehicleType` is the only field that
distinguishes them, and it was not being read.

**Every signal that something was wrong arrived as an ordinary gap:**

```
NEW RANGE: 'Riviera' is in Elddis's 2027 catalogue and not in this adapter's list
[Riviera 580 FL] WARNING: no price published, left blank
[Riviera 580 FL] WARNING: no body type proposed
[Riviera 580 FL] read: £0, 4 berth, None seats, 1800kg, 7170mm long
expected 18 layouts and collected 23
```

Each of those is a line an adapter prints routinely, and three of them have an innocent
reading. The one that cannot be read innocently is in the data: **an 1800 kg motorhome
with no travel seats is not a thing.** A caravan collected as a motorhome does not look
like a parsing failure; it looks like a manufacturer who has launched something unusual.

Two things generalise:

* **Before treating any index as the roster for one product area, find out whether it is
  one.** A brand that builds both will eventually put both in the same catalogue, and the
  day it does is not announced. Where the source states the kind — as this API does — read
  it. Where it does not, the roster needs a different source, or a guard on the figures.
* **A "new range" message is not a safe default.** Collecting an unknown range and saying
  so is right where the catalogue holds one kind of vehicle. Where it can hold two, the
  same generosity files the other kind under the wrong export. Drop what you cannot
  identify, name it, and let a person decide — which is what the adapter now does for a
  `vehicleType` that is neither motorhome, van nor caravan.

The sibling EHG brands were checked rather than assumed: Carado's 2027 index is motorhomes
and vans only; Eriba's genuinely mixes three caravan series with one van, but `eriba.py`
and `eriba_caravan.py` each drive off their own named range list rather than off the index,
so neither can reach the other's products.

### A self-check's premise is a claim about today's documents, and it can expire

**Auto-Trail, 26 November 2026.** `_reconciles` refused to emit a product whose two
published berth maxima disagreed — `Sleeps` against `Max. No. of berths` — on the evidence
that they agreed on all 21 models that stated both, so a disagreement meant two models'
blocks had been read as one. That was true when it was written and it caught a real fault.

The 2027 Adventure specification prints `Sleeps 4` with `Max. No. of berths 6` on two of
its four models, and it is not a slip — every other row in those blocks is the right
model's. They are four-berth vans that take six with the options fitted. **The check
dropped two real products the day the range went live.**

The repair is not to weaken the check but to ask which direction of disagreement can only
be an error. No vehicle sleeps more people than its maximum number of berths, so a maximum
*below* the top of `Sleeps` still drops the product; above it is ordinary and is narrated.
The check keeps its full strength against the fault it was built for and stops firing on
the manufacturer telling the truth.

So when a self-check fires on a product that looks real, **re-read the premise before
re-reading the product.** A premise of the form "these agree on all N models today" is a
statement about the documents in front of you, not a law, and a new range is exactly the
event that tests it. Record the count and the date in the docstring — as that one did —
so the next person can tell a premise from a rule.

**And say which figures failed.** Both Adventures were dropped on their berth rows under a
message naming three gross weights, all of them correct. A drop message that names a fixed
set of fields rather than the ones that actually failed sends the first investigation to
the wrong page of the document.

### Look for a drawing by what it is, not by what it is called

**Barefoot, 8 October 2026, and it is the second time this has happened.** The survey
searched the site's markup for an image whose name contained `floorplan`, `layout`, `plan`
or `diagram`, found none, and wrote into both the survey document and the adapter that
Barefoot publish no layout drawing at all. The drawing was on `/vital-statistics/` — a page
the adapter was already fetching for another figure — under the name
**`internal-model1.png`**. Nobody who names a file calls it what you are grepping for.

Search by **format and position** instead, and require both:

* **Line art is a PNG or an SVG; a photograph is a JPEG.** That one test separates a plan
  from the gallery, and without it the first photograph on a model page comes back as a
  layout.
* **Then exclude the site furniture by name.** Logos, "Made in Britain" flashes and
  warranty badges are line art too, and they sit on *every* page — so an image that passes
  the format test on one page and appears on all the others is furniture.

Discover it per run rather than writing the URL in, so the pointer only appears while a
drawing is really published, and check the whole page rather than the content area alone:
these are lazy-loaded as often as not, and the real address is in `data-src` while `src`
holds a placeholder.

**A drawing is not automatically a drawing of the product in front of you.** Barefoot
publish one for the range, and the Bothy has no washroom where the drawing plainly has
one — so the pointer is withheld for it, on the authority of the same page's bathroom row
reading *"(n/a in Bothy)"*. Sending a reviewer to a drawing of a different vehicle is worse
than sending them nowhere, because nothing downstream will catch it.

This is the roster lesson applied to assets: **an absence you cannot explain is a gap in
the search.** Eriba's configurator, immediately below, is the same mistake reached by a
different route.

### A flipbook is a PDF wearing a costume

Globe-Traveller, 30 October 2026. Their catalogue and price list are "published" only as
page-turning web viewers — `public.globe-traveller.eu/books/<id>/#p=1` — which look like
the end of the road: fetching that path redirects to the home page, the pages render client
side, and the page images are hashed `.webp` files that would need OCR.

**The original PDF was three plain fetches away.** These viewers are FlipHTML5, and its
config file names the source document:

    /books/<id>/index.html            the directory redirects; the file does not
    /books/<id>/javascript/config.js  50-60 KB, holding pageCount, title, and:
    "downloadconfig":{"pdf":{"isOriginPath":true,
      "url":"https://fliphtml5.com/api/download/download-file?bookId=<n>&type=1"}}

That URL returns `%PDF-1.4` with its text layer intact. `isOriginPath: true` is the viewer
saying the file behind it is the publisher's own upload rather than a re-render.

So when a brand's documents are behind a flipbook, **look for the viewer's config before
concluding the text is unreachable**, and before reaching for a browser or OCR. The hosts
differ — FlipHTML5, Heyzine (WildAx), Publuu, FlippingBook, Issuu — but the shape is the
same: a small JSON or JS manifest beside the viewer, naming a page count, a title and often
a download URL.

### But that PDF may not be the document on the screen

**Corrected 30 October 2026, the same day it was written, after the requester read the
live viewer and found it said something else entirely.** The key is in the config, spelled
out:

    "downloadconfig":{"pdf":{"isOriginPath":true, …, "type":"originalFiles"}}

`originalFiles` means **the file first uploaded**, not the pages being displayed. A
publisher who replaces a book's contents — a new edition, a different market — leaves the
superseded upload sitting behind that download link, and nothing in the viewer says so.

Globe-Traveller's price list is the worked example, and the difference was not subtle. The
book is titled *"UK … Pricelist"*; the pages on screen are **sterling, right-hand drive,
on the road, VAT at 20% included**; and the PDF behind the download link is the **euro,
ex-VAT, ex-works** edition, with zero pound signs in it. Reading the download and
reporting on it produced a confident and wholly wrong conclusion — that the brand had no
usable price and could not be built.

So the rule has two halves, and the second matters more:

1. Look for the config; it often hands over a real PDF with its text layer, which turns a
   hand-typed constant into something a run can re-read.
2. **Then check that PDF against the live pages before trusting a word of it.** A page
   number, a currency symbol, a column heading — one spot-check is enough. If the two
   disagree, the screen wins and the download is a previous edition.

`isOriginPath: false`, or a `type` other than `originalFiles`, is the reassuring case. On
FlipHTML5 the other `type=` values return the string `NOT_DOWNLOAD`, so there is no second
URL to try: when the original is stale the displayed pages are hashed `.webp` images whose
filenames sit in an obfuscated `fliphtml5_pages` blob, and the practical route is to ask
the brand for the document rather than to decode it.

**Page count is no help, so do not reach for it.** Checked on the Globe-Traveller pair
30 October 2026: the superseded euro price list and the UK one the viewer displays are
*both* eight pages, and the config's `pageCount` agrees with each. A replacement edition
of a document is usually the same document re-set, so its structure matches. The spot-check
has to be on **content** — a currency symbol, a column heading, a price — and one is enough.

The reassuring case is a title that cannot contradict anything. Globe-Traveller's catalogue
download passes because its own cover reads `2026/2027 EN` against a viewer titled
*"EN Globe-Traveller Catalogue 2026/2027"*, and it claims no market it might have lost. The
price list gave itself away by being titled *"UK … Pricelist"* while its first page read
*"Prices in euros … UE ex. VAT"*.

Two further cautions:

- **A download URL is not permission to republish.** Fetch it as the adapter's source and
  snapshot it like any other document; do not commit the PDF into the repo.
- **Check the text layer before celebrating.** A flipbook built from scanned pages yields a
  PDF with no text, and then it really is OCR or nothing.

### A configurator is a data source, not a dead end

A "needs JavaScript" page is not the same as unreachable data. Eriba's configurator renders
nothing server-side, so searching its HTML for a layout or a drawing finds neither, and the
survey concluded that Touring had no floorplan anywhere on the site and that the
configurator offered no per-layout link. Both were wrong, and the requester disproved them
by clicking through it.

Two steps got the whole of it without a browser:

* **The mount point's own config.** Eriba's `<div id="configurator" data-config='…'>` holds
  base64 JSON with the `seriesId` the API is keyed on. Configurators are built this way as
  a rule — the page hands its JavaScript the parameters, and those parameters are in the
  served HTML even when nothing else is.
* **The endpoint table in the bundle.** Grepping the configurator JS for `"/…api…"` turned
  up `fetchModels: "/configurator-api/series/{seriesId}/models"` verbatim. Public,
  unauthenticated, plain JSON.

What it yielded is the point: a per-layout URL and drawing for every layout, `bed_types`
and `sleeping_area` as *structured* records (`bedType`, `installedIn`, `isOptional`) rather
than prose to be parsed, and an independent republication of the berth count and both
masses. That last one matters most — it corroborated the adapter's positional reading of a
columnar price list, which is the fragile thing it does.

So before recording a field as unobtainable, or a pointer as the best available compromise,
check whether the interactive part of the site is fed by an API. And when a reviewer says a
page does something your notes say it cannot, believe the reviewer: they are looking at it.

### A site that publishes nothing may be publishing everything, inside its own payload

A modern CMS-driven site ships its whole content tree to the browser as JSON and renders
it client- or server-side from there. Project Yonder's is Remix over Storyblok, and every
page carries the lot in `window.__remixContext`. What looks on screen like a styled
graphic with no markup worth parsing arrives as a typed record:

```json
{"big_text": "4.1T", "small_text": "GVW", "component": "callout_spec"}
```

Two consequences, both of which change what a survey concludes.

**A page can publish text that never renders.** Project Yonder's FAQ answers sit in
collapsed accordions written into the DOM only on a click, so anything reading the
rendered page finds fifteen questions and no answers — and that page is the only place on
their whole site where a width or a height appears. The survey very nearly recorded "no
dimensions published" on the strength of a rendered read.

**And the payload is a better source than the markup even where both work**, because a
label survives a redesign and a CSS class does not. Read the tile by its `small_text`,
never by its position: Project Yonder's Freedom 4X carries eight tiles in two groups and
its Nomad carries four, so the fourth tile is the gross weight on one page and something
else on another.

**So before concluding a site has no specifications, look for the payload.** `grep` the
served HTML for `__remixContext`, `__NEXT_DATA__`, `__NUXT__`, `__sveltekit`, or a
`<script type="application/json">` block. `json.JSONDecoder().raw_decode` reads the object
out from the assignment onwards without needing to find its end. None of this needs a
browser, and reaching for `BrowserFetcher` first would have hidden it.

### A one-layout range's leaflet is a spec sheet, not marketing

The reason brochure tables are hard is that they put layouts side by side. A range with
**one** layout has nothing to put side by side, so its leaflet prints one value per row
and the whole difficulty disappears.

That is worth knowing because the product with no model page is often exactly the odd
one-off that gets its own range: Rimor gives the Van 238 a marketing page with no spec
table, and its leaflet turned out to carry every figure FMLV asks for — MTPLM, MRO,
dimensions in exact millimetres, certified seats, berths split into fixed and made-up.
Four sibling leaflets for multi-layout ranges carry no technical table at all.

So when a layout has no page of its own, check the range's own documents before recording
it as unspecifiable. Two cautions:

* **Read the layout name out of the document and check it against the one you are joining
  to.** A leaflet is a range document: if the manufacturer adds a second model, the file
  at that URL becomes a different vehicle's data sheet, and handing the first one someone
  else's weights is a silent, plausible-looking error.
* **Say in the provenance which document it was.** The link opens a PDF, and a reviewer
  who clicked expecting a model page needs to know what they are looking at.

### Payload is arithmetic, so it is checkable even when nothing was published

`mh_payload_kilograms` is MTPLM minus MRO. That means a payload can be checked against
the other two whether or not the manufacturer published anything this run — and where it
disagrees, the pipeline proposes the derived figure rather than only warning about it.

Rimor's Horus 38 is the case that prompted it: FMLV holds MRO 2624, MTPLM 3500 and
payload 676, which is 200kg out, and Rimor withdrew MRO from its site the day after
publishing it. So nothing was read, both masses were carried over from FMLV, and the
mismatch had been reaching the issues file as a `payload_mismatch` warning *after* the
upload was generated. The requester, 7 September 2026: *"even though you have no source to
prove what the actual MRO and MTPLM are, you've simply carried it over from FMLV"* — the
figures are still the figures, and the arithmetic still holds.

This covers the **automatic variant too**, on the same reasoning: it has no MTPLM of its
own — the same chassis with a different gearbox — so `automatic.payload_kilograms`
derives from the one `mtplm_kilograms` and its own MRO. Horus 38 and 40, Kilig 77 Plus,
Sailer 69 and Sarus 66 Plus were all out there as well.

**The arithmetic also wins over a published payload that is smaller than it.** Le Voyageur
is the case (10 September 2026): its 2027 handbook prints MAM, MRO and payload for all 18
layouts, and on the eight Héritage models the printed payload is *always lower* than
MAM − MRO — by 85, 105, 165, 185, 355 and 365 kg, with only two reconciling. The Eterna
range, in the same document, reconciles on seven of eight.

The requester's ruling: *"what some manufacturers do is have two payloads, of personal
effects and an optional equipment split. However, I think we have to stick to our rule,
and we won't divide it into two... I would suggest that we use the calculation for payload
because the MRO is real, the MTPLM is real, and we can reasonably use the difference."*

So a printed payload that undershoots the arithmetic is read as **one fraction of a split
the document does not label**, and the derived figure is recorded. This is the mirror of
the caravan rule further down — there a single published figure may be the *total* where
FMLV expects a half; here it may be a *half* where FMLV expects the total — and both
resolve the same way, because MTPLM and MRO are the published masses and their difference
is the capacity. **Do not populate two payload columns to make a printed figure fit**, and
do not distrust the two masses because a third number disagrees with them.

Only the motorhome fields work this way. Caravans keep the exception below.

`store.changes._derived_payload_proposals` takes each mass from the site where the adapter
found one and from FMLV where it did not, which is what the upload row will actually hold,
and says which in the snippet. It stands down in three cases:

* **the adapter already proposed a payload** — it does the same arithmetic itself, so its
  figure, with its real source, wins;
* **the arithmetic already agrees** — nothing to say;
* **caravans** — `personal_effects_payload_kilograms` is *not* MTPLM minus MRO but the
  personal-effects half of a split, and one published figure may be the total. Deriving it would be wrong.

### A gross weight offered as a choice still yields an MTPLM, through the payload

A manufacturer who sells one shell on two chassis often prints the gross weight as a
choice rather than a figure — Itineo's technical guide gives `LIGHT: 3.5 T / 3.65 T` and
`HEAVY: 4.4 T` on one row spanning all ten models. There is no column to read a per-model
MTPLM from, and the first instinct is to record nothing.

**Record the arithmetic instead.** `MIRO + payload` *is* the MTPLM — that is what a
payload means — and a manufacturer who prints both rows has published it without saying
so. The derivation is safe when two conditions hold:

1. **The sum lands on one of the published gross weights.** If it lands nowhere, a row was
   misread, and a misread MTPLM is exactly the plausible wrong number nothing downstream
   catches. Emit nothing.
2. **The tonnage it lands on is the base one.** It almost always is, because a payload is
   quoted against the chassis the price is quoted against. Itineo's ten all sum to exactly
   3,500 kg — the light figure — which is both the check and the proof that the light
   chassis is what the rest of the row describes. The heavy chassis is an upgrade, and the
   base-vehicle rule above sends us to the base one anyway.

Ten independent subtractions agreeing to the kilogram is as good as published arithmetic
gets, and far better evidence than a single stated figure would be. `itineo._derived_mtplm`
is the implementation; the provenance it writes names both source rows and says the figure
was derived, so a reviewer is never shown a number dressed up as something it was not.

**Say "derived" in the provenance, always.** The difference between a figure a
manufacturer printed and a figure we computed from two they printed matters to whoever has
to defend it later, and it costs one word.

### One published mass, qualified, is still the mass to record

Settled by the requester on 15 October 2026, when Beauer forced the question.

Beauer publish a single mass per model — *"Weight of the fully equipped trailer"* — and
footnote it *"depending on the options selected"*. That reads like the optioned figure the
base-vehicle rule exists to refuse.

**It is recorded anyway.** The requester: *"the MRO is supposed to be the weight as it
comes out of the factory, so I think I'm going to have to quote what they quote and hope
that it is effectively the caravan with beds and equipment in it but perhaps not all the
optional extras … at least it mirrors what they say."*

The distinction from the base-vehicle rule is **how many figures are published**. That rule
chooses between two: a base and an optioned variant, and it takes the base. Where a
manufacturer publishes only one, there is nothing to choose — and the alternatives are both
worse than a qualified figure. Leaving the field blank loses a mass the manufacturer does
publish; adjusting it downwards invents a number nobody published and that no buyer can
check against the brochure.

**So mirror the manufacturer and say so in the provenance**, naming the qualification in
their own words. A reviewer can then see exactly what was recorded and on what basis, which
is the thing that makes it defendable.

### To withhold a mass, clear the value — not just its provenance

Because that derivation reads **the masses the product carries**, not the fields the
adapter chose to provenance, an adapter that wants to propose nothing has to leave
`mtplm_kilograms` and `mro_kilograms` unset. Recording them and omitting their provenance
still yields a payload proposal, sourced to the pipeline rather than to the adapter.

`wildax.py` is the worked example, 23 September 2026. Its self-check is the published
payload against MTPLM minus MRO, and three of eighteen models fail it — one of the three
figures is a typo and nothing on the page says which. Withholding the provenance alone
still proposed `442 → 438` on the Constellation 3 XL, off the back of a `3496` MTPLM
that should read 3500, overwriting a figure FMLV already had right. Clearing the values
raises the no-op "in-scope field not found this run" row instead, which preserves all
three.

The general rule, and it applies to every field the pipeline can derive: **emitting
nothing means holding no value, not hiding one.**

### The importer's word beats the importer's website

The rule above gives the UK importer authority over what the range is. That authority is
**the importer**, not the importer's website, and the two can disagree — the website
being the slower of the two, because somebody has to update it.

Cara Motorhomes, 12 November 2026, their General Manager to the NCC directory:

> *"There are 2 new models within the Robeta range for 2027, Hercules and Ananya."*

Their website listed six that day, and listed six the day after. The adapter had been
right to leave both out until then, on exactly the right grounds — no UK seller listed
them — and was wrong to go on doing so the moment the seller said otherwise.

**So an email, a price list or a phone call from the importer settles the range, and a
website that has not caught up is not evidence against it.** The corollary matters as
much: it settles the *range*, not the *numbers*. The models are in scope; their masses and
their UK prices are still unpublished, and inventing them from a foreign-market figure
would be the usual error wearing a new hat.

**Record the claim and its date where the adapter can be read**, because a roster entry
with no provenance is indistinguishable from a guess six months later. `robeta._Model`'s
`on_cara` field carries the email and the date in its own docstring.

One practical consequence: **do not build the roster check so that it silently passes.**
Robeta's run narrates, every time, that Cara have no range page for these two and names
the URL to watch — so the day a page appears, with a price and three masses on it, the
run says so rather than quietly improving.

### A filtered roster needs a check on what the filter threw away

Where the roster comes from a source you **narrow** — a sitemap filtered to known URL
shapes, an index filtered to known paths — the filter is a silent failure waiting to
happen. Nothing errors, nothing is dropped with a warning, and the run simply collects
fewer products than exist while looking entirely healthy.

`auto_sleepers.py` cost four products this way, 25 September 2026. Its sitemap **is** the
roster, complete and accurate, and the adapter matched
`/<body>/<fiat|fiat-active|mercedes>/<slug>`. Auto-Sleepers launched their LXV line under
`/motorhomes/lxv/` and `/campervans/lxv-campervans/`, and Broadway EL LXV, Broadway IB LXV,
Warwick XL LXV and Kingham LXV were never seen. It went unnoticed for weeks and was found
by a mailshot, not by a run.

So an adapter that filters a roster **reports what its filter excluded**, in the shape the
excluded thing would have taken. `auto_sleepers.unknown_segments` is the worked example:
every `/<body>/<segment>/<slug>` URL under a segment the roster does not know is named in
the run, with what to do about it.

This is the same instinct as the product-count check that `docs/adapters/README.md` asks
for in stage 1.5 — know the number you expect — but it applies where no published count
exists. Where one does, assert it: Carthago's nine range pages state their own `Floor
plans` counts, and Malibu's A-Class page claims `19 layouts`.

### What makes two vehicles two products

Settled by the requester on 23 September 2026, when Carthago forced the question.

**A different base vehicle is a different product.** One layout sold on a Fiat and on a
Mercedes has two prices, two masses, two lengths and two FMLV rows, and the chassis is part
of a product's identity everywhere the pipeline handles it — `_dedupe_baseline`,
`diff.matching`, `store.products` and the `product` table's unique key. The requester:
*"it is becoming more common that there are two models, one say Fiat and one say Mercedes
with the same model number … if the base vehicle is different then it is a different
vehicle"*.

**A different trim or option package is not.** *"I'm not sure that is a different model. I
think that's the same model. Otherwise we would have to accommodate every combination of
extra as a different model."* An inclusive pack, a comfort bundle or a set of options
bought together does not make a second product, however much it moves the price — record
the base vehicle, which is the settled rule anyway. Sun Living's all-inclusive pack and
Campod's chassis dropdown are the worked examples.

**Unless the package carries a name of its own.** *"The only exception would be if that
extra package comes with a different name to it, like Special or Anniversary version —
then it's got a different name, it's a different model."* A named edition is a product; an
unnamed bundle is an option.

Carthago sits on the right side of that line twice over: its `lightweight 3.5 t` and
`comfort 4.2 t` are named, are different weight classes with different homologated masses,
and FMLV already holds them as separate models.

**Two brands are documented exceptions, and the exception is decided by the brand's own
baseline, not by an adapter's preference.**

**T@B** (19 September 2026) derives the payload after all, because all 23 rows of its
export hold `personal_effects_payload_kilograms` *exactly* equal to MTPLM minus MRO with
`optional_equipment_payload_kilograms` empty on every one — so for that brand FMLV plainly
uses the arithmetic. What forced the question is that T@B publishes a `Maximum payload`
assuming full gas bottles and a full water tank: 57kg on the 320 against an arithmetic
147, the same homologation trap `knaus.py` and `weinsberg.py` record for the rest of the
Knaus Tabbert group.

**Adria** (21 September 2026) is the same shape, which is what makes the pattern worth
naming: all 11 live caravan rows hold the arithmetic remainder with the optional-equipment
column empty, and its PDFs publish a `Max loading weight` that deducts an option pack —
161kg on the Alpina Rio Grande where FMLV holds 215.

So the recurring situation is a manufacturer publishing *a* payload that is not FMLV's,
and a baseline that plainly uses the arithmetic. **Before deriving a caravan payload,
check the brand's own baseline the same way**: if every row already equals MTPLM minus MRO
and the optional-equipment column is empty, deriving it matches what FMLV does. The
general rule still holds for every other caravan brand surveyed, where the published
figure really is one half of a split.

Each is gated by `was_previously_rejected` like any other proposal, and suppresses the
confirm-or-replace row for its own field, so a reviewer never sees "the existing figure
is wrong" directly above "confirm the existing figure".

### A figure that could not be found must be visible, and must never be inherited

Where a manufacturer normally publishes a spec and it is **absent for a particular model**,
the run must say so and the upload must leave it **blank**. Never carry the previously held
value forward on the assumption it is still correct: once it is in FMLV, an inherited
figure is indistinguishable from a confirmed one, and stale data presented as current is
worse than an obvious gap a human can chase.

This does **not** mean deleting figures a manufacturer never publishes at all — Morelo
publishes no berths, Swift and Rimor no prices. Those stay as they are. The rule is about
gaps *within* the data we do collect.

**Not yet implemented.** Two things stand in the way, and they are worth understanding
before relying on this:

- `diff/compare.py` iterates only `extracted.provenance`, so a field the adapter did not
  find is never compared and never proposed.
- `output/build.py` builds the upload from the baseline row and applies approved changes
  on top, so an un-proposed field keeps its old value.

Fixing it means separating two cases the model currently conflates: **"never attempted"**
(Adria's adapter never looks at the ~40 layout flags, and those must keep their baseline
values — this is why the present design exists) versus **"attempted and not found"** (the
weight was searched for and is absent). Only the second should propose a blank. New
products already behave correctly, since there is no baseline to inherit from, and
`validation.py` flags the blank as `missing_required` — but only for a field the adapter
attempted at all; see [A field is only real if it has provenance](#a-field-is-only-real-if-it-has-provenance)
for the third case, which is silent.

### A published figure can be wrong, and once accepted it stops being shown

The rule above covers a figure that is **absent**. This one covers a figure that is
**present and wrong** — the harder case, because nothing in the pipeline is suspicious of
it. An adapter that reads its source faithfully will propose it, a reviewer with no
sibling figure in front of them will accept it, and from then on the baseline and the site
agree. `diff/compare.py` then reports the field as verified-unchanged on every subsequent
run, which is exactly when a reviewer stops being shown it. **A wrong figure is loudest on
the run that introduces it and silent forever after**, so the check has to sit on that
first run or it may as well not exist.

Bailey's Endeavour B65 page is the worked example (4 September 2026). It publishes
`Overall Body Length: 1.951m` in both its summary block and its technical specification;
a comparison table further down that same page gives the truth, 5.980m. A 1.9m campervan
reached FMLV in the 20 August upload and then went quiet — the field was reported as
verified-unchanged on the next run, alongside 281 genuinely-confirmed ones.

**So a dimension gets a plausibility floor in `validation.py`, not in the adapter.**
`MIN_PLAUSIBLE_LENGTH_MM = 4000` flags anything shorter as an `error`, which makes
`generate_upload` report `has_errors` and points the review app's banner at the issues
file instead of announcing a clean CSV. Three things about the shape of that check are
deliberate and worth copying for the next one:

- **It lives in the shared layer.** Every adapter's upload passes through `validation.py`,
  and a mis-keyed dimension is nobody's brand-specific quirk. The one adapter whose source
  happened to be wrong is the wrong place for it.
- **It highlights rather than blocks.** Per `validation.py`'s own docstring, problems are
  reported as data — a reviewer who has checked a figure and stands by it must not be
  stuck. The requester's condition (4 September 2026) was that such a figure "should not
  be accepted without being highlighted", which is a bar on silence, not on the upload.
- **It is a floor, not a range.** The longest products here are 8.1m Autographs, but
  nothing rules out a longer one arriving legitimately, so no upper bound is imposed. A
  bound you cannot justify from the data becomes a false positive a reviewer learns to
  click past.

**A cross-check inside the source is better than a floor when the source offers one, but
check how often it really does.** Bailey's comparison table would have caught B65 exactly,
and it was rejected as an automatic check for one reason: it appears on only 3 of the 22
model pages. A check that fires on an eighth of the roster reads as reliable and is not.

### A product with only one name carries it twice, because Nova will not take a blank

Some manufacturers give a product a single name and no variant: Auto-Sleepers' **Air**,
Hymer's **Grand Canyon**, Freedom's **Sunseeker**. FMLV has three name columns — brand,
range and model — and **Nova rejects an upload that leaves any of them empty**, so the one
name goes in twice and the row reads `Air / Air`.

**This is the convention, not a defect in the data.** Counted across every export on disk,
7 October 2026: **27 unarchived rows repeat the range as the model**, across Auto-Sleepers,
Hymer, Wingamm, Wildax, Westfalia, Visiontech and Moto-Trek — and **not one row anywhere
leaves the model blank**. So an adapter facing a single-named product repeats the name
rather than inventing a variant from a strapline or a layout code, and rather than leaving
a column empty that the upload would bounce.

The requester explained it on 7 October 2026: *"every model must have a brand name, a
range name and a model name and sometimes they don't … if I leave it blank then Nova
rejects the upload. We normally upload them with the duplicate naming, and then once it's
uploaded we change the display name manually in Nova."*

Two things follow:

- **The duplication is never shown to a consumer.** The display name is corrected by hand
  in Nova after the upload, so `Air / Air` is a storage shape, not what the site reads.
  Do not "fix" it by shortening one of the columns, and do not treat it as a rename
  waiting to be proposed.
- **It is a known rough edge, not a settled design.** The requester would change the
  blank-field rule if Nova allowed it. If that changes, this convention goes with it.

**Where FMLV holds an invented variant that the manufacturer has dropped, propose the
duplicate.** Freedom's Sunseeker was `Sunseeker / Classic` from an earlier range name the
site no longer uses anywhere; the correction to `Sunseeker / Sunseeker` scores exactly
0.500 against the row it corrects — the default threshold itself — so declare it in
`RENAMED_MODELS` or it may arrive as a new product beside a disappearance notice for the
row it was meant to fix. See [`freedom.md`](freedom.md).

### Spell the base vehicle FMLV's way, not the manufacturer's

`base_vehicle_manufacturer` is compared against FMLV's own stored string, so the spelling
decides whether a run confirms the field or proposes a rename. **FMLV holds `Mercedes` —
never `Mercedes-Benz`** (35 rows across Adria, Bürstner, Coachman and Moto-Trek; the
requester confirmed it 27 August 2026: "we say Mercedes not Mercedes Benz in FMLV, meaning
the same thing but shorter"). The full legal name proposes a pointless rename on every
existing product and leaves every new one inconsistent with the rest of the database.

The second rule, confirmed the same day: **`Citroën` with the diaeresis, for Chausson and
every other brand.** Chausson reads its make from a CSS class (`porteur picto citroen`),
which cannot carry the accent, so nothing but an explicit mapping can recover it.

**Match the source's spelling, then record FMLV's — and do it in one place.**
`base.fmlv_base_vehicle` holds the whole mapping and every adapter routes its make
through it, so the decision is made once rather than thirteen times. That is precisely
what went wrong: four adapters each picked a spelling locally, and every choice was
reasonable in isolation. An unrecognised make passes through **unchanged rather than
blanked** — a chassis nobody has met yet is likelier than a parse error, and this is a
`schema.REQUIRED` field.

The makes in the baseline exports as of August 2026 are `Fiat`, `Peugeot`, `Ford`,
`Mercedes`, `Citroën`, `Renault`, `MAN` and `IVECO`. Add a new spelling to the map, not to
an adapter.

`tests/adapters/test_registry_wiring.py` asserts the mapping and, separately, that **no
adapter setting `base_vehicle_manufacturer` bypasses the helper** — so a new adapter
picking its own spelling fails a test rather than reaching a reviewer.

**Still unreconciled:** `bailey.py` once proposed `AL-KO` — a chassis maker, not a base
vehicle — which was correctly rejected and is recorded in [`bailey.md`](bailey.md). It is
deliberately *not* in the map: mapping it would legitimise it.

### A "permitted" figure is a ceiling, and the baseline is evidence

Two rules that came out of the same mistake, Bürstner 27 August 2026.

**"Permitted number of seats (including driver)" is not `mh_passenger_seats_inc_driver`.**
It is a type-approval ceiling — the manufacturer's own footnote says it is "determined by
the manufacturer in what is referred to as the type-approval procedure", and it exists to
drive the 75kg-per-passenger mass calculation. FMLV records the belted seats **fitted as
standard**. Those coincide on a conventional layout with a belted rear bench, and come
apart on a lounge layout where the belted rear seats are an equipment item: Bürstner
publish `4 - 5` for every Signature layout where FMLV holds `2` on three of four.

So the lower-figure rule for **berths** does not transfer to seats by analogy. It is safe
for berths because that row is explicitly labelled `standard / max`. Where a seats row is
labelled "permitted", the lower bound is a homologation minimum, not a fitment claim —
corroborate it before recording it, and leave the field unset (and *unregistered*) if you
cannot. See [`burstner.md`](burstner.md).

### A pair of figures is only a range if something says which end is the vehicle

Globe-Traveller, 30 October 2026. Their model pages print `No. of seats` as a plain figure
with a second in brackets, and the pair runs **both ways**:

| series | printed | records |
|---|---|---|
| Explorer | `2(3)` | **2** |
| Pathfinder, Voyager | `4(3)` | **4** |

Read as a range and resolved by the berths habit, the six Pathfinders and Voyagers would
have recorded **three seats against a stated four**. The pair is not ordered at all: the
plain figure is the fitment and the bracket is the alternative configuration, which on one
series is more seats and on the other is fewer.

What settled it was their catalogue saying so in prose, three times — *"Four travel seats
are standard, while an optional three seat configuration provides more room in the living
area"* — and, for the Explorers, the other direction: *"an optional third travel seat
available depending on the model"*.

So the rule the ceiling case states for "permitted" generalises: **`a (b)`, `a / b` and
`a - b` are notation, not meaning.** Before taking either end, find the sentence that says
which one the vehicle leaves the factory with. Where the source is silent, the field stays
unset rather than guessed — and where a second document explains the first, that is worth
more than any convention about which figure comes first.

### A priced line is not always a product, and an identical uplift proves it

Globe-Traveller again, the same day. Their UK price list has **fourteen** lines where the
website has **twelve** model pages. The two extra are `Explorer Z Bike` and
`Pathfinder Z Bike`, which read as two more models nobody had a specification for.

The prices answered it without needing anything else:

| | base | "Bike" | uplift |
|---|---|---|---|
| Explorer Z | £95,671 | £96,018 | **£347** |
| Pathfinder Z | £101,580 | £101,927 | **£347** |

**One option costs one price wherever it is fitted.** Two different vehicles — different
lengths, different layouts, £6,000 apart — separated from their siblings by the same £347
is an option line, not a product. A genuinely new model does not land on another model's
figure to the pound. The catalogue confirmed it afterwards: *"The Explorer Z and Pathfinder
Z can be ordered in Bike Version, with the garage adapted to carry two bicycles inside the
vehicle."*

So when a price list carries a line the model pages do not, **difference the prices across
the range before treating it as a product**. A constant uplift is an option; a figure that
moves with the vehicle is a model. This is the same question as "what makes two vehicles
two products", approached from the only document that prices both.

### A number drawn as a picture may still be readable, in the filename

Fleurette Florium, 29 October 2026. Their catalogue bands the seats row on four of
seventeen layouts — `4/3 selon configuration` — and footnotes it as a **maximum**, so the
ceiling rule above says leave it unset unless something corroborates it. The corroborating
figure was on their website, inside a graphic: a tile showing a number over a seat icon,
nowhere in the page's text.

It was machine-readable anyway, because the number is in the **image filename**:

    pictos-4-carte-grise-fleurette-florium-GB.png
    pictos-3-4-carte-grise-fleurette-florium-GB.png

So before concluding a figure is locked in an image, read the `src` attributes. A CMS
names picto assets after what they depict, and a brand that publishes one tile per value
has to name them distinctly. The same goes for `alt` text and `title`.

Two things made it worth trusting here rather than merely convenient:

- **It was the same field, not a lookalike.** `carte grise` is the French registration
  document, and the catalogue's own row is called `Places carte grise`. A picto that
  happened to show a number would prove nothing; one that names the same field is a second
  publication of it.
- **It was checked where the answer was already known.** Across all seventeen columns the
  picto agreed with the catalogue on every column the catalogue states plainly, and banded
  on precisely the four it bands. Corroboration that only ever appears where nothing can
  contradict it has not been tested.

**Reading it in an adapter is a separate decision from reading it once.** Here the site was
already disqualified as a specification source — its model pages mix model years without
saying so — so the figure is carried as a documented constant, re-verified at the model-year
changeover, rather than fetched every run from pages that are wrong about everything else.
See [`fleurette-florium.md`](fleurette-florium.md).

### An MTPLM can be a band, and a unit's plate sits somewhere inside it

Airstream, 14 October 2026. Their European owner's manual publishes **two** MTPLMs per
model, not one:

```
                            534      684     25IB
MASS IN RUNNING ORDER     1580kg   2165kg  2475kg
MTPLM Lower limit         1830kg   2500kg  2800kg
MTPLM Upper limit         1900kg   2920kg  3500kg
```

**Record the upper limit.** MTPLM is the *maximum* technically permissible laden mass, and
the band exists because a caravan may be plated anywhere inside it — downplating is routine
and is usually done so the outfit fits a towing licence. The lower-figure rule that governs
berths does not transfer here: a berth range is a statement about one vehicle's capacity,
whereas a mass band is a range of vehicles.

The consequence matters more than the rule. **A figure read off a specific vehicle — a
dealer's stock listing, a registered unit, anything with a plate — is a fact about that
vehicle and not about the model.** Lowdhams list the 534 at 1830kg, its band's floor, and
the 684 at 2400kg, which is *below* its band. Recorded, the second would have taken 520kg
off a live product, and nothing downstream would have questioned it: the number is
plausible, internally consistent and genuinely published.

So where an adapter's source is a dealer or a stock page, treat every mass as suspect by
default and prefer the manufacturer's own document even when it is harder to reach. Where
a band is published, it also gives a **real self-check** — place the figure against the
band and say which it is, rather than quietly dropping it. `airstream.plating_verdict` is
the worked example; a refusal that explains itself is worth far more to a reviewer than a
field that was silently never read.

### `sleeping_area_separate_childrens_area` is always blank

Rule from the NCC side, 3 September 2026: **never select it.** *"We don't use the separate
children's area field … We always leave that blank because it might be suitable for
children, but it's not a designated children's area. And to be honest, no manufacturers at
the moment specify that."*

So `sleeping_area` only ever takes `front`, `rear` or `both`. A rear bunk pair is a
sleeping area at the rear like any other, and the fourth option stays empty on every
product — it is reserved for a *designated* children's area that no manufacturer currently
declares.

**The trap is that a family layout invites it.** Weinsberg's CaraHome 600 DKG is the worked
example: the layout code literally spells it — `D` double, `K` Kinder, `G` garage — the
drawing shows two narrow rear bunks partitioned off, and the range page sells it as the
family motorhome. All of that is evidence about who sleeps there, and none of it is a
manufacturer declaring a designated children's area. Record `both` and move on.

The value stays in `SleepingArea` and in `config/field_guide_motorhome.csv` because it is
FMLV's own schema — this is a rule about what to *emit*, not a reason to delete a column.
No adapter sets `sleeping_area` at all today; it is filled by hand from the habitation
pack, so the rule belongs there as much as here.

### Count three-point belts only — a lap belt is not a travel seat

Rule from the NCC side, 3 September 2026: **`mh_passenger_seats_inc_driver` counts
three-point belted seats and nothing else.** *"Lap belts aren't safe for adults, we should
only count 3 point seat belts in our output."*

This decides a question that would otherwise recur on every European brand, because the
manufacturers publish the two separately and invite the sum. Weinsberg's CaraHome price
list prints `Three-point belts in driving direction 2 2 2` **and**
`Lap seat belts against driving direction 2 2`, so a 6-berth family alcove looks like it
seats four; on the rule it seats **two**. `weinsberg.py` reads only the three-point row and
says in the provenance why the other is refused.

Two things follow:

- **A lap-belt row is not a tie-break for an ambiguous seats figure.** It had looked like
  the resolution for CaraHome — 2 three-point plus 2 lap belts reconciling neatly with the
  6 that FMLV's baseline and the `Max. belt-secured seats` row both suggested. That
  reconciliation is exactly the trap: it makes a wrong figure look corroborated.
- **The rule is about safety, not about counting**, so it holds however the manufacturer
  labels or positions the seat. Do not reinstate a lap belt because a brand calls it a
  travel seat, prices it as one, or homologates the vehicle for the higher number.

**And when a scrape proposes changing a value FMLV already holds, treat the baseline as
evidence, not just as a target.** Several products disagreeing *the same way* is a signal
about the parse, far more often than it is several stale records. Bürstner's run proposed
`2 → 4` on five products at once; that shape was the tell, and it was missed because the
question being asked was "is the adapter's reading defensible?" rather than "why does the
customer's own data disagree five times?".

Note this cuts both ways and neither side can be assumed: on `body_type` the same brand's
baseline was **wrong** and the manufacturer right. The rule is not "trust the baseline" —
it is that a systematic disagreement is a question to answer, and often only the requester
can answer it.

### A fridge is a fridge freezer unless the freezer is ruled out

FMLV has two refrigeration columns and the guide says not to put Yes in both. Where a
specification names a freezer, that settles it. Where it names only a fridge — "90 L
compressor fridge", "141 L refrigerator column" — record **`fridge_freezer` anyway.**

The requester's ruling, 7 September 2026: *"eighty to ninety percent of fridges supplied
to caravan and motor home providers actually come with a freezer compartment […] unless
it says it doesn't have a freezer compartment, we should be basically saying it has a
fridge freezer even if the specification just says it has a ninety litre or a hundred and
forty litre fridge, because the freezer compartment often goes unsaid."* The trade fits
Dometic units, nearly all of which have one. FMLV's hand-filled baseline agrees:
`fridge_freezer` is Yes on 89% of its 1,590 rows, so reading a silent spec as a plain
fridge was contradicting the reviewers most of the time — it produced a downgrade
proposal on every Rimor van, the Horus 12 among them, which is what surfaced this.

A plain `fridge` is therefore proposed only where the page **denies** the freezer — "no
freezer compartment", "without a freezer", "freezer not fitted". `habitation._NO_FREEZER`
is that test, and it runs *before* the freezer test because "fridge without freezer
compartment" matches both.

This is the one habitation feature asserted from something other than the words on the
page, so it is not allowed to be silent about that: the `Feature` carries a `note` saying
which of the three cases applied, and the reviewer reads "a fridge, with a freezer neither
stated nor ruled out …" above the manufacturer's own quote rather than finding a
fridge-freezer proposal under a line that says "fridge" and reading it as a bug.

Positive evidence is still required to propose anything at all. A page that never mentions
refrigeration still proposes nothing: the assumption is about what a stated fridge
includes, not about what every vehicle has.

### Marketing prose is not a specification, even when the habitation module reads it

`habitation.features_from` is built for a manufacturer's own specification list —
`Refrigerator '85L compressor refrigerator'`, `Fresh Water Tank '107L'` — where every
line is a statement about the vehicle. Point it at a launch page or a brochure essay and
it keeps working, confidently, on sentences that are not about this vehicle at all.

Robeta's two 2027 additions produced both failure modes in one run:

> *"a tiny counter, a camping stove, maybe a mini-fridge if you're lucky"*

read as the **Ananya's** refrigeration. The sentence is about how *other* manufacturers
build vans, and it is there to disparage them.

> *"…with an optional 140-litre refrigerator"*

read as the **Hercules's** refrigeration, where its own specification list gives 90 l as
standard and names the 140 l as the option. The value happened to be right and the
citation was wrong, which is worse than being plainly wrong: a reviewer checking the
quotation finds a real sentence about a real fridge.

Both would have reached a reviewer as a finding with a plausible-looking quotation
attached, and a finding is typed in by hand — there is no second check behind it.

**So decide what a page *is* before reading habitation off it, and prefer a structured
block over prose every time.** Where a manufacturer publishes both — Robeta's five
original models carry an `additionalProperty` JSON-LD block and the prose besides — read
the block and ignore the prose. Where a model has only prose, emit nothing and quote the
manufacturer's own labels into the run instead, so a person reads the words and decides.
`robeta._habitation_of` is the implementation: one guard, returning `{}` for the models
that have no structured block.

The general shape: **a parser that cannot fail is not the same as a parser that is
right.** The habitation module has no way to know whether a sentence is about the vehicle
in front of it, so that judgement belongs in the adapter, which does.

### An option written in a sentence needs a different filter from one written in a list

`habitation._OPTION` catches an extra the way a **specification document** writes one: a
price on the line (`Rear Adjustable Bed Option: £1,500`), or the word `option` followed by
a colon. That is the right test for every manufacturer who publishes a spec sheet.

Project Yonder publish no spec sheet at all. They publish paragraphs, and they put the
standard fitting and the paid upgrade in the same sentence:

> *"…a two ring induction hob plus a 90L fridge freezer & a variety of additional cooking
> options such as air fryer, microwave & coffee machine…"*

> *"Optional belted passenger seats, cosy kids bunk beds or even an elevating pop-top roof
> will make your little ones dreams a reality."*

No price, no colon, so the shared filter passes both through whole. Read whole, the first
asserts a microwave in every van they build and the second asserts fixed bunks in a van
that has none.

**Where prose is the only source, cut the sentence rather than keeping or dropping it.**
Everything before the word that turns a sentence into an offer — `optional`, `options such
as`, `upgrade`, `or even`, `add-ons` — describes the vehicle as built; everything after is
a catalogue. `project_yonder._standard_prose` truncates at the first such marker, so the
fridge survives and the microwave does not, and a sentence whose marker is its first word
disappears entirely, which is correct.

This is the narrower companion to the rule above. There, the adapter decides a whole page
is unreadable and emits nothing. Here the page is the only source there is, so the cut has
to happen inside the sentence.

### Habitation features split into the factual and the subjective

`schema.LAYOUT` holds twenty-odd Yes/No columns describing the inside of the vehicle, and
until September 2026 **no adapter populated any of them** beyond body type. They are not
one problem, and the requester drew the line on 6 September 2026:

| | fields | source |
|---|---|---|
| **Factual** | refrigeration, heating, microwave, rear garage, separated shower/toilet | stated *in words* in the specification list |
| **Subjective** | lounge location, sleeping area, kitchen location, bathroom rear-vs-side | need the floorplan drawing |
| **Both** | bed types | named in the copy by some brands, not others |

**None of them is a proposal any more, except rear garage.** They are **findings**: the
adapter states what it read and quotes the line, and a person enters the value into FMLV
by hand. `src/product_model/findings.py` carries the ruling and the reasoning, and the
short version is that the group cost two reviewers their answers inside a week — an Eriba
Touring 430 lost its washroom location and a Dethleffs Alpa A 6820-2 its bed types, both to
an Accept on an empty list that read as a confirmation. The requester, 9 September 2026:
*"an additional line, not to accept or reject, but simply to state a finding […] we could
leave it to humans to add those elements to the CSV."*

What this changes for an adapter: **nothing.** Read the features, set them on the product,
record provenance quoting the line — exactly as before. The pipeline decides what becomes
a finding and what becomes a proposal, in one place, and a new adapter gets the behaviour
for free. What it changes downstream is that a new product's habitation columns reach the
CSV **blank** rather than `No`, so the person is filling a gap they can see.

**That blank is a gate.** FMLV rejects a row with an empty cell in one of these columns, so
the upload fails until a person has filled them — which is the requester's own reason for
preferring it, 9 September 2026: *"although it won't upload to FMLV with empty cells, it
highlights that we need to fill them in and we can see them."* A `No` would upload cleanly
and be wrong. Confine it to the habitation columns for the same reason: a blank anywhere
the pipeline is genuinely responsible for would block an upload nobody needs to touch.

`rear_garage` and a caravan's `twin_axle` stayed proposals, at the requester's direction:
both are stated plainly in a specification, both are single booleans with no list to go
empty, and there is no drawing to read. So is `body_type`, which is derived from a
published height and segment.

`adapters/habitation.py` does the factual half. An adapter passes in its specification
lines and gets back `{field name: Feature}`, where a `Feature` carries the value **and the
manufacturer's own line verbatim** — which becomes the provenance snippet. That is the
point of collecting these at all: the requester asked for "a source which takes me to
precisely that section of text", so a decision that used to mean opening a floorplan
becomes reading one sentence.

It lives outside any one adapter because the vocabulary is **the industry's, not a
brand's**. "141L fridge with freezer compartment", "Combi C4 heating", "separate shower
cubicle and cassette toilet", "electric drop-down double bed" recur across manufacturers,
so the second adapter to want these should be one call and a loop.

**So is the shape of the page.** `habitation.sectioned_equipment` reads an accordion of
headed sections into an `Equipment(standard, optional)` — the layout almost every British
manufacturer uses, differing only in which tag carries the heading. Bailey, Swift and
Swift's caravans all go through it. Give it the heading pattern, the pattern for headings
that mean "upgrade" rather than "equipment", and optionally `inside` (a container, where
the region also holds navigation), `include_head` (a summary above the first heading) and
`until` (where the accordion stops, so the last section does not swallow the footer).

Two rules run through it, both learned on Rimor's 34 products:

* **Only ever assert a feature from positive evidence.** A page that never mentions a
  microwave is not a page saying there is none. `microwave_from` returns `None`, never
  `False`. `rear_garage` and `microwave` are `bool | None` on both products for exactly
  this reason — they were plain booleans defaulting to `False` until 6 September 2026,
  which meant every adapter silently wrote "No" for a microwave it had never looked for.

  An adapter that checked and found nothing should still **record provenance with no
  value**. That becomes a finding reading "not stated", with the adapter's own explanation
  beneath it — so a reader can tell "checked, and the manufacturer is silent" from "never
  looked", which is the distinction saying nothing at all destroys.
  `rimor.UNCONFIRMED_FEATURES` is the worked example.
* **Never read a paid option as standard.** "Rear Adjustable Bed Option: £1,500" is a bed
  the buyer may not have, and the price is what gives it away.

**The one exception, and what earns it: an itemised equipment table.** The positive-evidence
rule exists because a *marketing page* that does not mention a microwave is not a page
saying there is none. A price list's equipment table is a different kind of document: it
gives an appliance a row when the appliance is fitted, so silence there is a statement.
Eriba's is the case — it itemises `Burner hob`, `Refrigerator volume incl. freezer (l)` and
`Warm water tank (l)`, names an *oven* only as optional equipment, and never mentions a
microwave in any context — so `microwave` is recorded `False`, with all of that in the
provenance. The requester, 9 September 2026: *"it should probably just recommend no, and
[say] we couldn't find any evidence or mention of microwave, and I would just default to
accepting a no."*

Three conditions before doing this on another brand, all of which matter:

* **The document has to itemise, not describe.** A brochure paragraph earns nothing.
* **A mention anywhere cancels it.** One named in an options list is not one the buyer has,
  and telling those apart is a human's job — so a mention leaves the field alone rather
  than flipping it to `True`. Absence is the only thing read. (A *priced* mention is
  already dropped by `habitation.usable_lines`, so it correctly falls through to absence:
  the vehicle as standard has none.)
* **It is a recommendation, never a silent write.** It reaches the reviewer as a finding
  with the reasoning beneath it and writes nothing at all, and a product FMLV already
  holds `Yes` for keeps its `Yes` untouched. That visibility is the whole difference from
  the failure the rule guards against — every adapter writing "No" for a microwave it
  never looked for.

**The vocabulary is where the work is, and two words were missing until Dethleffs.** `hot
air` is the Erwin Hymer Group's phrase for warm air, and without it Dethleffs answered the
heating on **none** of its 54 layouts; `hot water heating` is the industry's name for a wet
system, used that way by Adria, Knaus, Bürstner and Dethleffs alike, and it sits one word
from a `hot water boiler` that heats the taps and means nothing about the space heating.
When a brand yields no reading for a field its specification plainly states, suspect the
vocabulary before the parser — `habitation.heating_is_unclear` exists to narrate exactly
that case.

### One bed takes one description, the most specific that fits

`bed_types` is the schema's only multi-select group, and it is multi-select because a
vehicle has **several beds** — not so that one bed can be described several ways. Ticking
two types for a single bed makes the vehicle look like it sleeps more people than it does.

So the fixed types form a hierarchy, and the most specific one wins:

| Bed | Record |
|---|---|
| Transverse — across the vehicle | `transverse_bed`; a transverse bed is always fixed, so **not** also `fixed_bed` |
| Island — central, walk round it | `island_bed`, and not also `fixed_bed` |
| Twin singles | `fixed_separate_beds` |
| Bunks | `fixed_bunks` |
| Fixed, but none of the above | `fixed_bed` |

`fixed_bed` is therefore a **fallback**, not a general "this bed is fixed" flag. The
requester, 8 September 2026:

> *"Transverse beds are always fixed, so that should go down as a transverse bed. If it is
> an island bed, so you can walk all the way around it and it's located in the centre, you
> would call it an island bed. If it is other than those two, and it is a fixed double bed,
> it would be a fixed bed. […] I don't want to double up and tick both transverse bed and
> fixed bed, it implies there are more beds than there are in the vehicle."*

**Scope the rule per bed, not per line.** One sentence usually names several: *"a rear
fixed double bed and a front island bed"* is two beds and keeps both types, where *"rear
fixed double transverse bed"* is one bed and records only `transverse_bed`.
`habitation._fixed_is_covered_by_a_specific_type` splits on the connectives for that
reason, and keeps `fixed_bed` wherever a clause asserts fixedness with nothing more
specific in it.

This is separate from the make-up question, which asks whether the bed exists when nobody
is making it up. A bed can be both `fixed_separate_beds` and `make_up_beds` — twins that
join into a double — because those are two facts about one bed, not two names for it.

### Blown air or wet central: read the plumbing, not the fuel

**The fuel and the output tell you nothing.** "6 kW diesel heater", "Gas heating, 3.5 kW"
— neither says which kind of system it is, and the temptation to infer one is the mistake
to avoid. The requester, 10 September 2026: *"neither of those things determine whether
it's a wet heating system or a blown air system."*

What does settle it, from the same ruling:

| wet central | blown air |
| --- | --- |
| **Alde** — the manufacturer, more than likely a wet system | airflow in **m³/h** |
| **glycol** | **ducting** and its diameter, e.g. 60 mm / 90 mm |
| a **circulation pump** | **outlet vents** |
| a **fluid capacity** in litres, an expansion vessel | |

plus the phrases the sites themselves use: `hot water heating` and `warm water heating`
(Dethleffs and Niesmann), `heating circuit`, `radiator`, `underfloor heating`, `water
based` for wet; `blown air`, `warm air`, `hot air`, `forced air`, `Combi`, `AirTop` for
air.

**Those plumbing clues are weaker than the phrases and must be read as such.** Every one
of them appears innocently elsewhere: a fresh water tank has a capacity in litres, an air
conditioner quotes m³/h, and a washroom has an extractor vent. `habitation` therefore
trusts them **only on a line that also mentions heating**, and requires "circulation"
alongside "pump" because Eriba and Laika both list a *submersible* pump, which is the
fresh-water one.

Where nothing settles it, say so rather than guess — `habitation.heating_is_unclear`
exists for exactly that, and Laika's "6 kW diesel heater, remotely controllable" is what it
is for.

### Which adapters report findings, and what is left

Rolled out 10 September 2026, **19 of 26 adapters**: Adria, Auto-Trail, Bailey (both
halves), Bürstner, Carado, Dethleffs, Elddis, Eriba (both halves), Hymer, Knaus, Laika,
Moto-Trek, Murvi, Niesmann + Bischoff, Rimor and Swift (both halves).

**The retrofit is parked here deliberately**, at the requester's direction on 10
September 2026: it costs far more to go back into an adapter than to write the findings
while the source is already understood. So the remaining seven are done **when that
adapter is next touched**, and every new adapter includes them from the start.

| left to do | what the source looks like, from the fixture survey |
| --- | --- |
| `chausson` | model pages, 18 signals across 7 fixtures — the smallest real source of the seven |
| `etrusco` | catalogue pages, 22 signals; EHG family, so `sectioned_equipment` should fit |
| `sunlight` | 8 signals, all in run JSON rather than a spec source |
| `wingamm` | 7 signals in the catalogue text |
| `weinsberg` | 6 signals in the price-list page JSON |
| `coachman`, `morelo` | **none at all.** Neither source names a fridge, a heater or a microwave anywhere in the captured fixtures, so there may be nothing to read |

Five traps worth knowing before writing the next one:

* **A bare "wet" is not wet central heating.** "Wet room Shower and cassette toilet"
  appears on seven Rimor products, all of them blown air. Match `wet central`, `Alde`,
  `radiator` — never `wet`.
* **An oven is not a microwave.** Rimor lists "Oven" on 24 products. Conflating them
  invents 24 microwaves.
* **Nor is a "combination oven".** In the British trade the phrase means an oven and a
  grill in one housing, burning gas — Bailey publish "Combination oven (oven, grill, hob
  combined)" and "Thetford triplex combination oven, grill with electronic ignition and
  flame failure device". It was in the vocabulary until 10 September 2026 and gave every
  Bailey caravan and the Endeavour campervan a microwave they do not have. A real
  microwave-combi says the word "microwave" in its own name, so nothing is lost.
* **An option is not an absence, and the option filter is not enough on its own.**
  `habitation.usable_lines` drops a line that marks itself as an extra, and
  `microwave_offered` deliberately does not, so an adapter can say "offered but not
  fitted" instead of "never mentioned" — Bailey's "Fitted microwave oven (Retailer fit)"
  and Niesmann's priced 800-watt one both need that wording. But where a source publishes
  its options under a **heading**, split on the heading rather than trusting every line to
  mark itself: Bailey's Endeavour lists "Pop-top roof to create additional high level
  double bed" under OPTIONAL UPGRADES with no marker of any kind, and read as standard it
  gives a campervan with no over-cab bed one.
* **The summary and the specification disagree, and the specification is right.** Rimor's
  Sarus 66 Plus summary says "141 L fridge" where its spec list says "141L fridge with
  freezer compartment". Read *every* line for a freezer, and put the itemised list ahead
  of the marketing paragraph when choosing which line to quote — `rimor._spec_lines` does
  that reordering, and it is why the quoted line is a bullet and not a hundred words of
  prose. The stakes on the freezer itself are lower now that an unstated one is assumed
  either way, but the precedence still decides *which line the reviewer is shown*, and it
  still governs every other feature.

**A washroom's location and its construction are two facts, not one choice.**
`BathroomLayout` used to look like a single-select group of seven, and the field guide says
"select one", but its members answered two different questions: `rear_shower_toilet` and
`side_shower_toilet` say *where*, while `separate_shower_toilet` says *whether a partition
divides the shower from the toilet*. A washroom can be both, and FMLV's own data is: **84
of the 1,590 motorhome rows** in `data/exports` carry a location and the separated flag
together — Sunlight's T69L is `side_shower_toilet` and separate at once.

**And what remains of `BathroomLayout` is multi-select.** A vehicle with no washroom is
`no_toilet` *and* `no_shower` — two boxes, not one — and **32 of the 2,537 rows** in
`data/exports` already hold that pair. The requester, 9 September 2026: *"if a vehicle or a
caravan has got no toilet and no shower, I need to tick two boxes, but I only get the
option to select one in the bathroom layout."* So both products hold it as a `list`, like
`bed_types`, and the review renders tick boxes.

That took the group out of `_select_single`, which is where the exclusivity check lived —
so the one pair that **is** genuinely exclusive moved to
`validation._contradictory_washroom`: a washroom cannot be both rear and side, and 21 rows
say it is (one of them Bailey's Pegasus Grande GT75 Ancona). Worth noting as a pattern: when
a group stops being exclusive, check what the old exclusivity check was catching before you
let it go.

**`separate_shower_toilet` is therefore not a member of `BathroomLayout` at all.** Modelling
the field as its own column was not enough on its own, because the enum still drove two
things and both got it wrong: the review renders a single-select group as one exclusive
list, so a reviewer could pick a location *or* separation but never both; and `_select_single`
read a perfectly good FMLV row as two options set in one group and warned about it every
time. It came out of the enum on 9 September 2026, after a reviewer worked through a whole
Rimor run unable to record what he could plainly see — *"I've consistently said side
bathroom because that's where it is, but I haven't been able to add separated bathroom and
shower where I know on some of the Sarus vehicles it is separated."* The column still ships
in its original position, pinned explicitly in `schema.COLUMNS`; only its membership of the
exclusive group is gone.

Taking it out also stopped the group masking a real gap: seven of the 81 Bailey caravan
rows record separation and **no location**, which the enum had been counting as though the
location question were answered. They now raise `layout_group_unset`, which is what they
always deserved.

So both products carry `shower_toilet_separated: bool | None` beside `bathroom_layout`,
read from the export's `separate_shower_toilet` column as its own fact and written back on
its own terms. The requester settled it for caravans on 3 September 2026 and for
motorhomes on 7 September, after a Kilig 66 Plus was proposed as `separate_shower_toilet`
over a held `side_shower_toilet`: *"those are not mutually exclusive. The location is
mutually exclusive. But if the type or the construction or layout of the shower and toilet
is that it is separate, those are two values."*

For an adapter that means: **read the construction from the copy, and never the location.**
`habitation.shower_toilet_separated_from` does the first; the location goes to the
floorplan with everything else positional. Proposing the separated value as a *location*
is the bug to avoid — it overwrites a side washroom with a construction detail and loses
what a reviewer set by hand.

This is the second time a "select one" group has turned out not to be exclusive, so treat
the guide's wording as advice to the typist and query the export before believing it.

**Hand the reviewer the floorplan for the subjective half.** An adapter that cannot know
a positional field can still say *where to look*, and should: record provenance whose
`source_url` is the floorplan and whose value is empty, with
`Provenance(reviewer_reference=True)`. One row per field, all pointing at the same
drawing, so the link sits beside the field being decided — the requester, 6 September
2026: *"the link will be to the same place because that's where a human can interpret the
diagram"*. `rimor.FLOORPLAN_FIELDS` is the worked example.

**Use `base.floorplan_provenance`, don't hand-roll it.** It takes the product, the URL and
the label, and returns a pointer for each positional field *that has no answer yet* — so a
field the adapter did fill drops out on its own. `base.FLOORPLAN_QUESTIONS` holds the
wording, shared so a reviewer working across manufacturers meets the same five questions
phrased the same way each time.

**Finding the drawing is the part that needs care, and the failure is silent.** A layout
page usually shows several plans: the other layouts in the range, and often a related-range
teaser. Taking the first image you find is how you hand a reviewer someone else's layout,
which is worse than offering nothing — they read a kitchen position off it and record it as
fact. On Dethleffs, unfiltered, `globebus-performance-4x4/t-46` takes the **T-16's**
drawing and `xl-a/a-6822-2` takes a seating-group conversion diagram. The discriminator
there is the class on the owning tag (`m-model-variants__img`, `m-productteaser__img`);
elsewhere it may be the filename or the DOM position. Whatever it is, **check it across the
whole roster before trusting it** — Dethleffs came out 54 of 54, each page's own plan, and
that number is the reason the pointer is safe to ship.

`reviewer_reference` exists because an empty field is otherwise ambiguous.
`swift_caravan` records one to ask for a stale figure to be *cleared*, which is rightly
dropped on a product that never had one; a floorplan pointer must survive onto a new
product, or its positional fields have nothing to click. `store.changes` is where the two
part company.

**On a matched product, "checked and unchanged" must not cover a field nobody checked.**
`compare_fields` compares the adapter's value against FMLV's, and two blanks compare equal
— so a field the adapter could not fill, on a product FMLV also holds nothing for, was
reported as *verified* and raised no row. It then uploaded blank again, run after run. An
Eriba Touring 310 whose washroom neither source describes is the case that surfaced it:
*"I'm not sure why […] there isn't an option to confirm the bathroom equipment."*

Two blanks now raise a needs-a-choice row instead — **but only where the provenance is a
`reviewer_reference`**, and that distinction is the whole of it:

* A **pointer** (`reviewer_reference=True`) is the adapter saying *"I cannot know this,
  here is where to look"*. Blank on both sides means the question is still open, so it is
  still worth asking.
* An **ordinary empty-valued provenance** is a claim about the value. `swift_caravan`
  records one to ask for a stale figure to be *cleared*; on a product that never had one
  there is nothing to clear and a row would be noise. 22 of its 26 caravans are in exactly
  that position.

The row carries `old_value=None`, which is what tells `store.changes` there is no "keep it"
answer to offer — so it gets the same red flag and set-or-leave-blank buttons as a new
product's empty column.

**A field the copy cannot settle is always the reviewer's to answer — never silently
`No`.** An adapter recording nothing is not the end of it: `store.changes`
`fields_needing_a_choice` raises a row for every column a new product would otherwise
reach FMLV blank on, blank by default, and `choices.needs_selection` marks it red so
*Accept all* cannot bury it. That covers the required numerics and the single-select
layout groups, and since 9 September 2026 `bed_types` and `shower_toilet_separated` as
well — the two that belong to neither list and so were going out unasked. The requester:

> *"If bed types or indeed separated shower and toilet are not available in the copy, they
> should be available for a reviewer like myself to either leave the default as blank or
> input a value. I can sometimes see from the picture of the inside whether or not, or
> what, the bed types are, and also sometimes whether the shower and toilet are
> separated. I can also see very clearly whether it's on the side or the rear."*

Two things this needs to work, both easy to get wrong:

* **`bed_types` is empty as `[]`, not `None`.** It is the schema's only list, so the
  is-it-blank check has to admit both — and an empty list is exactly the case worth
  asking about, since it writes `No` across all seven bed-type columns and thereby
  asserts the vehicle has no beds. Eriba surfaced it: its price list publishes bed
  *dimensions* and never describes the washroom, so all 18 caravans would have gone out
  claiming no beds and an undivided washroom, with nothing in the review to say so.
* **A yes/no field needs offering as a choice, not a text box.** `field_choices` returns
  `Yes`/`No` for anything in the profile's `bool_fields`, storing Python's own
  `str(bool)` because `output.build.apply_field` parses it back with `raw_value ==
  "True"`. Left as free text, a reviewer typing "yes" reads back as `False`.

Record a pointer **per field the copy left open**, not per product. Rimor's
`bathroom_layout` is settled by the words on 23 of its 34 layouts ("separate shower
cubicle and cassette toilet"); those keep their extracted value and get no drawing. The
other 11 say "Wet room" or "Central washroom" — combined, but rear-versus-side is still
open, and `BathroomLayout` demands one of the two.

**Do not flip `automated_collection_scope_flag` to `in_scope` to "enable" any of this.**
The flag does not gate collection — `diff.compare.compare_fields` iterates over the
fields an adapter recorded **provenance** for, so an adapter can already propose any
field it can evidence. What `in_scope` adds is an *obligation*: for a field the adapter
did not touch where FMLV holds a value, the reviewer is asked to confirm or replace it
rather than letting it pass. Setting it before extraction exists would add a prompt per
field per product across every manufacturer with nothing behind them. Extract first, then
flip the flag per field once most adapters cover it.

That is not theoretical for the subjective fields. FMLV holds `sleeping_area` on 1,585 of
its 1,590 baseline rows, `kitchen_location` on 1,588, `lounge_location` on 1,581 and
`bed_types` on 1,589 — 99% each — and no adapter sets any of them. Marking those three
in-scope today would raise a confirm-or-replace on roughly 4,700 rows across the twenty
adapters that cannot answer them. Use a `reviewer_reference` instead: it reaches the
reviewer on new and matched products alike, and costs the other brands nothing.

Know also that **these fields are not empty in FMLV** — they have been filled in by hand.
Across the 1,590 baseline rows in `data/exports`, `fridge_freezer` is Yes on 89%,
`blown_air_heating` on 68%, `microwave` on 50%, `rear_garage` on 46%, and the three
bathroom columns between them on nearly all. So an adapter here is proposing *changes*,
not filling blanks, and the accuracy bar is correspondingly high — which is the argument
for adding one manufacturer at a time and reading the result. (`no_heating` is Yes on
zero rows of 1,590, so that value appears to be unused.)

### A field is only real if it has provenance

`ExtractedMotorhome` carries the value and the provenance separately, and **the provenance
dict is the pipeline's only record of what the adapter looked at.** Both consumers key off
it, not off the model:

- `diff/compare.py` compares only the fields the dict names. A value set on the model but
  not registered is never compared against the baseline and never proposed — so on an
  existing product it is also never *confirmed*, and the baseline's own value carries
  through untouched however wrong it has become.
- `store/changes.py` proposes only those fields for a `NEW_PRODUCT`, and `output/build.py`
  seeds a new product's row with nothing but `manufacturer`, `manufacturer_display_name`,
  `manufacturer_range` and `model`. Anything else that is not proposed lands **blank**.

So an unregistered field fails in the way that is hardest to notice: correct-looking on
every product FMLV already holds, blank on every genuinely new one. Bürstner 27 August
2026 — `base_vehicle_manufacturer` was set for all 20 layouts from the first run and
registered for none, so run #11 proposed it 0 times; the 13 with a baseline row looked
right and all 7 new layouts arrived with a REQUIRED field empty. The same omission was
sitting in `morelo.py` and `sunlight.py`.

**Register every field you set, including the ones that come from a per-range constant
rather than a parsed cell.** A constant is still a claim about the vehicle, and a reviewer
needs to see what it rests on — and where the document does state it somewhere, read it
from there and keep the constant as a cross-check, so a chassis change is caught rather
than asserted over. Note the qualification this puts on the section above: new products
behave correctly only for a field the adapter *attempted*. Set-but-unregistered is a third
case, and it is silent in both directions.

### Model year rolls over gradually, July to the end of the year

The transition varies by brand and is driven by the show calendar: next year's models
appear at the **Caravan Salon in Düsseldorf in early September** and at the **NEC in
Birmingham in October**, and only the following year's models are shown — so manufacturers
settle the range just before. Material published from around August onwards is taken to be
the *next* year's range.

Three qualifications: trust what the manufacturer actually publishes; expect two model
years to be live at once during the window; and **re-check at the end of September**, when
revisions often arrive. Morelo and Sunlight had both moved to MY2027 by 6 August 2026
while Auto-Trail was still publishing "2026 SEASON" — the whole spread in one snapshot.

**The tail is longer than "early September" suggests.** On 1 October 2026 both Carthago
and Adria were still publishing 2027 vehicles, so `year_rollover.ROLLOVER_WINDOW` was
widened that day from 1 June–30 September to **1 June–31 December**. It ends with the
calendar year because that is where `can_bump_year` ends: a bump only ever turns *this*
calendar year's model into next year's, so on 1 January a 2026 product stops being
offered one at all. The window only governs whether the review app *offers* a year bump
on a product that changed; `year` is never advanced without a person asking.

In practice the year is set by hand in the export before upload, so treat the offer as a
convenience rather than the mechanism.

### A "non-core" brand's UK site is a deliberate subset, not a partial rendering

Some European manufacturers are **non-core** to the UK market: Etrusco, Bürstner, Carado and
Eriba are Erwin Hymer Group brands of which only **a selection of the full European range** is
sold here. Where such a manufacturer publishes a market path — Etrusco's is `/gb/en/` — that
path **is** the UK range, and it should be taken as authoritative rather than reconciled
against the European roster, which lists models the UK does not get.

Two practical consequences, from the NCC side on 19 August 2026:

- **Do not treat a shorter UK roster as evidence of a parse failure.** It is the point.
  Chausson makes the same trap concrete from the other direction: its UK and global sites are
  different ranges *in both directions*, seven models the UK lacks and one it uniquely has.
- **For these brands the website is the source of truth, not the manufacturer.** Asking Erwin
  Hymer directly is possible but slow and undependable, so the strategy is to build against
  the site, record the model year, and re-run when the site changes — rather than to write to
  the contact, which is the right move for Coachman and Chausson but not here.

### A specification table can be a previous season's, and nothing on it says so

Dreamer's `fourgon-caracteristiques-techniques_dreamer.php` is the cleanest source this
project has met: a plain HTML `<table>` of masses, dimensions, berths and bed sizes, with
`MIRO + payload == GVW` holding on eight of its nine columns. It sits on a site headed
`Vans DREAMER 2027`, beside model pages for the current range, and it describes **vehicles
Dreamer stopped selling a year ago**.

Nothing on the page admits it. The giveaway was a **dimension held in common with a second
source**: every height in the table is 40 mm short of what the model pages publish — fixed
roof `2,59` against `2.63`, pop-top `2,72` against `2.76`, Camper Five `2,88` against
`2.92`. Once that was visible the rest followed: trims no longer sold (`ADDICT`,
`EXCLUSIVE`), a replaced model numbering (`D42`/`D53`/`D60` where the site says
`D43`/`D55`/`D68`), and a current model missing from it altogether.

**So before trusting a table that is not reachable from the model pages, check one figure
it shares with them.** A height or a width will do; it need not be a figure you intend to
collect. This is cheap, and it is the only check that works, because:

- **the arithmetic cannot catch it.** A superseded table reconciles perfectly — it was
  correct when it was published;
- **the model count cannot catch it.** Dreamer's nine columns against sixteen live FMLV
  products looked like an incomplete table, which is what it was mistaken for first; and
- **nothing downstream can catch it.** Last year's masses are entirely plausible masses
  for this year's vans, and a reviewer has no reason to doubt them.

Note the inversion of the usual advice. Elsewhere in this file a glossy summary is the
thing to distrust and the technical table is the data. That still holds *within* one
document set — but a technical table is also the page a manufacturer forgets to replace,
precisely because nobody browsing the site ever opens it.

### The website overrules the PDF, and a document's year is what the page says

> **A corollary worth stating outright, Swift, 26 November 2026: a downloaded leaflet may
> not delete a vehicle the page publishes.** `swift.py` cross-checks its derived payload
> against the campervan quick guide, and *dropped* the product where the two disagreed.
> Asked which document wins, the requester answered with the question that settles it:
> **is the quick guide a download — effectively a brochure?** It is; and the masses the
> adapter reads are the ones each layout's own pop-up on the live page shows. So the rule
> above already decided it, and the adapter was not applying it.
>
> This cost five products. Swift's 2027 Merlin is a new nine-layout campervan range whose
> guide and website disagree on five of the nine while four agree to the kilogramme — so
> it is five wrong numbers in one document, not a units or a basis problem. Five **new**
> products were withheld from a range FMLV does not hold, and the only trace was a line in
> the run log.
>
> The general shape: **a cross-check earns the right to drop a product only when failing
> it means the parse is wrong.** Where it instead means two of the manufacturer's
> documents disagree, the check has found a fact about the manufacturer, and a fact
> belongs in front of a reviewer rather than in a filter. Ask which it is before wiring a
> check to `continue`. Swift's own module docstring had the reason already — one JSON
> object is one vehicle, so there is no join to misalign — and still dropped.
>
> **One documented exception, Elddis, 25 August 2026.** The rule below rests on a reason —
> a PDF is usually the last thing updated, so it is usually the stale one. Where that
> reason demonstrably does not hold, the rule does not either. Elddis's website publishes
> the *base* range's weights on every Evolve page, byte for byte, while its current 2026
> brochure gives the real figures, internally consistent and matching the equipment
> difference. There the PDF wins, and `elddis.py` says why in `apply_brochure_weights`.
>
> The test to apply is not "which source is newer" but **"can I show one of them is
> wrong?"** — here, that the Evolve figures are a different vehicle's, and that every
> non-Evolve range agrees between the two sources exactly. Diverge from a rule only with
> that kind of evidence, and write it down where the next person will see it.
>
> **A second exception on the same test, Fifth Wheel Co, 16 October 2026.** Their INOS is
> published three times with three unit weights: 2,400kg in the brochure their email form
> sends, 2,600kg in the brochure their site links, and 2,500kg on the range page itself.
> The site's brochure **fails its own arithmetic** — 2,600 plus a 1,000kg payload is 3,600
> against an MTPLM of 2,800 — while the emailed one reconciles exactly and matches what
> FMLV holds. The requester: *"it's the fact that it adds up where the other one doesn't
> that sways me."*
>
> So where published figures conflict, **a set that reconciles beats a set that is merely
> newer**, and that is the same test rather than a different one: the arithmetic is how you
> show one of them is wrong. `fifth_wheel.KNOWN_MASSES` carries the sound figures, names
> both documents in the provenance, and defers to the fetched brochure the moment its own
> sums work — so the override retires itself rather than outliving the fault.

Where a site and its downloadable documents disagree, **the site wins**. A PDF is usually the
last thing on a website to be updated, so a price list can be a model year behind the pages
around it. Rule from the NCC side, 19 August 2026.

**Establish a document's model year from the page that links it, not from its filename.**
Etrusco's price lists are served from `etrusco_pim_pricelist_2027_atvi_uk.pdf` and carry
`ENG - 2027` in their own footer, yet the download page labels them **2026** — the 2027 is an
internal PIM asset code. They are a model year behind the site: they lack four of the families
it lists, and their weights are last season's. Building on them would have put year-old
figures on the whole range while missing a tenth of it.

When checking, read what a **customer** sees. The year sat in the card's title element; the
text inside the `<a>` tag was only the word "Download".

### "I know what this is, but not which one" is now something an adapter can say

Added 29 August 2026, on the requester's suggestion, after the first Swift review found
fifteen new products with no `body_type` and nothing to act on.

Normally an adapter records provenance only for fields it filled, and a field it left
empty is invisible — which is right for the ~40 layout flags nobody attempts. But there
is a middle case: **the adapter can identify a product's family without resolving the
exact value.** Swift's Carrera is certainly a campervan; which of the four campervan types
it is cannot be told from a site that publishes no height.

An adapter says that by **recording provenance for the field with no value on it**:

```python
provenance = {
    name: Provenance(source_url=url, snippet=...)
    for name, value in values.items()
    if value is not None or name in {"body_type"}
}
```

What happens next depends on whether the product already exists, and both are safe:

- **New product** — `store.changes.persist_diff` proposes every field in `provenance`,
  value or not, so it reaches the review queue as a choice.
- **Existing product** — `diff.compare.compare_fields` turns it into a `MissingField`,
  the same confirm-or-replace offer an unfound in-scope field gets. **It never becomes a
  change proposing `None`**, which would offer a reviewer an "accept" that silently blanks
  a good stored value. That guard is the whole reason this is pipeline behaviour rather
  than something each adapter improvises.

For the single-select fields (`body_type`, `sleeping_area`, `heating`, …) the review form
renders a grouped dropdown rather than the free-text box — `webapp/choices.py`. Before
this, correcting one meant typing `type_campervan_high_top_elevating_roof` exactly, and a
typo only failed later, at upload, in `output.build.apply_field`.

**Put the manufacturer's own words in the snippet, not your reasoning about them.** The
provenance travels all the way to the review form, link included, and it is what a
reviewer uses to settle the value — so quote the page. Swift's undetermined campervans
carry the source URL of the range page and the line that identifies them:

> Swift describe this as a campervan — it is listed under `/campervans/` on their site and
> its range page says so. Swift's own words for it: *"Fiat Ducato panel van in Artense
> Grey, with body coloured grille and front bumper"*. Which of the four campervan types it
> is cannot be settled from the site … Open the source link to see the vehicle, then choose.

Quote from **inside one element**, by splitting the HTML on tags rather than stripping
them. Flattening a page runs one feature bullet into the next, and the quote ends up
finishing mid-sentence in the following bullet — `swift.find_family_evidence` has the
worked example.

**Use it where the family is genuinely certain and the value genuinely is not.** It is not
a way to defer work an adapter could do: a field the source *does* answer should be
parsed, not passed to a reviewer.

### A source can be retired outright, and a clean skip hides it

Every rule above is about choosing between sources that exist. Swift, 28 August 2026, is
the first case of a source simply **ceasing to exist mid-life**, and the failure mode is
worth knowing before it happens to another adapter.

Swift retired the annual brochure. For 2027 the motorhome, campervan and caravan
catalogues were all replaced by a two-page *quick guide*, and the per-layout data moved
onto the website. `swift.py` had been built on the brochure's "Specification at a glance"
table, matched `_brochure.pdf`, and so collected **zero products**:

```
[Motorhomes] SKIPPED: no brochure link found on https://www.swiftgroup.co.uk/motorhomes/
0 product(s) collected
```

Three things follow, none of them about parsing.

**A zero-product run is a *successful* run.** Narrated skips, no exception, status
`succeeded`. That default is right — on any given run a missing link is usually a
transient site change, and raising would be worse — but it means a permanently dead
source is indistinguishable from a quiet week. When adding a manufacturer, note its
expected product count somewhere a human will compare against, which is what
`config/manufacturers.csv`'s `notes` is for.

**Presence in the review app's trigger dropdown is not health.** That list is filtered by
`adapter_for()`, which only checks a module is registered under the manufacturer name.
Swift stayed in the dropdown throughout, and looked entirely normal.

**The superseded document usually stays live**, which makes the obvious fix the wrong
one. Swift's 2026 brochure still resolves — 20MB — and is still linked from
`/brochures/` beside 69 other archived PDFs. Loosening the pattern enough to match
`2027-swift-motorhome-quick-guide.pdf` also matches
`2026_swift_motorhome_brochure.pdf`, and would have proposed last season's whole range
as current: plausible, internally consistent, entirely stale, and nothing downstream
would flag it.

So when a document pattern stops matching, **do not widen it**. Establish what the
manufacturer publishes *now*, from the pages a customer sees, and anchor the new pattern
on whatever distinguishes the current document from the archive — for Swift,
`quick-guide` rather than `.pdf`. Then add a negative test that feeds the adapter the
superseded URL and asserts it is not matched; `test_swift.py` has one, and it is the most
valuable test in that file.

### No single menu is a complete roster

**Take the list of ranges from the sitemap, then reconcile it against a second count.** Rule
from Etrusco, 19 August 2026, where every individual source was short:

| Source | Families listed | Missing |
|---|---|---|
| Page navigation | 5 of 8 | the three below |
| `/gb/en/modeloverview` | 7 of 8 | `semi-integrated-ford`, four layouts |
| `sitemap.xml` | 8 of 8 | — |
| The 2026 price lists | 7 of 8 | the same family, plus stale weights |

Two failure modes, and they compound:

- **A range can be in no menu at all.** Etrusco's Ford semi-integrateds are their newest
  family and appear only in the sitemap. Nothing on the site links them.
- **URL shape is not uniform.** Six Etrusco families sit at `/models/<segment>`, two at
  `/models/model-overview/<german-slug>`. Code that builds a URL from a pattern finds the six
  and silently misses the two — and anything deriving meaning from the path (body type, for
  instance) needs a rule that survives both shapes. Prefer the manufacturer's own naming, such
  as the model letter every Etrusco layout carries.

The reconciliation is the point, not the sitemap. A range index that publishes a count, a card
per range, or a "from" price per range gives a free check that the roster is complete: seven
overview cards against six collected families is what exposed the gap. **An absence you cannot
explain is a gap in the search, not a fact about the manufacturer** — do not write it up as a
discontinued range until a second source agrees.

**And a roster that was complete can quietly stop being complete.** Rule from Panama,
18 November 2026. Their homepage linked all five model pages at the survey, so it was the
roster; `sitemap.xml` listed only dynamic sitemaps for videos and news and was written off.
Panama then rebuilt the site into two ranges whose buttons Wix renders client-side, and the
homepage came to link four pages out of nine. The run collected three models for two months
and said nothing, because **an unlinked page and a withdrawn model are the same thing from
an adapter's side** — there is no error to raise.

Two things follow, and they apply to every adapter whose roster is a page a person edits:

- **Prefer the machine-written list and keep the human one as a cross-check.** Panama's
  *pages* sitemap — a different file from the `sitemap.xml` that was useless — lists every
  page that exists, because Wix writes it from the pages rather than from the navigation.
  Read both, take the union, and narrate any page that is in one and not the other. Where
  the machine list is the only one, every URL still has to yield a title, a price and a
  spec block before it becomes a product, because a sitemap can keep a page that is no
  longer sold.
- **Re-check the roster source, not just the roster.** The note in that adapter said "do
  not use the sitemap", which was true when written and false fourteen weeks later. A
  survey decision about *where* the list lives deserves the same periodic doubt as the
  numbers on it.

### The roster parser is the one that must have a fixture test

**Anchor a roster on the page's meaning, not on a framework's spelling — and pin it with
real captured markup.** Rule from Adria, 1 October 2026.

Adria's layout selector marks each button `wire:click="setProductId('...')"`. On 1 October
they changed it to `wire:click.prevent="..."`. `.prevent` is an ordinary Livewire modifier
and changes nothing about what the button means, but the attribute name was matched
literally, so **both** Adria adapters — motorhomes and caravans share the parser — went
from 35 and 8 products to zero overnight.

Two lessons, and the second is the one that cost the time:

- **Framework attributes take modifiers.** Livewire has `.prevent`, `.stop`, `.self`,
  `.debounce`, and they chain. Alpine, HTMX and Stimulus all do the same. Match
  `wire:click(?:\.[a-z]+)*=` rather than the one spelling that was on the page the day
  the adapter was written.
- **A roster parser with no fixture test is the most expensive gap in an adapter.** Every
  other parse failure loses one field on one product and a reviewer sees it. A roster
  failure loses the whole brand and looks exactly like a manufacturer closing down.
  `parse_dom_products` had no test at all, so nothing failed until a live run did.

The empty-scrape guard caught the consequence, which is what it is for — but it only ever
reports that a run collected nothing, never why. Capture the real markup as a fixture when
the adapter is written, and assert the product count against it.

### An accent that survives the adapter can still die in Excel

**The upload CSV is written UTF-8 *with* a byte-order mark**, and that is not cosmetic.
Rule from Carado, 2 October 2026.

`Citroën` is two bytes in UTF-8. Open a `.csv` with no byte-order mark in Excel on a UK
Windows machine and it is read as Windows-1252, so those two bytes become two letters and
the cell says `CitroÃ«n`. Save from there and the damage is in the data; upload it and
**FMLV gains a second base vehicle manufacturer that no filter will ever join back to the
first**. The adapter did nothing wrong — `fmlv_base_vehicle` had already produced the
right string — and nothing in the pipeline could see it happen.

Three defences, all of them now in place:

- **`product_model/io.py` and `caravan_io.py` write `utf-8-sig`.** The mark is three bytes
  Excel uses to recognise UTF-8; `read_csv` already skipped it, so nothing downstream
  changed. A test pins the exact bytes of the first row, because this is the kind of thing
  a later tidy-up removes without knowing why it was there.
- **`base.repair_mojibake` reverses the damage** where it reverses cleanly, and
  `fmlv_base_vehicle` runs every make through it. A manufacturer's own page can be served
  with the wrong charset, and a spreadsheet round-tripped through Excel carries the damage
  in its cells, so the value can arrive broken from outside us too.
- **`Ã` and `Â` are the tell.** Neither appears in any real base-vehicle make, so finding
  one is proof rather than a guess. Worth grepping an export for if a brand suddenly grows
  an extra chassis.

The general rule: **a value that is correct in the adapter is not yet correct in FMLV.**
Everything between — the CSV encoding, the spreadsheet a human opens, the upload parser —
can still change it, and only the first of those is ours to control.

### A space inside a layout code is not a different vehicle

**`CV 640` and `CV640` are the same van, and the matcher now knows it.** Rule from Carado,
2 October 2026.

FMLV's rows are typed by hand, so a layout code can carry an internal space that the
manufacturer's own site does not — and the spacing is not even consistent within one
brand: Carado's `CV540` matched perfectly while `CV 640` and `CV 541 PRO` did not match at
all. Not *weakly*: `_jaccard` zeroes any pair whose layout codes disagree completely, and
`cv` + `640` shares nothing with `cv640`, so the score was **0.00**.

The consequence is the worst kind. A van on sale at GBP53,090, on the range page, collected
correctly by the adapter, was reported as **missing from the site** and offered up for
deactivation. The requester checked it against the site and found it there, which is the
only reason it was caught.

`matching._tokenize` already joined `V 60` into `v60`; it now also joins a **two- or
three-letter run to digits that follow it**. The direction matters and is the whole care
in the rule: joining forwards fixes `CV 640`, while joining backwards would destroy
Adria's `670 DC` and `670 DL` by making each a single token. `A Class`, `MWB Harris` and
`Campervan 640` are all left alone.

**The general point: a disappearance notice is a claim about the manufacturer, and the
cheapest explanations are ours.** Before believing one, check the product on the
manufacturer's site — and if it is there, suspect the name before the roster.

### A manufacturer's spreadsheet may describe the vehicle with options fitted

**A specification sent for data entry is not automatically the standard vehicle.** Rule
from Auto-Trail, 2 October 2026, and the requester's own words: the spreadsheets they send
"are thinking about options and not the standard".

Three of the new Adventure range's figures were wrong for FMLV in that exact way, and all
three were settled by *another document from the same manufacturer*:

- **Berths** said 4 / 6 / 6 / 6 where Auto-Trail's news post says "every Adventure model
  sleeps four people and comes with four seatbelts as standard, **with the option to
  upgrade**" — and their price list sells the sixth and seventh belts as a GBP995 option
  requiring a gross-weight upgrade. The standard figure is 4.
- **Length** repeated one model's figure down every row, where the price list gives two
  distinct lengths and the news post says the range comes "in two lengths".

Two things follow. **Cross-check a supplied spreadsheet against anything the manufacturer
published themselves** — a price list, a news post, a brochure — before trusting it; it is
the only check available when there is no arithmetic one. And where the two disagree,
**prefer the published document and narrate the disagreement** rather than silently
correcting one: `auto_trail.adventure_products` compares the lengths every run and reports
the gap, so a reviewer sees that a figure was overridden and why.

This is the same shape as the berth-range rule — "sleeps 2-4" means record 2 — arriving by
a different route. The question is always *what does the vehicle have before anyone pays
for anything*.

### A product can be filed outside the range that sells it

**Scope a roster by what the card says, not by where the link points.** Rule from Carthago,
1 October 2026.

Twelve model cards sit on the chic c-line range page. Nine link to
`/en/motorhomes/a-class-motorhomes/chic-c-line/<slug>/`. The other three — the Fiat I 5.0 QB,
I 5.0 QB L and I 6.2 XL QB — link to `/en/wohnmobile/<slug>/`, outside any range. They are not
drafts or strays: each has a price, a technical table, and a Mercedes sibling collected
happily from the same grid. A reader anchored on the range path collected the nine and
proposed deactivating the three.

Two things follow:

- **Anchor on the part of the card that every card has.** Carthago's compare checkbox carries
  `data-compare-brand-icon`, which both scopes the card to the grid and names the base
  vehicle. The three stray permalinks end `-3` and name no chassis, so a URL-derived identity
  would have lost them twice over.
- **The manufacturer's own count can be built on the same mistake.** Carthago's `Floor plans`
  figure says 9 for chic c-line against the 12 the page renders — their counter walks the
  range directory too. A published count is a check worth having, but when it disagrees with
  what the page renders, find out which is wrong before trusting either. Here the page was
  right and the count was stale.

### A proposed deactivation is a claim about the manufacturer, and gets checked like one

An implausible number of *new* products means a rename (see "Deciding whether it *is* a
rename"). The mirror holds: **a product proposed for deactivation is a claim that the
manufacturer has stopped selling it**, and the cheapest way to be wrong about a range is to
silently not look at part of it. Before reporting deactivations, open the manufacturer's page
for each one. If it is still on sale, the roster is short — which is a bug in the adapter, not
news about the range.

This is the same rule as "a filtered roster must report what it filtered out", arriving from
the other end: the Carthago filter reported nothing because, as far as it could tell, there
was nothing to report.

### A relisted product comes back as "new", because the baseline cannot see it

**The baseline is not every row FMLV holds.** It keeps a row only where it is *not archived
and active*, and then only for this calendar year or next — `_is_current_model_year` in
`src/cli.py`. A **deactivated** row is therefore invisible to the matcher while the
manufacturer's page is not, so **the day a manufacturer relists something that was
deactivated, the run proposes it as a new product** and accepting that creates a duplicate
beside the row FMLV already has.

Chausson's V691 is the worked example, 27 October 2026. The site listed 19 models against a
baseline of 18 and the run proposed `Vans V691` as new. FMLV already held it as product
8322, `Sport` V691 at year **2026 — a year that is in scope** — deactivated. Same price
(£60,990), same MTPLM, same length, width, berths, seats and chassis; only MRO (3015 →
3085) and height (2610 → 2650) had moved, which is an ordinary model-year revision. The fix
was to rename 8322 and bring it back into scope keeping its product ID, after which the run
matched it and proposed those two figures as ordinary changes.

**The year is the wrong thing to blame, and blaming it was the mistake here.** Of Chausson's
131 rows only 18 survive the filter, and it is tempting to read that as "only the current
model year counts". It is not: the 2026 rows that drop out split into six *archived* trim
twins and two merely *deactivated* products, and only the archiving is permanent.

**So before accepting a new product, search the export for a deactivated row carrying the
same model number** — and settle it on price and mass, never on length alone, since a range
shares its chassis lengths. Reactivate that product rather than creating a second one. This
is not specific to one brand; any manufacturer can relist a layout it dropped, and
a deactivated product is kept Google-findable on purpose, and never archived, means these rows are kept on purpose rather than cleared
away.

### One manufacturer, several brands

**`fmlv_manufacturer` is not unique**, and neither is it meant to be: it names the *legal*
manufacturer, and one of those can own several brands, each with its own FMLV id and its own
display name.

| id | `fmlv_manufacturer` | display name |
|---|---|---|
| 26 | `Swift Group Ltd` | Swift |
| 228 | `Swift Group Ltd` | Bessacarr |
| 264 | `Swift Group Ltd` | Ace Motorhomes |
| 187 | `Trigano` | Silver |
| 222 | `Trigano` | Mini Freestyle |
| 278 | `Trigano` | Atom |

So **`ADAPTERS` is keyed on `(manufacturer, display name, product area)`**, and an adapter
declares both `MANUFACTURER` and `MANUFACTURER_DISPLAY_NAME` to claim its row. Keyed on the
manufacturer alone, the second brand's adapter would replace the first and one of them
would answer for both — a full set of plausible, wrong proposals written against the other
brand's real `product_id`s. `registry.loader` cross-checks duplicate `manufacturer_id`s and
`website_url`s but not duplicate `fmlv_manufacturer`, so nothing else warns.

`adapter_for` takes the display name as an optional keyword: where one adapter answers to a
manufacturer it is returned without one, and where several do and none is named the answer
is `None` rather than an arbitrary pick.

**The baseline filter is unaffected** and still matches on `manufacturer` alone. It can be,
because an export is downloaded per *supplier* — each brand's file holds only its own
products, so the filter is a belt-and-braces check rather than the thing separating them.

### Sole UK distribution is not a dealer special

The caravan export has three dealer columns — `dealer`, `dealer_specials_range` and
`dealer_model_variant` — and **no adapter writes any of them.** A brand sold through one
retailer looks like a dealer special from every angle except the one that counts.

Bessacarr, 17 September 2026, is the case that settled it. `bessacarrcaravan.co.uk` is
titled *"Bessacarr By Design | Couplands Caravans Ltd"*, Couplands are the only retailer,
the vehicles are rebadged Swift Elegance Grandes, and FMLV already holds a **predecessor
range filed as a dealer special** — `Cameo by Design`, same dealer, all three columns
filled. Every signal pointed one way and the conclusion was still wrong.

What decides it:

* **does the brand have its own public-facing site**, separate from the retailer's own? A
  dealer special lives on the dealer's site among the other makes they sell;
* **does the parent still run a dealer-special programme at all?** Swift have stopped, so
  a current Swift-built range cannot be one whatever it resembles;
* **sole distribution is an ordinary arrangement.** Benimar is sold in the UK only through
  Marquis Leisure and is unambiguously a brand; the same is true of several importers.

An adapter that fills these columns asserts a commercial relationship it cannot see from a
spec page. Leave them blank and let a person set them — and if a range really is a dealer
special, that is an NCC-side decision about which manufacturer row it belongs to, not
something for an adapter to encode.

### A brand new to FMLV needs three things created, not two

Almost every manufacturer already exists in FMLV with products and an export. **A genuinely
new brand has none of that**, and the bootstrap order is not obvious — Atom cost a working
afternoon to establish it on 16 September 2026:

1. a **manufacturer** row, whose `manufacturer_id` is the NCC's to allocate. Never invent
   one; a wrong id detaches a run from its product history;
2. its **products**, from the first upload. Until then run against `fmlv empty-baseline
   <manufacturer>`, which writes a header-only export so `latest_export` does not refuse to
   start, and **set the model year at upload** — the adapters emit none, and a blank year
   drops the row out of every future baseline;
3. a **supplier/exhibitor record** matching `ncc_supplier_name`.

**The third is the one that surprises.** Uploading the products does not create it: there is
no supplier column anywhere in `schema.COLUMNS`, so nothing in the upload can. It is a
separate NCC-side record, and until it exists `fetch-export` has nothing to select and a
run triggered from the review app fails on the supplier drop-down.

Until all three exist, **do not upload twice**: every run still diffs against the empty
baseline and classifies the same products as new, so a second upload duplicates them.

### Let the FMLV export decide the range and model strings, not the website

**Fetch the baseline export before choosing what to put in `manufacturer_range` and `model`.**
`fmlv fetch-export "<name>"` needs only `ncc_supplier_name`, and it answers a question no amount
of reading the manufacturer's site can: what FMLV already calls these vehicles.

Etrusco's site markets `CV-Model Plus` and names the vehicle `CV 600 DB+`. FMLV holds range
`CV`, model `600 DB+`. Emitting the site's form would have cost twice over — a weaker fuzzy
match on every product, and then a proposed range rename on all 27 that did match. The
manufacturer's own family name still belongs in the provenance, where a reviewer can see it.

**Two things to check in the export while it is open:**

- **How the identity is split.** Which half carries the range letter, prefix or trim name.
- **Whether the existing data is right.** FMLV recorded Etrusco's whole V range as coach built
  low profile; they are 2870 mm Ford vans. Proposing the correction is the adapter working, not
  a parse error — but know which of the two you are looking at before accepting it.

**If you propose one half of the identity, propose both.** The two are a single name split
across two columns, and moving one without the other corrupts it. Bailey is the worked
example: FMLV holds the XL layouts as range `Adamo XL` + model `I`, the site as range
`Adamo` + model `XL-I`. The adapter proposed the range alone, so accepting it left the
baseline's `I` in place and wrote back **`Adamo I`** — the XL gone from the vehicle's name
altogether.

**And some renames cannot be delivered at all.** A rename that removes most of the
identity's words takes the product below the matching threshold, so the run proposes it as
*new* and reports the original as *disappeared* — an upload would then create a duplicate
of a product the NCC already holds. Wingamm 26 August 2026: FMLV files its Brownie under
range `Coach Built low profile`, a body type in the range column, and correcting it to
`Brownie` scores `{brownie}` against `{coach, built, low, profile, brownie}` — **0.200**.
Run #30 orphaned `product_id` 5855 exactly as arithmetic predicts.

**So check the score before proposing an identity change, and where it fails, emit the
baseline's own wrong value with no provenance on either half.** Nothing is then proposed,
the product matches at 1.000, and its weights and dimensions update normally; the rename
becomes a one-line manual edit on the FMLV site, narrated every run until someone makes it.
Wingamm's City Pro is the same class of error and *is* proposed, because `Campervan` +
`City Pro` to `City Pro` + `City Pro` scores 0.667 — the asymmetry is the matcher's, not the
manufacturer's.

Note this closes the other door too: Etrusco shows `DEFAULT_THRESHOLD` cannot be *raised*
to reject its bad matches, and 0.200 is far below anything that could be *lowered* to admit
this one while still separating real vehicles. A rename is a different operation from a
match, and the token bag cannot express it.

### Deciding whether it *is* a rename: match on a mass, never on a dimension

Before declaring a pair, or telling anyone that a disappearing product is really a new one
under another name, the two have to be shown to be the same vehicle. **Exterior dimensions
cannot show that**, and reaching for them is the easy mistake.

Globecar is the case (19 September 2026). Its eleven layouts publish three exterior
lengths — 5413, 5998 and 6358 mm — because every one is built on one of three Ducato
wheelbases. Four unrelated products share 5413: a Summit, a Summit Prime, a Summit Shine
and a withdrawn Roadscout. Matching on length paired three disappearing products with
three new ones, neatly and completely wrongly, and the neatness was the tell — a
coachbuilder's whole range agreeing on three numbers means the numbers describe the
chassis, not the model.

**The mass in running order does identify a vehicle**, because it is the one figure a trim
level, a model-year refresh and a rename all leave alone. On that test Globecar's three
withdrawn products hold 2720, 2820 and 2970, and the site's eleven layouts publish only
2680, 2695, 2835, 2890, 2960 and 3010 — not one of the three appears anywhere, so the
range really had gone. The four new products' true predecessors were elsewhere in the
export entirely, matching on 2680, 2835 and 2960 exactly.

So: compare MRO first, then MTPLM and payload. Treat agreement on length, width or height
as worth nothing on its own, and be suspicious of a *tidy* correspondence rather than
reassured by it. The same applies to the sanity check in `CLAUDE.md` — an implausible
number of new products usually means a rename, but which rename has to be evidenced on a
figure that varies between models.

### A live product proposed as new is never a new product

**Panama, 19 November 2026.** A run proposed `P\50+` as a new product. FMLV held it, live
and active, under exactly that name.

`_tokenize` keeps letters and digits, so **a `+` does not survive it**: `P\50` and `P\50+`
both reduce to `{p, 50}` and score **1.000** against each other and against FMLV's `P\50+`.
That cost nothing while Panama sold only the `+`. The day they added a plain `P\50`, the
greedy assignment had two perfect candidates for one baseline row, fell through to
collection order, and handed the row to the newcomer — leaving the incumbent with nothing
to match and classifying it as new.

`match_products` now ranks **the name verbatim** above an equal score and below the score
itself, so the row goes to the product carrying its name exactly. Two rows that both match
exactly still tie there and are separated by the chassis, as before.

**The narrow fix was the right one.** Teaching `_tokenize` about `+` would split `Matrix
Plus` from `Matrix +` across every manufacturer that writes the suffix as a word, to mend
one that writes it as a symbol.

**"The same name" ignores spacing as well as case.** The two sides of the comparison are a
manufacturer's page and a row somebody typed into FMLV, and they space a suffix
differently: FMLV holds Etrusco's `CV` / `640 SB +` where the site writes `640 SB+`, and
Carthago writes a weight as both `4.2 t` and `4.2t`. Compared as typed, neither scraped
name would rank as the exact match of the row FMLV holds, and the tie-break above would
never fire. Nothing is lost by dropping the spaces — a name that differs only in where
they fall is the same name to a reader, while a digit, a trailing letter or a symbol
survives untouched, so Sunlight's `CLIFF 540` and `CLIFF 540 V` stay apart.

Swept on 19 November 2026, four brands besides Panama sell two live layouts the tokeniser
cannot separate: Elddis (`Whirlwind GT 196` and `196+`), Etrusco (three `CV` pairs),
Carthago (six `C2-tourer` pairs differing only by that space in the weight) and Malibu
(`comfort` against `comfort **`). All of them match correctly today. The point of the rank
is that they go on doing so when the other half of a pair appears, or disappears.

**The general lesson, which outlives the `+`.** Two products whose names differ *only* in
punctuation are one product to the matcher. Where a manufacturer distinguishes two live
layouts by a symbol alone — `+`, `S`, a hyphen, a trailing letter — that pair is a standing
hazard: it is invisible until both halves exist at once, and then it presents as a product
FMLV is actively selling arriving as new. **Check the export before believing it.** A
"new" product whose name is already in the baseline is never a new product.

#### And the second time, it was the baseline itself

**Panama again, the same day.** The matcher fix went out, the run went again, and `P\12+`
and `P\50+` came back as new *once more* — this time both of them. Nothing was wrong with
the matcher. **They were not in the baseline to be matched against.**

FMLV's export is taken one supplier at a time, from the site's own "Export Products by
Supplier" dropdown, and the registry's `ncc_supplier_name` names which entry to ask for.
Panama appears in that dropdown **twice** — once as `Marquis Leisure`, their importer, and
once as `Panama`. The two return different sets: `Marquis Leisure` returned three Panama
products, `Panama` returned five. The two missing from the importer's export were the two
this pipeline created itself, from the September run's upload.

So the baseline was two rows short, the run could not match what was not there, and it did
the only thing left — proposed them as new. Nothing failed. Nothing warned. **An incomplete
baseline is indistinguishable from a brand that has genuinely grown.**

**What to do about it.** When a product FMLV holds live arrives as new, the matcher is the
*second* thing to look at. The first is whether the baseline contains it at all — read the
export the run actually used, by name, before reasoning about scores. Only once it is in
there and still unmatched is it a matching problem.

**The run page now says which baseline it used** — the supplier label, the file and how
many of its rows survived the filter (`store.record_baseline`). It is the first line under
the run's own heading, because it is the first thing to check. A run from before this
shipped says so rather than showing a zero.

**When the supplier label is the importer's name, check it is the whole brand.** A brand's
own name in that dropdown may be a different, larger view of it than its importer's entry.
This is not a reason to prefer one by default: audited on 19 November 2026, `Hobby`
configured as `AURA` was right (the brand's own entry held 145 rows and not one of them
survived the baseline filter, while `AURA` held every live Hobby product), and `Airstream` configured as `Lowdhams` was right (both entries
returned the same three live caravans). Panama was the only one of the three that was
wrong. Check, rather than assume either way.

### Naming a rename, when the score cannot reach it

An adapter can declare the pair outright instead, which is the lever the paragraph above
says the token bag lacks. Keyed on **what the site now says**, giving **what FMLV still
holds**:

```python
RENAMED_RANGES = {"Galaxy": "Sport"}                        # every layout in the range
RENAMED_MODELS = {("Fusion", "330"): ("Baron", "530")}      # one layout
```

The same `getattr` opt-in as `MATCH_THRESHOLD`, read by `cli.renames` and applied by
`diff.Renames` — see `tests/diff/test_renames.py`.

**Reach for it only where the score genuinely cannot get there**, which is narrower than it
sounds. A range merely *shortened* still matches on its own, because the layout code agrees
and the code is most of a short name — Pilote's `Van Vega V540G` to `Van V540G` scores
0.667 and Sunlight's `Van Adventure Edition` to `Van Adventure` scores 0.750. Declaring
either would be dead config the day it was written. Two cases do need it:

* **the layout code moved.** `token_similarity` returns 0 whenever both sides name a code
  and none agree, deliberately, so no threshold recovers it. Auto-Sleepers' `FG635` against
  an older export's transposed `FG365`; McLouis's `Baron 530/560/573/579` becoming
  `Fusion 330/360/373/379` when the range moved to Elnagh.
* **the range was replaced outright**, leaving only the code in common — 0.333, and
  reaching that by lowering the threshold would match almost anything.

**This makes the undeliverable rename deliverable.** Matching and proposing are separate
levers: a rename is proposed like any other field change when the adapter records provenance
for both identity halves, and suppressed when it records none. `_IDENTITY_FIELDS` only keeps
those columns out of the *needs-a-choice* prompt for a new product — it does not stop them
being compared.

So an adapter that previously had to emit FMLV's own wrong value to hold the match can now
emit the right one, declare the rename, and propose the correction through review. Wingamm's
Brownie is the worked example: `Coach Built low profile` scored 0.200 and orphaned
`product_id` 5855; with the rename it matches at 1.000 and proposes
`Coach Built low profile` -> `Brownie`. Propose **both halves or neither** — accepting a
range rename alone left Bailey's `Adamo XL` + `I` as `Adamo I`.

**Leave the entry in place until the correction shows up in a fresh export.** Both the
product's own name and the rewritten one are scored and the better wins, so a rename can
only ever *raise* a score: it matches while FMLV still holds the old name, and keeps
matching the moment FMLV is corrected. That property is load-bearing rather than tidy —
scoring only the rewritten identity meant accepting the Wingamm correction took the Brownie
from 1.000 to 0.200 and orphaned the very product the rename existed to protect.

**A rename is still meant to stop being needed.** Once the export shows the new name the
entry is useless and misleading, so `diff.stale_renames` narrates any entry that did nothing
— either the site no longer publishes the name, or the baseline no longer holds the target.
Nothing is deleted automatically; removing it is a code change.

**And `model` will not warn you.** `compare_fields` walks only fields that *have
provenance*, while the in-scope missing-field check fires only where the adapter found
**nothing at all** — so a `model` that was read but never given a provenance entry is
neither compared nor reported missing. It falls between the two and is silently invisible.
Record provenance for both halves, and say in each snippet that they belong together, so a
reviewer accepting one knows to accept the other.

**And know the matcher's limits.** `diff/matching.py` scores a Jaccard similarity on the
range-plus-model word bag and accepts anything from 0.5 up. It tokenizes letters and digits only,
so a trailing `+` disappears and `6.6` collapses to `{6}`. Two consequences, both seen on
Etrusco's first run:

- **A differing bed code is one token of three or four**, so `6.9 SF` against `6.9 BB` scores
  0.600 and `600 SB` against `600 BB` scores 0.500 — both matched.
- **A differing number can score higher still**: `6.8 SF` against `6.6 SF` scores 0.750, because
  the repeated digit in `6.6` collapses to a single token.

All three were *replacement* vehicles reported as revisions of the ones they replaced. The names
tell you: each shared one half of its identity — number or bed code — and differed in the other.
**A base vehicle changing manufacturer is the surest tell**, since chassis do not change under a
vehicle mid-life. Check any match whose proposal includes one, and any where only half the model
name lines up.

**Do not try to fix this by raising `DEFAULT_THRESHOLD`.** Adria's documented good match scores
**0.667** — lower than Etrusco's worst bad match at 0.750 — so the two cannot be separated by a
number. Anything high enough to reject the Etrusco pairs orphans Adria's product ID. A
per-manufacturer threshold would work (Etrusco's good matches are all 1.000) and is the shape to
reach for if a third brand hits this.

**Knaus was that third brand, 1 September 2026, and the hook now exists.** An adapter may
declare a module-level `MATCH_THRESHOLD`; `cli.match_threshold` reads it with the same `getattr`
opt-in as `DEFAULT_RANGES` and `baseline_in_scope`, so declaring one affects nobody else.
Knaus's 2027 SKY TI moved from Fiat to VW and replaced its `700 MEG` layout with a `700 DEG`;
that pair scores exactly **0.500** against FMLV's old row and was being offered as a revision,
which would have rewritten a Fiat coachbuilt into a VW one *and* hidden the 700 MEG's
discontinuation — a claimed baseline row cannot also be reported as disappeared.

`knaus.MATCH_THRESHOLD = 0.55` works because that brand's own matches are separable, which is
the precondition and is **not** general: Knaus's lowest legitimate score is 0.600 (five
`Boxlife` -> `BOXLIFE PLATINUM SELECTION` renames) and its only 0.500 is the bad pair. Before
reaching for this, check the same thing — list every score in a real run and look for a gap. If
the good and bad matches interleave, as Adria's and Etrusco's do, no threshold helps and the
answer is still a human reading the proposal.

**A wrong match also hides a discontinuation**, which is easy to miss when reading the counts: a
claimed baseline row cannot also be reported as disappeared. Etrusco's run said 4 new and 3
disappeared where the truth was 7 and 6.

### An answer about one base vehicle is not a statement about the range

When a manufacturer replies to a question, the scope of the answer is the scope of the
question. Bilbo's sales manager wrote, on 6 October 2026, *"Attached are the dimensions &
payload and a price list for the **new VW T7**. We have 3 models in the range at the
moment Celex, Nexa & Nexa+ all based on the SWB VW T7."* Read as a description of the
range, that retires two models and five wheelbase variants. Read as what it says — three
models **on the new van** — it retires nothing: the website sells five models across nine
SWB/LWB combinations, all on the T6.1, and the stock list carried a T7 and a T6.1 side by
side that same day.

**A converter mid-changeover publishes two ranges at once**, exactly as a manufacturer
publishes two model years at once during the rollover. Before treating any product as
withdrawn, check it against the site rather than against the scope of an email, and ask
which base vehicle each existing FMLV row describes — the new figures may belong on new
rows rather than over the old ones. See [`bilbos.md`](bilbos.md).

### A provenance sentence must branch with the data it describes

Provenance is how a reviewer decides whether to trust a figure, so a sentence that is
true of most products and false of one is more dangerous than no sentence at all. It
spends the trust earned on every other row to get the wrong number accepted.

Adria's caravans normally publish two permissible masses, and the provenance said so
unconditionally: *"NOT the 'Maximum technical permissable laden mass' of Nkg on the line
above it, which is the uprated chassis — FMLV records the base vehicle."* On the one
sheet where the maximum and the minimum are the same figure, that sentence claimed to
have avoided the uprated chassis while recording precisely that.

Write the explanation as a function of the figures, not as a constant. If a clause says
"NOT the other figure", the code has to have checked there *was* another figure and that
it differed. Where there is only one, say that instead — and see the rule above on a
single qualified mass still being the mass.

### A regex that moves to the wrong line is worse than one that stops matching

When a manufacturer relabels a row, the failure to want is a clean miss: the field goes
blank, nothing is proposed, and somebody investigates. The failure to fear is a loose
pattern that finds a *different* line and reports it as fact.

Adria renamed `Max loading weight (kg) with …` to `Max loading weight in kg (user
payload) with …` between model years. The old pattern kept matching, because a bare `Max
loading weight (kg) 2000` sits further down the same sheet — a table artefact that
tracks the permissible mass and is not a payload at all. Nothing raised, nothing went
blank, and the provenance simply began naming the wrong figure.

So when a pattern reads one labelled row out of a document:

- **Anchor on the whole label**, not a fragment of it. `Max loading weight \(kg\)` is a
  prefix of several lines; `with` was what made it unambiguous.
- **Add the new wording as a new pattern and keep the old one as a fallback**, tightened
  so it can only match what it used to. Manufacturers reissue sheets per market and per
  model year, so both formats are live at once during a changeover.
- **Sanity-check the value's magnitude against its siblings.** A payload equal to the
  permissible mass is not a payload; the tell was there in the number long before anyone
  read the label.

### An empty baseline is a finding, not a starting point

A run that collects the right products against a baseline of **nothing** reports every one
of them as new, and every number in it can be correct. There is no parsing fault to find,
the rename check clears, and the proposal looks like a manufacturer who replaced their
whole range overnight — which does happen, so the shape alone does not give it away.

The baseline comes from one NCC supplier entry, named in the registry's
`ncc_supplier_name`. **A brand can hold several**, and which one its products sit in is a
fact about the NCC site, not about the brand. Elddis has three; Panama is in the dropdown
twice with the importer's entry holding half the range.

So before accepting that a manufacturer has replaced everything:

- **Read the other entries in the dropdown.** Not all of them are named after the product
  area they hold. Elddis's campervan entry holds the coachbuilts too.
- **A timeout is not evidence that an entry is empty.** It is no evidence at all. Elddis's
  campervan entry timed out twice and was written off; on the third attempt it held the
  entire live range, and a run had meanwhile proposed all 18 of those products as new.
- **Do not reason from last season's arrangement.** Where products sit is re-decided when
  they are uploaded, so a range replacement is exactly the moment the filing changes. The
  entry that was demonstrably right in August was empty by November.
- **Count against `EXPECTED_LAYOUTS` before repointing.** An entry holding the full
  expected count is the whole answer; one holding part of it means the range is split and
  both entries matter.

The upload is where this becomes expensive: the products are already in FMLV, so accepting
the run creates a second row for each and a deduplication job. **Do not upload a run whose
baseline was empty until the emptiness itself is explained.**

## Start here: is there a brochure or price list PDF?

**Ask this before looking at the website's rendering behaviour at all.** It was the
last thing tried for Adria and the first thing that worked for the four after it:

| | Adria | Morelo | Swift | Sunlight | Rimor | Auto-Trail |
|---|---|---|---|---|---|---|
| JavaScript needed | Yes (Livewire, scroll-triggered) | No | No | No | No | No |
| Fetches | 2 per product | 2 total | 2 per catalogue | 2 per catalogue | 1 per product + 1 per range | 3 per range |
| Products | 54 | 61 | 30 | 26 | 41 | 37 |
| Price | AJAX JSON | In the PDF (EUR) | **Not published anywhere** | In the PDF (**GBP**) | **Not published anywhere** | **Price list is a scanned image** |
| Berths / seats | Per-product PDF | Not published | In the PDF | In the PDF | In the HTML | In the PDF |
| Weights + dimensions | Per-product PDF | In the PDF | In the PDF | In the PDF | Dimensions in the HTML; MTPLM only, from the catalogue | In the PDF |

Three of five publish everything in a PDF, and where they do, the PDF has been the
better source every time — cheaper (one fetch, no browser, no per-product work) *and*
more complete than the website.

**But ask the question, don't assume the answer.** Rimor is the counter-example, and it
is worth being precise about *why*, because the obvious reading is wrong.

Rimor's catalogue is not thin. It publishes everything the website does **plus**
wheelbase, MTPLM, engine, tank capacities and equipment — on field count it beats the
HTML comfortably. What it cannot do is say **which model a number belongs to**. Its spec
pages set two or three models side by side and print a value once where it spans several
columns:

```
HORUS 12    HORUS 38    HORUS 45      <- three models
Outside length (mm) 5413 5998         <- two values
```

pypdf returns that whole row as a single run at a single x, so there is nothing to
recover the spans from. The numbers are present and unattributable.

The website wins because **attribution is free**: one URL per model, one set of numbers
on it. That is what the question at the top of this section is really asking. "Is there
a PDF?" is a proxy for *where can I get many products in one fetch, with each number
unambiguously attached to one of them?* For Adria, Morelo, Swift and Sunlight the PDF
was that place. For Rimor it is the place where attribution collapses, so the PDFs are
demoted: the catalogue is kept for the two fields that are **constant down the page**
(MTPLM, engine) and so need no alignment at all, and the leaflets — which genuinely do
carry a strict subset of the HTML — are kept only as the cross-check.

Two things to carry forward:

- **Rank sources by attribution, not by field count.** A document with fewer fields and
  one product per page beats a richer one whose columns cannot be separated.
- **A PDF that looks parseable may not be.** Check whether the value you want varies per
  column *before* planning to read columns. If it does, and the layout merges cells, no
  amount of effort recovers it — but a page-constant value is still safe to take.

Adria's shape, a JS-rendered catalogue plus a per-product PDF, remains the other
exception.

**Auto-Trail is the opposite pole from Rimor**, and worth knowing as the best case. Its
per-range spec PDFs give each model a run of *whole pages* with the model name as a
running header — no columns at all, so attribution is free in the PDF and every
alignment defence below is unnecessary. When a document looks like this, the parsing
risk moves entirely from "which column is this?" to "which *label* is this?" — and
Auto-Trail's labels are the trap: `Max. gross train weight` sits one row from
`Max. gross weight` and is 1250–2500 kg larger, one model omits the latter entirely, and
the campervans call it `Max. authorised weight` instead.

Two more general lessons from it:

- **A PDF being present is not the same as its numbers being extractable.** Auto-Trail
  publishes a price and options list, and it is a rasterised image: `extract_text`
  returns headings and footnotes, and the whole of page 2 yields four text runs, none of
  them a price. Check `extract_positioned_text` on a page you *expect* to be dense
  before concluding a document is a usable source — an almost-empty page is the tell.
- **A stated roster beats any heuristic for finding record boundaries.** Every
  Auto-Trail document names the models it covers (`Applicable to Excel 620S, 620G,
  690T`). Matching headings against that roster both filters out the section headings
  that look identical (`POWER`, `SAFETY`) and gives a free completeness check. Look for
  a document's own table of contents before writing a pattern for "what a record header
  looks like".

Two follow-on questions the later surveys added:

- **Is there a market-specific edition?** Sunlight is German but publishes a UK & Ireland
  price list in sterling, which removes the exchange-rate problem that is the single
  worst piece of data in the Morelo adapter. Check before converting a currency.
- **Does the downloads page list more than the current document?** Every one so far has
  had a near-miss sitting beside the file actually wanted — Morelo's catalogue in a
  directory called `kataloge_preislisten`, Swift's opaque media key, Sunlight's three
  superseded model years *and* a differently-named glossy catalogue. Match precisely,
  prefer the newest, and rediscover per run rather than hardcoding.
- **Ask the PDF question against the `sitemap.xml`, not against the pages you have
  fetched.** Elddis's survey concluded "there is no PDF anywhere on the site" on the
  strength of finding no `.pdf` link on any page it had fetched. That was wrong: the
  downloads page holds 30+ PDFs, and it is an **orphan** — in no menu, linked from nothing,
  reachable only from the sitemap or a search engine. A link-following search cannot find
  an unlinked page by construction, so absence of a link is not absence of a document.
  Grep the sitemap for `brochure`, `download`, `specification` and `price` before concluding
  a manufacturer publishes nothing. It cost a wrong conclusion in the write-up and, worse,
  nearly cost 17 products their correct weights.

  Elddis has three such orphans — `/help-support/brochures` and two `*-specification`
  comparison pages listing every layout with its price. Orphan pages are *useful*: they are
  often exactly the roster or comparison view an adapter wants, and nobody links to them
  because they are not part of the sales funnel.

- **On WordPress, ask the site's own media library.** Where the sitemap holds pages,
  `/wp-json/wp/v2/media?per_page=100&media_type=application` holds *files* — every
  non-image upload, with its title and upload date, and it needs no authentication. RS
  Motorhomes is the case that proves it: not one PDF is linked from any page on that site,
  both the price list and the brochure sit behind an email form, and the endpoint returns
  three current specification documents regardless. **Take the date from the listing and
  never from the path**, which lies in both directions there — the 2027 documents are filed
  under `/2026/02/` and a 2026 brochure under `/2024/01/`. Asking costs one fetch, and a
  WordPress site announces itself in any page's `/wp-json/` or `wp-content` links.

### The maximum nose weight is collected, and never carried over

**Added 9 November 2026, caravans only.** TowCheck — FMLV's sister site — tells an owner
whether their car may legally tow a given caravan, and cannot answer without the caravan's
maximum nose weight. Every FMLV caravan page carries a link through to the matching
caravan on `towcheck.co.uk`, and that check is what the figure is for.

**Nova neither collects it nor exports it**, the requester, 18 November 2026. So it is not
an FMLV field, it is not getting one, and — the part that matters here — **the baseline can
never contain one.** There is nothing for a run to compare its reading against and nothing
to inherit, which is why found-or-blank below is the only behaviour available rather than
merely the chosen one.

So it is collected into `Caravan.max_nose_weight_kilograms` and written to **column BM of
both generated CSVs** — the upload and the readable copy alike — two blank columns past
`archived`, which is the last of FMLV's own. `caravan_schema.GENERATED_COLUMNS` is that
arrangement and `UPLOAD_COLUMNS` remains FMLV's 62-column template exactly, so nothing has
been added to, reordered within or removed from what the importer reads.

**Changed 17 November 2026**, on the requester's ask: it used to be written only to the
readable copy, in BK, and transposed to BM by hand every time. The two spacers are a
buffer rather than decoration — Steadfast's *export* already carries an `active` column in
BK that the upload template does not, so a column of ours hard against `archived` would
sit exactly where FMLV's own next one is likeliest to land.

**Proven, 18 November 2026.** This rested on FMLV's importer reading only as far as BJ,
which was the requester's understanding and nothing this repo could show. An Adria run was
then generated, deployed and uploaded carrying all three extra columns, and **it went
through clean** — so the arrangement is settled and the remaining caravan adapters can pick
the field up. The 65-column file is what a caravan run produces from now on.

`caravan_schema.OUTSIDE_FMLV_TEMPLATE` is what holds it out of `UPLOAD_COLUMNS`, and it is
not the same thing as the motorhome schema's `NOT_YET_IN_UPLOAD_TEMPLATE`: that one held
back a column Steadfast had built but not released, which is temporary by nature — it was
emptied on 30 November 2026 when they released column BN, and the mechanism remains for
the next one. This one is permanent.

Three rules, all the requester's, 9 November 2026:

* **Nothing proposes it and nothing decides it.** *"I don't think it needs to be something
  that's approved or rejected."* It is a finding, like the habitation fields — but recorded
  for **every** product rather than new ones only, because the column is meant to carry what
  this run read.
* **Found, or blank.** *"If it's not readily accessible, then we don't collect it and we
  leave it blank."*
* **Never carried over.** *"We don't carry over any nose weight figures in the same way that
  we do with other weights. So either it is current and factual, off the website, or we
  couldn't find it and it's blank."* This is the **one exception** to
  `missing-data-must-blank-not-inherit`, which everywhere else preserves a figure a run
  could not re-find. The reason is what the figure is for: a stale nose weight feeds advice
  about whether a tow is safe and legal, so it is worse than no figure at all.
  `output.build.build_upload_products` therefore assigns it unconditionally, including to
  `None`.

**Where it is actually published, which is not many places.** Of the seventeen caravan
adapters, four sources are known to carry a real figure:

| | what it says | read? |
|---|---|---|
| **Eriba** | `Maximum nose weight (kg) 100 100 100 100`, per layout, in the price list | yes |
| **Coachman** | `Maximum Hitch Weight`, on every weighed model's technical panel | yes |
| **Adria** | `Max nose weight 100`, in the technical-data PDF's mass block | yes, 17 Nov 2026 |
| **Freedom** | `Noseweight: 70kg`, on the model page | yes, 18 Nov 2026 |

**The other thirteen adapters have never looked.** A blank in BM therefore means one of
two quite different things today — the maker publishes nothing, or nobody has checked —
and only the four above distinguish them. Each adapter picks the field up when it is next
touched, the way the habitation findings were done, rather than in a sweep.

**What the stored snapshots say about the rest, 18 November 2026.** Every caravan snapshot
held locally was searched for `nose weight`, `noseweight`, `hitch weight`, `hitch load` and
`Stützlast`, HTML and extracted PDF text alike. Outside the four above the only hits were
Campod's empty label and Bailey's marketing line, both named below. That is a real signal
and not a proof: a snapshot only holds the pages an adapter already fetches, so a figure on
a tab nobody opens would not show up. Treat it as "no reason to expect one" rather than
"the maker publishes none".

**Adria states no unit on its line**, alone in a mass block where everything else is in
kilogrammes. It is read as kilogrammes and the provenance says the document does not say
so, which is the general rule: record the reading and name the assumption, rather than
leaving the figure out or quietly asserting it.

Campod prints the label with no value after it. Bailey's pages mention nose weight only as
marketing copy — *"centrally mounted gas locker for enhanced towing stability and reduced
nose weight"* — which is the trap worth naming: **grep for the label, then read the hit.** A
tooltip is not a specification. Swift publishes MTPLM and payload and no nose weight.

Absence of a hit in the snapshots held is not proof a maker publishes nothing — see the
Elddis orphan-page lesson above.

### A catalogue link can disappear from one language and survive in another

**Mini Freestyle, 9 November 2026.** A rerun would have failed outright: `catalogue_url`
found no PDF on `/en/`, which the adapter correctly treats as "the only source is gone".
It had not gone. The English 2026 catalogue was *unlinked* — still answering 200 at its old
address — because there is no English 2027 edition yet, and **`/fr/` links the 2027
catalogue**, which the English pages do not mention at all.

So when a document vanishes, check the other language homepages before concluding the
manufacturer has withdrawn it. The lesson generalises past catalogues: a maker who
translates their site will update the authoritative language first, and for a French or
German maker that is not English. Mini Freestyle's own catalogue says so outright — *"en
cas de version multilingue, c'est la langue française qui fait foi"*.

The trap that follows is worse than the missing link. The **site** had already moved to the
2027 roster and naming while the **English catalogue** still described 2026, so an adapter
pinned to the old URL would have gone on proposing a model the maker no longer sells, from
a document that still parses perfectly. A source that still answers is not the same as a
source that is still current — check the edition, not the status code.

### A download card can name the right market and link the wrong one

Weinsberg, 3 September 2026, and it is the nastiest near-miss found so far — because the
label is not merely unhelpful, it is *reassuring*.

`weinsberg.com/en-uk/support/catalogues-price-lists/` offers three documents on cards
reading **"Price list, UK"**. All three link the `global`, `DE-EN` editions, which quote
`List price in EUR including 19% VAT` on every spec page; the word `GBP` appears **zero
times** in either in-scope document. The sterling per-range lists exist, and are linked
from the range pages instead.

Every other rule in this file would have waved it through. It is the current model year, it
is the only price list on the downloads page, it is not a glossy catalogue, its filename is
undated in the way that matters, and the card says UK. "Read what a customer sees" —
the rule that caught Etrusco's mislabelled year — actively points the wrong way here,
because what the customer sees is the word UK.

So the check that works is not about the label or the filename at all:

- **Read the currency, and the tax rate, out of the document you actually downloaded, and
  assert on them.** `weinsberg.py` requires `List price in GBP including 20% VAT` on a page
  before it will take a price from it, and narrates a page offering EUR instead. That is one
  line, it is checked every run, and it is the only thing standing between a euro figure and
  `rrp_pounds`.
- **The same assertion makes a foreign-currency document safely reusable.** Weinsberg's one
  UK-priced range with no UK price list, X-PEDITION, has its specification read out of the
  euro document and its price taken from a sterling index card. Because the parser refuses
  the euro price by rule rather than by which file it was handed, pointing it at the
  European list costs nothing.

Generalise it as: **a price is the one field where the document's own units have to be
verified, not inferred from where the document was found.** Dimensions and weights announce
their units in the row label; a price announces its currency somewhere else entirely, and a
manufacturer selling into thirteen markets publishes the same table thirteen ways.

### A 404 can arrive with HTTP 200, so check the title

Also Weinsberg. `/en-uk/motorhomes/caracore/layouts/650-meg/` is served **200** with
`<title>404 - Page not Found | WEINSBERG</title>` and 34KB of chrome. Anything branching on
`status_code` reads that as a successful fetch of a page with no specification on it —
which is indistinguishable from a template change, and on a site where the per-layout page
is the thing you are looking for, it is indistinguishable from the page existing and being
empty.

Probing for a page that may not exist is a normal thing for an adapter to do (it is how
Weinsberg's two `EDITION [FIRE]` slugs were confirmed under `/en-uk/`), so **test the title
as well as the status** on any site whose 404 behaviour has not been checked. It costs one
`in` and it is the difference between "this range was withdrawn" and "this range parsed to
nothing".

### A card that renders is not a card that links

Third from the same site, and the reason "no single menu is a complete roster" needs one
more clause: `/en-uk/camper-vans/` renders a full card — name, price, key facts — for all
four campervan ranges, and **links only one of them.** The other three cards are
`<div class="link__button">` with no `href` anywhere in the served HTML.

So a link-following crawl of that page finds one range in four, while a human reading the
same page sees all four. Two consequences:

- **A card is a roster signal even when it is not a link.** Weinsberg's index is where
  X-PEDITION's only published sterling price lives, and where the survey first learned the
  range existed at all — its URL had to come from the German sitemap's slug.
- **Count the cards, then count what you can reach.** The gap between the two is the
  measure of how much of the roster the crawl is missing, and it is free.

### If the document is behind a name/email form

Two things, in this order.

**First, check whether the form is actually protecting anything.** Rimor's catalogue is
fronted by a lead-generation form (name, email, city, three consent boxes) and the PDF
itself sits unauthenticated on a public asset path — no token, no cookie. The form was
a front door, not a lock. A web search for the filename found it in a minute. Try that
before anything else; a gated-looking document may not be gated at all.

**On a Squarespace site, look in the page's own markup first — no search needed.** Twice
on 16 October 2026, with Fifth Wheel Co and RP Motorhomes, the page offering a brochure
behind an email form **also carried the PDF's own `/s/…pdf` path in its HTML**, and
fetching that served the document. Both adapters now rediscover the link per run and need
no stored copy and no manual step. One requester had filled the form in three times before
this was checked, so it is worth checking first.

One caution learned the same day: **the form and the site can serve different revisions.**
Fifth Wheel Co's emailed INOS brochure and the one their site links disagree on three
masses, and only the emailed one adds up. Where both are to hand, check them against each
other — see the exception recorded above under "The website overrules the PDF".

**If it really is gated, use Ben's details.** `config/reviewers.csv` holds them, and
there is standing permission to submit them to a manufacturer's catalogue or brochure
request form. This is what the form is for: a real person at the NCC asking a
manufacturer for their catalogue.

Two rules when doing so:

- **Never invent details.** Fabricated names and addresses go into a real CRM under a
  real consent flow, and they poison the manufacturer's data. Use the real ones or
  don't submit.
- **Tick only the consent that is required.** Read the labels: there is usually one
  mandatory "I have read the privacy policy" box and one or two optional marketing and
  profiling consents. Rimor's form validates `privacy_1` only. Leave the optional ones
  unticked — the permission is to request a document, not to sign the NCC up for a
  manufacturer's marketing.

Say in the survey document which route was used, and if a form was submitted, say so
explicitly at the checkpoint.

### A document a run cannot fetch can still be stored, if the live site audits it

Sometimes the only source for a manufacturer's masses is a document behind a form that
posts to itself, so the PDF's URL exists only after a human submits it, and the file is
not publicly indexed. Both routes above fail, and the choice is between recording nothing
and recording figures the adapter cannot re-read.

**Record them — but only alongside something that can tell when they have gone stale.**
A stored table that cannot notice it has rotted is a liability. One the live site audits
is not, and the audit is usually free, because the website almost always publishes
*something* that overlaps with the document. Dreamer's model pages give a height and the
range tiles a length; the document gives those too, so each run compares them.

Build two checks, and run them every time rather than trusting the transcription:

1. **The document against itself.** `MIRO + payload == GVW` is the usual one. Make sure it
   is not trivially true — if every model is 3,500 kg, agreement proves nothing. Dreamer's
   nineteen include three vans at 3,300, 3,175 and 3,070 kg, and all three land exactly,
   which is what makes the other sixteen believable.
2. **The document against the live site**, on whatever they share. A divergence does not
   mean the masses are wrong, so do not drop the product — say it out loud. The height
   is usually the first thing to move when a model is revised.

Two further rules:

- **Record the base finish only.** These documents list each model two or three times —
  `D43 FUN`, `D43 FUN +`, `D43 SELECT SAPHIR` — because they are configurators on paper.
  The trimmed version carries extra equipment and a few more kilos, and the settled rule
  takes the base vehicle.
- **Where the stored document and the live site disagree, the live site wins.** Requester's
  ruling on Dreamer, 12 November 2026: *"let the length stated on the website take
  precedent if there's a conflict like that."* The site is re-read every run and the
  document is not, so the site is the fresher of the two by construction. Say which was
  taken in the provenance.

Name the file and the date obtained in the constant's docstring. The next person needs to
know what to re-request and how old what they have is. `dreamer.SPECIFICATION_2027` is the
worked example.

## Then: parsing a spec table is where the real risk is

For a PDF-sourced manufacturer, finding the numbers is easy and *attaching them to the
right product* is hard — and it fails silently. Swap two columns of a Morelo page or
misjoin two Swift tables and you get plausible, internally consistent motorhomes
carrying each other's weights and prices. Nothing downstream flags it and a reviewer
accepts the change.

Three defences, all of which earned their place:

- **Never infer a column from reading order alone.** pypdf emits runs in content-stream
  order, which on some Morelo pages is right-to-left. `fetch.pdf.extract_positioned_text`
  gives coordinates — but note that pypdf also fails to place *some* runs (reporting
  (0, 0)), so coordinates can't be trusted blindly either. See [`morelo.md`](morelo.md)
  for the rule that satisfies both.
- **Parse runs, not lines, wherever cell boundaries carry meaning.** A line is a lossy
  rendering of a table: joined up, `CLIFF 540 V` and `CLIFF 540` followed by a stray
  `V` are the same string, and Sunlight sells both. Where a value can contain a space,
  run boundaries are the only thing that says where a cell ends.
- **Look for arithmetic the manufacturer publishes against itself.** Morelo and Swift
  give MTPLM, MRO *and* payload, so `payload == MTPLM − MRO` is a free check on the
  parse — per column for Morelo, per join for Swift. Sunlight publishes no payload but
  prints each mass with its ±5% tolerance band, which is self-consistent in the same
  way and serves the same purpose. Look for *some* redundancy in the document; there
  has been one every time. Products that fail it are dropped rather than proposed. It
  catches misaligned columns, not mislabelled ones.

  Rimor publishes no payload *and* no MRO, so its redundancy is **cross-document**: the
  range leaflet republishes every layout's `length x width`, and the body-style listing
  republishes the seats and berths that the model's own page states. Where one document
  has no internal arithmetic, look for a second that says the same thing twice — and
  compare as an **unordered multiset**, since the leaflets extract in scrambled reading
  order and any position-dependent comparison would be checking noise.

One trap common to all of them: when slicing a row's values, **stop at the next row's
label** rather than taking a fixed count. A short row otherwise swallows the following
label, padding the count back to what was expected and defeating the very check meant
to catch it.

Anchor row patterns on whichever end of the row is **typed and fixed-width**. Swift's
rows have ragged engine prose on the left and a fixed run of metres/integers/`kg` on the
right, so every pattern anchors right and never parses the left at all.

## What Adria's survey found

Kept because it is still the pattern for a JS-driven catalogue, and some manufacturer
will have one.

A model-range page's plain HTML is nearly useless: no price, no specs, sometimes not
even the layout list, because the actual data loads via client-side JS after the page
renders. This should be checked first for every manufacturer — fetch the page with
plain `httpx` (`fetch/http.py`) and look for the numbers before reaching for a browser.

Two different pieces of data lived in two different places, discovered by two different
means:

1. **Layout, trim, berths, price** — inside a JSON blob attached to a scroll-triggered
   AJAX call (a Laravel Livewire component, in Adria's case), invisible to a plain HTTP
   fetch and invisible to a browser fetch that only waits for `networkidle` — it had to
   be found by watching the network panel while actually scrolling the rendered page.
2. **Weights and dimensions** — nowhere in that JSON. Found only by chasing a "download
   technical data" button through to its PDF, which turned out to sit at a predictable,
   unauthenticated URL keyed by a product ID that *was* in the JSON. Once known, that
   PDF is a plain deterministic fetch — no browser needed for it at all.

**A scroll-triggered load can be missed by scrolling too fast, and it looks identical to
having no data.** Adria's three 60Y range pages returned zero captures for a reason that
was not in the adapter at all: `BrowserFetcher` scrolled in 2000px steps against a 720px
viewport, which tiles a page with gaps, and the element carrying `x-intersect` is 20px
tall. It fell in a gap, was never on screen while the page was still, and its
intersection observer never fired. The same element on the ordinary range pages happens
to land inside a rest position — which is the only reason the adapter ever worked.

Two things generalise:

- **Never scroll further than a viewport per step.** `_scroll_to_bottom` now caps every
  step at half a viewport so consecutive positions overlap. Fixed in the shared fetcher,
  so no adapter has to know about it.
- **Narrate "no captures", because silence is ambiguous.** A page that yields nothing
  looks exactly like a page with no lazy-loaded data, so this presents as "those pages
  must be built differently" rather than as a defect. Any adapter capturing XHR should
  say out loud when a page it expected to fire made no matching call.

The general shape this suggests: **expect two fetches per product, not one** — a
JS-rendered page (or its underlying AJAX response) for identity/price/layout, and a
separate, often-plain-HTTP, document for the numeric technical spec. Don't assume the
spec sheet is reachable from a static URL pattern alone; it was only found by reading
what a real interaction (the "download" button) actually requested.

## Adapter interface

`adapters/base.py` defines the shared shape:

- `Provenance(source_url, snippet)` — where one field's value came from, for the reviewer.
- `ExtractedMotorhome(motorhome, provenance)` — a `Motorhome` plus a `{field_name:
  Provenance}` map. Not every field needs an entry.
- `Adapter.collect(http, browser, snapshot_dir) -> list[ExtractedMotorhome]` — one
  method, not fetch/parse split. For a JS-driven catalogue, deciding what to fetch next
  (e.g. which PDF) depends on content already fetched, so the adapter owns its whole
  fetch-then-parse sequence. Every fetch still goes through `Fetcher`/`BrowserFetcher`,
  so everything is still snapshotted to disk regardless (DESIGN.md §6.6).

`fetch/browser.py`'s `BrowserFetcher.fetch_with_capture()` is the one genuinely
manufacturer-agnostic addition this required: render a page, optionally scroll it in
steps, and snapshot any XHR/fetch response whose URL matches a substring. Scroll-
triggered lazy loading is common enough on modern marketing sites that this is written
as a generic capability, not something specific to Adria.

### A specification behind a button: `click_selector`

Added 11 September 2026, for Pilote, and written as a generic capability for the same
reason. **Both `fetch()` and `fetch_with_capture()` take `click_selector`**, press the
first element matching it, and snapshot the DOM as it then stands — so nothing downstream
needs to know a click happened. Pair it with `settle_ms` when the content arrives over the
network rather than from markup already present.

```python
result = browser.fetch(
    url,
    click_selector="text=Technical information",
    settle_ms=3000,
    on_progress=on_progress,
)
```

Three things about it are deliberate, and each is a rule rather than an implementation
detail:

- **A missing selector is narrated, not raised.** A renamed button is the same class of
  problem as a spec row that has moved: the page still yielded its markup, the fields
  behind the click simply come back empty, and that reaches a reviewer as a field not
  found. Raising would lose every other product in the sweep. Pass `on_progress` so the
  miss is visible.
- **`.first` is explicit**, so a selector matching several elements clicks the leading one
  instead of failing a strictness check. **This is also the trap**: prefer a selector on
  the control itself (`button.btn-popup`) over a text match. Pilote's popup contains an
  `<h3>Technical information</h3>`, so `text=Technical information` matches the heading
  before the button — and **clicking the wrong element neither fails nor times out**, so
  nothing is narrated and it looks as though the panel simply had no data. That cost an
  afternoon and a wrong conclusion in `pilote.md`.
- **Clicking is reading, not API access.** It lets the site's own JavaScript make the call
  it would make for any visitor. That is categorically different from taking a credential
  out of the page source and calling the backing service directly — Pilote's page leaks an
  Airtable personal access token, and `pilote.md` records why that route is refused even
  though it would be easier.

The cost is real and worth planning for: a click means a full browser render per product,
so a 43-page manufacturer takes minutes rather than the seconds a plain-HTTP sweep takes.
Check the plain HTML first, every time.

## What to check for the next manufacturer

- **Is there a brochure or price list PDF with a spec section?** Check this first — see
  the top of this file.
- Does the plain-HTML page already have the numbers? (Don't reach for the browser
  before checking.)
- If not, is the real data in a JS framework's own state/AJAX payload (React/Vue
  hydration data, a Livewire snapshot, a GraphQL call)? Read the rendered DOM's
  `<script>` tags for a state blob before assuming a browser render alone is enough —
  Adria's data only appeared after triggering a *scroll*, not just a load.
- Is there a "download spec sheet" / "compare" / "brochure" button? Follow it — it may
  resolve to a stable, unauthenticated, non-JS URL that's cheaper to fetch directly than
  scripting the interaction that produces it every time.
- **Is the specification behind a button rather than absent?** Pilote's figures are in no
  server-rendered HTML at all and appear only once "Technical information" is pressed. Try
  `click_selector` before concluding a field cannot be collected — and note that a click
  can reveal *more* than expected: Pilote's also yields a per-model standard-equipment
  list, which is a better habitation source than the emailed brochure it replaced.
- Are weights/dimensions ever in the HTML/JSON path at all, or always PDF-only? This
  was Adria's answer; DESIGN.md §9 open question 6 expects this to vary by manufacturer.
- **Does the roster agree across the sitemap, the navigation and the range index?** Take it
  from the sitemap and reconcile — see "No single menu is a complete roster" above.
- **Does your verification probe fail where the adapter fails?** A throwaway script with a
  fallback the adapter lacks will report a healthy parse while the adapter collects nothing.
  Etrusco's first live run returned zero products for exactly this reason.
- **Does the same site label the same field differently per vehicle type?** Elddis heads its
  spec block `Technical Specification` on motorhomes and `Technical Specifications` on
  campervans, with `NOTES` against `Notes` — one plural away from silently dropping all 15
  campervans while collecting all 34 motorhomes. A count that looks plausible is the only
  symptom. Check one page of *each* type before trusting a label, and prefer the roster's
  own count over "it parsed" as the success condition.
- **Check the units per range, not per site.** Elddis publishes millimetres everywhere
  except its three newest campervans, which use metres to two decimal places — so a
  pattern anchored on `mm` returns nothing for those three, and their dimensions are
  genuinely only good to the nearest 10mm. A brand-new range is where a template
  convention breaks.
- **If a `--range` selector is not an FMLV range, declare `baseline_in_scope`.**
  `cli.baseline_scope` matches the selector against `manufacturer_range` by default, which
  is right whenever the two coincide. Wingamm's don't: three of its five documents are one
  range (`Oasi`) and `cli.resolve_ranges` keys on a *unique* label, so the labels must name
  documents (`Oasi 690`) instead. The default then scoped a two-product run to **zero**
  baseline rows and proposed both as new. Scope on `model` where the range column is the
  thing you are proposing to change — scoping on a column mid-rename misses the row you are
  renaming and duplicates it.
- **Run `--range` before calling an adapter done.** A completeness check that compares a
  run against the manufacturer's full published roster will cry wolf on every legitimate
  single-range run unless it is gated on what was actually *requested*. Elddis's did, and a
  check that fires on correct runs trains a reviewer to ignore it — which is worse than not
  having one.
- **Read the export's `year` column before writing up "disappeared".** Elddis's export has
  77 un-archived rows against 49 products on sale, which reads as 48 discontinued vehicles
  — but `cli._is_current_model_year` already drops them, because they carry 2024 and 2022.
  The baseline the diff sees was 29 and nothing disappeared. Count against the *filtered*
  baseline, not the raw export.

## Writing a caravan adapter

Bailey's is the first (`src/adapters/bailey_caravan.py`, `docs/adapters/bailey.md`), and
the shape it settled is worth reusing.

**A manufacturer that builds both gets two adapter modules, not one with a flag.** They
are different URLs, a different specification table and a differently-shaped product.
Declare `VEHICLE_CLASS = VehicleClass.CARAVAN` at module level — omitting it means
motorhomes, which is why none of the seventeen motorhome adapters needed an edit — and
register the module in `_MODULES`; the `(manufacturer, class)` key is derived from what
the module declares, so it cannot drift.

Import the sibling's parsing helpers rather than reimplementing them. Bailey's caravan
pages use markup identical to its motorhome pages, so `bailey_caravan.py` imports
`_field`, `_kilograms`, `_metres_to_mm` and `_leading_int` from `bailey.py` unchanged.
`swift_caravan.py` goes further and imports `parse_layouts_json`, `range_and_model` and
`find_quick_guide_url` too: Swift's caravan ranges are served by the same CMS template as
its motorhome ranges, one `data-product-layouts-data` block per range page.

**Which existing adapter to copy is decided by the site's shape, not by the product
area.** Bailey's caravan adapter is one page per vehicle with a literal spec table; Swift's
is one page per range with embedded JSON, so it was built on `swift.py` and took only the
field mapping and the domain rules from `bailey_caravan.py`. Reaching for the nearest
caravan adapter because the run is a caravan run is the wrong instinct.

**Four lengths, and they are not interchangeable.** `internal_length_mm` is the habitable
space; `exterior_body_length_mm` is the body; `shipping_length_mm` adds the towing hitch,
so it is always the larger of those two; and `awning_length_mm` is an awning rail
measurement rather than a vehicle dimension at all — it routinely exceeds the body length.
Getting shipping and exterior body the wrong way round is the most plausible single
mistake available: both are lengths, both sit in the same table, and on any one product
either ordering looks reasonable. `validation` makes it an error rather than leaving it to
a reviewer's eye.

**`exterior_body_length_mm` is out of automated scope.** Bailey do not publish it at all,
and the requester reads that as an industry trend rather than one brand's omission
(3 September 2026). Do not add it back for a manufacturer that happens to publish it
without asking first — whatever FMLV already holds is left untouched.

> **Asked for the first time on Eriba, 7 September 2026, and the answer was yes.** So the
> rule is a requirement to *ask*, not a prohibition — and the question is cheap enough to be
> worth asking whenever a brand publishes the figure distinctly. Eriba does: `Body length
> (exterior) (cm)` sits in the same table as the shipping length and the interior length,
> under three separate labels, so there is no risk of the confusion the scope rule protects
> against. Note this does **not** re-open it for a brand that publishes one ambiguous
> "length" — ask again, per case.

**The payload check is `mtplm - mro == published_payload`, and `published_payload` is not
always one column.** There are two — `personal_effects_payload_kilograms` and
`optional_equipment_payload_kilograms` — and they must *sum* to `mtplm - mro`. On Bailey's
and Adria's 92 products the optional column is blank throughout, so the check collapses to
the personal-effects figure alone. **Swift's four Elegance Grandes are the counter-example**
(3 September 2026): FMLV holds 160kg personal effects plus 41kg optional equipment against
a 201kg derived payload. Report a mismatch rather than dropping the product: six of Bailey's
81 fail it on FMLV's own published figures.

**Counted across every caravan export on disk, 7 September 2026 — 515 rows over Bailey,
Swift and Eriba — the split is vanishingly rare and worth knowing exactly:**

| How the two columns are filled | Rows |
|---|---|
| `personal_effects` only | **487** |
| `optional_equipment` only | 21 |
| **both** | **7** |
| neither | 0 |

- **All 7 splits are one Swift range**, and they are the *same* split repeated: `160 + 41 =
  201` on the four 2026 Elegance Grandes and the three 2022 Elegance rows. The 41kg is
  identical on every one, so it is a published range-level figure rather than anything
  computed per layout. There is no second brand doing this.
- **Three of the 7 do not sum.** The 2022 Elegance rows carry `160 + 41 = 201` against a
  derived `231` — 30kg unaccounted. They are superseded rows, but it is a reminder that a
  split found in the baseline is not self-evidently right.
- **The 21 `optional_equipment`-only rows are all Eriba, and they are the wrong column.**
  Every one holds precisely that row's own `mtplm - mro`, with the REQUIRED
  `personal_effects` column left blank — the inverse of what the field guide asks for and of
  what Bailey and Swift do. See [`eriba.md`](eriba.md#what-the-fmlv-baseline-holds).

So the default is unambiguous: **the derived payload goes in `personal_effects`, and
`optional_equipment` gets provenance with no value** so a reviewer can clear a stale figure.
Populating both is for a manufacturer that publishes a genuine split, and no surveyed one
does — Eriba publishes an optional-equipment *allowance*, which is a ceiling on what may be
ordered and not weight that is present, exactly as the motorhome rule for that same label
says.

**A manufacturer's single published payload figure may be the total rather than the
personal-effects half — emit it anyway, and know which four products it will argue with.**
The requester's instruction (4 September 2026) is that two published masses determine the
payload, so a blank column beside them is the wrong answer: derive it as `mtplm - mro`,
exactly as `swift.py` does for `mh_payload_kilograms`, and say so in the provenance.

Where FMLV holds a **non-blank optional figure**, that total would leave the optional
column in place and the row over-stating its capacity — Swift's four Elegance Grandes would
read 242kg against 201kg. The requester's rule (4 September 2026) resolves it: *where a
model previously had a split and no longer does, take the one published figure and use it
as the personal-effects total.*

So **record provenance for `optional_equipment_payload_kilograms` with no value.**
`diff.compare` turns a value-to-nothing change into a confirm-or-clear row rather than a
silent blanking, so the reviewer clears it with the "Leave blank" action and the two
columns then sum to the published total. Where FMLV already holds it blank the field comes
back confirmed and no row appears. `_validate_caravan_payload` is the backstop either way.

Two things this leans on, both worth knowing before copying it:

- `compare_fields` walks **every field an adapter records provenance for**, in scope or
  not — which is what lets an adapter speak about an out-of-scope column at all.
- On a **new** product an empty out-of-scope field is skipped rather than proposed, since
  there is no stored figure to clear. An empty *in-scope* one is still proposed: that is
  `swift._body_type_basis`'s feature, where the reviewer is offered a choice the adapter
  could not make.

**Body type is nearly always `type_rigid`.** `type_micro` needs **both** the
manufacturer's own naming **and** MTPLM of 1250kg or lower — a micro should be towable by
a very small car. Weight alone would have mislabelled thirteen products across Bailey and
Adria; Bailey's Discovery D4-2 is 995kg and FMLV holds it as rigid, as is Swift's 1043kg
Basecamp. Folding and pop-up exist in the schema but no surveyed brand builds one yet.

**Wingamm's two Rookies are the first products to meet the micro test** (17 September
2026), and how that was found is the point. `wingamm_caravan.py` first asserted `RIGID`
unconditionally, copying `bailey_caravan.py` and `swift_caravan.py`, and the dry run
against the real export proposed downgrading two rows FMLV already held as `type_micro`,
correctly. Both halves are there — 1000kg and 1200kg, and Wingamm's own word for the line
throughout (*"Luxury Mini Caravan With Fiberglass Monocoque"*).

Two things worth taking from it. **Apply the rule, do not assert its usual answer**: a
constant is right until it is not, and the brand that breaks it will not announce itself.
And **the manufacturer's naming can live at range level** rather than on each layout — the
Rookie L's own page never says "mini caravan" and the range index says it of both, so an
adapter looking only at the layout page would have got one of the pair wrong.

### A scrape that falls to zero: ask where the data went, not what the selector missed

Coachman's run #283 collected 0 products against 11. The reflex is to find the renamed
class and loosen the pattern onto it. That was the wrong question: the homepage carried
no price, weight, berth count or seat count **in any markup at all**, so there was
nothing a looser pattern could have found.

Count the labels before touching the selector. `MTPLM` appearing zero times on a page
that used to print it eleven times is a different fault from `listings--posts--grid`
appearing zero times — the first says the data left, the second says the markup moved.
They need opposite fixes, and the cost of confusing them is a pattern loose enough to
match something it should not. Swift's 2026 brochure, still live beside the 2027 guide,
is what that costs when it goes wrong.

Then look for the figures elsewhere on the same site before concluding they are gone.
Coachman's were already being read, on the range pages, by this same adapter — which had
been fetching that panel for six weeks for three other fields and could have had the
whole set from it at any point.

### `automatic_available`: an option counts, and silence is blank

FMLV added column **BN, `automatic_available`**, on 3 November 2026. It records whether an
automatic-gearbox version of the model can be had at all. It is **not** part of the
`automatic_*` group beside it: those four columns are the automatic's own weights and
prices, and the requester asked specifically that this be collected without them —
*"not weights or dimensions, of automatic, simply if an automatic version is cited"*.

Three states, and all three are used:

| Source says | Record |
|---|---|
| An automatic is offered — standard **or** as a paid option | `Yes` |
| An automatic is explicitly ruled out | `No` |
| Nothing either way | **blank** |

`adapters/gearbox.py` holds the vocabulary; an adapter passes its lines in and gets back
`(available, the line that said so)` or `None`. Three things about it are worth knowing
before you wire a new manufacturer in.

**A paid option is a `Yes`.** This is the one rule that runs opposite to `habitation`,
where reading an extra as fitted is the classic error. An automatic is a factory option
on nearly every chassis FMLV holds, so filtering option lines out would discard almost
every true answer. `gearbox` therefore reads its lines **unfiltered**, and must never be
handed `habitation.usable_lines`.

**Silence is blank, not `No`.** Most manufacturers' sites never raise the subject. A
blanket `No` on silence would put an unevidenced negative on roughly sixty brands, and
FMLV's own data argues against it: Rimor's first export under the new template carries
`Yes` on all 39 rows and `No` on none. A `No` needs a sentence that actually denies it —
and note that *"6-speed manual gearbox"* is **not** one, because naming the standard
gearbox says nothing about the options list.

**Column BN is live, as of 30 November 2026.** It was held out of every upload from the
day it was added, because Steadfast had built the column but not released it and a file
carrying it was rejected — see `schema.NOT_YET_IN_UPLOAD_TEMPLATE`, now empty. A Nova
export of Atom downloaded that morning settles the position the 3 November note could
only assume: the export is **70 columns with `automatic_available` at BN**, and `COLUMNS`
is byte-identical to that header minus the read-only `active`. Uploads now carry all 69
columns, and the blank third state is written as a blank cell.

**Read the whole page, not the specification table.** The gearbox belongs to the base
vehicle, so it is rarely in the table describing the conversion: Globe-Traveller print
`Automatic gearbox` twelve times on a model page and not once in the spec table.
`gearbox.lines_from_page` exists for this. Reading a whole page is only safe because the
vocabulary is narrow — the word `automatic` on its own is never matched, since a
specification is full of automatic energy selection, automatic ignition, automatic gas
changeover and automatic levelling. Every pattern demands a gearbox word beside it or a
chassis maker's trade name (`Hi-Matic`, `9G-Tronic`, `EAT8`, `PowerShift`, `DSG`).

### One range blank and the rest `Yes` is a wording you don't know, not a silence

Auto-Trail's run on 16 December 2026 put `Yes` on 27 products and left the four
Adventures blank. The reviewer's reasonable reading was that the adapter was not looking
hard enough, and the obvious fix was to point it at the price list — which does, plainly,
price three automatics for that range.

The actual cause was narrower. The Adventure is Auto-Trail's **Peugeot** range, and
Peugeot's technical specification names the gearbox without ever using a gearbox word:

    Standard engine 140BHP
    140 manual    - Max. Torque 350Nm   Included
    140 automatic - Max. Torque 380Nm   Cost option
    180 automatic - Max. Torque 450Nm   Cost option

Their Fiat and Ford documents say `Fiat 8 speed automatic gearbox`, which this vocabulary
has read since the day it was written. Nothing was wrong with the adapter and nothing was
missing from the source. **One manufacturer can speak in two house styles, because the
house is the chassis maker's, not theirs** — and a field that is blank on exactly the
range with a different base vehicle is pointing at the vocabulary, not at the scraper.

So: when one range is blank and its siblings are not, open that range's document and read
the lines around the field before widening where you look. Reaching for a second document
would have worked here, and would have hidden a gap that affects every Peugeot-based
range in FMLV.

**What that costs when the vocabulary grows.** `140 automatic` has no gearbox word, so
matching it means matching a bare number beside the word — and four lines below it in the
same table sits `Max. axle loading (front/rear) - 3,650kg automatic - 1850kg/2000kg`. The
number has to prove it is an engine, which these documents let it do two ways: a unit
(`140bhp automatic`) or a torque figure on the same line (`- Max. Torque 380Nm`). Nothing
but an engine is quoted in Nm. See `_AUTOMATIC_ENGINE_VARIANT`.

### Quote the plainest line that agrees, not the first one

The verdict and the sentence shown beside it are two decisions, and only the first was
being made. `automatic_available_from` returned the first line that matched, and on
Auto-Trail's Adventure price list that was the footnote:

    *Adventure 64 is not available with a 180bhp 8-speed automatic gearbox
    ...
    140bhp 8-speed automatic gearbox   £2,375.00   £475.00   £2,850.00

Both lines assert an automatic, and both are a `Yes` — the 64 is barred from the 180bhp
automatic and can have the 140bhp one. But the reviewer was shown *"An automatic version
is offered: ... is not available with ..."*, which reads as a contradiction and invites
the rejection of a correct value.

A reviewer cannot check a figure they have been given bad evidence for, so the line
quoted is part of the output, not decoration. `gearbox` now prefers an assertion carrying
no qualifier. **This cannot change a verdict** — a denial is still matched first and
across every line — so it is safe to apply to every adapter at once, which is the only
reason it was.

### A gearbox named as another feature's condition says nothing about the gearbox

`gearbox.automatic_available_from` reads a page's lines and returns `True`, `False` or
nothing. Give it a whole equipment list and it can return a confident, wrong `False`.

Dreamer's Select list, in order:

```
Adaptive cruise control - manual transmission only
Lane-keeping assist and warning - manual transmission only
Lane-keeping assist, warning and centring - automatic transmission only
```

The first line reads as an automatic being ruled out. It is nothing of the kind — it is a
caveat on a *driver-assistance feature*, and the third line proves an automatic exists.
Accepting the first writes an explicit `No` into FMLV where the correct answer is `Yes`,
and an explicit `No` is worse than a blank: a blank asks a question, a `No` answers it.

**So filter to the lines that state an offering before calling it.** The reliable test is
that an offering names the base-vehicle make, because a manufacturer listing a gearbox
lists the engine with it:

```
FIAT 140 hp automatic transmission, 3.5T - LIGHT DUTY     <- an offering
FORD EcoBlue 2.0-litre 136 hp engine with manual transmission   <- an offering
Adaptive cruise control - manual transmission only        <- a caveat, discard
```

`dreamer._transmission_lines` is the implementation. The same shape will appear on any
manufacturer whose equipment list qualifies ADAS features by gearbox, which is most of
them now — the feature genuinely differs between the two transmissions, so the caveat is
honest and common and will keep turning up.

### The `automatic_*` columns are for a maker who prices the automatic separately

The four columns beside `automatic_available` — `automatic_mro_kilograms`,
`automatic_mh_payload_kilograms`, `automatic_rrp_pounds` and
`automatic_price_min_range_pounds` — went unwritten by every adapter until **Landseer, 10
November 2026**, because no manufacturer surveyed before them published a separate figure
for the automatic. The guide's instruction is plain enough: *"IF AUTOMATIC OPTION, COMPLETE
THESE EXTRA COLUMNS TO FEATURE IN AUTOMATIC FILTER RESULTS (otherwise leave blank)"*.

**So fill them where, and only where, the manufacturer publishes a figure for the automatic
specifically.** Landseer's price list prints

```
2027 Landseer Custom 2.0 - 150ps 6 Speed Manual (SWB)     £76,000
2027 Landseer Custom 2.0 - 170ps 8 Speed Automatic (SWB)  £79,950
```

which is two published prices for one product, not two products: the gearbox is an option,
not a model. The manual's price is `rrp_pounds` on the base-vehicle rule, and the
automatic's goes to `automatic.rrp_pounds` — which is the field path `diff.compare` uses,
since the model holds these under a nested `AutomaticVariant`.

Three things follow:

- **Fill each column independently.** Landseer publish an automatic price and no automatic
  weight, so the two mass columns stay blank. Deriving a weight because the price was found
  is the inheritance error under its own name.
- **An automatic-only model fills them with its own single price.** Landseer's PHEV is a
  *1 Speed Automatic* with no manual offered, so its one price is both `rrp_pounds` and
  `automatic.rrp_pounds`. That looks like duplication and is not: the two carry different
  claims, one the model's price and one the automatic's. Until 30 November 2026 these
  columns were also the *only* thing putting an automatic-only product into FMLV's
  automatic filter, because `automatic_available` was held out of uploads.
- **This does not weaken the identical-uplift rule above.** A gearbox priced at one uplift
  across a range is still an option rather than a model — it just happens to be an option
  FMLV has four columns for.

### Beware the habitation module's `mattress` exclusion when a bed is named once

`habitation.bed_types_from` skips any line containing `mattress`, which is right far more
often than it is wrong: "bed linen and mattresses" is ordinary equipment copy that read as a
bed gave products beds nobody published. But it costs a real type where the **only**
statement of a bed's shape is in a line that also sells the mattress — Landseer's Artemis
says just *"Custom Design Premium Memory Foam Mattress – 6' 5" Transverse Bed"*, and its
`transverse_bed` is lost.

**Do not loosen the filter for one brand**; it is shared by every adapter. Bed types are a
*finding* a person types in by hand, so the fix is to put the manufacturer's own sentence in
front of them — narrate the bed lines through `on_progress`, as `landseer._narrate_habitation`
does. The same applies to any habitation field whose evidence the vocabulary cannot reach:
state it, do not force it.

### A lifting roof does not change a caravan's body type

**Rule from the NCC side, 7 September 2026: the type is rigid even where the manufacturer's
own name for the roof is "pop up". It holds for every brand — asked and confirmed for Eriba,
Bailey and Swift together.**

Eriba is the case that raised it, and it is the strongest possible version of the question,
because nothing here has to be inferred from a photograph: Eriba publishes a `Roof type` row
in the same table as the weights, reading **`Pop-up roof`** on six Touring layouts,
`Sleeping roof` on six more, and `Fix roof` on the six Novaline. FMLV's own baseline had
followed that wording — `type_pop_up` on 15 of the 21 current rows, exactly the 15 with a
raisable roof.

**That baseline is wrong and the adapter corrects it.** The reasoning, in the requester's
terms: an Eriba is a hard-sided caravan whose roof panel lifts, and `type_pop_up` is not a
description of a roof — it is a description of a *kind of caravan*, the folding sort a UK
buyer means by the term. So the manufacturer's vocabulary loses to FMLV's.

Three consequences worth keeping straight:

- **`type_folding` and `type_pop_up` still have no product behind them**, and the bar for
  either is a caravan whose **walls** fold or rise, not its roof. `type_rigid` is the
  answer for every caravan surveyed but two — 21 Eriba, 23 Bailey, 26 Swift, 4 Bessacarr —
  the exceptions being Wingamm's two Rookies, which are `type_micro` on the rule above.
- **The manufacturer's own naming is decisive for `type_micro` and for nothing else.** That
  asymmetry is deliberate and it is easy to over-read: the micro rule spells out "the
  manufacturer calls it one", so a brand's vocabulary is *part* of that test. No other value
  in the enum works that way.
- **Say where the roof went.** It is a real feature and often the reason a range exists, so
  quote the manufacturer's row in the `body_type` provenance. `bailey_caravan.py` and
  `swift_caravan.py` both assert `RIGID` unconditionally and say so in the snippet; the
  wording should cite this rule rather than a claim about what one brand happens to build,
  which would look falsified the first time that brand ships a pop-top.

> **This replaces an earlier, narrower version of this note** written on 7 September before
> the Eriba export had been fetched, which reached the same answer from the wrong evidence
> and was withdrawn for a day when the baseline turned out to disagree. The lesson stands on
> its own: **fetch the baseline before writing a rule about what a field means.**
