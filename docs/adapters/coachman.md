# Coachman — site survey and adapter notes

Surveyed 16 August 2026 against the 2026 site; **adapter written 17 August 2026** against
the 2027 site, once Coachman had published it.

Coachman is the seventh manufacturer surveyed and the first that makes **both caravans and
motorhomes**. It is also the first where the identity of a product and the specification of
that product come from two different systems and must be joined through a **taxonomy term
ID** — the page itself never states which range a motorhome belongs to.

**6 motorhomes across 4 ranges, in scope. 20 touring caravans, out of scope.**

| | Ranges | Models |
|---|---|---|
| Motorhomes (in scope) | Avventura, Sportivo, Travel Master, Travel Master Imperial | 6 |
| Caravans (out of scope) | Acadia, VIP, Laser, Lusso | 20 |

## What the requester brought to the survey

Recorded because none of it is discoverable from the site, and two points changed the plan:

- **Coachman make motorhomes as well as caravans.** Worth stating plainly because the
  surveyor's first assumption was that they were a caravan-only brand — they are best known
  for touring caravans, and the NCC contact list has them under *both* headings with the
  same contact. They are in scope.
- **The site is due to be updated on 17 August 2026** to the 2027 range, and **may add a new
  campervan model**. Everything below describes the 2026 site; it is a day from changing.
- **Some weights are missing from the 2027 data.** Expected, and handled: an unfound figure
  must surface blank and narrated, never inherited — see the missing-data rule in
  [`README.md`](README.md). Gaps here are a data condition, not a parse failure.
- Contact is **Jackie Shipley**, `jackie@coachman.co.uk`.

## The 2027 range, from the preview spec sheet

The requester supplied *Coachman, 2027 preview floorplan and spec sheet A4 v2.3* on
16 August 2026 — a document that is **not on the website**, and which the site was due to
catch up with on 17 August. It changes the roster substantially and is the reason this
adapter should be written against 2027 rather than the 2026 site.

**In scope grows from 6 to 10**, and a whole new campervan range appears:

| Range | 2026 site | 2027 preview | Change |
|---|---|---|---|
| Avventura | 545, 565 | 545, 565 | — |
| Sportivo | 565 | 565 Compact *(new)*, 565, 565 TRAQ *(new)* | 1 → 3 |
| Travel Master | 545, 565 | 545, 565, 565 L *(new)* | 2 → 3 |
| Travel Master Imperial | 845 | **absent** | likely discontinued |
| **Veloce** (campervan) | — | VR65 *(new)*, VL65 *(new)* | 0 → 2 |
| | **6** | **10** | |

Caravans move too, and are still out of scope: Acadia gains a 655 Xtra and loses the 460,
Laser loses the 480 Xtra, Lusso gains a III. Nineteen caravans in the preview against
twenty on the 2026 site.

### The site can show a model that is not in the current line-up

**Travel Master Imperial 845 was in Coachman's 2025 line-up and *not* in 2026** — yet on
16 August 2026 it is live on the site, priced at £206,650, indistinguishable from the five
genuinely current motorhomes. The requester was surprised to see it there.

This is the most important thing learned about this source, and it generalises beyond one
model: **presence on the website is not evidence that a model is current.** An adapter that
takes the site's product list as the roster will propose a discontinued vehicle as a live
one, and nothing downstream would question it — it has a price, a weight and a page.

Two consequences:

- The roster needs corroboration from something with a model year on it. The preview spec
  sheet and the dated price list both qualify; the website does not.
- A model on the site but absent from the current-year documents is a **candidate for
  archiving**, not a product to propose.

**The rule for this one, agreed 16 August 2026:** if the 845 is still on the site tomorrow
alongside the other 2027 models, treat it as back for 2027 and include it. If it is gone,
exclude it. Either way the ambiguity is resolved by tomorrow's update rather than guessed
at now.

### The identity collision gets much worse

The 2026 site already had `545` twice. **In 2027 the string `565` belongs to five different
vehicles** across three ranges — Avventura 565, Sportivo 565, Sportivo 565 Compact,
Sportivo 565 TRAQ, Travel Master 565 — plus a Travel Master 565 L. A card heading is
useless on its own, and this is no longer an edge case but the dominant pattern. The
taxonomy-ID join described below is not defensive over-engineering; without it most of the
2027 range would be unidentifiable.

Note also that the three Sportivos differ **only** by suffix and carry different weights:
565 Compact and 565 at 3500 kg, 565 TRAQ at 4500 kg (its spec page says
`3500kg AL-KO chassis (option to upgrade to 3900kg) on 565` and `4500kg AL-KO chassis
(TRAQ only)`). Truncating or normalising away the suffix would merge a 3500 kg van with a
4500 kg one.

### What the preview does and does not publish

For every motorhome and campervan it gives exactly **three** fields:

```
Base vehicle    Mercedes-Benz
Berths          2
MTPLM           4500kg
```

No mass in running order, no payload, no length, no width, no height, and **no prices at
all**. This is the concrete form of the requester's warning that "some weights are missing":
MRO is absent for the entire 2027 range, so payload cannot be derived from this document.
The website remains the only source for price, length, seats and MRO — which is why the
adapter is built against the site, with this document as the roster and the cross-check.

The caravan pages publish a different trio again — Berths, Axles, Width in feet — so a
caravan phase cannot reuse the motorhome field mapping.

