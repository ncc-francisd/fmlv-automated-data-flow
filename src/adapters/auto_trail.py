"""Auto-Trail (auto-trail.co.uk) — the sixth adapter, motorhomes and campervans.

See `docs/adapters/auto-trail.md` for the full write-up. Auto-Trail is the cleanest
source surveyed. Every range publishes a "Website Tech Spec" PDF that gives each model a
run of whole pages to itself, with the model name repeated as a running header:

    EXPEDITION COACHBUILT C63
    Sleeps 4
    Total seats 4
    Seatbelts 4 (inc. driver)
    Length 6338mm
    Width (excl. door mirrors) 2373mm
    Height 3060mm
    ...
    Max. gross weight (with 3650kgs no cost option) 3500/3650kg
    Max. gross train weight (with 3650kg upgrade MGTW increases to 4900kg) 4750/4900kg
    Mass in running order 2960kg
    Max. towing weight 1250kg

There are no side-by-side columns anywhere, so the column-misalignment failure that
dominates `morelo.py`, `swift.py` and `sunlight.py` — and that defeated Rimor's
catalogue outright — does not arise. Attribution is free: a number is inside exactly one
model's block or it is nowhere.

Two ranges were both called **Expedition** — a coachbuilt motorhome range and a
campervan range — and nothing in a model's own name separates `EXPEDITION 68`
from `EXPEDITION COACHBUILT C73`. The range therefore always comes from *which document
the model was read out of*, never from the model name. **Auto-Trail ended the coachbuilt
range for 2027** and confirmed it by email on 9 November 2026, so only the campervans are
collected now; the rule stands and the parsing is kept, because a withdrawn range can
return and this one would return into the same name. See `DEFAULT_RANGES` and
`WITHDRAWN_RANGES`.

Price comes from a second source, and is the one join this adapter makes. Auto-Trail's
price and options list PDF is a rasterised image — the whole of page 2 extracts to four
text runs, none of them a price — but each **range page** carries a `Price from` figure
per model in plain HTML. Rendering the price list as images and reading it confirmed that
this website figure is exactly the price list's `ON THE ROAD PRICE` column, on ten of ten
models across two ranges, which is the basis FMLV's guide price records.

The two sources name the same vehicle differently and in a different order — the document
says `V-Line 610 Sport` where the page says `V-Line Sport 610`, and the page says
`Expedition Van 54` where the document says `54` — so the join is on a key with the
range's own words removed, never on position. See `_match_key` and `price_for`.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from decimal import Decimal
from html import unescape
from pathlib import Path

from ..fetch.http import Fetcher
from ..fetch.pdf import extract_text
from ..product_model.enums import BodyType
from ..product_model.model import Motorhome
from . import gearbox, habitation
from .base import ExtractedMotorhome, Provenance, floorplan_provenance, fmlv_base_vehicle

BASE_URL = "https://www.auto-trail.co.uk"
MANUFACTURER = "Auto-Trail"
MANUFACTURER_DISPLAY_NAME = "Auto-Trail"

#: (range page path, range label). The label is what reviewers see as
#: `manufacturer_range`, and it is also the `--range` selector.
#:
#: **From 2027 there is only one Expedition.** The name used to sit on two ranges at
#: once — four coachbuilt motorhomes and seven campervans — which is why the
#: coachbuilts carried the suffix "Expedition Coachbuilt" while the campervans went bare.
#: Auto-Trail have ended the coachbuilt range (see `WITHDRAWN_RANGES`), so "Expedition"
#: now means the campervans and nothing else. Their spec PDF is
#: `...Tech-Spec-Expedition-Van.pdf`, but "Expedition Van" is a document-internal name
#: appearing nowhere on the website, so it is still deliberately not the range label.
#:
#: The code that reads the coachbuilt document is kept, and still tested against its
#: fixture: a range that has ended is a range that can come back, and all that changed is
#: which documents Auto-Trail publish.
#:
#: Campervans are included on the same basis as Swift's and Adria's: FMLV treats them as
#: motorhomes and the export carries both under one manufacturer.
DEFAULT_RANGES: tuple[tuple[str, str], ...] = (
    # Added 26 November 2026, the day `_adventure_range_is_published` first said yes.
    # Until then the Adventures came from the 2027 price list joined to the spreadsheet
    # Auto-Trail sent the NCC, because `motorhomes-range-sitemap.xml` did not list them.
    # The range page now carries the four models and their prices like any other, and the
    # technical specification is linked from the **model** pages — which is where this
    # adapter reads every range's spec from — so nothing special is needed any more.
    #
    # The label is `Adventure`, which is the page's own title and the price list's
    # heading, not a name of ours. See `ADVENTURE_RANGE_LABEL`.
    ("motorhomes-range/adventure", "Adventure"),
    ("motorhomes-range/excel", "Excel"),
    ("motorhomes-range/f-line", "F-Line"),
    ("motorhomes-range/imala", "Imala"),
    ("motorhomes-range/frontier", "Frontier"),
    ("motorhomes-range/grande-frontier", "Grande Frontier"),
    ("campervans-range/expedition", "Expedition"),
    ("campervans-range/v-line-sport", "V-Line Sport"),
)

#: Range pages Auto-Trail have taken down, mapped to what was established about each
#: withdrawal and when. Every entry is re-checked on every run and narrated if the page
#: answers again — see `_withdrawn_ranges_returned`.
#:
#: **Why a dead path is not simply left on the roster.** One that stays there announces
#: its own disappearance as `SKIPPED: ... returned 404`, and then says the same thing on
#: every run forever; a 404 a reviewer learns to expect is a 404 they learn to ignore.
#: Taking the path off buys that silence and pays for it with silence on the return, which
#: is the debt this table settles.
WITHDRAWN_RANGES: dict[str, str] = {
    "campervans-range/adventure": (
        "the Adventure campervans (55 and 65), off the roster since 27 October 2026 on "
        "four independent sources: the range page 404s, campervans-range-sitemap.xml "
        "omits it, the 2027 price list has no rows for them, and the NEC line-up lists "
        "'Adventure - All New' among the motorhomes with no campervan Adventure at all. "
        "IF THIS RETURNS it files under the same name as the new Adventure coachbuilts, "
        "and the suffix that once kept the two apart has to come back with it"
    ),
    "motorhomes-range/expedition-coachbuilt": (
        "the Expedition coachbuilts C63, C71, C72 and C73. Auto-Trail's marketing "
        "executive confirmed it to the NCC by email on 9 November 2026: 'Yes that's "
        "right, the Expedition Coachbuilt and V-Line SE ranges have ended for 2027.' The "
        "site had already said so on three signals - the range page 404s, "
        "motorhomes-range-sitemap.xml omits it, and the 2027 price list has no section "
        "for it. This is what frees the name 'Expedition' for the campervans alone"
    ),
    "campervans-range/v-line-se": (
        "the V-Line SE campervans 540 SE, 610 SE, 635 SE and 636 SE, ended in the same "
        "email of 9 November 2026 and on the same three site signals. V-Line Sport is a "
        "different range, is unaffected, and stays on the roster"
    ),
}

#: Auto-Trail's new 2027 coachbuilt range, which **has no range page yet**. It is
#: announced on a news post, specified in a spreadsheet sent to the NCC, and priced in the
#: 2027 price list PDF — but `motorhomes-range-sitemap.xml` lists six ranges and Adventure
#: is not one of them, so the ordinary roster cannot reach it. See `adventure_products`.
#:
#: **Auto-Trail's own name, which is simply "Adventure"** — in the price list heading, in
#: the launch post, and in the 2027 show line-up. It carried the suffix `Adventure
#: Coachbuilt` from 2 October to 27 October 2026, to keep it apart from the *Adventure
#: campervans* (55 and 65) that FMLV filed under the same manufacturer. **That collision
#: is gone:** the campervans are withdrawn on four independent sources — the range page
#: 404s, `campervans-range-sitemap.xml` omits it, the 2027 price list has no rows for
#: them, and the NEC line-up lists "Adventure – All New" among the motorhomes with no
#: campervan Adventure at all. The requester could not find the suffixed name anywhere on
#: the site, which is the point: nor can a buyer. So the range takes Auto-Trail's name,
#: on the same footing as F-Line, Excel and Imala, which never needed a suffix.
ADVENTURE_RANGE_LABEL = "Adventure"

#: What the Adventure's "Price from" card adds to the price list's ex-works-including-VAT
#: figure, for the fallback that runs only while Auto-Trail have no Adventure cards.
#:
#: **GBP455, and it was GBP635 until 28 November 2026.** The GBP635 came from the nine
#: ranges that do have a card: verified across 25 models on 2 October 2026, every card
#: sits exactly that far above its price-list row (one a pound out, from rounding). The
#: price list's stated government charges are GBP455, so GBP180 of it was Auto-Trail's own
#: and unexplained in the document — presumably delivery.
#:
#: Auto-Trail published the Adventure cards on 26 November 2026, and **they do not carry
#: that GBP180**: 68,500 -> 68,955 and 71,000 -> 71,455, exactly GBP455 on all four. So
#: the one range this constant was ever used for is the one range the GBP635 was wrong
#: for, and every Adventure price FMLV held was GBP180 high until the cards replaced it.
#:
#: Left at the figure the Adventure's own cards prove rather than the one its siblings
#: use, because this fallback exists for the case where those cards cannot be read, and
#: it must not quietly reintroduce the error they just corrected. Note the Adventure page
#: of the price list states a *third* figure, GBP257, for "Private Heavy Goods (Over
#: 3,500kg GVW)" — Auto-Trail's own documents disagree, and the website card wins because
#: FMLV records the maker's headline published price.
_ON_THE_ROAD_UPLIFT_POUNDS = 455

#: How far the spreadsheet's length may sit from the price list's before the price list
#: wins. The price list prints metres to 2dp, so a 7288mm vehicle reads as `7.29m` and the
#: two agree to within 2mm; a disagreement of any real size means one of them is wrong.
_ADVENTURE_LENGTH_TOLERANCE_MM = 60


@dataclass(frozen=True)
class _AdventureSpec:
    """One Adventure, from the specification spreadsheet Auto-Trail sent the NCC.

    **Three of its figures are deliberately not the spreadsheet's**, because the
    spreadsheet describes the range *with options fitted* and FMLV records the standard
    vehicle. Auto-Trail's own news post settles all three: "every Adventure model sleeps
    four people and comes with four seatbelts as standard, with the option to upgrade".
    The spreadsheet says 6 berths on three of the four; the price list confirms the
    mechanism by selling six belts as a GBP995 option needing a 3,650kg GVW upgrade.
    The requester ruled on 2 October 2026 to record the standard figures.
    """

    model: str
    #: Standard berths. 4 on all four — not the spreadsheet's 4/6/6/6.
    berths: int
    #: Standard three-point belts, including the driver. 4 on all four.
    mh_passenger_seats_inc_driver: int
    mro_kilograms: int
    mh_width_mm: int
    mh_height_mm: int
    #: The length in millimetres, **checked against the price list** and overridden where
    #: the two disagree by more than `_ADVENTURE_LENGTH_TOLERANCE_MM` — see
    #: `adventure_products`.
    #:
    #: **The price list cannot settle this field, only check it.** It prints metres to 2dp,
    #: so every length in it is a figure rounded to the nearest centimetre: `7.29m` for a
    #: 7288mm vehicle, `6.37m` for a 6371mm one. The check exists to catch a *gross* error,
    #: which it did — the spreadsheet repeated 7288mm down all four rows, and the 64 is
    #: 900mm shorter than that.
    length_mm: int


ADVENTURE_SPECS: tuple[_AdventureSpec, ...] = (
    # The 64's 6371mm is **Auto-Trail's own correction**, sent to the NCC on 9 November
    # 2026 when they asked us to check the range. It is not in any document they publish:
    # the price list and the 2027 fold-out leaflet both print `6.37m`, which rounds to
    # 6370mm, and that millimetre is the whole of the discrepancy they reported. Their
    # word about their own vehicle outranks a figure rounded off their own brochure.
    _AdventureSpec("64", 4, 4, 2880, 2353, 3041, 6371),
    _AdventureSpec("74", 4, 4, 3000, 2353, 3041, 7288),
    _AdventureSpec("76", 4, 4, 3030, 2353, 3041, 7288),
    _AdventureSpec("76G", 4, 4, 3000, 2353, 3041, 7288),
)

#: **Auto-Trail's own published wording**, from 9 November 2026. Their 2027 fold-out
#: leaflet introduces the range as *"four thoughtfully designed **Hi-Line** models, each
#: featuring a comfortable **overcab bed**, including the Adventure 64, Adventure 74, the
#: Adventure 76 and Adventure 76G"*.
#:
#: That settles a field this adapter carried as an explicit estimate from 2 October and
#: then as the requester's judgement from 27 October, when nothing Auto-Trail had published
#: bore on it: no body type, no floorplan, not one photograph. The estimate was
#: `coach_built_low_profile`, reasoned from the launch post's "Luton overcab bulkhead
#: design ... bed-making experience" reading as a drop-down bed, and from the Adventure
#: being the only coachbuilt range that does not sell one as a GBP1,500 option. The
#: inference was sound and the conclusion was wrong: the Luton holds a fixed bed, and
#: Auto-Trail call these Hi-Lines.
#:
#: The note recorded against the estimate said to overturn it on a floorplan or an interior
#: photograph and **never on the 3041mm height**. That still holds, and no height was used
#: here — FMLV has Frontier Delaware and Comanche at 3030mm and Grande Frontier at 3040mm
#: as low profiles, so Auto-Trail's own data puts both body types in that band. What
#: overturned it is better than a drawing: the maker naming the body style in print.
ADVENTURE_BODY_TYPE = BodyType.COACH_BUILT_OVER_CAB_BED

#: The 2027 fold-out leaflet, which settled the body type on 9 November 2026 and
#: independently confirms four berths and four belts on all four models — the figures the
#: requester ruled in favour of on 2 October against the spreadsheet's 4/6/6/6. Its
#: "MEET THE RANGE" block prints each model's length, and prints it in metres to 2dp, so it
#: is no better than the price list on `length_mm`.
_ADVENTURE_LEAFLET_URL = f"{BASE_URL}/wp-content/uploads/A4-Fold-Out-Leaflet-2027.pdf"

#: Where the berths, the belted seats, the two lengths and the Luton wording all come
#: from. It is the only page Auto-Trail have published about the 2027 Adventure at all.
_ADVENTURE_LAUNCH_POST_URL = (
    f"{BASE_URL}/were-heading-to-the-motorhome-caravan-show-2026/"
)

#: Said in full on every Adventure's `body_type`, because an estimate that reaches review
#: looking like a parsed figure is worse than no estimate at all.
_ADVENTURE_BODY_TYPE_NOTE = (
    "PUBLISHED by Auto-Trail in their 2027 fold-out leaflet: 'With four thoughtfully "
    "designed Hi-Line models, each featuring a comfortable overcab bed, including the "
    "Adventure 64, Adventure 74, Adventure 76 and Adventure 76G'. This replaces the "
    "estimate of 27 October 2026, which read the launch post's 'Luton overcab bulkhead "
    "design' as a drop-down bed and recorded a low profile. The maker's own words settle "
    "it, and no height was used either way: Frontier and Grande Frontier are low profiles "
    "at 3030 and 3040mm against the Adventure's 3041mm"
)

#: The spreadsheet, named in every Adventure provenance so a reviewer can see which
#: document a figure came from. Move both on when a new one arrives.
_ADVENTURE_SPEC_SOURCE = "the Adventure specification spreadsheet Auto-Trail sent the NCC"
_ADVENTURE_SPEC_READ_ON = "2 October 2026"

#: One row of the price list's `ADVENTURE PRICE LIST` page:
#:
#:     64* Peugeot Boxer 140bhp (manual) 3,500/3,650kg 6.37m (20'9")  £57,083.00 £11,417.00 £68,500.00
#:
#: The three prices are ex works excluding VAT, the VAT, and ex works including VAT; the
#: last is the one that matters. The asterisk on the 64 footnotes a gearbox it cannot have.
_ADVENTURE_PRICE_ROW = re.compile(
    r"^(?P<model>\d{2}G?)\*?\s+"
    r"(?P<chassis>Peugeot|Fiat|Ford)\b[^\n]*?\s+"
    r"(?P<gvw>[\d,]+(?:\s*/\s*[\d,]+)*)\s*kg\s+"
    r"(?P<length_m>\d+\.\d+)\s*m[^£\n]*"
    r"£[\d,]+\.\d{2}\s+£[\d,]+\.\d{2}\s+£(?P<incl_vat>[\d,]+)\.\d{2}",
    re.M,
)


@dataclass(frozen=True)
class AdventurePriceRow:
    """One Adventure as Auto-Trail's own 2027 price list states it."""

    model: str
    base_vehicle_manufacturer: str | None
    #: Every gross vehicle weight offered. FMLV records the **base** one, so the lowest.
    gross_weights_kg: tuple[int, ...]
    length_mm: int
    #: Ex works including VAT. Not what FMLV holds — see `_ON_THE_ROAD_UPLIFT_POUNDS`.
    ex_works_incl_vat_pounds: int

    @property
    def mtplm_kilograms(self) -> int:
        return min(self.gross_weights_kg)

    @property
    def on_the_road_pounds(self) -> int:
        return self.ex_works_incl_vat_pounds + _ON_THE_ROAD_UPLIFT_POUNDS


