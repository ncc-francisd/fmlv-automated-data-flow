"""Coachman (coachman.co.uk) — the seventh adapter, motorhomes and campervans.

See `docs/adapters/coachman.md` for the full write-up. Coachman make caravans as well as
motorhomes, and the site separates the two completely — two WordPress post types, two
taxonomies, two sets of homepage sections — so the ~20 touring caravans are excluded by
simply never asking for them. See `DEFAULT_RANGES`.

**Identity and specification come from different systems and must be joined.** The two
pages a person would use are both useless to a parser: `/coachman-motorhomes/` renders no
products at all, and the per-model pages carry no numbers. Both are client-side rendered.
What works instead needs no browser:

* **Identity** — the open WordPress REST API. `/wp-json/wp/v2/motorhome` gives every
  product with its full title; `/wp-json/wp/v2/motorhome_model` gives the ranges, each
  with a `count` that doubles as a completeness check.
* **Specifications** — the **homepage**, which server-renders a card per product carrying
  price, berths, travelling seats, length, MTPLM and mass in running order.

The join is the trap. A motorhome card's heading is the **model number alone** — `545`,
`565`, `845` — and `545` belongs to both an Avventura (£110,725) and a Travel Master
(£133,030). Auto-Trail's two Expeditions at least differed in their numbering; here they
collide exactly, and Coachman's 2027 preview makes it worse by putting `565` on five
different vehicles. The range therefore comes from the **taxonomy term ID in the enclosing
section's class** (`listings--posts-2-motorhome-8` → term 8 → Travel Master), never from the
card, so the join key is the triple `(post type, term ID, model)`.

**Width, height and the base vehicle now come from the range page's technical panel**, added
to the site since the survey and found by the requester on 14 October 2026 behind each
model's `Technical` button. They are server-rendered as labelled rows, one panel per model
under an `<h2>` carrying the model name alone — see `parse_specification_panels`. All three
were previously blank on every Coachman product, and the base vehicle was transcribed from
a spec sheet that could not refresh itself.

The panel also publishes a `Personal Payload` that equals `MTPLM - mass in running order` on
every model, which is the first self-check this manufacturer has offered. It is read and
agrees; the masses themselves still come from the homepage card.

`body_type` remains unset. A published height makes the campervan rule answerable in
principle, but Coachman's height **includes the roof-mounted air conditioning** — their own
label says so — which is not the body height the threshold was set against.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from decimal import Decimal
from html import unescape
from pathlib import Path

from . import gearbox, habitation
from ..fetch.http import Fetcher
from ..product_model.model import Motorhome
from .base import ExtractedMotorhome, Provenance, fmlv_base_vehicle

BASE_URL = "https://www.coachman.co.uk"
MANUFACTURER = "Coachman"
MANUFACTURER_DISPLAY_NAME = "Coachman"

#: (WordPress post type, label). Unusually for this repo a "range" here is a *vehicle
#: family*, not a model range: Coachman's actual ranges (Avventura, Travel Master, Veloce…)
#: are discovered from the taxonomy at run time and must be, since Veloce appeared as a new
#: one between the survey and the build. What is stable enough to select on is the post
#: type, so `--range Campervans` runs the campervans and nothing else.
#:
#: **`caravan` is deliberately absent.** Coachman's ~20 touring caravans are a separate post
#: type and out of the prototype's scope; omitting it here is the whole of the exclusion.
DEFAULT_RANGES: tuple[tuple[str, str], ...] = (
    ("motorhome", "Motorhomes"),
    ("campervan", "Campervans"),
)

#: What Coachman call a model against what FMLV holds, **for matching only** — nothing is
#: renamed in FMLV by this, and no `model` change is proposed, because the adapter records
#: no provenance for that field.
#:
#: FMLV prefixes the two original Travel Masters `TM ` where Coachman do not, and where
#: FMLV's own other Coachman ranges do not either: it holds `Avventura 545` and
#: `Travel Master Imperial 845` without a prefix. `TM 545` against `545` scores exactly
#: 0.5 on token overlap, which is the threshold rather than above it, so the pair failed to
#: match and each product was reported **twice** — once as disappeared and once as new.
#:
#: **Evidenced on the figures, not on the name.** Each pair is identical in mass in running
#: order (3571kg), length (8391mm), berths and travelling seats; only the price differs,
#: and that is a real rise. The layout code is preserved exactly on both sides, which is
#: the part of a name meant to be unique within a range. `565L` is a genuinely new layout —
#: 3510kg and 8058mm — and is left alone.
#:
#: Normalising FMLV's two rows to `545` and `565` would make this entry unnecessary, and
#: `cli.stale_renames` will say so once that happens.
RENAMED_MODELS: dict[tuple[str, str], tuple[str, str]] = {
    ("Travel Master", "545"): ("Travel Master", "TM 545"),
    ("Travel Master", "565"): ("Travel Master", "TM 565"),
}

#: One product card on the homepage. Every product is rendered twice, so callers
#: deduplicate; the first occurrence wins.
_CARD = re.compile(r'<div class="listings--posts--grid[^"]*">(?P<body>.*?)</ul>', re.S)

#: A card's `<label><value>` pair. The values are `£110,725.00*`, `4`, `7996 mm`,
#: `4500 kg` — parsed per label below rather than by one shared pattern.
_FEATURE = re.compile(r"<span>(?P<label>[^<]+)</span>\s*<span>(?P<value>.*?)</span>", re.S)

#: The heading, which for a motorhome is the bare model number. Caravan headings also carry
#: a range logo `<img>`; stripping tags leaves the number either way.
_HEADING = re.compile(r"<h3[^>]*>(?P<text>.*?)</h3>", re.S)

#: The section a card sits in: `listings--posts-<n>-<post type>-<taxonomy term id>`. The
#: term ID is the only thing on the page that says which range a motorhome belongs to.
_SECTION = re.compile(
    r'class="listings--posts [^"]*listings--posts-\d+-(?P<kind>[a-z]+)-(?P<term>\d+)"'
)

#: Bounds on a plausible payload, in kg. Coachman's real spread is 480–1250 kg across the
#: six motorhomes. Wide enough not to reject a genuine outlier, tight enough to catch a
#: card's MTPLM having been paired with another card's running order.
MIN_PAYLOAD_KG = 100
MAX_PAYLOAD_KG = 2500

#: The base vehicle, which Coachman publish **nowhere a run can reach** — not on the cards,
#: not in the REST API, not on the model pages. It is in the 2027 preview spec sheet, a
#: document supplied by Coachman rather than fetched, so it is transcribed here.
#:
#: Keyed on the **range**, not the model, deliberately. That is the granularity Coachman
#: state it at, it is the safer assumption (a chassis belongs to a range, not a floorplan),
#: and it means the three models still unpublished — Sportivo 565 Compact, Sportivo 565
#: TRAQ, Travel Master 565 L — inherit the right chassis the moment they appear, with no
#: edit here. The Sportivo TRAQ keeps its range's Mercedes despite a different weight and a
#: 4x4 engine, which is the case that would have broken a per-model table.
#:
#: **This does not refresh itself.** If Coachman move a range to another chassis nothing
#: here will notice, so every use is narrated with the date it was read and the reviewer
#: sees the same in the provenance. Re-verify at each model-year changeover, and prefer
#: leaving the field blank to guessing at a range that is not listed.
_PREVIEW_SOURCE = "Coachman 2027 preview floorplan and spec sheet (v2.3), supplied by Coachman"
_PREVIEW_READ_ON = "17 August 2026"
_BASE_VEHICLE_BY_RANGE: dict[str, str] = {
    "Avventura": "Fiat",
    # `Mercedes`, not the spec sheet's `Mercedes-Benz` - see `base.fmlv_base_vehicle`.
    "Sportivo": "Mercedes",
    "Travel Master": "Mercedes",
    "Travel Master Imperial": "Mercedes",
    "Veloce": "Fiat",
}


def base_vehicle_for(range_label: str) -> str | None:
    """The base vehicle for a range, or `None` for a range not in the preview.

    `None` rather than a guess: an unlisted range is one Coachman have added since the
    preview was read, and inventing a chassis for it would be exactly the kind of
    plausible-but-unverified value the missing-data rule exists to prevent.
    """
    return fmlv_base_vehicle(_BASE_VEHICLE_BY_RANGE.get(range_label))


def _squash(value: str) -> str:
    """Uppercase alphanumerics only, for comparing a card heading with a model name."""
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def _text(markup: str) -> str:
    """Tags stripped and whitespace collapsed."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", unescape(markup))).strip()