The document is explicitly provisional: *"reserves the right to, and does from time to time
alter technical specifications, prices and model ranges"*. Treat the roster as firm and the
figures as pending the site.

### Coachman state their model year

> *"Touring caravans are designated by the model year. The model year runs from the 1st
> September to the 31st August."*

An unusually precise statement of something the project had only inferred, and it sits
squarely inside the July–September rollover window described in
[`README.md`](README.md) — a 2027 preview circulating in mid-August, with the year turning
on 1 September. Stated for caravans; whether Coachman apply the same convention to
motorhomes is not said.

## Scope: keeping the caravans out

The prototype covers motorhomes and campervans only. Coachman separate the two cleanly at
every level, so this costs nothing:

- Two WordPress post types, `motorhome` and `caravan`, with separate REST endpoints and
  separate Yoast sitemaps (`motorhome-sitemap.xml`, `caravan-sitemap.xml`).
- Two taxonomies, `motorhome_model` and `caravan_model`.
- Homepage sections tagged `listings--posts-<n>-motorhome-<id>` against
  `listings--posts-<n>-caravan-<id>`.

`categories=motorhome` on the registry row, and every fetch below is motorhome-only. The 20
caravans are listed in the registry notes so the caravan phase has a starting point.

## Where the data lives — three places, and a join

Nothing here is behind JavaScript, but only because of the route chosen. **The two pages a
person would reach for are both useless to a parser:**

- `/coachman-motorhomes/` — the models index. 213 KB of HTML containing **no products, no
  prices, no specs and not a single product link**. Client-side rendered.
- `/motorhome/<slug>/` — the per-model pages. 192 KB each, and equally empty: no MTPLM, no
  price, no berths.

The data is in three other places:

**1. Identity — `/wp-json/wp/v2/motorhome?per_page=100`.** The WordPress REST API is open,
unauthenticated and returns all six products with their full titles:

```
slug=avventura-565            title="Avventura 565"       class_list=[… motorhome_model-avventura]
slug=travel-master-imperial-845  title="Travel Master Imperial 845"
```

**2. Ranges — `/wp-json/wp/v2/motorhome_model`.** Four terms, each carrying a `count`:

```
id=49  avventura                Avventura                count=2
id=9   sportivo                 Sportivo                 count=1
id=8   travel-master            Travel Master            count=2
id=56  travel-master-imperial   Travel Master Imperial   count=1
```

**3. Specifications — the homepage.** Every product is server-rendered into a card, twice
(52 cards for 26 products). A motorhome card reads:

```html
<div class="listings--posts--grid …">
  <h3><div class="title-box"><img src="…/sportivo-logo.svg" alt=""> 565</div></h3>
  <div class="listing--features"><ul>
    <li><span>Price</span><span>£117,075.00<span class="otr-price-span">*</span></span></li>
    <li><span>Berths</span><span>2</span></li>
    <li><span>Travelling seats</span><span>2</span></li>
    <li><span>Length</span><span>7445mm</span></li>
    <li><span>MTPLM</span><span>3500 kg</span></li>
    <li><span>Mass In Running Order</span><span>3020 kg</span></li>
  </ul></div>
```

That is price, berths, seats, length, MTPLM and MRO for every model — the fields FMLV
actually chases, minus width, height and payload.

## The trap: a motorhome card never says which range it belongs to

**The card's heading is the model number alone.** `545`, `565`, `845`. And `545` appears
**twice on the same page as two different vehicles**:

| Card heading | Price | Length | MRO | Actually |
|---|---|---|---|---|
| `545` | £110,725 | 7996 mm | 3250 kg | **Avventura 545** |
| `545` | £128,890 | 8391 mm | 3571 kg | **Travel Master 545** |

Reading the heading alone merges two products, or attaches one's weights to the other. This
is the same class of failure as Auto-Trail's two Expeditions, but worse: there, the model
numbering differed (`68` against `C73`); here the two collide exactly.

**The range is recoverable only from the enclosing section's class**, which carries the
taxonomy term ID:

```html
<div class="listings--posts bg-lightgray-2 listings--posts-0-motorhome-49">   <- 49 = Avventura
```

Two things make that safe rather than fragile:

- The ID is joined to `/wp-json/wp/v2/motorhome_model`, so the **name comes from the API**,
  not from a hardcoded mapping. If Coachman renumber their terms, the join still holds.
- The reconstructed `"<range> <model>"` must equal a title in the API roster. `Avventura` +
  `545` = `Avventura 545`, which exists; a mis-attribution produces a string that does not.

**The caravan route does not work here.** Caravan cards carry a range logo
(`acadia-logo.svg`) and a product photo filename (`2026-Acadia-460-300x154.png`) that both
name the range. Motorhome cards have **neither** — no photo filename at all, and a logo only
for Sportivo. Anything relying on the image filenames would work in testing against caravans
and silently fail on the products actually wanted.

## The self-check

**There is no arithmetic self-check.** Coachman publish MTPLM and MRO but no payload, so
payload is derived and cannot verify itself — the same position as Auto-Trail and Sunlight.
What replaces it is unusually good, because the manufacturer's own CMS counts its products:

1. **The taxonomy publishes a `count` per range** — 2, 1, 2, 1. The cards found in each
   homepage section must match it. This is a completeness check Coachman maintain against
   themselves, and it is per-range rather than per-document.
2. **The API roster is the authority on what exists** — six titles. Every card must join to
   exactly one, and every title must be claimed by exactly one card.