#: The Adventure page of the price list, from its heading to the next range's. **The row
#: pattern must be scoped to it**: every range in the document prints rows of the same
#: shape, so an unscoped read also returns the campervan Expedition's `54`, `66`, `67` and
#: `68`. None of those collides with an Adventure model today, which is exactly why it
#: would go unnoticed until one did.
_ADVENTURE_SECTION = re.compile(
    r"ADVENTURE\s+PRICE\s+LIST(?P<body>.*?)(?=[A-Z][A-Z /&-]{2,}\s+PRICE\s+LIST|\Z)",
    re.S,
)


def adventure_price_list_section(text: str) -> str:
    """Just the `ADVENTURE PRICE LIST` page, or `""` if the document has none."""
    match = _ADVENTURE_SECTION.search(text)
    return match.group("body") if match else ""


def parse_adventure_price_list(text: str) -> dict[str, AdventurePriceRow]:
    """Every Adventure the 2027 price list prices, keyed by model.

    **The 2027 price list is machine-readable; the 2026 one was a rasterised image** that
    yielded no text at all, which is why `_MANUALLY_SOURCED_MTPLM_KG` exists and why
    `parse_prices` reads the website cards instead. Nothing else has been moved onto this
    document yet — only the Adventure range, which has no card to read.
    """
    rows: dict[str, AdventurePriceRow] = {}
    for match in _ADVENTURE_PRICE_ROW.finditer(adventure_price_list_section(text)):
        weights = tuple(
            int(part.strip().replace(",", ""))
            for part in match.group("gvw").split("/")
            if part.strip()
        )
        if not weights:
            continue
        rows[match.group("model")] = AdventurePriceRow(
            model=match.group("model"),
            base_vehicle_manufacturer=fmlv_base_vehicle(match.group("chassis")),
            gross_weights_kg=weights,
            length_mm=round(float(match.group("length_m")) * 1000),
            ex_works_incl_vat_pounds=int(match.group("incl_vat").replace(",", "")),
        )
    return rows


