"""Auto-Trail's Adventure Coachbuilt range — the one range with no range page.

Everything here is pure parsing and joining; `collect` is not exercised.
"""

from __future__ import annotations

from src.adapters import auto_trail, gearbox
from src.adapters.auto_trail import (
    ADVENTURE_RANGE_LABEL,
    ADVENTURE_SPECS,
    adventure_price_list_section,
    adventure_products,
    parse_adventure_price_list,
)
from src.product_model.enums import BodyType

#: The Adventure page of Auto-Trail's 2027 price list, as `fetch.pdf` extracts it, plus
#: the campervan Expedition rows that follow it in the same document.
PRICE_LIST = """\
ADVENTURE PRICE LIST
Applicable to Adventure 64, 74, 76, 76G
MODEL BASE VEHICLE  GROSS VEHICLE
WEIGHT
OVERALL
LENGTH
EX WORKS PRICE
Excl. VAT
VAT
20%
EX WORKS PRICE
Incl. VAT
ADVENTURE
64* Peugeot Boxer 140bhp (manual) 3,500/3,650kg 6.37m (20'9")  £57,083.00 £11,417.00 £68,500.00
74 Peugeot Boxer 140bhp (manual) 3,500/3,650/4,400kg 7.29m (23'9")  £59,167.00 £11,833.00 £71,000.00
76 Peugeot Boxer 140bhp (manual) 3,500/3,650/4,400kg 7.29m (23'9") £59,167.00 £11,833.00 £71,000.00
76G Peugeot Boxer 140bhp (manual) 3,500/3,650/4,400kg 7.29m (23'9") £59,167.00 £11,833.00 £71,000.00
*Adventure 64 is not available with a 180bhp 8-speed automatic gearbox

EXPEDITION VAN PRICE LIST
54 Fiat Ducato 140bhp (manual) 3,500kg 5.41m (17'9") £45,270.00 £9,054.00 £54,324.00
68 Fiat Ducato 140bhp (manual) 3,500kg 6.36m (20'10") £49,598.00 £9,920.00 £59,518.00
"""


#: The same page with the blocks below the price table, which the gearbox is read from.
#: `Integrated microwave oven` is in here deliberately: it is what the habitation reader
#: must never be shown, and a test asserts it is not.
PRICE_LIST_WITH_OPTIONS = PRICE_LIST.replace(
    "\nEXPEDITION VAN PRICE LIST",
    """
PEUGEOT ENGINE, WEIGHT AND TRANSMISSION OPTIONS
140bhp 8-speed automatic gearbox £2,375.00 £475.00 £2,850.00
180bhp 8-speed automatic gearbox £4,296.00 £859.00 £5,155.00
180bhp 8-speed automatic gearbox (with a 4,400kg heavy chassis) £5,296.00 £1,059.00 £6,355.00
Gross vehicle weight upgrade from 3,500kg to 3,650kg before vehicle registration FOC
LIFESTYLE PACK - £2,250.00
Integrated wind-out awning system
Integrated microwave oven

EXPEDITION VAN PRICE LIST""",
)


def _spec(model: str):
    return next(s for s in ADVENTURE_SPECS if s.model == model)


# --- the range label ------------------------------------------------------------------


def test_the_label_is_auto_trails_own_name() -> None:
    """**Auto-Trail call it simply "Adventure"**, and so do we since 27 October 2026.

    It wore `Adventure Coachbuilt` for twenty-five days, to keep it apart from the
    Adventure campervans. Those are withdrawn, so the suffix now only hides the range
    from anyone searching the name Auto-Trail actually publish.
    """
    assert ADVENTURE_RANGE_LABEL == "Adventure"


def test_the_withdrawn_campervan_adventure_is_off_the_roster() -> None:
    """It has to be, or two ranges would file under one name — see
    `_withdrawn_ranges_returned`, which is what now watches for its return.

    **The motorhome Adventure joined the roster on 26 November 2026**, when Auto-Trail
    published its range page. So `Adventure` is a label here now; what must stay true is
    that it belongs to the *motorhome* path and that exactly one range claims the name.
    """
    paths = {path for path, _label in auto_trail.DEFAULT_RANGES}
    labels = [label for _path, label in auto_trail.DEFAULT_RANGES]

    assert "campervans-range/adventure" not in paths
    assert labels.count(ADVENTURE_RANGE_LABEL) == 1
    assert ("motorhomes-range/adventure", ADVENTURE_RANGE_LABEL) in auto_trail.DEFAULT_RANGES


# --- reading the price list -----------------------------------------------------------


def test_the_price_list_is_read_for_price_length_weight_and_chassis() -> None:
    rows = parse_adventure_price_list(PRICE_LIST)

    assert sorted(rows) == ["64", "74", "76", "76G"]
    assert rows["64"].ex_works_incl_vat_pounds == 68500
    assert rows["64"].length_mm == 6370
    assert rows["64"].base_vehicle_manufacturer == "Peugeot"
    assert rows["76G"].length_mm == 7290