3. **Range + model must reconstruct the API title exactly**, which is what makes the
   term-ID join self-verifying rather than trusted.
4. **The price list PDF independently republishes five of the six prices**, so it is a
   cross-document check on price — see below.

Per-product sanity beyond that: `MRO < MTPLM`, and a derived payload in a plausible band.

## The price list, and what it is good for

`/downloads/2026-motorhomes-price-list/` →
`…/2025/09/Motorhome-Price-list-Options-2026-02-09-UK.pdf`. One page, real extractable text,
effective 9 February 2026:

```
Avventura 545 £110,725.00
Avventura 565 £110,725.00
Sportivo 565 £117,075.00
Travel Master 545
Travel Master 565
…
OTR Price* (Inc. VAT)
£128,890.00
£128,890.00
* Includes First Registration, Vehicle Excise Duty and Registration Plates
* Prices exclude Northern Ireland
```

Two reasons it is a **cross-check and not the source**:

- **Its text extracts out of order.** The two Travel Master names are separated from their
  two prices, which arrive several lines later under the column header. Pairing them by
  reading order is exactly the mistake that defeated Rimor's catalogue.
- **It is missing a product.** Travel Master Imperial 845 does not appear at all, though the
  homepage prices it at £206,650.

What it does settle is the **basis**: `OTR Price* (Inc. VAT)`, including first registration,
VED and plates. That is the on-the-road figure FMLV records as its guide price, so the
homepage prices can be taken as published. Note the Northern Ireland exclusion.

## Traps found while surveying

1. **The models index and the model pages are client-side rendered** and contain nothing.
   Concluding "Coachman needs a browser" from those two pages would be wrong — the REST API
   and the homepage give everything without one.
2. **`545` is two different motorhomes.** See above. The single most dangerous thing here.
3. **Motorhome cards carry no range identifier of their own** — not in the heading, not in
   an image filename, and the logo `alt` attributes are empty.
4. **Broken current download links, with the correct path hidden in the oEmbed parameter.**
   The 2026 caravan price list hrefs `…/2025/09/Price-list-Options-2026-Season.pdf` and the
   2026 handbook hrefs `…/2025/11/Coachman-2026-Handbook-and-Techinal-Data.pdf` — **both
   return an HTML 404 page**. The working URLs (`…/2026/01/…`, and note the misspelling
   `Techinal`) appear only inside the `wp-json/oembed` links on the same page. Fetch and
   check the content type; do not assume a `.pdf` href is a PDF.
5. **The downloads page lists 62 documents back to 2009**, including price lists and
   technical specifications for most years. Match on the current year and rediscover per run.
6. **The 180-page "2026 Handbook and Technical Data" is caravans only.** It mentions MTPLM 69
   times and payload 42 times, which looks ideal — and contains the strings `Travel Master`,
   `Sportivo` and `Avventura` exactly **zero** times. A promising-looking document that
   covers the wrong product line.
7. **Every product appears twice on the homepage** (52 cards, 26 products), so cards must be
   deduplicated rather than counted.

## What the 2027 site actually published — and the first run

Checked on **17 August 2026**, once Coachman had updated. The answer to each of the four
questions below, and one finding that was not anticipated at all.

**The motorhome roster did not grow.** Still the same six, *not* the eight in the preview:
Sportivo has only its 565 (no Compact, no TRAQ) and Travel Master only 545 and 565 (no
565 L). The three new models are not published yet.

**But 2027 pricing has been applied**, so the update is real rather than absent:

| | 2026 | 2027 site | |
|---|---|---|---|
| Sportivo 565 | £117,075 | **£120,831** | +£3,756 |
| Travel Master 545 / 565 | £128,890 | **£133,030** | +£4,140 |
| Avventura 545 / 565 | £110,725 | £110,725 | — |
| Travel Master Imperial 845 | £206,650 | £206,650 | — |

**The Imperial is present alongside the 2027 models, so it is included** — the rule agreed
on 16 August. It was in the 2025 line-up, absent from 2026, and is back.

**Veloce exists but has nothing to publish.** Coachman created a `campervan` post type and a
`campervan_model` taxonomy (term 60, `Veloce`, count 2) holding `Veloce VL 65` and
`Veloce VR 65`. But there is **no campervan section on the homepage** and the campervan model
pages are as empty as the motorhome ones, so the two products have a name, a range and no
numbers whatsoever. The adapter reads them, finds no card, and skips them with a narrated
reason rather than proposing two blank products. They will start working the moment the
cards appear, with no code change.

**The taxonomy IDs survived** — 49, 9, 8, 56 unchanged, and Veloce simply added 60. The join
reads them from the API rather than hardcoding, which is why a new range cost nothing.

**There is no 2027 motorhome price list**, only the 2026 one, which now disagrees with the
site (£117,075 against £120,831). **That costs a planned cross-check**: the price list can no
longer verify price. Downloads do have a 2027 caravan brochure and a 2027 caravan price list,
so the caravans are further ahead than the motorhomes.

### The unanticipated finding: `TBC` in a weight field

The 2027 caravan cards publish this:

```
Price                  £35,500.00*
Berths                 4
Length                 7390mm / 24′ 3″
Axles                  Single axle
MTPLM                  TBC
Mass In Running Order  TBC
```