def adventure_products(
    price_list_text: str,
    on_progress: Callable[[str], None] = lambda message: None,
) -> list[AutoTrailProduct]:
    """The four Adventures, joining the price list to the specification spreadsheet.

    The price list gives price, length, gross weight and base vehicle and **refreshes
    itself every run**; the spreadsheet gives the masses, dimensions, berths and belts and
    does not. Where the two state the same thing, the price list wins and the
    disagreement is narrated — that is the only self-check this range has, and it earns
    its place immediately on the 64's length.
    """
    priced = parse_adventure_price_list(price_list_text)
    # The same page the prices came from, kept whole for the gearbox vocabulary. Scoped
    # to the Adventure section rather than the document: every range prices its own
    # transmissions, and a document-wide read would put one range's answer on all seven.
    gearbox_lines = tuple(adventure_price_list_section(price_list_text).splitlines())
    if not priced:
        on_progress(
            f"[{ADVENTURE_RANGE_LABEL}] WARNING: the 2027 price list published no "
            f"ADVENTURE rows this run. Either the document has been reissued in a shape "
            f"this cannot read, or the range has been withdrawn. No Adventure is collected"
        )
        return []

    products: list[AutoTrailProduct] = []
    for spec in ADVENTURE_SPECS:
        row = priced.get(spec.model)
        if row is None:
            on_progress(
                f"[{ADVENTURE_RANGE_LABEL}] WARNING: {spec.model} is not in the 2027 "
                f"price list, so it has no price, length or gross weight. Collected from "
                f"{_ADVENTURE_SPEC_SOURCE} alone"
            )

        length_mm = spec.length_mm
        warnings: list[str] = []
        if row is not None:
            gap = abs(row.length_mm - spec.length_mm)
            if gap > _ADVENTURE_LENGTH_TOLERANCE_MM:
                warnings.append(
                    f"the spreadsheet says {spec.length_mm}mm but the 2027 "
                    f"price list says {row.length_mm}mm, {gap}mm apart. The price list is "
                    f"recorded: it is Auto-Trail's own published document, and their news "
                    f"post says the range comes in two lengths where the spreadsheet "
                    f"repeats one figure down every row"
                )
                length_mm = row.length_mm

        products.append(
            AutoTrailProduct(
                range_label=ADVENTURE_RANGE_LABEL,
                model=spec.model,
                berths=spec.berths,
                mh_passenger_seats_inc_driver=spec.mh_passenger_seats_inc_driver,
                mh_length_mm=length_mm,
                mh_width_mm=spec.mh_width_mm,
                mh_height_mm=spec.mh_height_mm,
                mtplm_kilograms=row.mtplm_kilograms if row else None,
                mro_kilograms=spec.mro_kilograms,
                body_type=ADVENTURE_BODY_TYPE,
                base_vehicle_manufacturer=(
                    row.base_vehicle_manufacturer if row else fmlv_base_vehicle("Peugeot")
                ),
                rrp_pounds=row.on_the_road_pounds if row else None,
                parse_warnings=tuple(warnings),
                gearbox_lines=gearbox_lines,
                source_description=(
                    f"{_ADVENTURE_SPEC_SOURCE} (read {_ADVENTURE_SPEC_READ_ON}) joined to "
                    f"Auto-Trail's 2027 price list"
                ),
            )
        )
    return products


#: A model page linked from a range page. Slugs are not derivable from model names — the
#: F-Line F67 lives at `/motorhomes/f67/` and the campervan Expedition 54 at
#: `/campervans/54-2/` — so links are read, never constructed.
_MODEL_HREF = re.compile(
    r"""["'](https://www\.auto-trail\.co\.uk/(?:motorhomes|campervans)/[a-z0-9\-]+/)["']"""
)

#: The technical specification PDF linked from a model page. The trailing digits are a
#: WordPress upload counter (`Tech-Spec-Excel-4.pdf`, `Tech-Spec-F-Line-8.pdf`) that
#: increments whenever Auto-Trail re-uploads, so this is rediscovered every run.
_SPEC_HREF = re.compile(
    r"""["'](https://www\.auto-trail\.co\.uk/wp-content/uploads/[^"']*Tech-Spec[^"']*\.pdf)["']""",
    re.IGNORECASE,
)

#: One model card on a range page: its link, its title and its "from" price.
#:
#: The three are captured in a single pattern that cannot cross a card boundary — the
#: `(?:(?!</a>).)*?` guards stop at the end of the enclosing anchor — so a card with no
#: price yields no match rather than silently borrowing the next card's.
_CARD = re.compile(
    r'<a\s+href="(?P<url>[^"]+)"\s+class="card">'
    r"(?:(?!</a>).)*?"
    r'<h4 class="card-title">(?P<name>[^<]*)</h4>'
    r"(?:(?!</a>).)*?"
    r'<div class="card-price">\s*Price from\s*£\s*(?P<price>[\d,]+(?:\.\d{2})?)',
    re.S,
)

#: The layout drawing on a model page. Auto-Trail publish one per page under an
#: `<h3>620S Internal Layout</h3>` heading, and it is a rendered interior view rather than
#: a line schematic — the more readable of the two, per the requester on 9 September 2026.
#:
#: **One per page, on all 37**, each filename naming its own range and model
#: (`2026-excel-620S-…png`, `2027-Expedition-68-XL-Flex.png`). So unlike Dethleffs there is
#: no neighbour's-drawing trap here: nothing has to be filtered out, because a page shows
#: only its own.
_LAYOUT_IMAGE = re.compile(
    r'<img[^>]*class="[^"]*internal_layout_main_image[^"]*"[^>]*src="([^"]+)"'
)


#: The roster each document states about itself, e.g.
#: `Applicable to Expedition Coachbuilt C63, C71, C72, C73`. This is the manufacturer's
#: own claim about how many models the document holds, and it is what makes a silently
#: dropped model detectable.
_APPLICABLE_TO = re.compile(r"Applicable to ([^\n]+)")

#: An all-caps line that might be a model's running header. Section headings (`POWER`,
#: `INSULATION & STRENGTH`) match this too and are filtered out by the roster.
_HEADING = re.compile(r"^([A-Z0-9][A-Z0-9 \-&'./]{2,})\s*$", re.MULTILINE)

#: The kerning artefact. The PDF renders `T` followed by a lowercase letter with a
#: spurious space — `T otal seats`, `T yre`, `T ruma`, `Max. T orque`, `Auto-T rail`.
#: Restricted to `T` on the evidence: across all ten documents every genuine occurrence
#: of this pattern starts with `T`, and the other single-capital-then-space matches
#: (`A compliance`, `C and`) are real word boundaries that a broader rule would corrupt.
#: Without this, `Total seats` never matches and every seat count comes back empty.
_KERNING = re.compile(r"\bT (?=[a-z])")

#: Auto-Trail mixes hyphen and em-dash as the same separator, sometimes within one
#: document (both `- 3,500kg/3,650kg manual` and `— 3,500kg/3,650kg manual` appear in
#: the Expedition Coachbuilt PDF).
_DASHES = re.compile(r"[‐-―−]")

#: Body styles, as the documents state them. Only the coachbuilt and A-class ranges
#: publish a `BODY STYLES` section; the four campervan ranges have none, so their
#: `body_type` is worked out from the roof instead — see `_campervan_body_type`.
_BODY_STYLES: tuple[tuple[str, BodyType], ...] = (
    ("a-class", BodyType.A_CLASS),
    # "Hi-Line ... with over cab bed area" is an over-cab bed; "Lo-Line ... with over
    # cab storage area" is not, despite also mentioning "over cab". Order matters:
    # check for the storage variant before the generic "over cab".
    ("over cab storage", BodyType.COACH_BUILT_LOW_PROFILE),
    ("low profile", BodyType.COACH_BUILT_LOW_PROFILE),
    ("over cab bed", BodyType.COACH_BUILT_OVER_CAB_BED),
)

#: Figures that exist only in the price list, which is a rasterised image no parser can
#: read. Transcribed by a human reading the rendered pages, and applied **only where the
#: specification document publishes nothing** — a parsed value always wins.
#:
#: There is exactly one. Expedition Coachbuilt C71's block omits `Max. gross weight`
#: entirely (see `_reconciles`), but the price list gives it as `3,500/3,650/4,400kg`,
#: matching its three siblings. The transcription was checked against Auto-Trail's own
#: arithmetic across all 37 rows before being trusted: ex works excl. VAT + VAT + £635 of
#: on-the-road charges reproduces the on-the-road price on every one.
#:
#: **This does not refresh itself.** If Auto-Trail reissue the price list with different
#: weights, nothing here will notice, so every use is narrated with the date it was read
#: and the reviewer sees the same in the provenance snippet. Re-verify at each model-year
#: rollover — `docs/adapters/README.md` covers when those fall. Prefer leaving a field
#: blank to adding to this table: a visible gap is safer than a stale figure, which is why
#: it holds one entry and not a copy of the price list.
_PRICE_LIST_SOURCE = "Price and Options List, 1st June 2026 (read from the page image)"
_PRICE_LIST_READ_ON = "16 August 2026"
#: **Dormant since 9 November 2026**, when Auto-Trail ended the Expedition coachbuilt
#: range. The entry is kept rather than deleted because the figure and its provenance are
#: still correct: deleting it would cost nothing today and everything on the day they
#: bring the range back.
_MANUALLY_SOURCED_MTPLM_KG: dict[tuple[str, str], int] = {
    ("Expedition Coachbuilt", "C71"): 3500,
}

#: An elevating pop-top fitted **as standard**, which is what distinguishes
#: `campervan_high_top_elevating_roof` from `campervan_high_top`. The trailing `Included`
#: is the whole point: the same row reads `Cost option` on the Expedition Van, and an
#: option does not change what the base vehicle is.
_ELEVATING_ROOF_STANDARD = re.compile(
    r"^[^\n]*elevating pop-top roof[^\n]*\bIncluded\s*$", re.MULTILINE | re.IGNORECASE
)

