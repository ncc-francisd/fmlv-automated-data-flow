# Auto-Trail — site survey and adapter notes

Surveyed 13 August 2026, against the **2026 season** website technical specifications.

Auto-Trail is the sixth manufacturer surveyed, and the cleanest source yet. It is the
first where **attribution is free in a PDF**: every range publishes a "Website Tech Spec"
document that devotes a run of whole pages to one model at a time, with the model name
repeated as a running header. There are no side-by-side columns anywhere, so the entire
class of column-misalignment failure that dominates [Morelo](morelo.md),
[Swift](swift.md) and [Sunlight](sunlight.md) — and that defeated
[Rimor](rimor.md)'s catalogue outright — simply does not arise.

**37 layouts across 10 ranges, 10 PDF fetches plus range-page discovery, no browser:**

| | Ranges | Layouts |
|---|---|---|
| Motorhomes | Expedition Coachbuilt, Excel, F-Line, Imala, Frontier, Grande Frontier | 21 |
| Campervans | Adventure, Expedition, V-Line SE, V-Line Sport | 16 |

**That was the August 2025 roster. Three of those ten ranges are now withdrawn,** and the
adapter walks seven. Each left on the same three site signals — the range page 404s, the
relevant `*-range-sitemap.xml` omits it, and the 2027 price list has no section for it:

| Range | Products | Established | Confirmed by Auto-Trail |
|---|---|---|---|
| Adventure (campervans 55, 65) | 2 | 27 Oct 2026 | the 2027 NEC line-up lists "Adventure — All New" among the *motorhomes* |
| Expedition Coachbuilt (C63, C71, C72, C73) | 4 | 9 Nov 2026 | yes — email, 9 Nov 2026 |
| V-Line SE (540, 610, 635, 636 SE) | 4 | 9 Nov 2026 | yes — email, 9 Nov 2026 |

Auto-Trail's marketing executive wrote to the NCC on 9 November 2026: *"Yes that's right,
the Expedition Coachbuilt and V-Line SE ranges have ended for 2027."* The site had already
said so; the email removes the possibility that three signals were three symptoms of one
rebuild. Ten live FMLV products go with these ranges, and the 2027 Adventure coachbuilts
replace the first of them. See the Adventure section below.

The withdrawn paths are not left on the roster to 404 forever — a 404 a reviewer learns
to expect is a 404 they learn to ignore — but they are not simply deleted either. Each
sits in `WITHDRAWN_RANGES` with what was established and when, re-checked every run, so a
range that comes back says so on the run it comes back.

## What the user brought to the survey

Ben supplied the example model page and the Expedition Coachbuilt tech spec PDF, and
both turned out to be the right documents — the tech spec PDF is the source this adapter
parses. He also flagged, in advance, that **Expedition is used twice**: once as a
coachbuilt motorhome range and once as a campervan range. That is correct and it is the
single most important naming hazard on this site (see below). Nothing he gave was
superseded.

## The two Expeditions

Auto-Trail sells:

- **Expedition Coachbuilt** — 4 motorhomes, C63/C71/C72/C73, on
  `/motorhomes-range/expedition-coachbuilt/`, spec PDF `...Tech-Spec-Expedition-Coach.pdf`.
- **Expedition** — 7 campervans, 54/66/67/67 Flex/68/68 XL/68 XL Flex, on
  `/campervans-range/expedition/`, spec PDF `...Tech-Spec-Expedition-Van.pdf`.

**The coachbuilt range ended for 2027** (see the roster above), so from that model year
`Expedition` means the campervans and nothing else. Everything below is kept because the
collision is dormant rather than solved: the coachbuilt document still has a fixture and a
passing test, and if Auto-Trail revive the range it revives into the same name.

These are different vehicles at different weights on different body styles, and nothing
in a model's own name distinguishes them — `EXPEDITION 68` and
`EXPEDITION COACHBUILT C73` only differ because the coachbuilt models carry the word.
The range label must therefore come from **which document the model was read out of**,
never from the model name. The adapter's range identifiers keep them apart explicitly:
`expedition-coachbuilt` vs `expedition-van`.

The PDF titles do disambiguate — `EXPEDITION COACHBUILT — TECHNICAL SPECIFICATION`
against `EXPEDITION VAN — TECHNICAL SPECIFICATION` — but the campervan range is called
"Expedition" everywhere on the website, so "Expedition Van" is a document-internal name
only. Do not surface it to reviewers as the range name.

## Where the data lives

**Specifications and price come from two different documents**, and joining them is the
only join this adapter makes.