**`TBC` where a weight should be.** This is the concrete form of the warning that some 2027
weights are missing, and it is a shape no previous manufacturer has produced. Three
consequences, all covered by tests:

- `TBC` must parse to **absent**, never to zero and never to an exception. It does.
- A product with `TBC` weights must still be **proposed with the weights blank**, not
  dropped: `_reconciles` treats missing figures as nothing to contradict rather than a
  contradiction. Dropping it would lose a real price and length over an unset weight.
- The blank then surfaces as `missing_required` for a human, which is the missing-data rule
  in [`README.md`](README.md) working as intended.

No motorhome card carries `TBC` today, but the caravans show it is Coachman's house style
for an unsettled figure, so the motorhomes are one publication away from it.

### First run — 17 August 2026

**6 products collected, 2 skipped, none dropped.**

| Range | Model | Berths | Seats | MTPLM | MRO | Payload | Length | Price |
|---|---|---|---|---|---|---|---|---|
| Avventura | 545 | 4 | 4 | 4500 | 3250 | 1250 | 7996 | £110,725 |
| Avventura | 565 | 4 | 4 | 4500 | 3250 | 1250 | 7996 | £110,725 |
| Sportivo | 565 | 2 | 2 | 3500 | 3020 | 480 | 7445 | £120,831 |
| Travel Master | 545 | 4 | 4 | 4500 | 3571 | 929 | 8391 | £133,030 |
| Travel Master | 565 | 4 | 4 | 4500 | 3571 | 929 | 8391 | £133,030 |
| Travel Master Imperial | 845 | 4 | 4 | 5880 | 5147 | 733 | 8822 | £206,650 |

The two skips are the Veloces, each narrated with the exact key that found no card. Seven
fetches in total: one homepage, then a taxonomy and a roster per post type.

**The critical case works:** Avventura 545 and Travel Master 545 both come through, with
their own weights and prices, 321 kg and £22,305 apart. Neither borrowed the other's card.

## The four questions this build had to answer first

Agreed with the requester: build against the 2027 range rather than the 2026 site. Before
writing any code, re-run the survey probes and settle these four:

1. **Does Veloce appear under the `motorhome` post type, or a new one?** Check
   `/wp-json/wp/v2/types` for a `campervan` type and `/wp-json/wp/v2/motorhome_model` for a
   Veloce term. If Veloce is a separate post type, the adapter needs a second endpoint and a
   second homepage section family — a structural difference, not a configuration one.
2. **Is Travel Master Imperial 845 still there?** Present alongside the 2027 models means
   include it; gone means exclude it. See the rule above.
3. **Do the homepage cards still carry price, length, MRO and travelling seats** for the new
   models, or only the three fields the preview publishes? The preview has no MRO at all, so
   if the site follows suit, payload cannot be derived for any 2027 product.
4. **Do the taxonomy term IDs survive the update?** 49/9/8/56 are WordPress term IDs; new
   ranges get new ones and Veloce will need one. The join reads them from the API rather
   than hardcoding, so this should cost nothing — but it is worth confirming rather than
   assuming, since it is the mechanism the whole identity story rests on.

## Known gaps

- **No width and no height are published anywhere** — the cards give Length only, and the
  `Technical` / `360°` / `Features` buttons on a model page were chased and are a dead end:
  the button text is not in the server HTML at all, the single-product REST endpoint has
  empty `acf` and `meta`, and every `admin-ajax` reference on the page belongs to a plugin
  (cookie consent, contact form, WhatsApp, popups). The panel is drawn client-side and no
  spec endpoint is discoverable without reading the theme's minified `main.js`. So two of
  FMLV's required fields stay blank on every product and surface as `missing_required`.
  **Asked of Coachman directly** — the right fix.
- ~~**No base vehicle manufacturer published**~~ — **resolved 17 August 2026, manually.**
  Coachman publish it nowhere on the site, but the 2027 preview spec sheet states it, so it
  is transcribed into `_BASE_VEHICLE_BY_RANGE`: Fiat for Avventura and Veloce,
  Mercedes for Sportivo, Travel Master and Travel Master Imperial (FMLV's spelling — the
  spec sheet says `Mercedes-Benz`, which is normalised away rather than proposed as a
  rename; see [`README.md`](README.md)). Held **per range**,
  which is how Coachman state it, is the safer assumption, and means the three unpublished
  2027 models inherit the right chassis with no edit — the Sportivo 565 TRAQ stays a
  Mercedes despite its different weight and 4x4 engine, which is the case a per-model table
  would have got wrong. Narrated on every run and flagged in the provenance as read from a
  document on a stated date, because **it cannot notice Coachman changing a chassis**.
  Re-verify at each model-year changeover, and a range not in the table is left blank rather
  than guessed.
- **No payload published**, so it is derived.
- **The 2027 changeover lands on 17 August 2026**, the day after this survey, possibly with a
  new campervan model. Everything above needs re-verifying then — particularly whether the
  new model appears under the `motorhome` post type or a new one.
- **`fmlv_manufacturer = "Coachman"`** is taken from `resources/manufacturers-full-list.csv`
  (ID 25) and is not confirmed against a real FMLV export.
- **`ncc_supplier_name` is unconfirmed** and deliberately left blank rather than guessed.
- The caravan side is mapped but not built. If the caravan phase starts, the same three
  sources serve it, and the caravan cards are *easier* — they name their own range.

## What this adds to the general pattern

