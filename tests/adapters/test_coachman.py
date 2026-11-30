"""Coachman's parsing and joining, against real captured pages and API payloads.

No network here. The HTML fixture is a trim of coachman.co.uk's homepage — one caravan
section plus every motorhome section, with the sections deliberately left duplicated
because the real page renders each product twice. The JSON fixtures are the REST API's
own responses, reduced to the keys the adapter reads.

Every negative test below is a trap that actually bit, or one the 2027 range is about to
spring — see `docs/adapters/coachman.md`.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from src.adapters import coachman, gearbox
from src.adapters.coachman import RENAMED_MODELS, CoachmanCard, CoachmanProduct

FIXTURES = Path(__file__).parent / "fixtures"

#: Taxonomy term IDs, as Coachman's CMS numbers them.
AVVENTURA, SPORTIVO, TRAVEL_MASTER, IMPERIAL, VELOCE = 49, 9, 8, 56, 60
ACADIA = 7


def _read(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def cards() -> dict[tuple[str, int, str], CoachmanCard]:
    return coachman.parse_cards(_read("coachman_homepage_cards.html"))


@pytest.fixture(scope="module")
def motorhome_ranges() -> dict[int, str]:
    return coachman.parse_ranges(_read("coachman_motorhome_model.json"))


@pytest.fixture(scope="module")
def motorhomes(motorhome_ranges: dict[int, str]) -> dict[str, CoachmanProduct]:
    roster = coachman.parse_roster(_read("coachman_motorhome.json"), "motorhome", motorhome_ranges)
    joined = coachman.join_cards(roster, coachman.parse_cards(_read("coachman_homepage_cards.html")))
    return {product.title: product for product in joined}


# --------------------------------------------------------------------------- #
# The trap this adapter exists for: a model number is not an identity
# --------------------------------------------------------------------------- #


def test_two_different_motorhomes_share_the_model_number(
    motorhomes: dict[str, CoachmanProduct],
) -> None:
    """`545` is both an Avventura and a Travel Master, 321kg and £22,305 apart.

    The homepage card for each is headed `545` and nothing else. Reading the heading alone
    merges them or gives one the other's weights — and the result would look entirely
    plausible.
    """
    avventura = motorhomes["Avventura 545"]
    travel_master = motorhomes["Travel Master 545"]

    assert avventura.model == travel_master.model == "545"
    assert avventura.range_label == "Avventura"
    assert travel_master.range_label == "Travel Master"

    assert avventura.card is not None
    assert travel_master.card is not None
    assert avventura.card.mro_kilograms == 3250
    assert travel_master.card.mro_kilograms == 3571
    assert avventura.card.rrp_pounds == 110_725
    assert travel_master.card.rrp_pounds == 133_030


def test_the_range_comes_from_the_taxonomy_term_not_the_card(
    cards: dict[tuple[str, int, str], CoachmanCard],
) -> None:
    """Two cards both headed `545`, distinguished only by the section they sit in."""
    assert ("motorhome", AVVENTURA, "545") in cards
    assert ("motorhome", TRAVEL_MASTER, "545") in cards
    assert cards[("motorhome", AVVENTURA, "545")].model == "545"
    assert cards[("motorhome", TRAVEL_MASTER, "545")].model == "545"


def test_the_join_key_is_an_exact_triple(motorhomes: dict[str, CoachmanProduct]) -> None:
    """Every product resolves to exactly one card, and to the right one."""
    assert all(product.card is not None for product in motorhomes.values())
    assert {p.card.key for p in motorhomes.values()} == {p.key for p in motorhomes.values()}


# --------------------------------------------------------------------------- #
# Model naming: the nested range names
# --------------------------------------------------------------------------- #


def test_a_nested_range_name_is_stripped_whole() -> None:
    """`Travel Master Imperial 845` must not lose only `Travel Master`.

    Trimming word by word leaves `Imperial 845`, which then matches no card — the card is
    headed `845`. The whole range name comes off, longest match first.
    """
    assert coachman.model_name("Travel Master Imperial 845", "Travel Master Imperial") == "845"
    assert coachman.model_name("Travel Master 545", "Travel Master") == "545"
    assert coachman.model_name("Avventura 565", "Avventura") == "565"


def test_the_imperial_is_identified_and_priced(motorhomes: dict[str, CoachmanProduct]) -> None:
    """It was in the 2025 line-up, absent from 2026, and is back for 2027."""
    imperial = motorhomes["Travel Master Imperial 845"]
    assert imperial.range_label == "Travel Master Imperial"
    assert imperial.model == "845"
    assert imperial.term_id == IMPERIAL
    assert imperial.card is not None
    assert imperial.card.mtplm_kilograms == 5880
    assert imperial.card.rrp_pounds == 206_650


def test_a_title_with_no_matching_range_is_kept_whole() -> None:
    """Better a wrong-looking name than a silently truncated one."""
    assert coachman.model_name("Something Else 900", "Avventura") == "Something Else 900"


# --------------------------------------------------------------------------- #
# Caravans are out of scope
# --------------------------------------------------------------------------- #


def test_caravans_are_not_in_the_default_ranges() -> None:
    """Coachman make ~20 touring caravans. Omitting the post type is the whole exclusion."""
    post_types = [post_type for post_type, _label in coachman.DEFAULT_RANGES]
    assert "caravan" not in post_types
    assert post_types == ["motorhome", "campervan"]


def test_caravan_cards_are_parsed_but_never_join_a_motorhome(
    cards: dict[tuple[str, int, str], CoachmanCard],
    motorhomes: dict[str, CoachmanProduct],
) -> None:
    """The post type is part of the join key, so a caravan cannot be picked up by mistake.

    Worth asserting rather than assuming: the caravans share the site, the homepage and the
    card markup, and an Acadia 460 is one `545` away from a motorhome in the same page.
    """
    assert ("caravan", ACADIA, "545XTRA") in cards
    assert all(product.card.kind == "motorhome" for product in motorhomes.values())


def test_a_caravan_model_number_does_not_collide_with_a_motorhomes(
    cards: dict[tuple[str, int, str], CoachmanCard],
) -> None:
    """The 2027 Acadia has a `545 Xtra` and two motorhome ranges have a `545`.

    They stay apart on two counts — the post type and the `Xtra` suffix — but the near-miss
    is why the post type is part of the key rather than an afterthought.
    """
    assert cards[("caravan", ACADIA, "545XTRA")].rrp_pounds == 35_500
    assert cards[("motorhome", AVVENTURA, "545")].rrp_pounds == 110_725
    assert cards[("motorhome", TRAVEL_MASTER, "545")].rrp_pounds == 133_030


def test_a_caravans_imperial_length_is_not_read_as_millimetres(
    cards: dict[tuple[str, int, str], CoachmanCard],
) -> None:
    """Caravan cards append the imperial equivalent: `7390mm / 24′ 3″`.

    A pattern taking the last number in the cell would record 3mm. Motorhome cards have no
    imperial suffix, so this only ever bites via the caravans — which is exactly why the
    caravan section is kept in the fixture.
    """
    assert cards[("caravan", ACADIA, "545XTRA")].mh_length_mm == 7390


# --------------------------------------------------------------------------- #
# Veloce: published, but with nothing to publish
# --------------------------------------------------------------------------- #


def test_veloce_is_in_the_roster_with_its_range() -> None:
    """The campervans exist in the CMS under their own post type and taxonomy."""
    ranges = coachman.parse_ranges(_read("coachman_campervan_model.json"))
    assert ranges == {VELOCE: "Veloce"}

    roster = coachman.parse_roster(_read("coachman_campervan.json"), "campervan", ranges)
    assert {p.title for p in roster} == {"Veloce VL 65", "Veloce VR 65"}
    assert {p.model for p in roster} == {"VL 65", "VR 65"}
    assert all(p.range_label == "Veloce" for p in roster)


def test_veloce_has_no_specification_card_yet() -> None:
    """There is no campervan section on the homepage, so there are no numbers anywhere.

    `collect` skips these with a narrated reason rather than proposing two products whose
    every field is blank.
    """
    ranges = coachman.parse_ranges(_read("coachman_campervan_model.json"))
    roster = coachman.parse_roster(_read("coachman_campervan.json"), "campervan", ranges)
    joined = coachman.join_cards(roster, coachman.parse_cards(_read("coachman_homepage_cards.html")))
    assert all(product.card is None for product in joined)
    assert all(not coachman._reconciles(product) for product in joined)


# --------------------------------------------------------------------------- #
# Counts, against Coachman's own CMS
# --------------------------------------------------------------------------- #


def test_the_taxonomy_counts_match_the_roster(motorhome_ranges: dict[int, str]) -> None:
    """Coachman's CMS reports a product count per range — a free completeness check."""
    counts = coachman.parse_range_counts(_read("coachman_motorhome_model.json"))
    assert counts == {AVVENTURA: 2, SPORTIVO: 1, TRAVEL_MASTER: 2, IMPERIAL: 1}
    assert sum(counts.values()) == 6

    roster = coachman.parse_roster(_read("coachman_motorhome.json"), "motorhome", motorhome_ranges)
    for term, expected in counts.items():
        assert sum(1 for p in roster if p.term_id == term) == expected