def _pounds(value: str) -> int | None:
    """`'£110,725.00*'` -> `110725`. The `*` footnotes the on-the-road basis."""
    match = re.search(r"([\d,]+(?:\.\d+)?)", value)
    return round(Decimal(match.group(1).replace(",", ""))) if match else None


def _kilograms(value: str) -> int | None:
    """`'4500 kg'` -> `4500`. Coachman are inconsistent about the space."""
    match = re.search(r"(\d[\d,]*)\s*kg", value, re.IGNORECASE)
    return int(match.group(1).replace(",", "")) if match else None


def _millimetres(value: str) -> int | None:
    """`'7996 mm'` -> `7996`; `'6255mm / 20′ 6″'` -> `6255`.

    Anchored on the **first** figure, because caravan cards append the imperial equivalent
    and a pattern taking the last number would read a feet-and-inches digit as millimetres.
    """
    match = re.search(r"(\d[\d,]*)\s*mm", value, re.IGNORECASE)
    return int(match.group(1).replace(",", "")) if match else None


def _count(value: str) -> int | None:
    match = re.search(r"\d+", value)
    return int(match.group(0)) if match else None


@dataclass(frozen=True)
class CoachmanCard:
    """One product's specifications, as rendered on the homepage."""

    kind: str  # the post type: "motorhome", "campervan", "caravan"
    term_id: int  # taxonomy term = the range
    model: str  # the heading, e.g. "545", "845", "VL 65"
    rrp_pounds: int | None = None
    berths: int | None = None
    mh_passenger_seats_inc_driver: int | None = None
    mh_length_mm: int | None = None
    mtplm_kilograms: int | None = None
    mro_kilograms: int | None = None

    @property
    def key(self) -> tuple[str, int, str]:
        """The join key — unique within a post type, unlike the model number alone."""
        return (self.kind, self.term_id, _squash(self.model))