- **A JS-rendered site can still be a plain-HTTP source.** Both pages a person would use are
  empty, and yet no browser is needed. Check the CMS's own REST API before concluding a site
  needs rendering — `/wp-json/wp/v2/types` lists every post type in one fetch and cost
  nothing to try.
- **When a listing shows a model number alone, assume it collides.** It did here, within a
  single category and on a single page. Identity must come from a source that states the
  range, and the reconstruction must be checked against a roster.
- **A CMS taxonomy's `count` is a free completeness check** — the manufacturer maintaining
  their own product count, per range, in a machine-readable field.
- **A `.pdf` href is not necessarily a PDF.** Two of Coachman's current documents 404 to an
  HTML page while looking like live links.

## The campervan range, and a prefix that cost two products — 14 October 2026

Coachman told the requester they had a new campervan range on the site. They have, and
**the adapter needed no change to find it**: ranges are read from the taxonomy at run time,
so `campervan_model` returning a new term is collected automatically. `Veloce` comes
through with **VL 65** and **VR 65**, both complete apart from the fields Coachman publish
for nothing.

What *did* need fixing was a matching failure the same run exposed.

### Travel Master was being counted twice

FMLV holds the two original Travel Masters as **`TM 545`** and **`TM 565`** where Coachman
call them `545` and `565` — and where FMLV's own other Coachman ranges carry no prefix at
all (`Avventura 545`, `Travel Master Imperial 845`). `TM 545` against `545` scores exactly
**0.5** on token overlap, which is the threshold rather than above it, so the pair never
matched: each product was reported **once as disappeared and once as new**.

`RENAMED_MODELS` declares the two, and the pairing is evidenced on the figures rather than
the name:

| | mass in running order | length | berths | seats | price |
|---|---|---|---|---|---|
| site `Travel Master 545` | 3571 | 8391 | 4 | 4 | £133,030 |
| FMLV `Travel Master TM 545` | **3571** | **8391** | **4** | **4** | £130,350 |

Identical but for the price, which is a real rise. **`565L` is left alone** — 3510kg and
8058mm are a different vehicle, and it is genuinely new.

Nothing is renamed in FMLV by this. The adapter records no provenance for `model`, so no
model change is proposed; normalising FMLV's two rows to `545` and `565` would make the
entry unnecessary, and `cli.stale_renames` will say so when it does.

### Run #169

```
scraped     11 products against a baseline of 6
classified  5 changed, 1 unchanged, 5 new, 0 disappeared
```

The five new are **Sportivo 565 Compact**, **Sportivo 565 TRAQ**, **Travel Master 565L**
and the two Veloce campervans. Before the rename it read 7 new and 2 disappeared.

**Width, height and body type are still unavailable** — Coachman publish none of them, for
campervans no less than motorhomes, so all five new products need those three by hand. That
is the pre-existing gap recorded above, not something the campervans introduce.

## The technical panel — width, height and base vehicle, at last

**Found by the requester on 14 October 2026**, behind each model's `Technical` button. When
Coachman was surveyed the model pages carried no figures at all, which is why the rest of
this adapter reads a homepage card. They do now, and the panel is **server-rendered**:

```html
<h2>…<div>VL 65</div></h2>
<p class="fs-22">Specification</p>
<div class="specifications">
  <div class='specification'><div class='meta-label'><strong>Overall Width</strong></div>
    <div class='meta-value'> <p>2050 mm</p> </div></div>
```

One panel per model, on the **range** page, under an `<h2>` holding the model name alone —
`VL 65`, `565 Compact`, `845` — which is exactly what `model_name` produces, so the two
join without translation. The range's URL slug is read from the taxonomy rather than built
from its name: `Travel Master Imperial` lives at `/travel-master-imperial/`.

### What it adds

| field | before | now |
|---|---|---|
| `mh_width_mm` | blank on every product | published per model |
| `mh_height_mm` | blank on every product | published per model |
| `base_vehicle_manufacturer` | transcribed from a spec sheet, could not refresh | read live |

The base vehicle is given as a whole description — `Fiat Ducato Panel Van in Expedition
Grey`, `Mercedes-Benz 170 HP Sprinter Automatic` — so only the first word is the make, and
it goes through `fmlv_base_vehicle` so `Mercedes-Benz` lands on FMLV's `Mercedes`. The
manual `_BASE_VEHICLE_BY_RANGE` fallback is kept for a range whose panel cannot be read, and
the panel wins wherever it has an answer.

**The height is the one Coachman publish**, which their own label says includes the
roof-mounted air conditioning. The requester's instruction, 14 October 2026: mirror the
website. That is also why `body_type` stays unset — an air-conditioned height is not the
body height the campervan threshold was set against.

### A self-check, for the first time

The panel prints a `Personal Payload` that equals `MTPLM − mass in running order` on every
model — 3500 − 3077 = 423 on the Veloce VL 65, as printed. It is read and it agrees. The
masses still come from the homepage card, so this is corroboration rather than the source,
but it is the first redundancy this manufacturer has offered.

### What run #171 corrects

```
scraped     11 products against a baseline of 6
classified  6 changed, 0 unchanged, 5 new, 0 disappeared
```

| | FMLV held | the panel says |
|---|---|---|
| Travel Master width | 2400 | **2470** |
| Travel Master height | 2960 | **2980** |
| Sportivo 565 width | 2410 | **2390** |
| Avventura width | 2445 | **2443** |
| Travel Master Imperial height | *blank* | **3015** |