#: A campervan taller than this is a high top — the roof line materially above the side
#: windows. Threshold set by the NCC side on 16 August 2026 from the live data: FMLV
#: currently carries six standard-height campervans and **the tallest is 2050mm**, so
#: 2300mm leaves a clear 250mm margin above every known standard roof while sitting far
#: below the 2680mm that all sixteen Auto-Trail campervans share.
HIGH_TOP_ABOVE_MM = 2300

#: Bounds on a plausible payload, in kg. Auto-Trail's real payloads run 355–965 kg
#: across the 37 layouts. These are wide enough not to reject a genuine outlier and
#: tight enough to catch the failure that matters: reading `Max. gross train weight` as
#: the MTPLM, which inflates the payload by the towing allowance (1250–2500 kg).
MIN_PAYLOAD_KG = 100
MAX_PAYLOAD_KG = 2000


def normalise(text: str) -> str:
    """Undo the two rendering artefacts that stop labels matching."""
    return _DASHES.sub("-", _KERNING.sub("T", text)).replace("’", "'")


def _squash(value: str) -> str:
    """Uppercase alphanumerics only, for comparing a heading with a roster entry."""
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def _pounds(value: str) -> int:
    """`'69,005.00'` -> `69005`, the whole pounds `rrp_pounds` carries."""
    return round(Decimal(value.replace(",", "")))


def _match_key(name: str, range_label: str) -> str:
    """A model's identity with the range's own words removed, for joining page to PDF.

    The range page and the specification document name the same vehicle differently, and
    not merely by prefix — the range words move around the number. The roster says
    `V-Line 610 Sport` where the card says `V-Line Sport 610`, so neither is a prefix of
    the other and no amount of head-trimming aligns them. Dropping *every* word that
    belongs to the range label, wherever it sits, leaves `610` on both sides.

    Compared on alphanumerics only, so the card's `GF-80` and the roster's `GF-80` agree
    regardless of punctuation, and the run of whitespace WordPress leaves inside
    `F-Line         F60` is irrelevant.
    """
    range_words = {_squash(word) for word in range_label.split()}
    return "".join(
        squashed
        for word in name.split()
        if (squashed := _squash(word)) and squashed not in range_words
    )


def _leading_kilograms(value: str) -> int:
    """`'3500/3650/4400'` -> `3500`.

    Auto-Trail lists the standard build first and chassis upgrades after it — the Imala
    736 offers all three of 3500, 3650 and 4400 kg. FMLV carries one MTPLM, and it is
    the standard one.
    """
    return int(value.split("/")[0].replace(",", ""))


def _leading_int(value: str) -> int:
    """`'2-4'` -> `2`, the standard build.

    Used for **both** berths and seat belts, per the base-vehicle rule in
    `docs/adapters/README.md`: where a manufacturer publishes a range, FMLV records what
    the vehicle has as standard, because the upper figure is generally reached only with
    options. Auto-Trail's own copy for the C73 calls it "a six-berth, and *optional*
    six-belt motorhome", which is the same distinction in their words.

    The upper figure is not discarded — `_trailing_int` still reads it for the
    reconciliation check, which is the only thing it was ever load-bearing for.
    """
    return int(value.split("-")[0])


def _trailing_int(value: str) -> int:
    """`'4-6'` -> `6`, the maximum.

    Used only for the two figures that *are* maxima: the separately published
    `Max. No. of berths` row, and the upper bound of `Sleeps` that it is checked
    against. The six motorhome documents publish both, and they agree on all 21 models
    with no disagreement, which is what makes a slipped block boundary detectable — see
    `_reconciles`.

    Deliberately **not** used for `berths`. That the maximum is real is a different
    question from what the vehicle sleeps as standard, and FMLV records the latter.
    """
    return int(value.split("-")[-1])


def _row(block: str, label: str) -> str | None:
    """The figure at the *end* of a labelled row, or `None` if the row is absent.

    Anchored on the end of the line and never on the parenthetical, because
    `Max. gross weight (with 3650kgs no cost option)` is boilerplate that Auto-Trail
    reproduces even on rows whose real value is 4500 or 5000 kg. Reading the
    parenthetical yields 3650 kg for a 5000 kg motorhome.
    """
    match = re.search(rf"^{label}[^\n]*?([\d,]+(?:/[\d,]+)*)kg\s*$", block, re.MULTILINE)
    return match.group(1) if match else None


def _millimetres(block: str, label: str) -> int | None:
    """A dimension in mm, or `None` if the row is absent or malformed.

    Takes the **first** figure where a row gives several, matching `_leading_kilograms`
    and the base-vehicle rule in `docs/adapters/README.md`. The Frontier ranges publish
    `Height 3030/3106mm`, where the extra 76 mm is the roof-mounted satellite dome in the
    optional Media+ pack — an accessory, not the vehicle. Capturing the whole
    slash-separated group rather than letting the pattern run to the last number is what
    makes this deliberate: the earlier form ended up reading 3106 simply because it
    anchored on `mm`.

    The `mm` unit is required rather than optional. The F-Line F74 publishes
    `Height 2880m` — a typo for 2880mm — and accepting a bare `m` would mean reading a
    figure whose unit the document got wrong. It stays unread, and `parse_models`
    narrates it so the gap is visible rather than silent.
    """
    match = re.search(rf"^{label}[^\n]*?([\d,]+(?:/[\d,]+)*)mm\s*$", block, re.MULTILINE)
    return int(match.group(1).split("/")[0].replace(",", "")) if match else None


def _dimension_row_present(block: str, label: str) -> bool:
    """Whether a dimension row exists at all, regardless of whether its value parsed."""
    return re.search(rf"^{label}\b", block, re.MULTILINE) is not None


def _figure(block: str, label: str) -> str | None:
    """The raw figure on a labelled row: `'4-6'` from `Sleeps 4-6`, or `'4'` from `Sleeps 4`.

    Kept as the published string rather than an int, because a range carries information
    a single number cannot. `docs/adapters/README.md` requires the manufacturer's own
    wording to reach the reviewer through the provenance snippet, so `berths` recording
    `4` is visibly a reading of `4-6` rather than a claim that Auto-Trail printed `4`.
    """
    match = re.search(rf"^{label}\s+(\d+(?:-\d+)?)", block, re.MULTILINE)
    return match.group(1) if match else None


def _count(block: str, label: str, *, take: Callable[[str], int]) -> int | None:
    figure = _figure(block, label)
    return take(figure) if figure is not None else None


@dataclass(frozen=True)
class AutoTrailProduct:
    """One model, as read from its block of a range's technical specification."""

    range_label: str
    model: str
    berths: int | None = None
    mh_passenger_seats_inc_driver: int | None = None
    mh_length_mm: int | None = None
    mh_width_mm: int | None = None
    mh_height_mm: int | None = None
    mtplm_kilograms: int | None = None
    mro_kilograms: int | None = None
    mgtw_kilograms: int | None = None
    towing_kilograms: int | None = None
    body_type: BodyType | None = None
    base_vehicle_manufacturer: str | None = None
    rrp_pounds: int | None = None
    #: True when `mtplm_kilograms` came from `_MANUALLY_SOURCED_MTPLM_KG` rather than from
    #: the specification document, so `collect` can narrate it and the reviewer can see it.
    mtplm_manually_sourced: bool = False
    #: The `Sleeps` row exactly as published — `'4-6'`, or `'4'` where there is no range.
    #: Carried into the provenance snippet so a reviewer seeing `berths = 4` can tell it
    #: was read from `4-6` rather than printed as `4`.
    sleeps_published: str | None = None
    #: The upper bound of `Sleeps`. Never written to FMLV — `berths` records the standard
    #: figure — but retained because it is one half of the berth cross-check.
    sleeps_max: int | None = None
    #: `Max. No. of berths`, published by the six motorhome documents but by none of the
    #: four campervan ones. Not written to FMLV either; it is the other half of that
    #: check, and the two must agree. See `_reconciles`.
    stated_max_berths: int | None = None
    #: Rows that exist in the document but could not be read, for `collect` to narrate.
    parse_warnings: tuple[str, ...] = ()
    #: What to call the document in the provenance a reviewer reads. Every range but one
    #: comes from a per-range technical specification PDF; the Adventure range has no such
    #: document and must not claim one — see `ADVENTURE_SPECS`.
    source_description: str = "Technical Specification"
    #: This model's own block of the specification document, line by line. Auto-Trail
    #: state the fridge, the heating, the microwave and the beds in ordinary rows of the
    #: same table the figures come from — "150Ltr fridge with integrated freezer
    #: compartment Included" — so the habitation findings need no second source. Each
    #: row ends `Included` or `Cost option`, and `habitation._OPTION` already knows the
    #: second, which is where the phrase came from.
    spec_lines: tuple[str, ...] = ()
    #: Lines to read the **gearbox** from, and nothing else, where `spec_lines` is empty.
    #:
    #: The Adventure has no technical specification PDF, so it reached review on
    #: 16 December 2026 with `automatic_available` blank while every other Auto-Trail
    #: product carried `Yes` — not because Auto-Trail are silent about its gearbox, but
    #: because the one document that states it was never put in front of the reader. Its
    #: own page of the price list prices three automatics.
    #:
    #: **Kept apart from `spec_lines` deliberately.** That attribute feeds
    #: `habitation.features_from` as well, and a price list page is the wrong document
    #: for it: the Lifestyle Pack lists an integrated microwave oven and a wind-out
    #: awning as things you can buy, which habitation would have to argue its way back
    #: out of. The gearbox has no such problem — an option *is* the answer there.
    gearbox_lines: tuple[str, ...] = ()

    @property
    def label(self) -> str:
        return f"{self.range_label} {self.model}"

    @property
    def mh_payload_kilograms(self) -> int | None:
        """Payload, which Auto-Trail does not publish, derived from the two masses."""
        if self.mtplm_kilograms is None or self.mro_kilograms is None:
            return None
        return self.mtplm_kilograms - self.mro_kilograms