def test_only_the_adventure_page_is_read() -> None:
    """**The trap this exists for.** Every range in the document prints rows of the same
    shape, so an unscoped read also returns the campervan Expedition's 54 and 68. Neither
    collides with an Adventure model today, which is exactly why it would go unnoticed
    until one did."""
    section = adventure_price_list_section(PRICE_LIST)

    assert "64*" in section
    assert "EXPEDITION VAN" not in section
    assert "54" not in parse_adventure_price_list(PRICE_LIST)


def test_a_document_with_no_adventure_page_yields_nothing() -> None:
    assert adventure_price_list_section("EXPEDITION VAN PRICE LIST\n54 Fiat ...") == ""
    assert parse_adventure_price_list("nothing here") == {}


def test_the_base_gross_weight_is_recorded_not_the_upgrade() -> None:
    """`3,500/3,650/4,400kg` is one vehicle with two paid upgrades. FMLV holds the base."""
    rows = parse_adventure_price_list(PRICE_LIST)

    assert rows["74"].gross_weights_kg == (3500, 3650, 4400)
    assert rows["74"].mtplm_kilograms == 3500


def test_the_on_the_road_price_adds_the_verified_uplift() -> None:
    """Auto-Trail's website card sits exactly GBP635 above the price list's ex-works
    including VAT, checked across 25 models. The Adventure range has no card yet."""
    rows = parse_adventure_price_list(PRICE_LIST)

    # GBP455, the government charges the price list states, and NOT the GBP635 the nine
    # carded ranges sit above their rows. Auto-Trail's Adventure cards, published
    # 26 November 2026, read 68,955 and 71,455 — exactly GBP455 up, so the extra GBP180
    # those other ranges carry is not charged on this one.
    assert rows["64"].on_the_road_pounds == 68500 + 455 == 68955
    assert rows["74"].on_the_road_pounds == 71000 + 455 == 71455


# --- joining the two documents --------------------------------------------------------


def test_four_products_are_built() -> None:
    products = adventure_products(PRICE_LIST)

    assert [p.model for p in products] == ["64", "74", "76", "76G"]
    assert {p.range_label for p in products} == {ADVENTURE_RANGE_LABEL}
    assert {p.body_type for p in products} == {BodyType.COACH_BUILT_OVER_CAB_BED}


def test_the_body_type_is_published_and_says_whose_words_it_is() -> None:
    """Settled 9 November 2026 by Auto-Trail's own 2027 fold-out leaflet: *"four
    thoughtfully designed Hi-Line models, each featuring a comfortable overcab bed"*.

    It was the requester's estimate from 2 October, recorded as a low profile on 27
    October, and reaching review labelled as an estimate throughout — which is the only
    reason it was safe to be wrong. Now it is the maker's statement and says so.
    """
    assert auto_trail.ADVENTURE_BODY_TYPE is BodyType.COACH_BUILT_OVER_CAB_BED
    note = auto_trail._ADVENTURE_BODY_TYPE_NOTE
    assert "PUBLISHED by Auto-Trail" in note
    assert "Hi-Line" in note
    assert "overcab bed" in note


def test_the_body_type_still_does_not_rest_on_the_height() -> None:
    """The argument offered first and withdrawn: 3041mm proves nothing either way, because
    Auto-Trail's own low profiles sit at 3030mm and 3040mm in FMLV. It did not decide the
    estimate and it did not decide the correction."""
    note = auto_trail._ADVENTURE_BODY_TYPE_NOTE

    assert "3030 and 3040mm" in note
    assert "3041mm" in note


def test_the_price_list_overrules_a_length_that_grossly_disagrees() -> None:
    """**The trap this exists for.** The spreadsheet repeated 7288mm down all four rows,
    but Auto-Trail's price list gives the 64 as 6.37m and their news post says the range
    comes in two lengths. The spreadsheet was describing one model's length four times.

    The 64 now carries Auto-Trail's own 6371mm, so the gross disagreement is gone and the
    check passes silently. Proved here against the figure that was actually wrong.
    """
    from src.adapters.auto_trail import _AdventureSpec, adventure_products as _build

    assert _spec("64").length_mm == 6371

    wrong = _AdventureSpec("64", 4, 4, 2880, 2353, 3041, 7288)
    original = auto_trail.ADVENTURE_SPECS
    auto_trail.ADVENTURE_SPECS = (wrong,)
    try:
        [sixty_four] = _build(PRICE_LIST)
    finally:
        auto_trail.ADVENTURE_SPECS = original

    assert sixty_four.mh_length_mm == 6370
    assert any("918mm apart" in w for w in sixty_four.parse_warnings)