#: Coachman's equipment headings, named explicitly rather than matched loosely. The same
#: page carries `Latest news & events` and a footer full of `<li>`s, and a general "any h2"
#: rule swallows both.
_EQUIPMENT_HEADING = re.compile(
    r"<h2[^>]*>\s*(Feature Highlights|Cab and Chassis|Exterior Features|Interior Features"
    r"|Kitchen Features|Bathroom Features|Electrical|Plumbing and Heating"
    r"|Safety and Security)\s*</h2>",
    re.I | re.S,
)

#: Coachman publish no options section today. The pattern is still declared, because a
#: section that appears later and is read as standard is how a vehicle acquires equipment
#: it has not got — see `habitation.Equipment`.
_OPTIONAL_HEADING = re.compile(r"\b(?:option|optional|extra|upgrade|pack)s?\b", re.I)

#: Where the equipment stops. Without it the last section runs to the end of the document
#: and takes the footer's model lists and newsletter form with it.
_EQUIPMENT_UNTIL = re.compile(r'<div class="specifications">')


def parse_equipment(page_html: str) -> habitation.Equipment:
    """A range page's headed equipment sections, for the habitation findings.

    **Coachman publish equipment per range, not per model**, so every model in a range
    shares this list. That is fine for the fields it is read for — refrigeration, heating
    and a microwave are range-wide standard fittings — and it is why `bed_types` is
    dropped: the Veloce's list names *"Electronic rear 'Rise and Fall' fixed bed (Veloce
    VR65)"*, which belongs to one of its two models and not the other.
    """
    return habitation.sectioned_equipment(
        page_html,
        heading=_EQUIPMENT_HEADING,
        optional_heading=_OPTIONAL_HEADING,
        until=_EQUIPMENT_UNTIL,
    )


#: One labelled row of a range page's technical panel:
#: `<div class='meta-label'><strong>Overall Width</strong></div><div class='meta-value'><p>2050 mm</p></div>`
_SPEC_PAIR = re.compile(
    r"<strong>(?P<label>.*?)</strong></div>\s*<div class='meta-value'>\s*"
    r"(?:<p>)?(?P<value>.*?)(?:</p>)?\s*</div></div>",
    re.S,
)

#: Where one model's panel begins. Each is preceded by an `<h2>` carrying the model name
#: alone — `VL 65`, `565 Compact` — which is exactly what `model_name` produces.
_SPEC_PANEL = '<div class="specifications">'


def _plain(fragment: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", unescape(fragment)).split())


def parse_specification_panels(page_html: str) -> dict[str, dict[str, str]]:
    """`{model: {label: value}}` from one range page's technical panels.

    **The panels are server-rendered**, which the rest of this adapter's sources exist
    because they were not: when Coachman was surveyed the model pages carried no figures at
    all. They do now, behind the `Technical` button, and they carry three fields nothing
    else on the site publishes — **overall width, overall height and the base vehicle** —
    as well as a payload, which is the first self-check this manufacturer has offered.

    Keyed on the `<h2>` immediately above each panel, which holds the model name on its own.
    """
    found: dict[str, dict[str, str]] = {}
    for index, panel in enumerate(page_html.split(_SPEC_PANEL)[1:], start=1):
        before = _SPEC_PANEL.join(page_html.split(_SPEC_PANEL)[:index])
        headings = re.findall(r"<h2[^>]*>(.*?)</h2>", before, re.S)
        model = _plain(headings[-1]) if headings else ""
        if not model:
            continue
        pairs = {
            _plain(match.group("label")): _plain(match.group("value"))
            for match in _SPEC_PAIR.finditer(panel[:12000])
        }
        if pairs:
            found.setdefault(model, pairs)
    return found


#: The panel's millimetre labels, against the `CoachmanSpec` field they fill, **in
#: preference order** — the first label present wins.
#:
#: `Overall Width` is matched exactly and never by prefix: the panel also carries
#: `Overall Width (including mirrors extended)`, and FMLV's width excludes mirrors.
#:
#: `Length` before `Overall Length` for two reasons. `Length` is on all eleven models and
#: `Overall Length` is missing from two of them, and where both appear they disagree by
#: up to 8mm (the Sportivo 565 TRAQ reads 7445 and 7453). `Length` is also what the
#: homepage card called the figure FMLV already holds, so preferring it means the move to
#: the panel does not propose a millimetre change on every product.
_PANEL_FIELDS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("Overall Width",), "mh_width_mm"),
    (("Overall Height (including Air Conditioning)",), "mh_height_mm"),
    (("Length", "Overall Length"), "mh_length_mm"),
)


def _panel_value(pairs: dict[str, str], *labels: str) -> str:
    """The first of `labels` the panel carries, as its raw text, or `""`.

    Exact labels in preference order. Coachman's panels are not uniform — a label on one
    range's panel can be missing from another's — so every read goes through here.
    """
    for label in labels:
        value = pairs.get(label, "").strip()
        if value:
            return value
    return ""