Every other width, height and base vehicle came back matching what FMLV already held.

## Habitation findings — 14 October 2026

**The requester noticed that new Coachman products arrived with no habitation notes at
all.** They never had: this adapter read figures and nothing else. It does now, and at no
cost in fetches — the range page was already being pulled for the technical panel, and the
equipment is on it.

Each range page carries nine headed sections — `Feature Highlights`, `Cab and Chassis`,
`Exterior Features`, `Interior Features`, `Kitchen Features`, `Bathroom Features`,
`Electrical`, `Plumbing and Heating`, `Safety and Security` — as ordinary `<li>` lists.
They are named explicitly rather than matched as "any heading", because the same page
carries `Latest news & events` and a footer full of list items.

The sections are bounded by the first technical panel. Without that the last one runs to
the end of the document and takes the site's model lists and newsletter form with it.

### What it finds

| | |
|---|---|
| Veloce | blown-air heating, fridge freezer |
| Travel Master | wet central heating, fridge freezer, microwave |
| Avventura | wet central heating, fridge freezer, microwave |
| Sportivo | wet central heating, fridge freezer |

Run #172 reports **11 findings across the 5 new products**, where it reported none.

### The list is per range, and `bed_types` is dropped because of it

Coachman publish one equipment list per range, shared by every model in it. For
refrigeration, heating and a microwave that is sound — they are range-wide standard
fittings. For beds it is not: the Veloce's list reads *"Electronic rear 'Rise and Fall'
fixed bed (Veloce VR65)"*, which is one of its two models and not the other. The field is
dropped rather than written onto both, and every finding's provenance says the list is
shared.

> One reading worth understanding before it surprises a reviewer: the Veloce states only
> *"Thetford T109OE 90 litre fridge"*, with no freezer mentioned anywhere, and is still
> recorded as a **fridge freezer**. That is `habitation`'s standing rule — *"a fridge, with
> a freezer neither stated nor ruled out — nearly all of these have a freezer
> compartment"* — and the reasoning is carried into the finding so it can be judged.

## The caravans come into scope — 15 November 2026

The survey left the caravan side "mapped but not built", with two things standing in the
way. Both are now settled, and neither was what the survey expected.

### The NCC list Coachman twice, and only one entry reaches the caravans

`Coachman Motorhomes` and `Coachman Caravans` are separate options in the "Export Products
by Supplier" dropdown — split for historic reasons on the FMLV side. Every dual-area brand
before this one had a single label returning both sheets together, which is why
`data/exports/28_Bailey/` holds a matched pair and `25_Coachman/` held only motorhome
files: the caravans were never under the supplier the registry knew about.

`config/manufacturers.csv` therefore gained `ncc_supplier_name_caravan`, read through
`Manufacturer.supplier_name_for`. Blank on every other row, and blank still means "the one
label serves both".

### A split supplier's *other* sheet is not a baseline

The export action always returns both sheets, whichever supplier is chosen. So
`Coachman Caravans` comes down with a motorhome sheet as well — containing **two** rows,
Avventura 545 and 565 (ids 8508 and 8509, which `Coachman Motorhomes` also holds), against
the thirteen the motorhome baseline really has.

`cli.latest_export` takes the newest file matching the area's stem. Left on disk, that
two-row sheet would have become the next motorhome run's baseline, and the run would have
reported eleven live motorhomes as disappeared — triggered by a caravan fetch nobody would
have connected to them.

So where the registry says the supplier is area-specific, `fetch_export` hands the
download to `_download_one_area`, which stages it in a temporary directory and moves only
the sheet that was asked for into place. It is narrated either way.

**Staging, rather than downloading into place and deleting the stray afterwards, which is
how this shipped on 15 November 2026 and was worse than leaving the stray alone.**
`download_export` writes *both* sheets to their final dated names before it returns, so a
caravan fetch on a day a motorhome fetch had already run wrote the two-row sheet over the
real thirteen-row motorhome baseline of the same date, and the tidy-up then deleted it.
The good file was gone, `latest_export` fell back a month, and nothing said so. Fixed the
same day, before any real fetch had been made through it.

This is the failure the file's own docstrings keep circling: silent, total, and arriving
from a direction unrelated to the thing that changed. It is worth noticing that the second
version of the guard was a better instance of the hazard than the thing it guarded against.

### What the export shows

19 caravans, all 2027, all active, matching the site's roster exactly — Acadia 4, Laser 6,
Lusso 4, VIP 5. **Every one has a blank MTPLM and MRO**, which is the gap the adapter is
being written to close.

Two columns are already right and should not be re-derived: `overall_width_mm` holds 2310
for the VIP and 2440 elsewhere, which is what the technical panels publish; and `height_mm`
holds 2675 throughout, which is Coachman's *"Overall Height (including T.V Aerial)"* rather
than the 2750 *"including Air Conditioning"* figure. FMLV has already chosen between those
two heights, so the adapter follows it.

One matching trap: `VIP 460` is stored with a **trailing space** in `model`.

### What the site now publishes

The `TBC` weights the survey found in August have been filled in for **17 of the 19**. The
exceptions are **VIP 520 and VIP 565**, which are `TBC` in every mass field — MTPLM, MRO,
personal payload, user payload, hitch weight, upper MTPLM — on the card *and* on the
technical panel. They came through with the weights blank and surfaced as
`missing_required`, which is the behaviour already built and tested.