def test_every_product_is_rendered_twice_and_deduplicated(
    cards: dict[tuple[str, int, str], CoachmanCard],
) -> None:
    """The homepage repeats each product; the fixture keeps the duplication deliberately."""
    motorhome_cards = [key for key in cards if key[0] == "motorhome"]
    assert len(motorhome_cards) == 6


# --------------------------------------------------------------------------- #
# Value parsing
# --------------------------------------------------------------------------- #


def test_price_drops_the_on_the_road_footnote_marker() -> None:
    """`£110,725.00*` — the asterisk footnotes the OTR basis, not a price."""
    assert coachman._pounds("£110,725.00*") == 110_725
    assert coachman._pounds("£206,650.00*") == 206_650
    assert coachman._pounds("") is None


def test_weights_parse_with_or_without_a_space() -> None:
    """Coachman are inconsistent: `4500 kg` on motorhomes, `1343kg` on caravans."""
    assert coachman._kilograms("4500 kg") == 4500
    assert coachman._kilograms("1343kg") == 1343
    assert coachman._kilograms("") is None


def test_a_weight_published_as_tbc_reads_as_absent() -> None:
    """Coachman ship the 2027 range with `TBC` where a weight is not settled yet.

    Their 2027 Acadia cards do exactly this. `TBC` must become an absent value, never a
    zero and never an exception — the missing-data rule then makes the gap visible.
    """
    assert coachman._kilograms("TBC") is None
    assert coachman._millimetres("TBC") is None
    assert coachman._pounds("TBC") is None