@dataclass(frozen=True)
class CoachmanSpec:
    """One model's technical panel: **every figure FMLV wants about the vehicle.**

    It used to be the three the homepage card did not carry. Coachman rebuilt the
    homepage on or before 30 November 2026 and took the specification cards off it
    entirely — see `collect` — so the panel is now the source for the whole set, and the
    card is a fallback for as long as one exists.
    """

    mh_width_mm: int | None = None
    mh_height_mm: int | None = None
    mh_length_mm: int | None = None
    base_vehicle_manufacturer: str | None = None
    rrp_pounds: int | None = None
    berths: int | None = None
    mh_passenger_seats_inc_driver: int | None = None
    mtplm_kilograms: int | None = None
    mro_kilograms: int | None = None
    #: Coachman's own `Personal Payload`, which is `MTPLM - MRO` on all ten models that
    #: publish it. The Travel Master Imperial 845 omits it, which is an absence rather
    #: than a contradiction — see `_reconciles`.
    personal_payload_kilograms: int | None = None


def spec_from_panel(pairs: dict[str, str]) -> CoachmanSpec:
    """One technical panel as the fields FMLV wants.

    The base vehicle is given as a whole description — `Fiat Ducato Panel Van in Expedition
    Grey`, `Mercedes-Benz 170 HP Sprinter Automatic` — so only its first word is the make,
    and that goes through `fmlv_base_vehicle` so `Mercedes-Benz` lands on FMLV's `Mercedes`.
    """
    values: dict[str, int | None] = {}
    for labels, field in _PANEL_FIELDS:
        values[field] = _millimetres(_panel_value(pairs, *labels))
    described = pairs.get("Base Vehicle", "").strip()
    make = fmlv_base_vehicle(described.split()[0]) if described else None
    return CoachmanSpec(
        mh_width_mm=values.get("mh_width_mm"),
        mh_height_mm=values.get("mh_height_mm"),
        mh_length_mm=values.get("mh_length_mm"),
        base_vehicle_manufacturer=make,
        rrp_pounds=_pounds(_panel_value(pairs, "Price")),
        berths=_count(_panel_value(pairs, "Berths")),
        mh_passenger_seats_inc_driver=_count(_panel_value(pairs, "Travelling Seats")),
        mtplm_kilograms=_kilograms(_panel_value(pairs, "MTPLM")),
        # Coachman capitalise this one inconsistently across panels.
        mro_kilograms=_kilograms(
            _panel_value(pairs, "Mass in Running Order", "Mass In Running Order")
        ),
        personal_payload_kilograms=_kilograms(_panel_value(pairs, "Personal Payload")),
    )


@dataclass(frozen=True)
class CoachmanProduct:
    """One product from the REST API, once its homepage card has been attached."""

    kind: str
    term_id: int
    range_label: str
    model: str
    title: str
    slug: str
    card: CoachmanCard | None = None
    spec: CoachmanSpec | None = None
    #: The range page's URL slug, for the technical panel.
    range_slug: str = ""
    #: The range's equipment, for the habitation findings. Shared by its models.
    equipment: habitation.Equipment | None = None
    #: Whether the range page states an automatic, and the line that says so.
    #:
    #: Read from the **whole range page**, not the equipment list: Coachman put it in
    #: prose — *"Based on the Fiat Ducato 180 HP engine with an 8-speed automatic gear
    #: box"* — and never in a specification row. Shared by the range's models like the
    #: equipment, because the page is.
    automatic_available: tuple[bool, str] | None = None

    @property
    def label(self) -> str:
        return self.title

    @property
    def key(self) -> tuple[str, int, str]:
        return (self.kind, self.term_id, _squash(self.model))

    def _figure(self, field: str) -> int | None:
        """One figure, **from the technical panel first and the homepage card second.**

        The panel is per model and read live from the range page. The card is what the
        homepage used to carry and no longer does, kept as a fallback for as long as a
        card exists at all — see `collect`. Neither is preferred for being better data:
        both are Coachman's own, and the panel is preferred for still being there.
        """
        for source in (self.spec, self.card):
            if source is not None:
                value = getattr(source, field, None)
                if value is not None:
                    return value
        return None

    @property
    def rrp_pounds(self) -> int | None:
        return self._figure("rrp_pounds")

    @property
    def berths(self) -> int | None:
        return self._figure("berths")

    @property
    def mh_passenger_seats_inc_driver(self) -> int | None:
        return self._figure("mh_passenger_seats_inc_driver")

    @property
    def mh_length_mm(self) -> int | None:
        return self._figure("mh_length_mm")

    @property
    def mtplm_kilograms(self) -> int | None:
        return self._figure("mtplm_kilograms")

    @property
    def mro_kilograms(self) -> int | None:
        return self._figure("mro_kilograms")

    @property
    def mh_payload_kilograms(self) -> int | None:
        """Payload, derived from the two masses rather than read.

        Coachman's panel publishes `Personal Payload`, and it is `MTPLM - MRO` to the
        kilogram on all ten models that carry it — so this is still a subtraction, and
        the published figure is spent checking it instead. See `_reconciles`.
        """
        mtplm, mro = self.mtplm_kilograms, self.mro_kilograms
        if mtplm is None or mro is None:
            return None
        return mtplm - mro

    @property
    def has_specifications(self) -> bool:
        """Whether anything at all describes this vehicle."""
        return self.spec is not None or self.card is not None