def _reconciles(product: AutoTrailProduct) -> bool:
    """Whether the weights are internally consistent enough to propose.

    Auto-Trail publishes no payload, so there is no `payload == MTPLM - MRO` identity to
    lean on the way Morelo and Swift allow. What it does publish is a strict ordering —
    gross train weight above maximum laden weight above mass in running order — and that
    is enough to catch the failure that actually threatens this document.

    That failure is concrete: **Expedition Coachbuilt C71 has no `Max. gross weight` row
    at all**, going straight from axle loadings to `Max. gross train weight`. A parser
    that matches `Max. gross` loosely reads C71's MTPLM as 4750 kg, and the result — a
    7.26 m motorhome with a 1670 kg payload — is plausible enough that nothing
    downstream would question it. Both the ordering test and the payload bounds reject
    it.

    A product with no MTPLM or no MRO passes, having nothing to contradict; it simply
    proposes no change to the fields it lacks.
    """
    mtplm, mro, mgtw = product.mtplm_kilograms, product.mro_kilograms, product.mgtw_kilograms

    # The berth *maximum* is published twice by the motorhome documents — as the upper
    # bound of `Sleeps` and again as `Max. No. of berths` — and a disagreement was taken
    # as proof that the block boundaries slipped and two models' figures had been mixed.
    #
    # **Only one direction of disagreement means that, and it took the Adventure to show
    # it.** Auto-Trail's 2027 Adventure specification prints `Sleeps 4` with
    # `Max. No. of berths 6` on the 76 and the 76G, and it is not a slip: every other row
    # in those two blocks is the right model's — 7288mm long, 3030kg and 3000kg in
    # running order. They are four-berth vans that take six with the options fitted, which
    # is ordinary, and the equal-or-greater reading is the only one a document can
    # legitimately print. Tested as equality, the check dropped two real products on
    # Auto-Trail telling the truth.
    #
    # `Max. No. of berths` **below** the top of `Sleeps` stays a failure: no vehicle
    # sleeps more people than its maximum number of berths, so that can only be two
    # models' figures mixed, which is the thing this guards against. The gap in the
    # ordinary direction is narrated by the caller instead of dropping the product.
    #
    # Note this compares the two published maxima with each other, not with `berths`.
    # `berths` records the *standard* figure (the lower bound of `Sleeps`, per the
    # base-vehicle rule in `docs/adapters/README.md`), so comparing it against
    # `Max. No. of berths` would reject every model whose `Sleeps` is a range while
    # catching nothing.
    if (
        product.stated_max_berths is not None
        and product.sleeps_max is not None
        and product.stated_max_berths < product.sleeps_max
    ):
        return False

    if mgtw is not None and mtplm is not None and mgtw <= mtplm:
        return False
    if mtplm is None or mro is None:
        return True
    if mtplm <= mro:
        return False
    payload = mtplm - mro
    return MIN_PAYLOAD_KG <= payload <= MAX_PAYLOAD_KG


def _why_it_does_not_reconcile(product: AutoTrailProduct) -> str:
    """Which figures failed `_reconciles`, in the words of the rows they came from.

    `_reconciles` returns a bare bool because that is what the caller needs to decide;
    this says what a person needs in order to go and look. Kept beside it so the two
    cannot drift apart.
    """
    mtplm, mro, mgtw = product.mtplm_kilograms, product.mro_kilograms, product.mgtw_kilograms
    if (
        product.stated_max_berths is not None
        and product.sleeps_max is not None
        and product.stated_max_berths < product.sleeps_max
    ):
        return (
            f"it sleeps {product.sleeps_max} but states a maximum of "
            f"{product.stated_max_berths} berths, which no vehicle does — so the berth "
            f"rows of two models have been read as one"
        )
    if mgtw is not None and mtplm is not None and mgtw <= mtplm:
        return (
            f"max gross train {mgtw}kg is not above max gross {mtplm}kg, so a weight row "
            f"may have been misread"
        )
    if mtplm is not None and mro is not None and mtplm <= mro:
        return (
            f"max gross {mtplm}kg is not above running order {mro}kg, so a weight row may "
            f"have been misread"
        )
    if mtplm is not None and mro is not None:
        return (
            f"the payload implied by max gross {mtplm}kg and running order {mro}kg is "
            f"{mtplm - mro}kg, outside the {MIN_PAYLOAD_KG}-{MAX_PAYLOAD_KG}kg a motorhome "
            f"carries, so a weight row may have been misread"
        )
    return "its published figures contradict each other"


def _towing_identity_holds(product: AutoTrailProduct) -> bool:
    """Whether `MGTW - MTPLM == max towing weight`, the stronger check where available.

    Published on the six motorhome ranges and holds on 17 of the 18 rows that carry all
    three figures. The exception is **Frontier Comanche**, a 5000 kg tri-axle that has
    kept the 1500 kg towing figure belonging to the 4500 kg Delaware and Scout:
    6000 - 5000 = 1000, not 1500.

    That is Auto-Trail's own inconsistency, not a misparse — Comanche's MTPLM, MRO and
    payload are all correct and mutually consistent. So this is narrated as a warning
    rather than used as the drop criterion: dropping the product would discard good
    weights over a bad figure in a field FMLV does not even carry. `_reconciles` remains
    the thing that decides.
    """
    mtplm, mgtw, towing = (
        product.mtplm_kilograms,
        product.mgtw_kilograms,
        product.towing_kilograms,
    )
    if mtplm is None or mgtw is None or towing is None:
        return True
    return mgtw - mtplm == towing


# --------------------------------------------------------------------------- #
# Discovery
# --------------------------------------------------------------------------- #


def find_model_urls(range_html: str) -> list[str]:
    """Every model page linked from a range page, in document order, deduplicated.

    Read rather than constructed, and taken from the range pages rather than
    `/sitemap.html`: the sitemap is stale and still lists `excel-675b`, `excel-690l`,
    `f-line-f68` and `grande-frontier-gf88`, all of which 404.
    """
    seen: dict[str, None] = {}
    for match in _MODEL_HREF.finditer(range_html):
        seen.setdefault(match.group(1), None)
    return list(seen)


def find_spec_pdf_url(model_html: str) -> str | None:
    """The technical specification PDF linked from a model page.

    `None` rather than a guess: the upload counter in the filename cannot be
    reconstructed, so a missing link means the page changed and is worth reporting.
    """
    match = _SPEC_HREF.search(model_html)
    return match.group(1) if match else None


def parse_prices(range_html: str, range_label: str) -> dict[str, int]:
    """Every model's "from" price on a range page, keyed by `_match_key`.

    **This is the on-the-road price**, which is what FMLV's guide price records. Verified
    against Auto-Trail's own price list, which prints four columns — ex works excluding
    VAT, VAT, ex works including VAT, and on the road — and the website figure is the
    last of them exactly, on ten of ten models checked across two ranges. The difference
    is a flat £635 of number plates, twelve months' VED, delivery and first registration.

    The price list PDF itself is a rasterised image and yields no text, so the range page
    is the only machine-readable source for it. See `docs/adapters/auto-trail.md`.
    """
    prices: dict[str, int] = {}
    for match in _CARD.finditer(range_html):
        name = re.sub(r"\s+", " ", unescape(match.group("name"))).strip()
        key = _match_key(name, range_label)
        if key:
            prices.setdefault(key, _pounds(match.group("price")))
    return prices


def price_for(model: str, range_label: str, prices: dict[str, int]) -> int | None:
    """One model's price, matched by suffix on the range-stripped key.

    Suffix rather than equality, because the campervan Expedition cards carry a word the
    document does not: the page says `Expedition Van 54` where the roster says `54`.
    ("Expedition Van" is the document-internal name; the range is called "Expedition"
    everywhere on the website, so neither side can simply be renamed to match.)

    Suffix matching is safe against the overlapping campervan names for the same reason
    it is safe when slicing the PDF into blocks — the variants extend the tail. `68` does
    not take `68 XL`'s price, because `VAN68XL` does not end with `68`.

    An ambiguous match yields `None` rather than a guess. Prices are the one field here
    with no arithmetic check behind them, so a wrong one would be invisible.
    """
    key = _match_key(model, range_label)
    if not key:
        return None
    matched = [price for card_key, price in prices.items() if card_key.endswith(key)]
    return matched[0] if len(matched) == 1 else None


def parse_floorplan(model_html: str) -> str | None:
    """The layout drawing on one model page, or `None`."""
    match = _LAYOUT_IMAGE.search(model_html)
    return match.group(1) if match else None


def parse_model_page_urls(range_html: str, range_label: str) -> dict[str, str]:
    """`{match key: model page URL}` from a range page's cards.

    The same cards `parse_prices` reads and the same key, so the drawing joins to a
    document model exactly as its price does — see `_match_key` for why the key is the
    range's own words removed rather than a prefix trim.
    """
    urls: dict[str, str] = {}
    for match in _CARD.finditer(range_html):
        name = re.sub(r"\s+", " ", unescape(match.group("name"))).strip()
        key = _match_key(name, range_label)
        if key:
            urls.setdefault(key, match.group("url"))
    return urls


def floorplan_for(model: str, range_label: str, plans: dict[str, str]) -> str | None:
    """One model's drawing, matched exactly as `price_for` matches its price.

    Suffix on the range-stripped key, and an ambiguous match yields `None` rather than a
    guess — for a stronger reason than the price has. A wrong price is at least visible as
    a number a reviewer may recognise; a wrong drawing is read as fact and recorded.
    """
    key = _match_key(model, range_label)
    if not key:
        return None
    matched = [plan for card_key, plan in plans.items() if card_key.endswith(key)]
    return matched[0] if len(matched) == 1 else None