def test_a_product_with_tbc_weights_is_proposed_not_dropped(
    cards: dict[tuple[str, int, str], CoachmanCard],
) -> None:
    """A gap is a gap, not a contradiction.

    The 2027 caravan cards carry a price and a length but `TBC` weights. Were a motorhome
    published the same way it must still come through, with the weights blank and reported,
    rather than being dropped for failing a check it cannot answer.
    """
    tbc = cards[("caravan", ACADIA, "545XTRA")]
    assert tbc.mtplm_kilograms is None
    assert tbc.mro_kilograms is None
    assert tbc.rrp_pounds == 35_500  # what it does publish still comes through

    product = CoachmanProduct(
        kind="motorhome", term_id=AVVENTURA, range_label="Avventura", model="545",
        title="Avventura 545", slug="avventura-545",
        card=replace(tbc, kind="motorhome", term_id=AVVENTURA, model="545"),
    )
    assert coachman._reconciles(product)
    assert product.mh_payload_kilograms is None


def test_lengths_parse_with_or_without_a_space() -> None:
    assert coachman._millimetres("7996 mm") == 7996
    assert coachman._millimetres("7445mm") == 7445


def test_payload_is_derived_because_coachman_publish_none(
    motorhomes: dict[str, CoachmanProduct],
) -> None:
    sportivo = motorhomes["Sportivo 565"]
    assert sportivo.card.mtplm_kilograms == 3500
    assert sportivo.card.mro_kilograms == 3020
    assert sportivo.mh_payload_kilograms == 480