def _reconciles(product: CoachmanProduct) -> bool:
    """Whether the figures are consistent enough to propose.

    Two checks, the first of them Coachman's own arithmetic. The panel publishes
    `Personal Payload` beside `MTPLM` and `Mass in Running Order`, and the three agree to
    the kilogram on every model that carries all three — so a subtraction that misses it
    means a row was read off the wrong panel, and the product is dropped rather than
    proposed. The Travel Master Imperial 845 publishes no payload; an absent figure
    contradicts nothing and that model falls through to the second check.

    The second is the plausibility band, which is what guarded the join when these
    figures came off the homepage card: two motorhomes share the model number `545` and
    sit 400 kg and £22,000 apart, so a slipped term ID paired one range's running order
    with another range's maximum weight.

    A product with neither panel nor card does not reach here — `collect` skips it.
    """
    if not product.has_specifications:
        return False
    mtplm, mro = product.mtplm_kilograms, product.mro_kilograms
    if mtplm is None or mro is None:
        return True  # nothing to contradict; the gaps are reported as missing fields
    if mtplm <= mro:
        return False
    published = product.spec.personal_payload_kilograms if product.spec else None
    if published is not None and mtplm - mro != published:
        return False
    return MIN_PAYLOAD_KG <= mtplm - mro <= MAX_PAYLOAD_KG


# --------------------------------------------------------------------------- #
# Parsing
# --------------------------------------------------------------------------- #


def parse_ranges(payload: str) -> dict[int, str]:
    """Taxonomy term ID -> range name, from `/wp-json/wp/v2/<type>_model`.

    The name comes from the API rather than a mapping held here, so Coachman renaming or
    renumbering a range costs nothing — Veloce arrived as term 60 between the survey and
    the build and needed no code change.
    """
    return {int(term["id"]): str(term["name"]).strip() for term in json.loads(payload)}


def parse_range_counts(payload: str) -> dict[int, int]:
    """Taxonomy term ID -> the product count Coachman's own CMS reports for it.

    A completeness check the manufacturer maintains against themselves, per range, in a
    machine-readable field. See `collect`.
    """
    return {
        int(term["id"]): int(term["count"])
        for term in json.loads(payload)
        if term.get("count") is not None
    }


def parse_range_slugs(payload: str) -> dict[int, str]:
    """Taxonomy term ID -> the range's own URL slug, for reaching its technical panel.

    `Travel Master Imperial` lives at `/travel-master-imperial/`, which is the taxonomy's
    `slug` rather than anything derivable from the name — read it rather than build it.
    """
    return {
        int(term["id"]): str(term["slug"])
        for term in json.loads(payload)
        if term.get("id") is not None and term.get("slug")
    }


def _term_ids(entry: dict) -> list[int]:
    """A product's taxonomy term IDs, from the `<type>_model` key the endpoint provides."""
    for key, value in entry.items():
        if key.endswith("_model") and isinstance(value, list):
            return [int(term) for term in value]
    return []


def model_name(title: str, range_label: str) -> str:
    """`('Travel Master Imperial 845', 'Travel Master Imperial')` -> `'845'`.

    Coachman's titles are the range name followed by the model, so the range comes off as a
    whole prefix rather than word by word. That matters for the nested names: trimming
    `Travel Master` from `Travel Master Imperial 845` would leave `Imperial 845`, which
    then matches no card — the card is headed `845`. Longest match first, compared on
    alphanumerics so spacing and punctuation cannot spoil it.
    """
    squashed_range = _squash(range_label)
    words = title.split()
    for index in range(len(words), 0, -1):
        if _squash(" ".join(words[:index])) == squashed_range:
            remainder = " ".join(words[index:]).strip()
            return remainder or title.strip()
    return title.strip()


def parse_roster(payload: str, kind: str, ranges: dict[int, str]) -> list[CoachmanProduct]:
    """Every product of one post type, with its range resolved from the taxonomy.

    A product whose term is missing from `ranges` keeps an empty range label rather than
    being dropped, so `collect` can report it instead of the product silently vanishing.
    """
    products: list[CoachmanProduct] = []
    for entry in json.loads(payload):
        title = _text(str(entry.get("title", {}).get("rendered", "")))
        term_ids = _term_ids(entry)
        term_id = next((t for t in term_ids if t in ranges), term_ids[0] if term_ids else -1)
        range_label = ranges.get(term_id, "")
        products.append(
            CoachmanProduct(
                kind=kind,
                term_id=term_id,
                range_label=range_label,
                model=model_name(title, range_label) if range_label else title,
                title=title,
                slug=str(entry.get("slug", "")),
            )
        )
    return products


def parse_cards(homepage_html: str) -> dict[tuple[str, int, str], CoachmanCard]:
    """Every product card on the homepage, keyed by (post type, term ID, model).

    Each card's post type and range come from the enclosing section's class, which is the
    only place on the page identifying a motorhome's range — the heading is the bare model
    number. Cards are rendered twice per product; the first wins.
    """
    text = unescape(homepage_html)
    sections = [
        (match.start(), match.group("kind"), int(match.group("term")))
        for match in _SECTION.finditer(text)
    ]

    cards: dict[tuple[str, int, str], CoachmanCard] = {}
    for card in _CARD.finditer(text):
        preceding = [(kind, term) for pos, kind, term in sections if pos < card.start()]
        if not preceding:
            continue
        kind, term_id = preceding[-1]

        body = card.group("body")
        heading = _HEADING.search(body)
        model = _text(heading.group("text")) if heading else ""
        if not model:
            continue

        values = {
            _text(match.group("label")): _text(match.group("value"))
            for match in _FEATURE.finditer(body)
        }
        parsed = CoachmanCard(
            kind=kind,
            term_id=term_id,
            model=model,
            rrp_pounds=_pounds(values.get("Price", "")),
            berths=_count(values.get("Berths", "")),
            mh_passenger_seats_inc_driver=_count(values.get("Travelling seats", "")),
            mh_length_mm=_millimetres(values.get("Length", "")),
            mtplm_kilograms=_kilograms(values.get("MTPLM", "")),
            mro_kilograms=_kilograms(values.get("Mass In Running Order", "")),
        )
        cards.setdefault(parsed.key, parsed)
    return cards