# --------------------------------------------------------------------------- #
# Parsing
# --------------------------------------------------------------------------- #


def parse_roster(text: str) -> list[str]:
    """The models a document says it covers, from its own `Applicable to` line.

    The line is repeated as a running footer on every page; they are identical, so the
    first is taken.
    """
    match = _APPLICABLE_TO.search(text)
    if match is None:
        return []
    return [entry.strip() for entry in match.group(1).split(",") if entry.strip()]


def _model_name(entry: str, range_label: str) -> str:
    """A roster entry with its range prefix removed: `'Excel 620S'` -> `'620S'`.

    Auto-Trail is inconsistent about whether the roster repeats the range name, and only
    ever does so on the first entry: `Applicable to Excel 620S, 620G, 690T`. Leading
    words are dropped for as long as they keep spelling out the start of the range
    label, so that `620S` and `620G` come out alike.

    Matching on squashed text is what makes this work across the site's punctuation:
    the roster writes `F-LINE F60` against a `F-Line` range label, and `V-Line 540 SE`
    against `V-Line SE` — where only the first word is a prefix, leaving `540 SE`.
    Entries carrying no range name at all — Frontier's `Delaware, Scout, Comanche` —
    are left untouched.
    """
    target = _squash(range_label)
    words = entry.split()
    consumed = ""
    while len(words) > 1 and target.startswith(consumed + _squash(words[0])):
        consumed += _squash(words[0])
        words = words[1:]
    return " ".join(words)


def _find_blocks(text: str, roster: list[str], range_label: str) -> list[tuple[str, str]]:
    """Slice the document into one `(model name, block)` pair per roster entry.

    Model blocks are found by matching the document's all-caps running headers against
    the roster, rather than by treating every all-caps line as a model: `POWER`,
    `SAFETY` and `INSULATION & STRENGTH` are indistinguishable from `EXCEL 690T` by case
    alone, and a roster-free approach picks all of them up.

    A heading matches an entry when it *ends* with it, which is what lets the bare
    `C71` find `EXPEDITION COACHBUILT C71`. Comparison is on alphanumerics only, so
    `GF-80` matches `GRANDE FRONTIER GF-80`. Suffix matching is safe against the
    Expedition campervans' overlapping names because the variants extend the tail rather
    than the head — `EXPEDITION 68 XL` does not end with `68`.
    """
    headings = [(match.start(), match.group(1).strip()) for match in _HEADING.finditer(text)]

    starts: list[tuple[int, str]] = []
    for entry in roster:
        squashed = _squash(entry)
        position = next(
            (pos for pos, heading in headings if _squash(heading).endswith(squashed)),
            None,
        )
        if position is not None:
            starts.append((position, _model_name(entry, range_label)))

    starts.sort()
    blocks: list[tuple[str, str]] = []
    for index, (start, model) in enumerate(starts):
        end = starts[index + 1][0] if index + 1 < len(starts) else len(text)
        blocks.append((model, text[start:end]))
    return blocks


def _campervan_body_type(block: str) -> BodyType | None:
    """A campervan's body type, from its roof — see the body-type rule in `README.md`.

    Two independent questions. **Is the roof a high top?** — the roof line materially above
    the side windows, which shows up as a published height far beyond a standard panel van;
    all sixteen Auto-Trail campervans are 2680mm. **Does it have an elevating roof?** — and
    critically, *as standard*, because the base-vehicle rule governs here as everywhere.

    Auto-Trail state it in a way that makes the distinction readable:

        Colour coded elevating pop-top roof (including bathroom window)  Included    <- Adventure
        Colour coded elevating pop-top roof (bathroom window included)   Cost option <- Expedition

    So the Adventure is a high top *with* an elevating roof, and the Expedition Van is a
    high top whose pop-top is an extra the buyer may not have. The word at the end of the
    row decides it, not the presence of the feature.

    The two questions are independent, so between them they settle all four campervan body
    types — no case is left to judgement:

    ==================  ====================  ==============================
    Height              No elevating roof     Elevating roof as standard
    ==================  ====================  ==============================
    > 2300mm            high top              high top + elevating roof
    <= 2300mm           campervan             campervan + elevating roof
    ==================  ====================  ==============================

    A missing height is the one thing that yields `None`, because then neither question can
    be answered.
    """
    height = _millimetres(block, "Height")
    if height is None:
        return None
    elevating = _ELEVATING_ROOF_STANDARD.search(block) is not None
    if height > HIGH_TOP_ABOVE_MM:
        return (
            BodyType.CAMPERVAN_HIGH_TOP_ELEVATING_ROOF
            if elevating
            else BodyType.CAMPERVAN_HIGH_TOP
        )
    return BodyType.CAMPERVAN_ELEVATING_ROOF if elevating else BodyType.CAMPERVAN


def _body_type(block: str) -> BodyType | None:
    match = re.search(r"^BODY STYLES\s*\n(.+)$", block, re.MULTILINE)
    if match is None:
        # No `BODY STYLES` section means a campervan document — the four campervan ranges
        # publish none, the six motorhome ranges all do.
        return _campervan_body_type(block)
    described = match.group(1).lower()
    return next((body for token, body in _BODY_STYLES if token in described), None)


def parse_models(text: str, range_label: str) -> list[AutoTrailProduct]:
    """Every model in one range's technical specification document.

    `text` must already have been through `normalise`.
    """
    roster = parse_roster(text)
    products: list[AutoTrailProduct] = []

    for model, block in _find_blocks(text, roster, range_label):
        # Campervans label the maximum laden weight differently — `Max. authorised
        # weight` rather than `Max. gross weight`. Matching only the motorhome label
        # loses all 16 campervan weights while looking like "campervans publish none".
        mtplm = _row(block, r"Max\. gross weight") or _row(block, r"Max\. authorised weight")
        # `Max. gross train weight` is the towing-combination figure and runs 1250-2500 kg
        # above the MTPLM. It is matched in full precisely so it is never mistaken for one.
        mgtw = _row(block, r"Max\. gross train weight")
        mro = _row(block, r"Mass in running order")
        towing = _row(block, r"Max\. towing weight")
        chassis = re.search(r"^Chassis type\s+(\S+)", block, re.MULTILINE)

        # (display name, row pattern) for the three dimension rows, so a row that is
        # present but unreadable can be named in a warning rather than silently missing.
        dimension_rows = (
            ("Length", "Length"),
            ("Width", r"Width \(excl\. door mirrors\)"),
            ("Height", "Height"),
        )
        dimensions = {name: _millimetres(block, pattern) for name, pattern in dimension_rows}
        warnings = tuple(
            f"{name} row is present but its value could not be read"
            for name, pattern in dimension_rows
            if dimensions[name] is None and _dimension_row_present(block, pattern)
        )

        # `Sleeps` yields three things: the standard figure FMLV records, the maximum
        # that `Max. No. of berths` is checked against, and the published wording that
        # the reviewer needs in order to see that `4` came out of `4-6`.
        sleeps = _figure(block, "Sleeps")

        # The document always wins; the manual figure only fills a hole it leaves.
        parsed_mtplm = _leading_kilograms(mtplm) if mtplm else None
        manual_mtplm = _MANUALLY_SOURCED_MTPLM_KG.get((range_label, model))
        mtplm_kilograms = parsed_mtplm if parsed_mtplm is not None else manual_mtplm

        products.append(
            AutoTrailProduct(
                range_label=range_label,
                model=model,
                berths=_leading_int(sleeps) if sleeps is not None else None,
                sleeps_published=sleeps,
                sleeps_max=_trailing_int(sleeps) if sleeps is not None else None,
                mh_passenger_seats_inc_driver=_count(block, "Seatbelts", take=_leading_int),
                mh_length_mm=dimensions["Length"],
                mh_width_mm=dimensions["Width"],
                mh_height_mm=dimensions["Height"],
                mtplm_kilograms=mtplm_kilograms,
                mtplm_manually_sourced=parsed_mtplm is None and manual_mtplm is not None,
                mro_kilograms=_leading_kilograms(mro) if mro else None,
                mgtw_kilograms=_leading_kilograms(mgtw) if mgtw else None,
                towing_kilograms=_leading_kilograms(towing) if towing else None,
                body_type=_body_type(block),
                base_vehicle_manufacturer=fmlv_base_vehicle(chassis.group(1)) if chassis else None,
                stated_max_berths=_count(block, r"Max\. No\. of berths", take=_trailing_int),
                parse_warnings=warnings,
                spec_lines=tuple(
                    stripped for line in block.splitlines() if (stripped := line.strip())
                ),
            )
        )

    return products


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #


#: How each habitation reading is introduced. Auto-Trail's rows are already sentences,
#: so the note only has to say which part of the table they came from.
_FEATURE_NOTES: dict[str, str] = {
    "heating": "the heating row of the specification table",
    "refrigeration": "the kitchen features",
    "microwave": "the kitchen features",
    "shower_toilet_separated": "the washroom features",
    "bed_types": "the maximum bed measurements",
}