# --------------------------------------------------------------------------- #
# The self-check
# --------------------------------------------------------------------------- #


def test_all_six_motorhomes_reconcile(motorhomes: dict[str, CoachmanProduct]) -> None:
    assert len(motorhomes) == 6
    assert all(coachman._reconciles(product) for product in motorhomes.values())


def test_a_running_order_above_the_maximum_weight_is_rejected() -> None:
    """What a slipped term ID looks like: one range's MRO against another's MTPLM."""
    slipped = CoachmanProduct(
        kind="motorhome",
        term_id=SPORTIVO,
        range_label="Sportivo",
        model="565",
        title="Sportivo 565",
        slug="sportivo-565",
        card=CoachmanCard(
            kind="motorhome",
            term_id=SPORTIVO,
            model="565",
            mtplm_kilograms=3500,
            mro_kilograms=5147,  # the Imperial's running order
        ),
    )
    assert not coachman._reconciles(slipped)


def test_an_implausible_payload_is_rejected() -> None:
    """A card paired with the wrong vehicle can still order correctly but be far out."""
    absurd = CoachmanProduct(
        kind="motorhome",
        term_id=AVVENTURA,
        range_label="Avventura",
        model="545",
        title="Avventura 545",
        slug="avventura-545",
        card=CoachmanCard(
            kind="motorhome", term_id=AVVENTURA, model="545",
            mtplm_kilograms=5880, mro_kilograms=3250,
        ),
    )
    assert absurd.mh_payload_kilograms == 2630
    assert not coachman._reconciles(absurd)


def test_missing_weights_do_not_fail_the_check(motorhomes: dict[str, CoachmanProduct]) -> None:
    """A gap is reported as a missing field, not treated as a contradiction."""
    partial = CoachmanProduct(
        kind="motorhome", term_id=AVVENTURA, range_label="Avventura", model="545",
        title="Avventura 545", slug="avventura-545",
        card=CoachmanCard(kind="motorhome", term_id=AVVENTURA, model="545", rrp_pounds=110_725),
    )
    assert coachman._reconciles(partial)
    assert partial.mh_payload_kilograms is None


# --------------------------------------------------------------------------- #
# Base vehicle: transcribed from a document, not fetched
# --------------------------------------------------------------------------- #


def test_base_vehicle_comes_from_the_range_not_the_model() -> None:
    """Coachman state the chassis per range, and that is the safer granularity.

    It also means the three unpublished 2027 models inherit the right chassis the moment
    they appear — Sportivo 565 Compact and 565 TRAQ are Mercedes because Sportivo is,
    despite the TRAQ having a different weight and a 4x4 engine.
    """
    assert coachman.base_vehicle_for("Avventura") == "Fiat"
    assert coachman.base_vehicle_for("Veloce") == "Fiat"
    # FMLV holds `Mercedes`, never `Mercedes-Benz` - see docs/adapters/README.md.
    assert coachman.base_vehicle_for("Sportivo") == "Mercedes"
    assert coachman.base_vehicle_for("Travel Master") == "Mercedes"
    assert coachman.base_vehicle_for("Travel Master Imperial") == "Mercedes"


def test_an_unknown_range_gets_no_base_vehicle() -> None:
    """A range added since the preview was read must not be given an invented chassis."""
    assert coachman.base_vehicle_for("Something New") is None
    assert coachman.base_vehicle_for("") is None


def test_the_base_vehicle_reaches_the_product_and_is_flagged_as_manual(
    motorhomes: dict[str, CoachmanProduct],
) -> None:
    """It is not fetchable, so the reviewer must be told where it came from."""
    extracted = coachman._build_extracted_motorhome(
        motorhomes["Sportivo 565"], "https://www.coachman.co.uk/", "https://example.invalid/api"
    )
    assert extracted.motorhome.base_vehicle_manufacturer == "Mercedes"

    snippet = extracted.provenance["base_vehicle_manufacturer"].snippet
    assert "MANUALLY SOURCED" in snippet
    assert "2027 preview" in snippet
    assert "not refreshed by later runs" in snippet
    assert "re-verify at the next model-year changeover" in snippet