def join_cards(
    products: list[CoachmanProduct], cards: dict[tuple[str, int, str], CoachmanCard]
) -> list[CoachmanProduct]:
    """Attach each product's card by exact key match on (post type, term ID, model).

    Equality, not a suffix or a fuzzy match: both sides come from Coachman's own data and
    the triple is unique within a post type. `565` alone is ambiguous across five vehicles
    in the 2027 range; `('motorhome', 8, '565')` is not.
    """
    return [replace(product, card=cards.get(product.key)) for product in products]


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #


def _build_extracted_motorhome(
    product: CoachmanProduct, homepage_url: str, api_url: str
) -> ExtractedMotorhome:
    card = product.card
    spec = product.spec
    assert product.has_specifications  # `collect` skips a product with neither
    # **The range page's technical panel wins where it has an answer.** It is Coachman's
    # own per-model figure, read live, where `base_vehicle_for` is a document someone was
    # sent in August and which cannot refresh itself.
    panel_base_vehicle = spec.base_vehicle_manufacturer if spec else None
    base_vehicle = panel_base_vehicle or base_vehicle_for(product.range_label)

    motorhome = Motorhome(
        manufacturer=MANUFACTURER,
        manufacturer_display_name=MANUFACTURER_DISPLAY_NAME,
        manufacturer_range=product.range_label,
        model=product.model,
        base_vehicle_manufacturer=base_vehicle,
        berths=product.berths,
        mh_passenger_seats_inc_driver=product.mh_passenger_seats_inc_driver,
        rrp_pounds=product.rrp_pounds,
        mtplm_kilograms=product.mtplm_kilograms,
        mro_kilograms=product.mro_kilograms,
        mh_payload_kilograms=product.mh_payload_kilograms,
        mh_length_mm=product.mh_length_mm,
        mh_width_mm=spec.mh_width_mm if spec else None,
        mh_height_mm=spec.mh_height_mm if spec else None,
    )

    # **Which document a figure came from is part of the figure**, so the provenance
    # names the panel or the homepage according to where the value was actually read.
    panel_url = f"{BASE_URL}/{product.range_slug}/"
    snippets = {
        "berths": ("Berths", product.berths),
        "mh_passenger_seats_inc_driver": ("Travelling Seats", product.mh_passenger_seats_inc_driver),
        "mh_length_mm": ("Length", product.mh_length_mm),
        "mtplm_kilograms": ("MTPLM", product.mtplm_kilograms),
        "mro_kilograms": ("Mass in Running Order", product.mro_kilograms),
    }
    provenance = {
        field: Provenance(
            source_url=(
                panel_url
                if spec is not None and getattr(spec, field, None) is not None
                else homepage_url
            ),
            snippet=(
                f"{product.title} — {row}: {value}"
                + (
                    ", from the technical panel on the range page"
                    if spec is not None and getattr(spec, field, None) is not None
                    else ""
                )
            ),
        )
        for field, (row, value) in snippets.items()
        if value is not None
    }

    if spec is not None:
        for field, label, value in (
            ("mh_width_mm", "Overall Width", spec.mh_width_mm),
            ("mh_height_mm", "Overall Height (including Air Conditioning)", spec.mh_height_mm),
        ):
            if value is not None:
                provenance[field] = Provenance(
                    source_url=panel_url,
                    snippet=(
                        f"{product.title} — {label}: {value}mm, from the technical panel on "
                        f"the range page. The height is the one Coachman publish, which "
                        f"includes the roof-mounted air conditioning"
                    ),
                )
        if panel_base_vehicle is not None:
            provenance["base_vehicle_manufacturer"] = Provenance(
                source_url=panel_url,
                snippet=(
                    f"{product.title} — Base Vehicle: "
                    f"{(spec and spec.base_vehicle_manufacturer) or ''}, read from the "
                    f"technical panel. This replaces the figure previously taken from a "
                    f"supplied spec sheet, so it now refreshes with the site"
                ),
            )

    if product.rrp_pounds is not None:
        from_panel = spec is not None and spec.rrp_pounds is not None
        provenance["rrp_pounds"] = Provenance(
            source_url=panel_url if from_panel else homepage_url,
            snippet=(
                f"{product.title} — Price £{product.rrp_pounds:,}"
                + (", from the technical panel on the range page" if from_panel else "")
                + ". Coachman's price list gives this as the OTR Price (Inc. VAT), "
                f"including First Registration, Vehicle Excise Duty and Registration "
                f"Plates, and excluding Northern Ireland"
            ),
        )
    if product.mh_payload_kilograms is not None:
        published = spec.personal_payload_kilograms if spec else None
        checked = (
            f", which equals the {published}kg Personal Payload Coachman publish beside them"
            if published is not None
            else " (this model publishes no payload of its own)"
        )
        provenance["mh_payload_kilograms"] = Provenance(
            source_url=panel_url if spec is not None else homepage_url,
            snippet=(
                f"{product.title} — derived: {product.mtplm_kilograms}kg MTPLM "
                f"- {product.mro_kilograms}kg mass in running order "
                f"= {product.mh_payload_kilograms}kg{checked}"
            ),
        )
    if base_vehicle is not None and panel_base_vehicle is None:
        provenance["base_vehicle_manufacturer"] = Provenance(
            source_url=f"{BASE_URL}/",
            snippet=(
                f"{product.title} — {base_vehicle}, MANUALLY SOURCED from the "
                f"{_PREVIEW_SOURCE}, read on {_PREVIEW_READ_ON}, because Coachman publish "
                f"the base vehicle nowhere on the site. Recorded per range, not per model. "
                f"Not machine-readable and not refreshed by later runs — re-verify at the "
                f"next model-year changeover"
            ),
        )

    if product.equipment is not None:
        features = habitation.features_from(
            habitation.usable_lines(product.equipment.standard)
        )
        # **Dropped, and this one matters here.** Coachman publish equipment per range, so
        # a bed named for one of its models — "fixed bed (Veloce VR65)" — would be read
        # onto both.
        features.pop("bed_types", None)
        for name, feature in features.items():
            setattr(motorhome, name, feature.value)
            provenance[name] = Provenance(
                source_url=panel_url,
                snippet=(
                    f"{product.title} — {feature.note or 'from the range page'}: "
                    f"{feature.snippet!r}. Coachman publish this list per range, so it is "
                    f"shared by every model in {product.range_label}"
                ),
            )

    if product.automatic_available is not None:
        motorhome.automatic_available = product.automatic_available[0]
        provenance["automatic_available"] = Provenance(
            source_url=f"{BASE_URL}/{product.range_slug}/",
            snippet=(
                f"{product.title} — "
                f"{gearbox.provenance_note(product.automatic_available)}. Stated on the "
                f"{product.range_label} range page, so it is shared by every model in it"
            ),
        )

    provenance["manufacturer_range"] = Provenance(
        source_url=api_url,
        snippet=(
            f"{product.title} — range '{product.range_label}' from taxonomy term "
            f"{product.term_id}. Neither the technical panel nor the homepage card names "
            f"the range — each is headed '{(card.model if card else product.model)}' "
            f"alone, which is not unique across ranges — so the range comes from the term"
        ),
    )
    return ExtractedMotorhome(motorhome=motorhome, provenance=provenance)