def test_the_64_carries_auto_trails_own_millimetre() -> None:
    """Auto-Trail reported our 6370mm as a fault on 9 November 2026, and it was one.

    **No document they publish states 6371.** Their price list and their 2027 leaflet both
    print `6.37m`, which converts to 6370mm, so the whole of the millimetre they
    complained about is the rounding in their own brochures. Their word about their own
    vehicle outranks a figure rounded off their own paper — and the price list can only
    ever check this field, never set it.
    """
    sixty_four = next(p for p in adventure_products(PRICE_LIST) if p.model == "64")

    assert sixty_four.mh_length_mm == 6371
    assert sixty_four.parse_warnings == ()
    assert auto_trail.parse_adventure_price_list(PRICE_LIST)["64"].length_mm == 6370


def test_a_length_that_agrees_to_the_rounded_metre_is_kept() -> None:
    """The price list prints 7.29m and the spreadsheet 7288mm — 2mm apart, so the more
    precise figure stands and nothing is warned about."""
    seventy_four = next(p for p in adventure_products(PRICE_LIST) if p.model == "74")

    assert seventy_four.mh_length_mm == 7288
    assert seventy_four.parse_warnings == ()


def test_the_standard_berths_and_belts_are_recorded_not_the_optioned_ones() -> None:
    """Auto-Trail's news post: "every Adventure model sleeps four people and comes with
    four seatbelts as standard, with the option to upgrade". The spreadsheet states 6
    berths on three of the four, and the price list sells six belts as a GBP995 option
    needing a GVW upgrade — so the extra capacity is an option and is not recorded."""
    products = adventure_products(PRICE_LIST)

    assert {p.berths for p in products} == {4}
    assert {p.mh_passenger_seats_inc_driver for p in products} == {4}


def test_the_payload_still_reconciles() -> None:
    for product in adventure_products(PRICE_LIST):
        assert product.mh_payload_kilograms == (
            product.mtplm_kilograms - product.mro_kilograms
        )


def test_the_provenance_does_not_claim_a_technical_specification() -> None:
    """There is no spec document for this range. Saying there is would send a reviewer
    looking for one that does not exist."""
    product = adventure_products(PRICE_LIST)[0]

    assert "Technical Specification" not in product.source_description
    assert "spreadsheet" in product.source_description
    assert "price list" in product.source_description


def test_an_empty_price_list_collects_nothing_rather_than_guessing() -> None:
    notes: list[str] = []

    assert adventure_products("", notes.append) == []
    assert any("No Adventure is collected" in n for n in notes)


# --- the gearbox, where there is no specification document ----------------------------
#
# The Adventure is collected from the site whenever Auto-Trail publish a range page for
# it, and from the price list when they do not. These cover the second of those: the
# price-list path has to answer the gearbox too, or the range goes back to being the one
# with a blank where every other Auto-Trail product has a `Yes`.


def test_the_price_list_answers_the_gearbox_where_there_is_no_spec_document() -> None:
    """The Adventure page prices three automatics; that is the whole evidence needed."""
    products = adventure_products(PRICE_LIST_WITH_OPTIONS)

    for product in products:
        assert gearbox.automatic_available_from(product.gearbox_lines) == (
            True,
            "140bhp 8-speed automatic gearbox £2,375.00 £475.00 £2,850.00",
        )


def test_the_64s_footnote_does_not_deny_it_an_automatic() -> None:
    """It rules out one *engine's* automatic, not the gearbox.

    Auto-Trail price a 140bhp 8-speed automatic for every Adventure including the 64, so
    all four are `Yes`. The footnote is also the wrong line to quote at a reviewer, and
    is no longer the one they see — see `tests/adapters/test_gearbox.py`.
    """
    found = gearbox.automatic_available_from(
        adventure_price_list_section(PRICE_LIST_WITH_OPTIONS).splitlines()
    )

    assert found is not None
    assert found[0] is True
    assert "not available" not in found[1]


def test_the_gearbox_lines_stop_at_the_adventure_page() -> None:
    """Every range in the document prices its own transmissions.

    Reading the whole document would put one range's answer on all seven, and the
    campervan Expedition page sits directly below this one.
    """
    products = adventure_products(PRICE_LIST_WITH_OPTIONS)
    joined = "\n".join(products[0].gearbox_lines)

    assert "EXPEDITION" not in joined


def test_the_price_list_is_never_read_for_habitation() -> None:
    """`gearbox_lines` is kept apart from `spec_lines` on purpose.

    The price list's packs sell an integrated microwave oven and a wind-out awning. Those
    are things a buyer may order, not things the vehicle has, and the habitation reader
    must never be handed a document that lists them as products.
    """
    products = adventure_products(PRICE_LIST_WITH_OPTIONS)

    assert products[0].spec_lines == ()
    assert any("microwave" in line.lower() for line in products[0].gearbox_lines)