def test_manufacturer_matches_the_registry_key() -> None:
    """`MANUFACTURER` is the `ADAPTERS` key and must equal `fmlv_manufacturer` exactly."""
    assert coachman.MANUFACTURER == "Coachman"


# --- the Travel Master prefix -------------------------------------------------------------
#
# Found on 14 October 2026, when a run reported Travel Master TM 545 and TM 565 as BOTH
# disappeared and new. FMLV prefixes those two `TM ` where Coachman do not — and where
# FMLV's own other Coachman ranges do not either.


def test_the_travel_master_prefix_is_declared_for_matching() -> None:
    """`TM 545` against `545` scores exactly 0.5, the threshold rather than above it."""
    assert RENAMED_MODELS[("Travel Master", "545")] == ("Travel Master", "TM 545")
    assert RENAMED_MODELS[("Travel Master", "565")] == ("Travel Master", "TM 565")


def test_only_the_two_original_travel_masters_are_renamed() -> None:
    """`565L` is a genuinely new layout — 3510kg against 3571 — and must stay new.

    Nor do the other ranges need it: FMLV holds `Avventura 545` and `Travel Master
    Imperial 845` with no prefix, which is why this is two entries and not a rule.
    """
    assert set(RENAMED_MODELS) == {("Travel Master", "545"), ("Travel Master", "565")}


def test_the_rename_renames_nothing_in_fmlv(
    motorhomes: dict[str, CoachmanProduct],
) -> None:
    """It is for matching only: the adapter records no provenance for `model`, so no model
    change is ever proposed and FMLV keeps whatever name it holds."""
    extracted = coachman._build_extracted_motorhome(
        motorhomes["Sportivo 565"], "https://www.coachman.co.uk/", "https://example.invalid/api"
    )
    assert extracted.motorhome.model == "565"
    assert "model" not in extracted.provenance


# --- the technical panel ------------------------------------------------------------------
#
# Found by the requester on 14 October 2026, behind the `Technical` button on a model.
# When Coachman was surveyed the model pages carried no figures at all, which is why the
# rest of this adapter reads a homepage card. They do now — and they carry three fields
# nothing else on the site publishes.


@pytest.fixture(scope="module")
def panels() -> dict[str, dict[str, str]]:
    return coachman.parse_specification_panels(_read("coachman_veloce_panels.html"))


def test_each_panel_is_keyed_on_its_own_model(panels: dict[str, dict[str, str]]) -> None:
    """The `<h2>` above each panel holds the model name alone — exactly what `model_name`
    produces, so the two join without translation."""
    assert sorted(panels) == ["VL 65", "VR 65"]


def test_the_panel_carries_the_three_fields_nothing_else_does(
    panels: dict[str, dict[str, str]],
) -> None:
    """Width, height and base vehicle were blank on every Coachman product before this."""
    spec = coachman.spec_from_panel(panels["VL 65"])
    assert spec.mh_width_mm == 2050
    assert spec.mh_height_mm == 2655
    assert spec.base_vehicle_manufacturer == "Fiat"


def test_the_base_vehicle_is_reduced_to_the_make(panels: dict[str, dict[str, str]]) -> None:
    """Coachman give a whole description — `Fiat Ducato Panel Van in Expedition Grey`."""
    assert "Ducato" in panels["VL 65"]["Base Vehicle"]
    assert coachman.spec_from_panel(panels["VL 65"]).base_vehicle_manufacturer == "Fiat"


def test_a_hyphenated_make_lands_on_fmlvs_spelling() -> None:
    """`Mercedes-Benz 170 HP Sprinter Automatic` is FMLV's `Mercedes`."""
    spec = coachman.spec_from_panel({"Base Vehicle": "Mercedes-Benz 170 HP Sprinter Automatic"})
    assert spec.base_vehicle_manufacturer == "Mercedes"