def _fetch_json(http: Fetcher, url: str, label: str, on_progress: Callable[[str], None]) -> str | None:
    result = http.fetch(url)
    if result.status_code != 200:
        on_progress(f"[{label}] SKIPPED: {url} returned {result.status_code}")
        return None
    return result.file_path.read_text(encoding="utf-8", errors="replace")


def collect(
    http: Fetcher,
    browser: object,  # noqa: ARG001 — Coachman needs no JS; see the module docstring
    snapshot_dir: Path,  # noqa: ARG001 — `http` already snapshots into it
    *,
    ranges: tuple[tuple[str, str], ...] = DEFAULT_RANGES,
    on_progress: Callable[[str], None] = lambda message: None,
) -> list[ExtractedMotorhome]:
    """Collect Coachman's motorhomes and campervans, excluding the touring caravans.

    One homepage fetch serves every product; the API is then two fetches per post type. A
    post type that cannot be read is narrated and skipped rather than raised, so the
    campervans failing does not cost the motorhomes.
    """
    homepage_url = f"{BASE_URL}/"
    on_progress(f"fetching {homepage_url} for the specification cards...")
    homepage = http.fetch(homepage_url)
    cards: dict[tuple[str, int, str], CoachmanCard] = {}
    if homepage.status_code != 200:
        on_progress(
            f"the homepage returned {homepage.status_code}, so there are no specification "
            f"cards this run. Not fatal: the range pages' technical panels carry every "
            f"figure the cards used to"
        )
    else:
        cards = parse_cards(homepage.file_path.read_text(encoding="utf-8", errors="replace"))
        on_progress(f"{len(cards)} specification card(s) found on the homepage")
        if not cards:
            # **Expected since 30 November 2026** and narrated rather than raised. Coachman
            # rebuilt the homepage into range tiles that carry a logo, a link and a model
            # count: `MTPLM`, `Berths`, `Travelling seats` and the price are not on the page
            # at all any more, in any markup. Every figure is read from the range pages'
            # technical panels instead, which is where they have always also been.
            on_progress(
                "NOTE: the homepage carries no specification cards. Coachman took them off "
                "it on or before 30 November 2026, so every figure now comes from the "
                "technical panel on each range page"
            )

    results: list[ExtractedMotorhome] = []

    for post_type, label in ranges:
        taxonomy_url = f"{BASE_URL}/wp-json/wp/v2/{post_type}_model?per_page=100"
        roster_url = f"{BASE_URL}/wp-json/wp/v2/{post_type}?per_page=100"

        on_progress(f"[{label}] reading the ranges from {taxonomy_url} ...")
        taxonomy = _fetch_json(http, taxonomy_url, label, on_progress)
        if taxonomy is None:
            continue
        ranges_by_id = parse_ranges(taxonomy)
        counts = parse_range_counts(taxonomy)
        slugs_by_id = parse_range_slugs(taxonomy)
        on_progress(
            f"[{label}] {len(ranges_by_id)} range(s): "
            + ", ".join(f"{name} ({counts.get(term, '?')})" for term, name in ranges_by_id.items())
        )

        on_progress(f"[{label}] reading the roster from {roster_url} ...")
        roster = _fetch_json(http, roster_url, label, on_progress)
        if roster is None:
            continue
        products = join_cards(parse_roster(roster, post_type, ranges_by_id), cards)
        on_progress(f"[{label}] {len(products)} product(s) in the roster")

        # **The technical panel, one fetch per range.** It carries the three fields nothing
        # else on the site publishes — width, height and the base vehicle — and a payload
        # that checks the two masses. See `parse_specification_panels`.
        panels: dict[int, dict[str, dict[str, str]]] = {}
        equipment: dict[int, habitation.Equipment] = {}
        automatics: dict[int, tuple[bool, str] | None] = {}
        for term, slug in slugs_by_id.items():
            if term not in {p.term_id for p in products}:
                continue
            page = http.fetch(f"{BASE_URL}/{slug}/")
            if page.status_code != 200:
                on_progress(
                    f"[{label}] no technical panel for {ranges_by_id.get(term, term)!r}: "
                    f"/{slug}/ returned {page.status_code}, so its width, height and base "
                    f"vehicle are left to FMLV"
                )
                continue
            range_html = page.file_path.read_text(encoding="utf-8", errors="replace")
            panels[term] = parse_specification_panels(range_html)
            equipment[term] = parse_equipment(range_html)
            automatics[term] = gearbox.automatic_available_from(
                gearbox.lines_from_page(range_html)
            )
        products = [
            replace(
                product,
                range_slug=slugs_by_id.get(product.term_id, ""),
                equipment=equipment.get(product.term_id),
                automatic_available=automatics.get(product.term_id),
                spec=(
                    spec_from_panel(panels[product.term_id][product.model])
                    if product.term_id in panels and product.model in panels[product.term_id]
                    else None
                ),
            )
            for product in products
        ]
        without = [p.title for p in products if p.spec is None]
        if without:
            on_progress(
                f"[{label}] NO TECHNICAL PANEL MATCHED for {sorted(without)} — since the "
                f"homepage cards went this is the only source of their price, weights and "
                f"dimensions, so each one falls back to its homepage card if it still has "
                f"one and is skipped if it does not"
            )

        # Say so every run: the base vehicle is transcribed from a document, not fetched,
        # so it cannot notice Coachman changing a chassis.
        named = {r for r in ranges_by_id.values() if base_vehicle_for(r) is not None}
        unnamed = {r for r in ranges_by_id.values() if base_vehicle_for(r) is None}
        if named:
            on_progress(
                f"[{label}] NOTE: base vehicle for {sorted(named)} taken from the "
                f"{_PREVIEW_SOURCE}, read on {_PREVIEW_READ_ON}. Coachman publish it nowhere "
                f"on the site, and that figure does not refresh itself — re-verify at the "
                f"next model-year changeover"
            )
        if unnamed:
            on_progress(
                f"[{label}] WARNING: no base vehicle known for {sorted(unnamed)}, so it is "
                f"left blank rather than guessed. Add the range to _BASE_VEHICLE_BY_RANGE "
                f"once Coachman state its chassis"
            )

        # Coachman's own CMS counts its products per range. A mismatch means the roster and
        # the taxonomy disagree, which is the manufacturer contradicting themselves rather
        # than a parse problem — but it is the only completeness check available, so say so.
        for term, expected in counts.items():
            found = sum(1 for product in products if product.term_id == term)
            if found != expected:
                on_progress(
                    f"[{label}] WARNING: taxonomy says {ranges_by_id.get(term, term)!r} has "
                    f"{expected} model(s) but {found} were found in the roster"
                )

        for product in products:
            if not product.range_label:
                on_progress(
                    f"[{label}] {product.title} — SKIPPED: its taxonomy term "
                    f"{product.term_id} is not a known range, so the range cannot be named"
                )
                continue
            if not product.has_specifications:
                on_progress(
                    f"[{label}] {product.title} — SKIPPED: no technical panel on the "
                    f"{product.range_label} range page for '{product.model}' and no "
                    f"homepage card for ({product.kind}, term {product.term_id}), so it "
                    f"has no price, weights or dimensions"
                )
                continue
            if not _reconciles(product):
                published = product.spec.personal_payload_kilograms if product.spec else None
                on_progress(
                    f"[{label}] {product.title} — SKIPPED: weights don't reconcile "
                    f"(MTPLM {product.mtplm_kilograms}kg, running order "
                    f"{product.mro_kilograms}kg, Coachman's own payload {published}kg), "
                    f"so a figure may have been read off another vehicle"
                )
                continue
            results.append(_build_extracted_motorhome(product, homepage_url, roster_url))

    on_progress(f"{len(results)} product(s) collected")
    return results