def _build_extracted_motorhome(
    product: AutoTrailProduct,
    spec_url: str,
    range_url: str,
    floorplan_url: str | None = None,
) -> ExtractedMotorhome:
    """One model as a `Motorhome`, plus the provenance a reviewer sees beside each field.

    The habitation fields come from `product.spec_lines` — the same block the figures
    were read from — and reach the reviewer as **findings** rather than proposals; see
    `product_model.findings`.
    """
    features = habitation.features_from(product.spec_lines)
    automatic = gearbox.automatic_available_from(product.spec_lines)
    if automatic is None:
        # Written out rather than an `or`, because a found `No` is the tuple
        # `(False, line)` and reads like a miss at a glance. Only genuine silence in the
        # specification block falls through to `gearbox_lines`.
        automatic = gearbox.automatic_available_from(product.gearbox_lines)
    motorhome = Motorhome(
        manufacturer=MANUFACTURER,
        manufacturer_display_name=MANUFACTURER_DISPLAY_NAME,
        manufacturer_range=product.range_label,
        model=product.model,
        base_vehicle_manufacturer=product.base_vehicle_manufacturer,
        berths=product.berths,
        mh_passenger_seats_inc_driver=product.mh_passenger_seats_inc_driver,
        rrp_pounds=product.rrp_pounds,
        mro_kilograms=product.mro_kilograms,
        mtplm_kilograms=product.mtplm_kilograms,
        mh_payload_kilograms=product.mh_payload_kilograms,
        mh_length_mm=product.mh_length_mm,
        mh_width_mm=product.mh_width_mm,
        mh_height_mm=product.mh_height_mm,
        body_type=product.body_type,
        # Habitation, from the same specification block — reported as findings rather
        # than proposed, so the pipeline never writes them.
        heating=features["heating"].value if "heating" in features else None,
        refrigeration=(
            features["refrigeration"].value if "refrigeration" in features else None
        ),
        shower_toilet_separated=(
            features["shower_toilet_separated"].value
            if "shower_toilet_separated" in features
            else None
        ),
        bed_types=features["bed_types"].value if "bed_types" in features else [],
        microwave=features["microwave"].value if "microwave" in features else None,
        automatic_available=automatic[0] if automatic else None,
    )

    # `berths` records the standard figure, so the snippet carries Auto-Trail's own
    # wording rather than the parsed number — a reviewer seeing `4` needs to know the
    # document said `4-6`, which one integer cannot tell them.
    snippets = {
        # `sleeps_published` is the document's own wording where there is a document; the
        # Adventure range has none, so it falls back to the figure itself.
        "berths": ("Sleeps", product.sleeps_published or product.berths),
        "mh_passenger_seats_inc_driver": ("Seatbelts (inc. driver)", product.mh_passenger_seats_inc_driver),
        "mh_length_mm": ("Length", product.mh_length_mm),
        "mh_width_mm": ("Width (excl. door mirrors)", product.mh_width_mm),
        "mh_height_mm": ("Height", product.mh_height_mm),
        "mtplm_kilograms": ("Max. gross weight", product.mtplm_kilograms),
        "mro_kilograms": ("Mass in running order", product.mro_kilograms),
        "base_vehicle_manufacturer": ("Chassis type", product.base_vehicle_manufacturer),
    }
    provenance = {
        field: Provenance(
            source_url=spec_url,
            snippet=f"{product.label} — {product.source_description}, {row}: {value}",
        )
        for field, (row, value) in snippets.items()
        if value is not None
    }
    # Overwrite the spec-document provenance where the figure did not come from there,
    # so the reviewer is told it was read off an image by a person and when.
    if product.mtplm_manually_sourced and product.mtplm_kilograms is not None:
        provenance["mtplm_kilograms"] = Provenance(
            source_url=f"{BASE_URL}/price-list/",
            snippet=(
                f"{product.label} — {product.mtplm_kilograms}kg, MANUALLY SOURCED from the "
                f"{_PRICE_LIST_SOURCE} on {_PRICE_LIST_READ_ON}, because the technical "
                f"specification omits the Max. gross weight row for this model. Not "
                f"machine-readable and not refreshed by later runs — re-verify at the next "
                f"model-year changeover"
            ),
        )

    # Every other range derives its body type from the specification table's roof rows.
    # The Adventure has no table, so its value is the requester's estimate and says so.
    if product.range_label == ADVENTURE_RANGE_LABEL and product.body_type is not None:
        provenance["body_type"] = Provenance(
            source_url=_ADVENTURE_LAUNCH_POST_URL,
            snippet=f"{product.label} — {_ADVENTURE_BODY_TYPE_NOTE}",
        )

    if product.rrp_pounds is not None:
        provenance["rrp_pounds"] = Provenance(
            source_url=range_url,
            snippet=(
                f"{product.label} — Price from £{product.rrp_pounds:,}. This is the "
                f"on-the-road price, which Auto-Trail's price list defines as the "
                f"ex-works price including VAT plus £635 of number plates, twelve "
                f"months' vehicle excise duty, delivery and first registration fee"
            ),
        )
    if product.mh_payload_kilograms is not None:
        provenance["mh_payload_kilograms"] = Provenance(
            source_url=spec_url,
            snippet=(
                f"{product.label} — derived: {product.mtplm_kilograms}kg max. gross weight "
                f"- {product.mro_kilograms}kg mass in running order "
                f"= {product.mh_payload_kilograms}kg (Auto-Trail publishes no payload)"
            ),
        )

    def record(field: str, snippet: str) -> None:
        provenance[field] = Provenance(
            source_url=spec_url, snippet=f"{product.label} — {snippet}"
        )

    if automatic is not None:
        record("automatic_available", gearbox.provenance_note(automatic))

    for name, feature in features.items():
        note = feature.note or _FEATURE_NOTES.get(name, "the specification table")
        record(name, f"{note}: {feature.snippet}")
    if product.spec_lines and "microwave" not in features:
        # Left unset, so `findings.SILENCE_MEANS` supplies the recommendation and its own
        # wording. Auto-Trail's table is exhaustive — every row it lists ends "Included"
        # or "Cost option", so a feature that is neither is genuinely not offered.
        record(
            "microwave",
            "no microwave in the specification table. Every feature Auto-Trail offer is "
            "a row in it ending 'Included' or 'Cost option', so its silence is a full "
            "answer rather than an omission",
        )
    if unclear := habitation.heating_is_unclear(product.spec_lines):
        if "heating" not in features:
            record("heating", f"heating is listed but its kind is not named: {unclear}")

    # The positional fields no specification table settles. Auto-Trail publish nothing
    # about them, so every one is a reviewer's to read off the drawing.
    if floorplan_url:
        provenance.update(floorplan_provenance(motorhome, floorplan_url, product.label))

    return ExtractedMotorhome(motorhome=motorhome, provenance=provenance)


def _fetch_floorplans(
    http: Fetcher,
    range_html: str,
    label: str,
    on_progress: Callable[[str], None],
) -> dict[str, str]:
    """`{match key: drawing URL}` for one range, one fetch per model page.

    The model pages were already being walked to find the specification PDF, but only
    until the first one that had it — so this is new traffic, one page per model. Worth it:
    the drawing is the only source for the five positional fields, and without it a
    reviewer is asked where the kitchen is with nothing to look at.

    A page that cannot be read costs its own drawing and nothing else.
    """
    plans: dict[str, str] = {}
    for key, url in parse_model_page_urls(range_html, label).items():
        page = http.fetch(url)
        if page.status_code != 200:
            on_progress(f"[{label}] {url} returned {page.status_code}, so no floorplan")
            continue
        plan = parse_floorplan(page.file_path.read_text(encoding="utf-8", errors="replace"))
        if plan is None:
            on_progress(f"[{label}] no layout drawing on {url}")
            continue
        plans[key] = plan
    on_progress(f"[{label}] {len(plans)} floorplan(s) found")
    return plans


def _fetch_range_page(
    http: Fetcher,
    range_url: str,
    label: str,
    on_progress: Callable[[str], None],
) -> str | None:
    """A range page's HTML, which carries both the model links and the "from" prices."""
    page = http.fetch(range_url)
    if page.status_code != 200:
        on_progress(f"[{label}] SKIPPED: {range_url} returned {page.status_code}")
        return None
    return page.file_path.read_text(encoding="utf-8", errors="replace")


def _spec_pdf_for_range(
    http: Fetcher,
    range_html: str,
    range_url: str,
    label: str,
    on_progress: Callable[[str], None],
) -> str | None:
    """Find a range's spec PDF: a model page linked from the range page -> `Tech-Spec`.

    Every model in a range links the same document, so the first model page that yields
    one is enough. Later ones are still tried if an early page has been rebuilt without
    the link, which costs a fetch only in the case that would otherwise lose the range.
    """
    model_urls = find_model_urls(range_html)
    if not model_urls:
        on_progress(f"[{label}] SKIPPED: no model pages linked from {range_url}")
        return None

    for model_url in model_urls:
        model_page = http.fetch(model_url)
        if model_page.status_code != 200:
            on_progress(f"[{label}] {model_url} returned {model_page.status_code}, trying the next model")
            continue
        spec_url = find_spec_pdf_url(
            model_page.file_path.read_text(encoding="utf-8", errors="replace")
        )
        if spec_url is not None:
            return spec_url
        on_progress(f"[{label}] no Tech-Spec link on {model_url}, trying the next model")

    on_progress(f"[{label}] SKIPPED: no technical specification PDF found on any model page")
    return None


#: Where the price list is linked. Both pages carry it; `/downloads/` is checked first
#: because it is the one that also lists the owners' manuals, so it is the page most
#: likely to survive a navigation change.
_PRICE_LIST_PAGES = ("/downloads/", "/price-list/")

#: The current price list PDF, whose name carries the model year.
_PRICE_LIST_HREF = re.compile(
    r'["\'](?P<url>https?://[^"\']+price-list-(?P<year>\d{4})[^"\']*\.pdf)["\']',
    re.I,
)


def _price_list_pdf_url(http: Fetcher, on_progress: Callable[[str], None]) -> str | None:
    """The newest price list PDF Auto-Trail link, or `None` if neither page offers one."""
    found: dict[int, str] = {}
    for page_path in _PRICE_LIST_PAGES:
        try:
            html = http.fetch(f"{BASE_URL}{page_path}").file_path.read_text(
                encoding="utf-8", errors="replace"
            )
        except Exception as error:  # noqa: BLE001
            on_progress(f"[{ADVENTURE_RANGE_LABEL}] {page_path} did not fetch ({type(error).__name__})")
            continue
        for match in _PRICE_LIST_HREF.finditer(unescape(html)):
            found[int(match.group("year"))] = match.group("url")
    if not found:
        on_progress(
            f"[{ADVENTURE_RANGE_LABEL}] WARNING: no price list PDF is linked from "
            f"{' or '.join(_PRICE_LIST_PAGES)}, so the Adventure range cannot be priced "
            f"or measured this run"
        )
        return None
    return found[max(found)]