def test_the_height_is_the_one_coachman_publish(panels: dict[str, dict[str, str]]) -> None:
    """Their only height includes the roof-mounted air conditioning, and the requester's
    instruction of 14 October 2026 is to mirror what the website states."""
    assert "Overall Height (including Air Conditioning)" in panels["VL 65"]
    assert coachman.spec_from_panel(panels["VL 65"]).mh_height_mm == 2655


def test_the_panel_publishes_a_payload_that_checks_the_masses(
    panels: dict[str, dict[str, str]],
) -> None:
    """The first self-check Coachman have offered: 3500 - 3077 = 423, as printed.

    Used as one since 30 November 2026 — see `_reconciles`.
    """
    for model, expected in (("VL 65", 423), ("VR 65", 401)):
        pairs = panels[model]
        spec = coachman.spec_from_panel(pairs)
        assert spec.personal_payload_kilograms == expected
        mtplm = coachman._kilograms(pairs["MTPLM"])
        mro = coachman._kilograms(pairs["Mass in Running Order"])
        assert mtplm is not None and mro is not None
        assert mtplm - mro == expected


def test_two_models_in_one_range_keep_their_own_figures(
    panels: dict[str, dict[str, str]],
) -> None:
    """They share a width here, but not a payload — so the panels must not be merged."""
    assert coachman.spec_from_panel(panels["VL 65"]).personal_payload_kilograms == 423
    assert coachman.spec_from_panel(panels["VR 65"]).personal_payload_kilograms == 401


def test_a_page_with_no_panel_yields_nothing() -> None:
    assert coachman.parse_specification_panels("<html><body>nothing here</body></html>") == {}


def test_the_range_slug_is_read_not_built() -> None:
    """`Travel Master Imperial` lives at `/travel-master-imperial/`, which the taxonomy
    states; deriving it from the name would be a guess."""
    payload = '[{"id": 56, "slug": "travel-master-imperial", "name": "Travel Master Imperial"}]'
    assert coachman.parse_range_slugs(payload) == {56: "travel-master-imperial"}


# --- habitation findings -------------------------------------------------------------------
#
# Added 14 October 2026, after the requester noticed that new Coachman products arrived
# with no habitation notes at all. The range page's feature sections are the source, and
# they were already being fetched for the technical panel.


@pytest.fixture(scope="module")
def veloce_equipment() -> coachman.habitation.Equipment:
    return coachman.parse_equipment(_read("coachman_veloce_panels.html"))


def test_the_feature_sections_are_read_as_equipment(
    veloce_equipment: coachman.habitation.Equipment,
) -> None:
    assert len(veloce_equipment.standard) > 50
    assert any("fridge" in line.lower() for line in veloce_equipment.standard)


def test_the_footer_is_not_read_as_equipment(
    veloce_equipment: coachman.habitation.Equipment,
) -> None:
    """The last section otherwise runs to the end of the document and takes the site's
    model lists and newsletter form with it."""
    joined = " ".join(veloce_equipment.standard).lower()
    assert "newsletter" not in joined
    assert "latest news" not in joined


def test_findings_come_out_of_the_equipment(
    veloce_equipment: coachman.habitation.Equipment,
) -> None:
    features = coachman.habitation.features_from(
        coachman.habitation.usable_lines(veloce_equipment.standard)
    )
    assert features["heating"].value.value == "blown_air_heating"
    assert "refrigeration" in features


def test_bed_types_are_dropped_because_the_list_is_per_range(
    veloce_equipment: coachman.habitation.Equipment,
) -> None:
    """The Veloce's list names a bed for one of its two models.

    `Electronic rear 'Rise and Fall' fixed bed (Veloce VR65)` belongs to the VR 65 alone,
    and a range-level list cannot say which model a bed is on — so the field is dropped
    rather than written onto both.
    """
    assert any("VR65" in line for line in veloce_equipment.standard)
    features = coachman.habitation.features_from(
        coachman.habitation.usable_lines(veloce_equipment.standard)
    )
    assert "bed_types" in features  # the reader finds one…
    built = coachman._build_extracted_motorhome(
        replace(
            coachman.CoachmanProduct(
                kind="campervan", term_id=VELOCE, range_label="Veloce", model="VL 65",
                title="Veloce VL 65", slug="veloce-vl-65",
                card=CoachmanCard(kind="campervan", term_id=VELOCE, model="VL 65"),
            ),
            equipment=veloce_equipment,
            range_slug="veloce",
        ),
        "https://www.coachman.co.uk/",
        "https://example.invalid/api",
    )
    assert "bed_types" not in built.provenance  # …and the adapter does not keep it