**Coachman sent the figures for both on 16 November 2026**, and the site still said `TBC`
when it was checked live that morning. They are recorded from
`MANUFACTURER_FILE_2027` — 1591/1449/142 on the 520, 1679/1524/155 on the 565, 100kg hitch
weight each, both reconciling — and the entry announces itself as deletable the moment the
site catches up.

**Two rows of that file do not reconcile, and in both the site is right.** Named as known
faults so nobody re-derives them, and narrated on every run:

| | Their file | The site | Why the site wins |
|---|---|---|---|
| Lusso IV | MRO 1096kg | MRO 1896kg | 2056 − 1896 = 160, their own payload. 1096 is a digit transposition and reconciles with nothing. |
| Acadia 660 Xtra | payload 160 + 5 = 165kg | 175kg | Both masses match the file and imply 175. 10kg are unaccounted for and there is no telling which half is short. |

The 660's split is refused rather than part-applied: the file may divide the published
total, never change it. **Worth querying the 660 breakdown with Coachman** — it is the one
Acadia whose two halves are still unknown.

The caravan technical panel is a richer source than the motorhome one:

* **`Personal Payload` and `Total / Maximum User Payload` are both published, and they are
  equal** — 125/125 on the VIP 460, 156/156 on the 545. MTPLM − MRO equals both, which is
  a genuine self-check and is still read as one.

  It was first written up as settling the question the Bailey pilot raised about a single
  payload figure secretly being a total. **It settled it the other way.** Coachman's own
  2027 model-data file, received 16 November 2026, divides the Acadia payload into 155kg
  personal effects and 5kg optional equipment — so on that range both published rows are
  the *total*, and the row labelled `Personal Payload` is mislabelled on Coachman's own
  page. Laser, Lusso and VIP carry no optional equipment, which is why the equality looked
  conclusive across all nineteen. See `MANUFACTURER_FILE_2027`.
* **`Upper MTPLM (Optional weight plate upgrade)`** is the optioned figure, so the base
  MTPLM is the one to record.
* The panels carry equipment prose — Alde heating, fridge, oven, microwave, shower,
  washroom — where `docs/adapters/README.md` records Coachman as publishing *"none at
  all"* for motorhomes. Whether it is per-model or range-wide needs checking before it is
  trusted; range-wide prose is what put a make-up bed on every Roller Team model.

### Built, 15 November 2026 — `coachman_caravan.py`