#: A range page that exists but is the theme's 404. Auto-Trail serve those with **HTTP
#: 200**, so the status code proves nothing and the title has to be read — the same trap
#: `docs/adapters/README.md` records.
_NOT_FOUND_TITLE = re.compile(r"<title[^>]*>[^<]*not found[^<]*</title>", re.I)


def _adventure_range_is_published(http: Fetcher, on_progress: Callable[[str], None]) -> bool:
    """Has Auto-Trail given the Adventure motorhomes a range page yet?

    **The retirement switch.** While this is false the four Adventures come from the price
    list and the spreadsheet. The day it goes true they are on the site like every other
    range, and keeping them here as well would propose each of them twice — so `collect`
    stops emitting them from the fallback.

    **It went true on 26 November 2026**, and `motorhomes-range/adventure` is on
    `DEFAULT_RANGES` from that day. The range page carries the four models and their
    prices; the technical specification is linked from the *model* pages, which is where
    this adapter reads every range's spec from, so nothing special was needed.

    The fallback is kept rather than deleted. It costs one fetch of a page that is being
    checked anyway, and it is the only other source of these four if Auto-Trail take the
    page down — which is exactly what they did to the Adventure *campervans*.
    """
    for path in ("motorhomes-range/adventure", "motorhomes-range/adventure-coachbuilt"):
        url = f"{BASE_URL}/{path}/"
        try:
            html = http.fetch(url).file_path.read_text(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            continue
        if _NOT_FOUND_TITLE.search(html):
            continue
        on_progress(
            f"[{ADVENTURE_RANGE_LABEL}] {url} resolves, so the Adventures are collected "
            f"from the site like every other range and the price-list fallback stays "
            f"dormant. It is kept rather than deleted: if Auto-Trail take the page down "
            f"again, the spreadsheet and the price list are still the only other source"
        )
        return True
    return False


def _withdrawn_ranges_returned(
    http: Fetcher, on_progress: Callable[[str], None]
) -> list[str]:
    """Narrate any `WITHDRAWN_RANGES` page that answers again, and return their paths.

    Nothing is collected from a page that comes back. Restoring a range means deciding
    what its label should be and what it would collide with, which is a person's call and
    not this function's — so it reports, loudly, and stops there.
    """
    returned: list[str] = []
    for path, established in WITHDRAWN_RANGES.items():
        url = f"{BASE_URL}/{path}/"
        try:
            html = http.fetch(url).file_path.read_text(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            continue
        if _NOT_FOUND_TITLE.search(html):
            continue
        returned.append(path)
        on_progress(
            f"WARNING: {url} resolves again, so a range recorded as withdrawn is back. "
            f"It is NOT collected, because the path is not in DEFAULT_RANGES; add it "
            f"there to collect it. What was established about the withdrawal: "
            f"{established}"
        )
    return returned


def collect(
    http: Fetcher,
    browser: object,  # noqa: ARG001 — Auto-Trail needs no JS; see the module docstring
    snapshot_dir: Path,  # noqa: ARG001 — `http` already snapshots into it
    *,
    ranges: tuple[tuple[str, str], ...] = DEFAULT_RANGES,
    on_progress: Callable[[str], None] = lambda message: None,
) -> list[ExtractedMotorhome]:
    """Collect every Auto-Trail layout from the current per-range specification PDFs.

    A range that can't be read is narrated and skipped rather than raised, so one
    rebuilt page doesn't cost the other nine ranges.
    """
    results: list[ExtractedMotorhome] = []

    for path, label in ranges:
        on_progress(f"[{label}] finding the current technical specification...")
        range_url = f"{BASE_URL}/{path}/"
        range_html = _fetch_range_page(http, range_url, label, on_progress)
        if range_html is None:
            continue

        plans = _fetch_floorplans(http, range_html, label, on_progress)

        prices = parse_prices(range_html, label)
        if not prices:
            on_progress(
                f"[{label}] WARNING: no 'Price from' cards on {range_url}; "
                f"weights and dimensions will still be collected, but no price"
            )

        spec_url = _spec_pdf_for_range(http, range_html, range_url, label, on_progress)
        if spec_url is None:
            continue

        on_progress(f"[{label}] downloading {spec_url} ...")
        spec = http.fetch(spec_url)
        if spec.status_code != 200:
            on_progress(f"[{label}] SKIPPED: specification returned {spec.status_code}")
            continue

        document = extract_text(spec.file_path)
        if document.is_empty():
            on_progress(f"[{label}] SKIPPED: {spec_url} has no extractable text")
            continue

        text = normalise(document.text)
        roster = parse_roster(text)
        if not roster:
            on_progress(f"[{label}] SKIPPED: no 'Applicable to' roster in {spec_url}")
            continue

        products = parse_models(text, label)
        # The document's own roster is the completeness check. A model named there but
        # not found is a parse failure, and saying so is the difference between noticing
        # it and reading a dropped model as a discontinued one.
        if len(products) != len(roster):
            found = {product.model for product in products}
            missing = [
                entry for entry in roster if _model_name(entry, label) not in found
            ]
            on_progress(
                f"[{label}] WARNING: document lists {len(roster)} model(s) but "
                f"{len(products)} were parsed; missing {missing}"
            )
        on_progress(f"[{label}] {len(products)} model(s) found")

        for product in products:
            if not _reconciles(product):
                # Naming the figures that actually failed, not a fixed list of weights.
                # The Adventure 76 was dropped on its berth rows under a message about
                # gross weights, which sent the first look at it to the wrong page of the
                # document.
                on_progress(
                    f"[{label}] {product.label} — SKIPPED: {_why_it_does_not_reconcile(product)}"
                )
                continue
            if (
                product.stated_max_berths is not None
                and product.sleeps_max is not None
                and product.stated_max_berths > product.sleeps_max
            ):
                on_progress(
                    f"[{label}] {product.label} — NOTE: sleeps {product.sleeps_max} but "
                    f"states a maximum of {product.stated_max_berths} berths. "
                    f"{product.berths} is recorded, the standard figure — the others need "
                    f"options, per the settled berths rule"
                )
            for warning in product.parse_warnings:
                on_progress(f"[{label}] {product.label} — WARNING: {warning}")

            if product.mtplm_manually_sourced:
                on_progress(
                    f"[{label}] {product.label} — NOTE: the specification publishes no "
                    f"max. gross weight, so {product.mtplm_kilograms}kg was taken from the "
                    f"{_PRICE_LIST_SOURCE}, read on {_PRICE_LIST_READ_ON}. That figure does "
                    f"not refresh itself — re-verify at the next model-year changeover"
                )

            # The price lives on the range page, the specs in the PDF, so this is the one
            # join in the adapter. A model the page does not price is proposed without
            # one rather than dropped: the weights are still good, and a silently
            # missing price is exactly what the narration exists to prevent.
            price = price_for(product.model, label, prices)
            if price is None and prices:
                on_progress(
                    f"[{label}] {product.label} — WARNING: no 'Price from' card matched "
                    f"this model, so no price is proposed for it"
                )
            product = replace(product, rrp_pounds=price)

            if not _towing_identity_holds(product):
                on_progress(
                    f"[{label}] {product.label} — WARNING: "
                    f"{product.mgtw_kilograms}kg gross train - {product.mtplm_kilograms}kg "
                    f"max gross != {product.towing_kilograms}kg max towing. Auto-Trail's own "
                    f"figures disagree; the weights below are still as published"
                )
            results.append(
                _build_extracted_motorhome(
                    product,
                    spec_url,
                    range_url,
                    floorplan_url=floorplan_for(product.model, label, plans),
                )
            )

    # The Adventure range has no range page, so the loop above cannot reach it. It is
    # collected from Auto-Trail's own 2027 price list joined to the specification
    # spreadsheet — see `adventure_products` — and retires itself the day they publish it.
    _withdrawn_ranges_returned(http, on_progress)
    if not _adventure_range_is_published(http, on_progress):
        price_list_url = _price_list_pdf_url(http, on_progress)
        if price_list_url is not None:
            on_progress(
                f"[{ADVENTURE_RANGE_LABEL}] reading {price_list_url.rsplit('/', 1)[-1]}"
            )
            try:
                price_list_text = extract_text(http.fetch(price_list_url).file_path).text
            except Exception as error:  # noqa: BLE001
                price_list_text = ""
                on_progress(
                    f"[{ADVENTURE_RANGE_LABEL}] WARNING: the price list could not be read "
                    f"({type(error).__name__}), so no Adventure is collected this run"
                )
            for product in adventure_products(price_list_text, on_progress):
                for warning in product.parse_warnings:
                    on_progress(f"[{ADVENTURE_RANGE_LABEL}] {product.model} — {warning}")
                on_progress(
                    f"[{ADVENTURE_RANGE_LABEL}] {product.model} — berths and belted seats "
                    f"are the STANDARD figures ({product.berths} and "
                    f"{product.mh_passenger_seats_inc_driver}), from Auto-Trail's news "
                    f"post. {_ADVENTURE_SPEC_SOURCE} states the optioned figures instead; "
                    f"read on {_ADVENTURE_SPEC_READ_ON}"
                )
                results.append(
                    _build_extracted_motorhome(
                        product,
                        price_list_url,
                        f"{BASE_URL}/price-list/",
                        floorplan_url=None,
                    )
                )

    on_progress(f"{len(results)} product(s) collected")
    return results