def test_the_automatic_is_read_from_the_range_page_prose() -> None:
    """Coachman state the gearbox in a sentence, never in a specification row.

    The range page carries *"8 - Speed automatic gear box"*, so the whole page is read.
    Like the equipment list it is published per range, which is why the provenance says
    the figure is shared by every model in that range.
    """
    page = _read("coachman_veloce_panels.html")

    found = gearbox.automatic_available_from(gearbox.lines_from_page(page))

    assert found is not None
    assert found[0] is True
    assert "automatic gear box" in found[1].lower()


# --------------------------------------------------------------------------------------
# The homepage cards went — 30 November 2026
#
# Coachman rebuilt the homepage into range tiles carrying a logo, a link and a model
# count. The sections and their taxonomy term IDs survive; the per-model specification
# cards do not, and no price, MTPLM, berth count or travelling-seat count appears
# anywhere on the page. Run #283 collected nothing and refused to compare. Every figure
# now comes from the technical panel that `spec_from_panel` already read.
# --------------------------------------------------------------------------------------


def test_the_rebuilt_homepage_carries_no_cards_at_all() -> None:
    """Not a renamed class — the figures are not on the page in any markup.

    So loosening the card pattern would find nothing to loosen it onto, and that is why
    the fix moved the source rather than the selector.
    """
    html = _read("coachman_homepage_rebuilt.html")

    assert coachman.parse_cards(html) == {}
    assert "listings--posts-2-motorhome-8" in html, "the sections and term IDs survive"
    for gone in ("MTPLM", "Berths", "Travelling seats", "Mass In Running Order"):
        assert gone not in html


def test_the_panel_carries_every_figure_the_card_used_to(
    panels: dict[str, dict[str, str]],
) -> None:
    """Price, berths, travelling seats, length and both masses, per model."""
    spec = coachman.spec_from_panel(panels["VL 65"])

    assert spec.rrp_pounds == 86500
    assert spec.berths == 2
    assert spec.mh_passenger_seats_inc_driver == 4
    assert spec.mh_length_mm == 6363
    assert spec.mtplm_kilograms == 3500
    assert spec.mro_kilograms == 3077


def test_a_product_with_no_card_is_built_from_its_panel_alone(
    panels: dict[str, dict[str, str]],
) -> None:
    """The state every Coachman product is in since the homepage was rebuilt."""
    product = coachman.CoachmanProduct(
        kind="campervan",
        term_id=60,
        range_label="Veloce",
        model="VL 65",
        title="Veloce VL 65",
        slug="veloce-vl-65",
        range_slug="veloce",
        spec=coachman.spec_from_panel(panels["VL 65"]),
    )

    assert product.card is None
    assert product.has_specifications
    assert coachman._reconciles(product)

    built = coachman._build_extracted_motorhome(product, "https://www.coachman.co.uk/", "api")
    motorhome = built.motorhome

    assert motorhome.rrp_pounds == 86500
    assert motorhome.mtplm_kilograms == 3500
    assert motorhome.mro_kilograms == 3077
    assert motorhome.mh_payload_kilograms == 423
    assert motorhome.mh_length_mm == 6363
    assert motorhome.mh_width_mm == 2050
    assert motorhome.mh_height_mm == 2655
    assert motorhome.berths == 2
    assert motorhome.mh_passenger_seats_inc_driver == 4
    # The provenance has to say the range page, not the homepage, or a reviewer checking
    # a weight would be sent to a page that no longer carries one.
    assert built.provenance["mtplm_kilograms"].source_url == "https://www.coachman.co.uk/veloce/"
    assert "technical panel" in built.provenance["rrp_pounds"].snippet