First run (#257): **19 collected, 19 matched, 0 new, 0 disappeared, 51 proposed, 17
findings, nothing dropped.** The 51 proposals are exactly the 17 weighed models' MTPLM,
mass in running order and personal-effects payload — every other field already agreed with
FMLV, which is the 209 "checked and unchanged". The two unchanged products are VIP 520 and
VIP 565, whose masses are `TBC` on both sides.

**The panel is the primary source here, which inverts the motorhome arrangement.** A
caravan panel publishes price, berths, axles, all four dimensions, both masses, both
payloads and the hitch weight — 22 labelled rows, identical on all 19 models. The homepage
card is read anyway and compared against it on MTPLM, mass in running order and berths: two
different joins over Coachman's own data, so agreement is evidence the panel belongs to
this caravan and disagreement means one join has slipped. A product that fails it is
dropped; none do.

**`Maximum Hitch Weight` is the nose weight TowCheck needs**, published on every weighed
model (100kg single axle, 120kg twin) and recorded as a finding for every product, new or
matched.

**The payload question the Bailey pilot raised is settled for Coachman.** They publish
`Personal Payload` and `Total / Maximum User Payload` side by side, and the two are equal
on all 17 — and equal to MTPLM minus mass in running order. So the optional-equipment half
is nil and belongs blank, and the self-check has four sides rather than three.

### The equipment lines are qualified, so a range-wide blanket is wrong here

`coachman.py` reads the range's standard-equipment list onto every model in it. On the
caravan side that would be a mistake, and FMLV's own rows prove it: the Acadia list carries

> Thetford N4090 91 litre electronic fridge freezer **(545 Xtra and 575 Xtra)**
> Thetford N4142 137 litre electronic fridge freezer **(665 Xtra and 660 Xtra)**

Writing either onto all four Acadias asserts a refrigerator the model has not got. So
`applies_to` narrows a line by its trailing parenthetical — by axle count, by the models
named, by the models excluded — and `(model specific)` reaches nobody, because Coachman are
saying outright that the line does not hold for all of them and not saying which.

**A line is only ever narrowed on a qualifier that names a model this range actually has.**
Most trailing parentheses are not about models at all — `(25m)`, `(Thatcham Approved)`,
`(5 year Glycol)` — and a rule that guessed at them would run silently on every line of
every range forever. The first draft did guess, matching roman numerals case-insensitively,
and read the `i` in *specific*, *fixed* and *possible* as the Lusso I: 29 unrelated lines
reported as site faults on the first run.

### Two qualifiers name a layout the range does not have

Reported every run as known faults, not put to a reviewer:

| Range | Line | What is wrong |
|---|---|---|
| Acadia | fridge freezer `(665 Xtra and 660 Xtra)` | there is no 665; the range is 545, 575, 655, 660 |
| Laser | fridge freezer `(480 Xtra, 545 Xtra & 575 Xtra)` | the 480 Xtra is a 2026 Laser, deactivated in FMLV as 8645 |

The Acadia one has a consequence: the 655 Xtra's only fridge line is the mistyped one, so it
is left with **no refrigeration finding at all** rather than being given its sibling's. A
typo is one wrong number in one place — named, not ruled on, exactly as the Bailey B65
length is.

### What the adapter declines to derive, and the model that settles it

The panel's `Layout` row is per-model and explicit — `Fixed Double`, `Fixed Single`,
`No Fixed Bed` — and `Bed Sizes` names `Front Beds`, `Fixed Bed` and `Side Dinette`. It is
tempting, and it is wrong:

> **VIP 520 publishes `No Fixed Bed` and a front make-up only. FMLV holds it as sleeping
> at both ends, with fixed bunks.**

Neither row says where a bed is, and the one model that tests the inference defeats it. So
`sleeping_area`, `bed_types`, `kitchen_location`, `bathroom_layout` and `lounge_location`
are all left alone.

### Mappings worth not rediscovering

| Coachman's label | FMLV column | Why |
|---|---|---|
| `Overall Length` | `shipping_length_mm` | body plus hitch. FMLV holds 7390mm for the Acadia 545 Xtra against an `exterior_body_length_mm` of 6480mm, and Coachman publish 7390mm |
| `Interior Length` | `internal_length_mm` | 5760mm on that same caravan, which FMLV also holds |
| `Overall Height (including T.V Aerial)` | `height_mm` | 2675mm. The `including Air Conditioning` figure is 2750mm and FMLV holds neither range at it |
| `Awning Size` | `awning_length_mm` | centimetres, with or without a space: `1014 cm`, `1062cm` |
| `Maximum Hitch Weight` | `max_nose_weight_kilograms` | TowCheck, not FMLV |
| `Upper MTPLM` | — | the optioned weight-plate upgrade; the base figure is the one recorded |
| `Length` | — | the same number as `Overall Length` on all 19 |

No `exterior_body_length_mm`: Coachman publish nothing between the interior and the
shipping length, which is the gap that took the field out of automated scope.

`Twin axle` and `Twin Axle` both appear — the Lusso IV capitalises where its three siblings
do not — so the axle count is matched case-insensitively rather than compared to a literal.
`VIP 460` is stored in FMLV with a **trailing space** in `model`.


## The homepage cards went, and the run collected nothing — 30 November 2026

Run #283 failed: **0 products collected against a baseline of 11**, which the pipeline
refused to compare rather than proposing the deactivation of every Coachman product.

Coachman rebuilt the homepage. The sections survive — `listings--posts-2-motorhome-8`
still carries the taxonomy term ID that is the only thing on the page naming a
motorhome's range — but each one now holds **range tiles**: a logo, a link, and the words
*"3 Models"*. The per-model specification cards inside them are gone.

Gone, not renamed. On the live page today:

| | occurrences |
|---|---|
| `listings--posts` (the sections) | 63 |
| `listings--posts--grid` (the card) | 0 |
| `MTPLM` | 0 |
| `Mass In Running Order` | 0 |
| `Berths` | 0 |
| `Travelling seats` | 0 |

So there was nothing to point a loosened pattern at. **The figures had to come from
somewhere else, and they were already there:** the technical panel on each range page,
which this adapter has read since 14 October for the three fields the cards never
carried. It turns out to carry everything — price, berths, travelling seats, length,
both masses — per model, for all eleven.

`spec_from_panel` now reads the whole set, and `CoachmanProduct` resolves each figure
**panel first, card second**. Neither source is better data; both are Coachman's own.
The panel is preferred for being per model, read live from the range page, and still
there. The card path is kept as a fallback rather than deleted, so a range page that
loses its panel falls back instead of losing its products.

### Two labels that need choosing between

**`Length`, not `Overall Length`.** Both are printed. `Length` is on all eleven models
and `Overall Length` is missing from two of them, and where both appear they can
disagree — the Sportivo 565 TRAQ reads `7445mm` and `7453mm`. `Length` is also what the
card called the figure FMLV already holds, so preferring it means moving to the panel
does not propose a millimetre change on every product.

**`Overall Width`, matched exactly.** The panel also carries
`Overall Width (including mirrors extended)`, and FMLV's width excludes mirrors. A
prefix match would take the wrong one — and on the Sportivo 565 the mirrors figure is
`2905mm`, which is that model's *height*, so Coachman's own label there is wrong as well.

### The self-check got better, not worse

The cards used to be a second source: their masses against the panel's `Personal
Payload`. That cross-source check is gone with them. What replaces it is Coachman's own
arithmetic inside the panel — `MTPLM - Mass in Running Order` equals the printed
`Personal Payload` on all ten models that publish one, to the kilogram — and `_reconciles`
now drops a product where it does not. That catches a 200kg misread the old plausibility
band passed happily, because 200kg sits comfortably inside 100–2500.

The **Travel Master Imperial 845** publishes no `Personal Payload`. An absent figure
contradicts nothing, so it falls through to the band: 5880 − 5147 = 733kg.

### The caravans were never at risk

`coachman_caravan.py` already read its figures from the panels and used the cards only as
a cross-check, degrading to a narrated note when there were none. It keeps its own
arithmetic check (`payload_reconciles`), which is the stronger of the two. The note now
distinguishes *the homepage failed* from *the homepage no longer carries cards*, because
a status code of 200 beside the words "no cards were read" invites exactly the wrong
conclusion.