- **Specifications** — the per-range **Website Tech Spec** PDFs, linked from each model
  page (not from `/downloads/`, which lists brochures and owner's manuals only).
- **Price** — the **range pages**, which carry a `Price from` figure per model in plain
  server-rendered HTML (`needs_javascript=no`).
- **Model page HTML** carries a "Specifications" block with berths, seatbelts, total
  seats, standard engine, length and width — but no weights. Useful as a cross-check, not
  as the source.
- **The price and options list PDF** (`Motorhome-Price-and-Options-List-1st-June-2026.pdf`)
  is a **rasterised image**. `extract_text` returns the page headings and footnotes only;
  page 2 yields four text runs in total and not one of them is a price. It is unusable as
  a parsing source — but see below, because it is not unusable as a *reference*.

### The price is the on-the-road price, and that was verified rather than assumed

The range page shows `F-Line F60 — Price from £69,005.00`. Rendering the scanned price
list to images and reading it (`pymupdf`, 130 dpi — `extract_text` cannot help here)
shows the same vehicle in a four-column table:

| Model | Ex works (excl. VAT) | VAT (20%) | Ex works (incl. VAT) | **On the road\*** |
|---|---|---|---|---|
| F60 | £56,975.00 | £11,395.00 | £68,370.00 | **£69,005.00** |

The website figure is the **on-the-road** column exactly, on **ten of ten models checked
across two ranges** (all six F-Line, all four Expedition Coachbuilt), and the arithmetic
closes: £68,370 + £635 = £69,005, where the £635 is the price list's own footnote —
"number plates, twelve month's vehicle excise duty, delivery and first registration fee
(as set by HM Government)". On-the-road is the basis FMLV's guide price records, so the
website figure is taken as published, with no adjustment.

An earlier revision of this document concluded that Auto-Trail publishes no
machine-readable price and that `rrp_pounds` is never proposed, as for Swift.
(Rimor was cited here too, and has since stopped being an example: the factory still
publishes no price, but its UK importer does — see [Rimor](rimor.md).)
That was right about the PDF and wrong about the manufacturer: the price was in the HTML
all along, one level up from the model pages that were surveyed. **The lesson worth
keeping is that "the document that should hold X does not" is not the same finding as
"X is not published."**

### Reading an image-only PDF, and the full audit it made possible

Nothing automated can extract from this document, but the pages can be **rendered and read
visually** — `pymupdf` at 130 dpi (`extract_text` is useless here, and the repo has no
poppler for `pdftoppm`). That turned an unusable document into the best verification the
project has had, because the price list also prints **Gross Vehicle Weight** and **Overall
Length** per model, from a source entirely independent of the tech specs.

All nine price pages were transcribed and cross-checked on 16 August 2026. Two things made
that trustworthy rather than a leap of faith:

1. **The document validates its own transcription.** Four price columns are redundant:
   ex works excl. VAT + VAT = incl. VAT, and incl. VAT + £635 = on the road. A misread
   digit breaks one of them. **34 of 37 rows are exactly self-consistent.**
2. **The result was then compared with the adapter's parse.** 110 values across all 37
   products — price, MTPLM, overall length — with **zero mismatches**.

The three rows that fail the arithmetic are **a misprint in Auto-Trail's price list, not a
transcription error** — confirmed by a second independent read of the document. Imala 730, 736 and 736G each show `£31,461.00` in the ex works
incl. VAT column where £67,884 + £13,577 = **£81,461** — an 8 printed as a 3. The
on-the-road column is unaffected and correct (£81,461 + £635 = £82,096, exactly as
printed), so the figure FMLV records is right and nothing needs changing. Worth passing
back to Auto-Trail.

That audit is also what filled the one gap the parser could not: see the C71 note below.

A model's block looks like this, verbatim from the Expedition Coachbuilt document:

```
EXPEDITION COACHBUILT C63
Sleeps 4
T otal seats 4
Seatbelts 4 (inc. driver)
Standard engine 140BHP
Length 6338mm
Width (excl. door mirrors) 2373mm
(2408mm with awning)
Height 3060mm
...
Max. gross weight (with 3650kgs no cost option) 3500/3650kg
Max. gross train weight (with 3650kg upgrade MGTW increases to 4900kg) 4750/4900kg
Mass in running order 2960kg
Wheel base 3450mm
Max. towing weight 1250kg
```

## Discovery, per run

The spec PDF URLs carry WordPress upload counters — `Tech-Spec-Excel-4.pdf`,
`Tech-Spec-F-Line-8.pdf`, `Tech-Spec-Imala-6.pdf` — which increment every time Auto-Trail
re-uploads a document. **They must be rediscovered each run and never hardcoded.** The
chain is: range page → any model page → the `Tech-Spec` PDF link on it.

### Do not use the sitemap

`/sitemap.html` lists a complete-looking set of model URLs and is **stale**:
`excel-675b`, `excel-690l`, `f-line-f68` and `grande-frontier-gf88` all 404. The
`/motorhomes-range/<range>/` and `/campervans-range/<range>/` pages are current and
agree exactly with the price list's "Applicable to" lines. Use those.

Model URL slugs are not derivable from model names — the F-Line F67 lives at
`/motorhomes/f67/`, and the campervan Expedition 54 at `/campervans/54-2/`. Read links,
don't construct them.

## The self-check

Each document states its own roster: `Applicable to Expedition Coachbuilt C63, C71, C72,
C73`. That line is the authority on how many models the document contains, and the
adapter asserts the blocks it found against it. This is a completeness check the
manufacturer publishes against itself, and it is what makes a silently-dropped model
detectable.

For the weights and berths, three checks:

1. **The berth maximum is published twice.** The upper bound of `Sleeps 4-6` and the
   separate `Max. No. of berths` row agree on **all 21 models that state both, with no
   disagreement**, which is how a slipped block boundary is caught. The four campervan
   documents have no `Max. No. of berths` row, so this is available on 21 of 37.

   Note the check compares the two published *maxima* with each other, not either of them
   against `berths`. `berths` records the **lower** bound — the standard build, per the
   base-vehicle rule in [`README.md`](README.md) — so comparing it against
   `Max. No. of berths` would reject every model whose `Sleeps` is a range, which is 17 of
   the 37, while catching nothing. The adapter keeps `sleeps_max` alongside `berths`
   purely so this check retains its full strength.
2. **Ordering and payload plausibility**, available on all 37: `MGTW > MTPLM > MRO`, and
   `payload = MTPLM − MRO` within 100–2000 kg (real values run 355–965 kg). This is the
   drop criterion, and it is what catches the C71 trap below.
3. **`MGTW − MTPLM == max towing weight`**, on the six motorhome ranges. Holds on 17 of
   the 18 rows publishing all three. Used as a warning, not a drop — see below.

Axle loadings are *not* usable as a check: only 4 of the 10 documents print numbers
against them, the rest carry the label with `Included` / `Cost option` and no figure.

### The one product that fails check 1

**Frontier Comanche** publishes MTPLM 5000 kg, MGTW 6000 kg and max towing weight
1500 kg. 6000 − 5000 = 1000, not 1500. This is Auto-Trail's own inconsistency, not a
parse error: Comanche is a 5000 kg tri-axle (`Max. rear axle loading 2x 1600kg`) that has
evidently kept the 1500 kg towing figure belonging to the 4500 kg Delaware and Scout.

The parsed MTPLM, MRO and payload for Comanche are all correct and internally consistent
(5000 − 4035 = 965 kg payload; axles 2100 + 2×1600 = 5300 ≥ 5000). Dropping the product
would discard good data over a bad towing figure in a field FMLV does not carry, so
check 1 is a **narrated warning**, not a drop, and check 2 is the drop criterion.

## Traps

1. **`Max. gross train weight` is not `Max. gross weight`.** MGTW is the towing-combination
   figure and is 1250–2500 kg larger. Any pattern matching `Max. gross` loosely will read
   4750 kg as the MTPLM of a 3500 kg motorhome. Match the labels in full.

2. **Expedition Coachbuilt C71 has no `Max. gross weight` row at all.** The document goes
   straight from axle loadings to gross *train* weight. This is the trap and the reason
   check 1 matters: a loose parser reads C71's MTPLM as 4750 kg, and the result — a
   plausible 7.26 m motorhome with a 1670 kg payload — looks entirely reasonable. MTPLM
   must be optional, and absent rather than guessed.

   **The figure does exist, in the price list**, which gives C71 as `3,500/3,650/4,400kg`.
   That document is a rasterised image, so no parser can reach it — but a person can read
   it, and on 16 August 2026 one did. C71's MTPLM is **3500 kg**, and it now comes from
   `_MANUALLY_SOURCED_MTPLM_KG` rather than being left blank.

   Three independent things agree on that figure, which is why it was trusted:

   - The price list prints `3,500/3,650/4,400kg`, and the transcription of the whole
     document was validated against Auto-Trail's own VAT arithmetic on all 37 rows. A
     second, independent read of the same document on 16 August 2026 reproduced all 21
     motorhome rows identically, including this one.
   - **The optional extras pages confirm which of the three figures is the vehicle.**
     `Gross vehicle weight upgrade from 3,500kg to 3,650kg before vehicle registration —
     FOC` and `4,400kg chassis upgrade from 3,500/3,650kg before registration — £1,200`.
     So 3,500 kg is the build, 3,650 an upgrade applied before registration, and 4,400 a
     paid option. This also settles the one place the base-vehicle rule looked strained:
     a *no-cost* uprate is still an uprate, not the vehicle.
   - **The technical specification corroborates it without publishing it.** C71 states
     `Max. gross train weight 4750kg` and `Max. towing weight 1250kg`, and 4750 − 1250 =
     3500. The towing identity closes exactly, from a different document.
   - Its three siblings, C63/C72/C73, are all 3500 kg.

   The entry is deliberately marked as manual: `collect` narrates it on every run and the
   reviewer's provenance snippet says it was read off a page image, on what date, and that
   **it does not refresh itself**. Prefer a visible gap to a stale figure — that table
   holds one entry, not a copy of the price list, and it must be re-verified at each
   model-year changeover.

3. **Campervans use a different label**: `Max. authorised weight 3500kg`, not
   `Max. gross weight`. All 16 campervans publish MTPLM this way. Matching only the
   motorhome label loses every campervan weight while looking like "campervans don't
   publish weights".

4. **MTPLM is often several figures**: `3500/3650kg`, and Imala 736 prints
   `3500/3650/4400kg`. The **first** is the standard build; the rest are upgrade options.
   Take the leading figure.

5. **Never parse the parenthetical.** `Max. gross weight (with 3650kgs no cost option)`
   is boilerplate reproduced even where it contradicts the row — the Frontier document
   carries that exact parenthetical on rows whose value is 4500 kg and 5000 kg. Anchor on
   the figure at the **end** of the row, per the tail-anchoring rule in
   [README.md](README.md).

6. **A kerning artefact inserts spaces after some capitals**: `T otal seats`, `Ty re s`,
   `T ruma`, `Max. T orque`. Normalise `([A-Z]) (?=[a-z])` before matching labels, or
   `Total seats` never matches and seat counts come back empty.

7. **Both hyphen and em-dash appear as separators**, sometimes in the same document
   (`- 3,500kg/3,650kg manual` and `— 3,500kg/3,650kg manual` both occur in the
   Expedition Coachbuilt PDF). Normalise before matching.

8. **All-caps section headings look like model headings.** `POWER`, `SAFETY`,
   `INSULATION & STRENGTH`, `LIVING ROOM FEATURES` are indistinguishable from
   `EXCEL 690T` by case alone. Anchor model blocks on the document's own
   `Applicable to` roster rather than on "is this line all-caps".

9. **The F-Line F74 publishes `Height 2880m`** — a typo for 2880mm. The `mm` unit is
   required rather than optional, so the value stays unread and the adapter narrates the
   gap. Accepting a bare `m` would mean reading a figure whose unit the document got
   wrong; every other F-Line states 2880mm correctly.

10. **The roster repeats the range name on its first entry only**, and does it
    inconsistently: `Excel 620S, 620G, 690T`, but `F-LINE F60, F62, ...` against a
    `F-Line` label, and `V-Line 540 SE, 610 SE, ...` against a `V-Line SE` label. Model
    names are taken by stripping leading words for as long as they keep spelling out the
    range label, compared on alphanumerics only. Frontier's roster (`Delaware, Scout,
    Comanche`) carries no range name at all and is left untouched.

11. **Height can be two figures too**: the Frontier ranges publish `Height 3030/3106mm`.
    The extra 76 mm is the roof-mounted satellite dome in the optional Media+ pack, so
    3030 is the vehicle. This one is easy to get wrong in a way trap 4 is not: a
    dimension pattern anchored on `mm` skips *forward* past the slash and lands on 3106,
    the exact opposite of the leading-figure rule applied to weights. Capture the whole
    slash-separated group, then take the first.

12. **The page and the document name the same vehicle differently, and in a different
    order.** This is what makes the price join non-trivial. The roster says
    `V-Line 610 Sport` where the card says `V-Line Sport 610`, so neither string is a
    prefix of the other and no head-trimming aligns them; and the campervan cards say
    `Expedition Van 54` where the roster says just `54`. Position is no help either —
    the Frontier range page lists Scout, Delaware, Comanche while the document's roster
    says Delaware, Scout, Comanche. The join drops every word belonging to the range
    label, wherever it appears, then matches on suffix. Suffix matching is safe here for
    the same reason it is when slicing blocks: the variants extend the tail, so `68` does
    not take `68 XL`'s price.

## Berths and seats: both take the standard figure

`berths` takes the **lower** figure of `Sleeps 4-6`, and
`mh_passenger_seats_inc_driver` the **lower** figure of `Seatbelts 4-6 (inc. driver)`.
Both follow the base-vehicle rule in [`README.md`](README.md): FMLV has one column per
spec, and it records the vehicle as standard.

Auto-Trail's own copy makes the same distinction — the `Sleeps 4-6` C73 is sold as "truly
a six-berth, and *optional* six-belt motorhome". The sixth berth and the fifth and sixth
belts are both things the buyer adds.

**This reversed an earlier decision, and the reasoning behind that decision was sound**,
so it is worth recording why it did not survive. The adapter previously took the upper
berth figure, on the evidence that Auto-Trail's separate `Max. No. of berths` row agrees
with it on all 21 models that publish one. That evidence is real, and the check built on
it is retained — but it establishes that the *maximum* is genuinely 6, which is a
different question from what the vehicle sleeps as standard. FMLV records the latter
(decision from the NCC side, 16 August 2026: "most of the time the higher figure will be
related to options").

Consequently `berths` records 4 for the C73 while `sleeps_max` and `stated_max_berths`
both hold 6 and are checked against each other. The provenance snippet carries
Auto-Trail's published wording — `Sleeps: 4-6` — so a reviewer seeing `berths = 4` can
tell it was read from a range rather than printed as `4`.

## Product count

37, cross-confirmed four ways: the ten documents' `Applicable to` rosters, the live
range pages, the price list's per-range "Applicable to" footnotes, and the row counts
within the documents themselves (37 `Sleeps` rows, 37 `Chassis type` rows). The
motorhome figure of 21 also matches the price list PDF exactly.

## Runs

**13 August 2026**, all ten ranges: 37 products, 30 fetches, 31 seconds, none dropped.
Two warnings, both expected and both genuine document faults rather than parse failures:
the F74 height typo and the Comanche towing figure.

**16 August 2026**, after adding price, changing berths to the standard figure, and
sourcing C71's weight from the price list image: **37 products, 37 priced, none dropped,
one field blank** (F74's height, the `2880m` typo). Two warnings as before, plus a note
narrating the manually sourced C71 weight.

Products hand-checked against the source documents, chosen to cover every weight trap and
now the price too:

| | Berths | Seats | L×W×H (mm) | MTPLM | MRO | Payload | Price |
|---|---|---|---|---|---|---|---|
| Imala 736G | 4 | 4 | 7258×2353×3065 | 3500 | 3075 | 425 | £82,096 |
| Adventure 65 | 4 | 4 | 6363×2050×2680 | 3500 | 3145 | 355 | £85,860 |
| Grande Frontier GF-80 | 4 | 2 | 8070×2350×3040 | 4500 | 3725 | 775 | £129,784 |
| Frontier Comanche | 4 | 2 | 8799×2350×3030 | 5000 | 4035 | 965 | £125,506 |
| F-Line F60 | 2 | 2 | 5994×2350×2880 | 3500 | 2790 | 710 | £69,005 |

All match. Imala 736G exercises the multi-value `3500/3650/4400kg` row, Adventure 65 the
campervan-only `Max. authorised weight` label, GF-80 the parenthetical trap (its row reads
`Max. gross weight (with 3650kgs no cost option) 4500kg`, and 4500 is correct), and
Comanche the dual height.

The weights and lengths were checked against the **price list's** own Gross Vehicle Weight
and Overall Length columns as well as the tech spec — a genuinely independent document.
Comanche's 5,000 kg / 8.80 m and GF-80's 4,500 kg / 8.07 m both agree, as do all four
prices against the price list's On The Road column.

Runs currently emit `the export has no rows for 'Auto-Trail', so every scraped product was
classified as new`, which is the unconfirmed join key below doing exactly what it should.

## What is unverified

- **`fmlv_manufacturer = "Auto-Trail"` is inherited from
  `resources/manufacturers-full-list.csv` (ID 61) and has not been confirmed against a
  real FMLV export** — there is no Auto-Trail export under `data/exports/`. If the export
  spells it differently (`Auto-Trail VR Ltd`, the legal name on the price list), the run
  will find an empty baseline and propose all 37 products as new. Confirm before the
  first real run is reviewed.
- `ncc_supplier_name = "Auto-Trail"` is likewise inherited and not confirmed against the
  NCC export dropdown.
- ~~Whether FMLV wants the awning-inclusive width or the bare width~~ — **settled, 16
  August 2026:** the bare width (`2373mm`), excluding both door mirrors and awning. Now a
  general rule for every manufacturer, in [`README.md`](README.md): "the basic width of
  the vehicle without wing mirrors, as most vehicles are normally quoted." It is also the
  figure the model page HTML shows.
- **Whether the £635 of on-the-road charges belongs in the guide price** was settled the
  same day — it does, FMLV records the on-the-road figure — but the corresponding question
  for the *other* manufacturers is still open. Morelo and Sunlight prices come from their
  price lists on an unstated basis, so Auto-Trail's prices may not currently be on the
  same footing as theirs.
- **`body_type` is unset for all 16 campervans.** Only the six coachbuilt and A-class
  ranges publish a `BODY STYLES` section. All four campervan ranges are 2680mm high-roof
  Ducato conversions, but Adventure fits an elevating pop-top as standard (`Included`)
  while Expedition offers one as a cost option and the V-Lines not at all — so whether
  they are `campervan_high_top`, `campervan_elevating_roof` or a mix is a domain call
  the documents do not settle. Nothing is guessed.
- The **cross-document check against the model page HTML** — which republishes berths,
  seatbelts, total seats, length and width per model — is documented here but **not
  implemented**. The in-document checks proved sufficient, and using it would cost 37
  extra fetches per run. It is the obvious next defence if a parse ever looks wrong.


## The habitation findings — 10 September 2026

Auto-Trail need no second source for these: the fridge, the heating, the microwave and
the beds are ordinary rows of the **same specification block** the figures come from, so
`AutoTrailProduct` simply keeps the block line by line and `habitation` reads it.

```
KITCHEN FEATURES
150Ltr fridge with integrated freezer compartment      Included
Fully fitted microwave                                 Included
WASHROOM FEATURES
Blown air heating outlets to washroom area             Included
MAX. BED MEASUREMENTS
Electric drop down bed (imperial) 1.23m x 1.93m
```

**Every row ends `Included` or `Cost option`**, and `habitation._OPTION` already knew the
second phrase — it was added for this brand, for `_campervan_body_type`. So a priced
extra is filtered before anything reads it, and there is no options section to split off.

That also makes the microwave absence unusually strong here. The Expedition Coachbuilts
name no microwave, and because every feature Auto-Trail offer is a row ending in one of
those two words, the table's silence is a full answer rather than an omission. The note
says exactly that.

### Where a washroom radiator is the only evidence

The Frontier Delaware and Comanche publish "Washroom area radiator Included" and no
blown-air row; the Scout in the same document publishes "Blown air heating outlets to
washroom area Included" and no radiator. So the contrast is deliberate and the radiator
is read as wet central — with the row quoted, so a reviewer can disagree.

It did expose an ordering bug in the shared vocabulary, though, and that is fixed:
`heating_from` used to test wet against **every** line before testing air against the
lines that mention heating, so a page saying "Blown air heating throughout" and, in
passing, "Towel rail above radiator" came back wet. A line that is *about* the heating
now outranks one that merely contains a heating word, whichever system it points at.

## Floorplans: 37 of 37, and no ambiguity

Every model page carries one drawing, under an `<h3>620S Internal Layout</h3>` heading:

```html
<img class="w-full max-w-[1200px] z-20 relative internal_layout_main_image"
     src="https://www.auto-trail.co.uk/wp-content/uploads/2026-excel-620S-e1766059036420.png">
```

It is a **rendered interior view** rather than a line schematic, which is the more readable
of the two for reading a layout off — the requester's preference, 9 September 2026.

**One image per page on all 37, each filename naming its own range and model.** So unlike
Dethleffs there is nothing to filter: a page shows only its own drawing, and the failure
mode that adapter has to guard against — taking a neighbouring layout's plan — does not
arise here. Checked page by page across every range before wiring it.

**The join is the price's join.** The drawing is on the *website*; the product comes from
the *specification PDF*; and the two name the same vehicle differently, which is what
`_match_key` already exists to resolve. `parse_model_page_urls` reads the same `_CARD`
matches `parse_prices` does, so a drawing reaches a model exactly as its price does, and
`floorplan_for` refuses an ambiguous match rather than guessing — for a stronger reason
than the price has, since a wrong price is at least a number a reviewer might recognise
while a wrong drawing is read as fact.

**Cost: one fetch per model page, 37 in total.** The model pages were already being walked
to find the specification PDF, but only until the first page that had it. This is new
traffic, and it buys the only source Auto-Trail has for the five positional fields — the
documents settle none of them.

## The Adventure range — 2 October 2026, renamed 27 October 2026

**Auto-Trail's new 2027 coachbuilt range, which has no range page.** It is announced on a
news post, specified in a spreadsheet sent to the NCC, and priced in the 2027 price list
PDF — but `motorhomes-range-sitemap.xml` lists six ranges and Adventure is not one of
them, so the ordinary roster cannot reach it. Four models: 64, 74, 76 and 76G, on the
Peugeot Boxer, all `coach_built_low_profile` — **an estimate, see below**.

**The range is called "Adventure", and that is now the label.** It carried `Adventure
Coachbuilt` from 2 to 27 October 2026, to keep it apart from the *Adventure campervans*
(55 and 65) that FMLV filed under the same manufacturer — the shape Auto-Trail themselves
use in `/motorhomes-range/expedition-coachbuilt/`. **The collision has gone.** The
campervans are withdrawn on four independent sources: `campervans-range/adventure` 404s,
`campervans-range-sitemap.xml` omits it, the 2027 price list prices no 55 or 65, and the
NEC 2026 line-up lists "Adventure – All New" among the motorhomes with no campervan
Adventure at all. So the range reverts to Auto-Trail's own name, on the same footing as
F-Line, Excel and Imala, which never needed a suffix *because they have no campervan
twin*.

The requester asked on 27 October where the suffixed name appeared on the site. **It never
did** — that is what settled it. A range name nobody publishes is a range name nobody can
search for.

`campervans-range/adventure` left `DEFAULT_RANGES` with the rename, because two ranges
cannot share one label. Dropping a page from the roster also drops the `SKIPPED` notice
that would announce its return, so `_campervan_adventure_returned` now asks that question
once a run and says the suffix has to come back if the answer is ever yes.

**It retires itself.** `_adventure_range_is_published` checks both plausible range URLs
every run; the day either resolves, the four built-in products are not emitted and the run
says so, because keeping them would propose each Adventure twice. The label should then be
taken from Auto-Trail's own page.

### It is a coachbuilt, and Auto-Trail say so

Worth recording, because the model numbers (64, 74, 76, 76G) sit in the same band as the
campervans and the only Adventure *content* on the site is a blog post about the campervan
55 and 65, so the range reads as a campervan to anyone searching it. The launch post
settles **that much** outright:

> three of the four new Adventure **motorhomes** … Built on the **Peugeot Boxer chassis**
> … A new **Luton overcab bulkhead design**, exclusive to the Adventure range, providing
> an improved and convenient bed-making experience.

2353mm wide against 2050mm for every Auto-Trail campervan, and the price list files
Adventure between F-Line and Imala with the campervan ranges on their own pages.

### Which coachbuilt is an estimate, and the height does not decide it

`coach_built_low_profile`, **estimated by the requester on 27 October 2026.** Auto-Trail
publish no body type for this range, no floorplan and not one photograph, so there is
nothing to derive it from; it carried `coach_built_over_cab_bed` unsourced from 2 October
until he asked where that came from.

**A height argument was offered for over-cab and withdrawn.** 3041mm proves nothing:
FMLV holds Frontier Delaware and Comanche at **3030mm** and Grande Frontier at **3040mm**
as low profiles, so Auto-Trail's own data puts both body types in that band. Check the
export before reaching for a threshold.

What the estimate rests on: a fixed over-cab bed is near-extinct in a new build, and the
Luton wording above reconciles with a low profile rather than against it — the Adventure
is the **only** coachbuilt range whose options list does not sell a drop-down bed, where
F-Line and Imala both charge GBP1,500, yet every Adventure layout sleeps four. A
drop-down bed fitted as standard explains the bulkhead redesign and the missing option
together.

**Overturn it on a floorplan or an interior photograph**, not on a dimension.
`_ADVENTURE_BODY_TYPE_NOTE` carries all of this into review, so the value never arrives
looking like something that was parsed.

### Where each figure comes from

| field | source | refreshes itself |
|---|---|---|
| price, length, gross weight, chassis | the 2027 price list PDF | **yes** |
| MRO, width, height | the NCC spreadsheet | no |
| berths, belted seats | Auto-Trail's news post | no |
| payload | derived, `MTPLM - MRO` | — |

**The 2027 price list is machine-readable.** The 2026 one was a rasterised image that
yielded no text at all, which is why `_MANUALLY_SOURCED_MTPLM_KG` exists and why
`parse_prices` reads the website cards. Only the Adventure range has been moved onto the
document so far, because it is the only range with no card to read. Worth revisiting for
the other nine.

**The parse is scoped to the Adventure page.** Every range in the price list prints rows of
the same shape, so an unscoped read also returns the campervan Expedition's 54, 66, 67 and
68. None collides with an Adventure model today, which is exactly why it would go
unnoticed until one did.

### The spreadsheet describes the vehicle with options fitted

**This is the lesson worth keeping.** The requester's note, 2 October 2026: the
spreadsheets Auto-Trail send "are thinking about options and not the standard". Three
figures were wrong for FMLV's purposes, and all three were caught by a second Auto-Trail
document:

| | spreadsheet | recorded | settled by |
|---|---|---|---|
| berths | 4 / **6 / 6 / 6** | **4** on all four | the news post: "every Adventure model sleeps four people" |
| belted seats | 4 | 4 | the same sentence: "four seatbelts as standard, with the option to upgrade" |
| length | **7288mm on all four** | 64 = **6370mm** | the price list: the 64 is 6.37m, and the news post says "two lengths" |

The price list confirms the mechanism on the belts by selling six of them as a GBP995
option requiring the 3,650kg GVW upgrade. The length disagreement is caught by the adapter
itself rather than hardcoded: `adventure_products` compares the two documents and takes the
price list where they differ by more than `_ADVENTURE_LENGTH_TOLERANCE_MM`, narrating it.

### The price

The price list prints ex works excluding VAT, the VAT, and ex works including VAT. FMLV
holds the **on-the-road** price, which is what the website's "Price from" card shows — and
that card sits **exactly GBP635 above** the price list's including-VAT figure, verified
across 25 models in the nine ranges that have one. The price list's own stated government
charges are GBP455, so GBP180 of that is Auto-Trail's and is explained nowhere in the
document.

So the Adventures are recorded at GBP69,135 (64) and GBP71,635 (74, 76, 76G). **That is an
extrapolation**, used only because this range has no card, and the first run after
Auto-Trail publish the range pages replaces it with the published figure.

## Auto-Trail checked our Adventure data — 9 November 2026

Auto-Trail asked the NCC to check the prices, lengths and specifications on the 2027
Adventure range, reporting the 64's length as wrong. Two things came out of it, and the
second matters far more than the first.

### The 64 is 6371mm, and no document they publish says so

They are right and we were 1mm out. The cause is in this adapter's own notes: **the price
list prints metres to two decimal places**, so `6.37m` converts to 6370mm, and
`parse_adventure_price_list` rounds it there. Their 2027 fold-out leaflet prints `6.37m`
too. So 6371 exists in neither document — it is their own correction, and it is recorded
as that.

The 64 is the only Adventure with this exposure. The other three take 7288mm from the
specification spreadsheet, which is millimetre-precise; the spreadsheet repeated that same
7288mm down all four rows, which is why the 64 fell back to the rounded price-list figure
in the first place. `_AdventureSpec.length_mm` now holds 6371 and the price-list check
passes silently at 1mm.

**The standing lesson:** a price list that prints metres to 2dp can *check* a length and
can never *set* one. Where a maker publishes only rounded dimensions, every figure taken
from them is up to 5mm out, and a maker who audits their own data will notice.

### The body type was wrong, and their leaflet settles it

`ADVENTURE_BODY_TYPE` was `coach_built_low_profile`, recorded as the requester's explicit
estimate on 27 October 2026 because Auto-Trail had published no body type, no floorplan and
no photograph. The estimate reasoned from the launch post's *"Luton overcab bulkhead design
... bed-making experience"* reading as a drop-down bed, plus the Adventure being the only
coachbuilt range not selling one as a GBP1,500 option.

Their **2027 fold-out leaflet** — `/wp-content/uploads/A4-Fold-Out-Leaflet-2027.pdf`, on
the downloads page — says plainly:

> With four thoughtfully designed **Hi-Line** models, each featuring a comfortable
> **overcab bed**, including the Adventure 64, Adventure 74, Adventure 76 and Adventure
> 76G, every vehicle offers four berths and four travelling seats as standard

So it is `coach_built_over_cab_bed`. The estimate's own overturn condition was "a floorplan
or an interior photograph, and **never** the 3041mm height" — this is better than either,
and no height was used.

Two things worth carrying forward:

* **A range with no model pages may still have a leaflet.** `/motorhomes/adventure/` is a
  404 and the Adventure has no page on the site at all, yet the downloads page carries a
  2027 leaflet that answers the question five weeks of inference could not. Check the
  downloads page again whenever a field is being estimated.
* **The leaflet corroborates four berths and four belts** on all four models, independently
  of the launch post. That is the second published source for the figures the requester
  ruled in favour of on 2 October against the spreadsheet's 4/6/6/6.

### Everything else reconciles

Run against the live price list on 9 November 2026, which is the document Auto-Trail sent:

| | 64 | 74 | 76 | 76G |
|---|---|---|---|---|
| Length | **6371** | 7288 | 7288 | 7288 |
| Price | GBP 69,135 | GBP 71,635 | GBP 71,635 | GBP 71,635 |
| Gross vehicle weight | 3500 | 3500 | 3500 | 3500 |
| Mass in running order | 2880 | 3000 | 3030 | 3000 |
| Berths / belts | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 |

The prices are the price list's ex-works-including-VAT (GBP 68,500 and GBP 71,000) plus
`_ON_THE_ROAD_UPLIFT_POUNDS`. **If Auto-Trail query the price, that is the figure to
discuss**: the Adventure has no "Price from" card on the website, so the uplift is inferred
from the 25 models that do have one, and GBP 180 of its GBP 635 is unexplained by the price
list's own stated government charges of GBP 455. Either an Adventure card on their site or
an on-the-road figure from them would retire the inference.


## The Adventure range went live, and a self-check expired with it — 26 November 2026

### Adventure is now collected from the site like any other range

`motorhomes-range/adventure` resolves. The retirement switch built on 2 October 2026 —
`_adventure_range_is_published` — went true, which until today meant the four Adventures
were emitted by **nothing at all**: the fallback stops, and the range was not on
`DEFAULT_RANGES` for the ordinary loop to pick up.

The page carries the four models and their prices like every other range page. The one
thing it does *not* carry is the technical specification: `2027-tech-spec-adventure-1-1-1.pdf`
is linked from the **model** pages, not the range page — which is where this adapter reads
every range's spec from anyway, so nothing special was needed. Adding
`("motorhomes-range/adventure", "Adventure")` to `DEFAULT_RANGES` was the whole change.

The price-list-and-spreadsheet fallback is **kept, not deleted**. It costs one fetch of a
page that is being checked anyway, and it is the only other source for these four if
Auto-Trail take the page down — which is exactly what they did to the Adventure
*campervans*.

### `Sleeps` and `Max. No. of berths` can legitimately disagree

`_reconciles` tested the two published berth maxima for **equality**, on the evidence that
they agreed on all 21 models that stated both, so a disagreement meant the block
boundaries had slipped and two models' figures had been mixed.

The 2027 Adventure specification falsifies that premise:

| | Sleeps | Max. No. of berths | Mass in running order | Length |
|---|---|---|---|---|
| Adventure 64 | 4 | 4 | 2880kg | 6371mm |
| Adventure 74 | 4 | 4 | 3000kg | 7288mm |
| **Adventure 76** | 4 | **6** | 3030kg | 7288mm |
| **Adventure 76G** | 4 | **6** | 3000kg | 7288mm |

It is not a slip. Every other row in those two blocks is the right model's — the masses
and lengths are distinct and correct, and the blocks are cleanly separated by their
`ADVENTURE 76` / `ADVENTURE 76G` headings. They are four-berth vans that take six with the
options fitted, which is ordinary. Tested as equality, the check **dropped two real
products the day the range went live.**

**Only one direction of disagreement can mean a slip.** No vehicle sleeps more people than
its maximum number of berths, so `Max. No. of berths` *below* the top of `Sleeps` remains a
failure and still drops the product. Above it is ordinary, and is narrated instead:

```
[Adventure] Adventure 76 — NOTE: sleeps 4 but states a maximum of 6 berths. 4 is
recorded, the standard figure — the others need options, per the settled berths rule
```

### The skip message now names the figures that failed

Both Adventures were dropped on their **berth** rows under a message about gross weights —
`SKIPPED: weights don't reconcile (max gross 3500kg, running order 3030kg, gross train
4750kg)` — all three of which are correct and none of which was the problem. That sent the
first look at it to the wrong page of the document. `_why_it_does_not_reconcile` now says
which test failed, in the words of the rows it failed on.

### The roster is 31, and the drop from 37 is accounted for

27 before Adventure, 31 with it. The 2026 figure was 37; the difference is three ranges
Auto-Trail have ended, all three already recorded in `WITHDRAWN_RANGES` and confirmed by
their marketing executive on 9 November 2026 — Expedition Coachbuilt (4), V-Line SE (4)
and the Adventure campervans (2). 37 − 10 + 4 = 31.

## The Adventure's on-the-road charge is £455, not £635 — 28 November 2026

Auto-Trail published the Adventure range page on 26 November 2026, so the adapter stopped
estimating the price and started reading the card like every other range. The four prices
each fell by **exactly £180**:

| | ex works incl VAT | our estimate | the card | delta |
|---|---|---|---|---|
| 64 | £68,500 | £69,135 | **£68,955** | −£180 |
| 74 | £71,000 | £71,635 | **£71,455** | −£180 |
| 76 | £71,000 | £71,635 | **£71,455** | −£180 |
| 76G | £71,000 | £71,635 | **£71,455** | −£180 |

**The change is a correction of ours, not a repricing by Auto-Trail.** The ex-works
figures in the price list are unchanged; only the uplift was wrong. A uniform delta across
a whole range, with the maker's own base figures standing still, is the shape of a
derivation error rather than a price move — a repricing does not land on four models to
the pound.

The estimate came from the nine ranges that *do* carry a card, where the card sits £635
above the price-list row on 25 of 25 models. The Adventure page of the price list prints
no `ON THE ROAD PRICE` column at all, so there was nothing to check it against, and £635
was the only figure available. It was wrong for this range by the £180 that is
Auto-Trail's own and has never been explained in the document.

Auto-Trail state **three** different on-the-road totals in one price list: £455 on the
Expedition Van, V-Line Sport and Excel pages, £257 on the Adventure, Imala and Frontier
pages for "Private Heavy Goods (Over 3,500kg GVW)", and an unprinted £635 implied by the
cards. The Adventure's own footnote says £257 and its card charges £455. Their documents
disagree with each other, so the **card wins** — FMLV records the maker's headline
published price.

`_ON_THE_ROAD_UPLIFT_POUNDS` is now £455. It is only reachable if the Adventure cards
cannot be read, and leaving it at £635 would have quietly reintroduced the £180 the cards
had just corrected.


## The Adventure's gearbox, and two chassis makers' house styles — 16 December 2026

Run 284 reached review with five changed products, of which four were Adventures, and
those four carried a blank `automatic_available` while all 27 other Auto-Trail products
carried `Yes`. The reviewer checked the price list, found the automatics priced there in
plain words, and asked whether the adapter was reading the brochures at all.

It was. The Adventure's own technical specification states the gearbox too — in Peugeot's
wording rather than Fiat's:

| Range | Base vehicle | What the technical specification says |
|---|---|---|
| Expedition, V-Line Sport, Frontier, Grande Frontier, Imala | Fiat | `Fiat 8 speed automatic gearbox   Included` |
| Excel, F-Line | Ford | `Ford 8 speed automatic gearbox   Cost option` |
| **Adventure** | **Peugeot** | `140 automatic - Max. Torque 380Nm   Cost option` |

No gearbox word at all in the third. The vocabulary in `adapters/gearbox.py` has always
required one — deliberately, because a specification is full of automatic fridges, hobs
and gas changeovers — so the Peugeot form read as silence. The fix is in the vocabulary,
not in this adapter: see `_AUTOMATIC_ENGINE_VARIANT`, and the README on why a bare number
beside `automatic` is not enough when `3,650kg automatic` sits four lines below.

All 31 products now collect with `Yes`.

### The price list is wired as the fallback, and is dormant

`adventure_products` builds from the price list and the specification spreadsheet, for
the days when Auto-Trail have no Adventure range page. That path now carries
`gearbox_lines` — the Adventure page of the price list, kept whole — so the range answers
the gearbox from either source.

**Scoped to the Adventure page, not the document.** Every range prices its own
transmissions, and the campervan Expedition page follows directly below; a document-wide
read would put one range's answer on all seven.

**Kept apart from `spec_lines`, which feeds the habitation reader as well.** A price list
is the wrong document for that one: the Lifestyle Pack sells an integrated microwave oven
and a wind-out awning, as things a buyer may order rather than things the vehicle has.
The gearbox has no such problem, because there an option *is* the answer.

As of this run `_adventure_range_is_published` returns true — Auto-Trail have published
`/motorhomes-range/adventure/` and the range is collected from the site like every other,
with a real `2027-tech-spec-adventure` PDF behind it. The price-list path is kept for the
day they take it down again.

### The 64's footnote is not a denial

    *Adventure 64 is not available with a 180bhp 8-speed automatic gearbox

It rules out one *engine's* automatic. Auto-Trail price a 140bhp 8-speed automatic for
every Adventure, the 64 included, so all four are `Yes`. The footnote was, however, the
line a reviewer was shown beside that `Yes`, because it is the first line on the page to
mention an automatic — see the README on quoting the plainest line that agrees.