def test_the_panel_wins_where_a_card_still_exists(panels: dict[str, dict[str, str]]) -> None:
    """Documented precedence, not an accident of ordering.

    Both are Coachman's own figures; the panel is preferred for being per model, read
    live from the range page, and still there.
    """
    product = coachman.CoachmanProduct(
        kind="campervan",
        term_id=60,
        range_label="Veloce",
        model="VL 65",
        title="Veloce VL 65",
        slug="veloce-vl-65",
        range_slug="veloce",
        spec=coachman.spec_from_panel(panels["VL 65"]),
        card=coachman.CoachmanCard(
            kind="campervan", term_id=60, model="VL 65", rrp_pounds=1, mtplm_kilograms=2
        ),
    )

    assert product.rrp_pounds == 86500
    assert product.mtplm_kilograms == 3500


def test_a_card_still_answers_where_the_panel_is_silent() -> None:
    """A range page that loses its panel falls back rather than losing its product."""
    product = coachman.CoachmanProduct(
        kind="motorhome",
        term_id=8,
        range_label="Travel Master",
        model="545",
        title="Travel Master 545",
        slug="travel-master-545",
        spec=coachman.CoachmanSpec(mh_width_mm=2470),
        card=coachman.CoachmanCard(
            kind="motorhome", term_id=8, model="545", rrp_pounds=133030, berths=4
        ),
    )

    assert product.rrp_pounds == 133030
    assert product.berths == 4


def test_the_width_is_never_the_mirrors_figure() -> None:
    """The Sportivo 565's panel carries both, and FMLV's width excludes mirrors."""
    spec = coachman.spec_from_panel(
        {
            "Overall Width": "2390 mm",
            "Overall Width (including mirrors extended)": "2905mm",
        }
    )

    assert spec.mh_width_mm == 2390


def test_length_is_preferred_to_overall_length_where_they_disagree() -> None:
    """Coachman print both, and they are not always the same figure.

    The Sportivo 565 TRAQ reads `Length 7445mm` and `Overall Length 7453mm`. `Length` is
    on all eleven models where `Overall Length` is missing from two, and `Length` is what
    the homepage card called the figure FMLV already holds.
    """
    assert (
        coachman.spec_from_panel({"Length": "7445mm", "Overall Length": "7453mm"}).mh_length_mm
        == 7445
    )
    assert coachman.spec_from_panel({"Overall Length": "8391 mm"}).mh_length_mm == 8391


def test_a_payload_that_contradicts_the_masses_drops_the_product() -> None:
    """Coachman's own arithmetic, used as the self-check it has always been.

    A subtraction that misses their printed Personal Payload means a row was read off
    the wrong panel — the failure the plausibility band cannot see, because a 200kg
    error lands comfortably inside it.
    """

    def built(mtplm: int, mro: int, payload: int) -> coachman.CoachmanProduct:
        return coachman.CoachmanProduct(
            kind="motorhome",
            term_id=8,
            range_label="Travel Master",
            model="545",
            title="Travel Master 545",
            slug="travel-master-545",
            spec=coachman.CoachmanSpec(
                mtplm_kilograms=mtplm,
                mro_kilograms=mro,
                personal_payload_kilograms=payload,
            ),
        )

    assert coachman._reconciles(built(4500, 3571, 929))
    assert not coachman._reconciles(built(4500, 3571, 729))


def test_a_model_publishing_no_payload_is_still_kept() -> None:
    """The Travel Master Imperial 845 prints MTPLM and MRO and no Personal Payload.

    An absent figure contradicts nothing, so it falls through to the plausibility band
    rather than being dropped — 5880 - 5147 = 733kg, which is a real motorhome.
    """
    product = coachman.CoachmanProduct(
        kind="motorhome",
        term_id=56,
        range_label="Travel Master Imperial",
        model="845",
        title="Travel Master Imperial 845",
        slug="travel-master-imperial-845",
        spec=coachman.CoachmanSpec(mtplm_kilograms=5880, mro_kilograms=5147),
    )

    assert product.mh_payload_kilograms == 733
    assert coachman._reconciles(product)
