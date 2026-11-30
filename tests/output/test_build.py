"""Tests for turning approved decisions into upload-ready `Motorhome`s and a CSV."""

from __future__ import annotations

import csv
import sqlite3
from datetime import date
from pathlib import Path

import pytest

from src import store
from src.adapters.base import ExtractedMotorhome, Provenance
from src.diff.classify import diff_products
from src.product_model import validation
from src.product_model.io import read_csv, write_csv
from src.product_model.model import Motorhome
from src.output import build_upload_motorhomes, generate_upload
from src.output.build import write_upload_csv
from src.registry.models import Manufacturer, Status, TriState


@pytest.fixture
def connection(tmp_path: Path) -> sqlite3.Connection:
    conn = store.connect(tmp_path / "runs.db")
    try:
        yield conn
    finally:
        conn.close()


@pytest.fixture
def run_id(connection: sqlite3.Connection) -> int:
    return store.start_run(
        connection, manufacturer_id=3, fmlv_manufacturer="Adria Mobil", trigger="manual"
    ).id


def make_manufacturer(**overrides: object) -> Manufacturer:
    fields: dict[str, object] = {
        "manufacturer_id": 3,
        "fmlv_manufacturer": "Adria Mobil",
        "fmlv_display_name": "Adria",
        "categories": (),
        "status": Status.ACTIVE,
        "pilot_priority": 1,
        "country": "UK",
        "website_url": "https://www.adria-mobil.com/",
        "uk_site_url": "https://www.adria.co.uk/",
        "models_index_url": None,
        "price_list_url": None,
        "brochure_url": None,
        "ncc_supplier_name": "Adria Caravans & Motorhomes",
        "ncc_supplier_name_caravan": None,
        "specs_format": "mixed",
        "needs_javascript": TriState.YES,
        "login_required": False,
        "ncc_member": True,
        "contact_name": None,
        "contact_email": None,
        "contact_phone": None,
        "last_verified": None,
        "notes": None,
    }
    fields.update(overrides)
    return Manufacturer(**fields)  # type: ignore[arg-type]


def make_baseline(**overrides: object) -> Motorhome:
    fields: dict[str, object] = {
        "product_id": 4147,
        "manufacturer": "Adria Mobil",
        "manufacturer_display_name": "Adria",
        "manufacturer_range": "Matrix",
        "model": "Supreme 670 DC",
        "rrp_pounds": 93950,
        "base_vehicle_manufacturer": "Fiat",
        "mh_passenger_seats_inc_driver": 4,
        "berths": 4,
        "mro_kilograms": 3200,
        "mtplm_kilograms": 4250,
        "mh_payload_kilograms": 1050,
        "mh_length_mm": 6990,
        "mh_width_mm": 2270,
        "mh_height_mm": 2900,
    }
    fields.update(overrides)
    return Motorhome(**fields)


def make_extracted(*, rrp_pounds: int, **overrides: object) -> ExtractedMotorhome:
    fields: dict[str, object] = {
        "manufacturer": "Adria Mobil",
        "manufacturer_range": "Matrix",
        "model": "Supreme 670 DC",
        "rrp_pounds": rrp_pounds,
    }
    fields.update(overrides)
    return ExtractedMotorhome(
        motorhome=Motorhome(**fields),
        provenance={
            "rrp_pounds": Provenance(
                source_url="https://www.adria.co.uk/motorhomes/matrix", snippet="£93,920"
            )
        },
    )


def test_accepted_change_is_applied_on_top_of_the_baseline(
    connection: sqlite3.Connection, run_id: int
) -> None:
    baseline = make_baseline()
    extracted = make_extracted(rrp_pounds=93920)
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    queue = store.list_change_queue(connection, run_id)
    entry = next(e for e in queue if e.change.field == "rrp_pounds")
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    assert motorhome.product_id == 4147
    assert motorhome.rrp_pounds == 93920
    # Everything not decided carries through from the baseline untouched.
    assert motorhome.mro_kilograms == 3200
    assert motorhome.model == "Supreme 670 DC"


def test_corrected_change_uses_the_corrected_value_not_the_proposal(
    connection: sqlite3.Connection, run_id: int
) -> None:
    baseline = make_baseline()
    extracted = make_extracted(rrp_pounds=93920)
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    queue = store.list_change_queue(connection, run_id)
    entry = next(e for e in queue if e.change.field == "rrp_pounds")
    store.record_decision(
        connection,
        proposed_change_id=entry.change.id,
        action="correct",
        corrected_value="94100",
        decided_by="ben",
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    assert motorhome.rrp_pounds == 94100


def test_rejected_change_leaves_the_baseline_value_untouched(
    connection: sqlite3.Connection, run_id: int
) -> None:
    baseline = make_baseline()
    extracted = make_extracted(rrp_pounds=93920)
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    queue = store.list_change_queue(connection, run_id)
    entry = next(e for e in queue if e.change.field == "rrp_pounds")
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="reject", decided_by="ben"
    )

    assert build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    ) == []


def test_undecided_change_is_not_included_in_the_output(
    connection: sqlite3.Connection, run_id: int
) -> None:
    baseline = make_baseline()
    extracted = make_extracted(rrp_pounds=93920)
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    assert build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    ) == []


def test_new_product_is_built_from_scratch_using_manufacturer_and_product_identity(
    connection: sqlite3.Connection, run_id: int
) -> None:
    extracted = make_extracted(
        rrp_pounds=45000, manufacturer_range="Sonic", model="Axess 600 SL"
    )
    diffs = diff_products([extracted], [])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    # A new product also gets a row per column it has nothing for; only the one carrying
    # a real value is accepted here. See `store.changes.fields_needing_a_choice`.
    entry = next(
        e for e in store.list_change_queue(connection, run_id) if e.change.field == "rrp_pounds"
    )
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[]
    )

    assert motorhome.product_id is None
    assert motorhome.manufacturer == "Adria Mobil"
    assert motorhome.manufacturer_display_name == "Adria"
    assert motorhome.manufacturer_range == "Sonic"
    assert motorhome.model == "Axess 600 SL"
    assert motorhome.rrp_pounds == 45000


def test_accepted_year_rollover_bumps_only_the_year(
    connection: sqlite3.Connection, run_id: int
) -> None:
    # A real field change (rrp) is needed too — year_rollover_eligible is only ever
    # set on a CHANGED_FIELD product (diff/classify.py), never an unchanged one.
    baseline = make_baseline(year=2026)
    extracted = make_extracted(rrp_pounds=93920)
    diffs = diff_products([extracted], [baseline], today=date(2026, 7, 15))
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    queue = store.list_change_queue(connection, run_id)
    year_entry = next(entry for entry in queue if entry.change.field == "year")
    rrp_entry = next(entry for entry in queue if entry.change.field == "rrp_pounds")
    store.record_decision(
        connection, proposed_change_id=year_entry.change.id, action="accept", decided_by="ben"
    )
    store.record_decision(
        connection, proposed_change_id=rrp_entry.change.id, action="reject", decided_by="ben"
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    assert motorhome.year == 2027
    assert motorhome.product_id == 4147
    # The rejected rrp change is not applied — the baseline value carries through.
    assert motorhome.rrp_pounds == 93950


def test_disappeared_product_contributes_nothing_to_the_upload(
    connection: sqlite3.Connection, run_id: int
) -> None:
    """A DISAPPEARED product gets a disappearance notice, not a proposed change — with
    nothing accepted or corrected for it, the upload CSV must carry it through
    unchanged rather than touching `archived` on the pipeline's own say-so."""
    baseline = make_baseline()
    diffs = diff_products([], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    assert store.list_change_queue(connection, run_id) == []
    [notice] = store.list_disappearance_notices(connection, run_id)
    assert notice.product.fmlv_product_id == 4147

    motorhomes = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    assert motorhomes == []


def test_generate_upload_writes_a_csv_in_fmlv_column_order_and_carries_product_id(
    connection: sqlite3.Connection, run_id: int, tmp_path: Path
) -> None:
    baseline = make_baseline()
    extracted = make_extracted(rrp_pounds=93920)
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    queue = store.list_change_queue(connection, run_id)
    entry = next(e for e in queue if e.change.field == "rrp_pounds")
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    csv_path = tmp_path / "motorhome-campervans.csv"
    result = generate_upload(
        connection,
        run_id=run_id,
        manufacturer=make_manufacturer(),
        baseline=[baseline],
        path=csv_path,
    )

    assert result.path == csv_path
    assert csv_path.exists()
    assert not result.has_errors
    assert result.issues_path is not None
    assert result.issues_path.read_text(encoding="utf-8") == validation.format_issues(
        result.issues
    )

    # The FMLV upload site expects the header on row 3 and data from row 4, and won't
    # parse the file correctly if those two rows are genuinely empty, so the file
    # starts with two rows each holding a single `-` — `read_csv` alone can't parse
    # that layout, only the FMLV site is meant to.
    lines = csv_path.read_text(encoding="utf-8-sig").splitlines()
    assert lines[0] == "-"
    assert lines[1] == "-"
    assert lines[2].startswith("product_id,")

    read_back = read_csv(csv_path, skip_leading_blank_rows=2)
    assert len(read_back.motorhomes) == 1
    assert read_back.motorhomes[0].product_id == 4147
    assert read_back.motorhomes[0].rrp_pounds == 93920


def test_generate_upload_surfaces_validation_issues_without_blocking_the_write(
    connection: sqlite3.Connection, run_id: int, tmp_path: Path
) -> None:
    # A baseline missing required fields (only product identity + the one change).
    baseline = Motorhome(
        product_id=4147,
        manufacturer="Adria Mobil",
        manufacturer_range="Matrix",
        model="Supreme 670 DC",
        rrp_pounds=93950,
    )
    extracted = make_extracted(rrp_pounds=93920)
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    [entry] = store.list_change_queue(connection, run_id)
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    csv_path = tmp_path / "motorhome-campervans.csv"
    result = generate_upload(
        connection,
        run_id=run_id,
        manufacturer=make_manufacturer(),
        baseline=[baseline],
        path=csv_path,
    )

    assert csv_path.exists()
    assert result.has_errors
    assert any(issue.code == "missing_required" for issue in result.issues)

    assert result.issues_path is not None
    assert result.issues_path.exists()
    issues_text = result.issues_path.read_text(encoding="utf-8")
    assert "[ERROR]" in issues_text
    assert "missing" in issues_text


# --------------------------------------------------------------------------- #
# The duplicate price column
# --------------------------------------------------------------------------- #


def test_accepted_price_is_written_to_both_price_columns(
    connection: sqlite3.Connection, run_id: int
) -> None:
    """FMLV carries one price in two columns, and they must not drift apart.

    `price_min_range_pounds` is deliberately out of scope, so no adapter collects it and
    it never reaches the review queue as a second price row. It is mirrored here instead,
    which means an accepted price has to land in both columns — otherwise the duplicate
    silently keeps last season's figure.
    """
    baseline = make_baseline()
    diffs = diff_products([make_extracted(rrp_pounds=93920)], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    entry = next(
        e for e in store.list_change_queue(connection, run_id) if e.change.field == "rrp_pounds"
    )
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    assert motorhome.rrp_pounds == 93920
    assert motorhome.price_min_range_pounds == 93920


def _extracted_with_weight(**fields: object) -> ExtractedMotorhome:
    """An extracted product whose mass is proposable too, not just its price.

    `make_extracted` records provenance for `rrp_pounds` alone, so nothing else it
    carries is ever compared. These two tests need a *second* proposable field: one to
    accept while the price is rejected, and one to accept where there is no price at all
    — without an accepted change the product contributes no upload row to inspect.
    """
    url = "https://www.adria.co.uk/motorhomes/matrix"
    return ExtractedMotorhome(
        motorhome=Motorhome(
            manufacturer="Adria Mobil",
            manufacturer_range="Matrix",
            model="Supreme 670 DC",
            **fields,  # type: ignore[arg-type]
        ),
        provenance={
            "rrp_pounds": Provenance(source_url=url, snippet="price"),
            "mro_kilograms": Provenance(source_url=url, snippet="MIRO"),
        },
    )


def test_a_rejected_price_leaves_both_columns_on_the_baseline_figure(
    connection: sqlite3.Connection, run_id: int
) -> None:
    baseline = make_baseline()
    diffs = diff_products(
        [_extracted_with_weight(rrp_pounds=93920, mro_kilograms=3111)], [baseline]
    )
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    queue = store.list_change_queue(connection, run_id)
    price = next(e for e in queue if e.change.field == "rrp_pounds")
    store.record_decision(
        connection, proposed_change_id=price.change.id, action="reject", decided_by="ben"
    )
    # Something else has to be accepted, or the product contributes no upload row at all.
    other = next(e for e in queue if e.change.field == "mro_kilograms")
    store.record_decision(
        connection, proposed_change_id=other.change.id, action="accept", decided_by="ben"
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    # The mirror must follow the *decided* price, not the scraped one it rejected.
    assert motorhome.rrp_pounds == 93950
    assert motorhome.price_min_range_pounds == 93950


def test_a_brand_with_no_price_gets_no_mirrored_price(
    connection: sqlite3.Connection, run_id: int
) -> None:
    # Swift, Rimor and Chausson publish no price at all. A blank must stay blank rather
    # than becoming a figure nobody read.
    baseline = make_baseline(rrp_pounds=None, price_min_range_pounds=None)
    diffs = diff_products([_extracted_with_weight(mro_kilograms=3111)], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    entry = next(
        e
        for e in store.list_change_queue(connection, run_id)
        if e.change.field == "mro_kilograms"
    )
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    assert motorhome.rrp_pounds is None
    assert motorhome.price_min_range_pounds is None


# --------------------------------------------------------------------------- #
# "Leave blank" — the decision whose approved value is emptiness
# --------------------------------------------------------------------------- #


def test_blanked_field_is_written_empty_not_preserved(
    connection: sqlite3.Connection, run_id: int
) -> None:
    """The point of the action: clear a column FMLV currently fills.

    Requested 3 September 2026. An in-scope field the adapter cannot find is proposed
    as a no-op so the stored figure survives an "accept" — but where the manufacturer
    has *withdrawn* the spec, a stale figure is worse than none, and until now there
    was no way to say so. Contrast
    `test_a_missing_field_left_undecided_keeps_the_baseline_figure`.
    """
    baseline = make_baseline()  # mh_height_mm = 2900
    extracted = make_extracted(rrp_pounds=93950)  # same price: the height gap is the only row
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    queue = store.list_change_queue(connection, run_id)
    entry = next(e for e in queue if e.change.field == "mh_height_mm")
    # The proposal is a no-op — old and new are both the baseline's own figure.
    assert entry.change.old_value == entry.change.new_value == "2900"
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="blank", decided_by="ben"
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    assert motorhome.mh_height_mm is None
    # Only the blanked field is cleared; the rest of the row carries through.
    assert motorhome.product_id == 4147
    assert motorhome.mro_kilograms == 3200
    assert motorhome.model == "Supreme 670 DC"


def test_accepting_a_missing_field_still_preserves_the_figure(
    connection: sqlite3.Connection, run_id: int
) -> None:
    """The other half of the pair, so the two answers are visibly different.

    `diff.compare` deliberately refuses to propose `None` over a good baseline value so
    that a reviewer cannot blank a field by clicking "accept". That guarantee has to keep
    holding now that blanking is possible on purpose.
    """
    baseline = make_baseline()
    extracted = make_extracted(rrp_pounds=93950)
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    queue = store.list_change_queue(connection, run_id)
    entry = next(e for e in queue if e.change.field == "mh_height_mm")
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    assert motorhome.mh_height_mm == 2900


def test_a_blanked_field_reaches_the_csv_as_an_empty_cell(
    connection: sqlite3.Connection, run_id: int, tmp_path: Path
) -> None:
    """Through `write_csv`, since an empty column is the actual deliverable."""
    baseline = make_baseline()
    extracted = make_extracted(rrp_pounds=93950)
    diffs = diff_products([extracted], [baseline])
    store.persist_diff(connection, run_id=run_id, manufacturer_id=3, diffs=diffs)

    entry = next(
        e for e in store.list_change_queue(connection, run_id) if e.change.field == "mh_height_mm"
    )
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="blank", decided_by="ben"
    )
    motorhomes = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )

    destination = tmp_path / "upload.csv"
    write_csv(motorhomes, destination)
    with destination.open(encoding="utf-8-sig", newline="") as handle:
        [row] = list(csv.DictReader(handle))

    assert row["mh_height_mm"] == ""


def test_a_readable_copy_is_written_beside_the_upload(tmp_path: Path) -> None:
    """The upload's header sits on row 3, so Excel opens it as a one-column sheet.

    Requested 7 September 2026, after run 86's Rimor export could not be read. The copy
    carries the same rows with the header on row 1 and is explicitly not for uploading.
    """
    path = tmp_path / "run1_upload.csv"
    issues, _issues_path, readable_path = write_upload_csv(
        [Motorhome(manufacturer="Rimor", manufacturer_range="Kilig", model="66 Plus")], path
    )

    assert readable_path is not None
    assert readable_path.name == "run1_upload-readable.csv"
    assert readable_path.exists()

    bom = b"\xef\xbb\xbf"
    upload = path.read_bytes()
    readable = readable_path.read_bytes()
    # Both carry the mark; only the upload carries the two `-` rows above the header.
    assert upload.startswith(bom + b"-\r\n-\r\nproduct_id,")
    assert readable.startswith(bom + b"product_id,")
    # Same rows, so the two differ only by those two lines.
    assert readable == bom + upload[len(bom + b"-\r\n-\r\n") :]
    # Validation still runs and still reports — writing a readable copy changes nothing
    # about what the upload says. A bare `Motorhome` is missing required fields, so there
    # is something to report here.
    assert isinstance(issues, list)


def test_the_readable_copy_keeps_the_run_prefix_the_download_route_checks(
    tmp_path: Path,
) -> None:
    """`download_upload` refuses a filename not starting `run<id>_`, so the copy needs it."""
    path = tmp_path / "run86_2026-09-07_1302_motorhome-campervans.csv"
    _issues, _issues_path, readable_path = write_upload_csv(
        [Motorhome(manufacturer="Rimor", model="66 Plus")], path
    )
    assert readable_path.name.startswith("run86_")
    assert readable_path.name.endswith("-readable.csv")


def test_a_finding_cannot_be_carried_into_the_upload(
    connection: sqlite3.Connection, run_id: int
) -> None:
    """The fridge the site states is a note for a person, not a column this writes.

    Deciding one is refused at the review endpoint, so this covers the layer beneath: a
    decision recorded against a finding by any other route still writes nothing, because
    `build_upload_products` only ever sees `list_change_queue`, and findings are not in it.
    See `product_model.findings`.
    """
    from src.product_model.enums import Refrigeration

    extracted = make_extracted(rrp_pounds=93920, refrigeration=Refrigeration.FRIDGE_FREEZER)
    extracted.provenance["refrigeration"] = Provenance(
        source_url="https://www.adria.co.uk/matrix", snippet="141L fridge with freezer"
    )
    store.persist_diff(
        connection, run_id=run_id, manufacturer_id=3, diffs=diff_products([extracted], [])
    )

    finding = next(
        row
        for rows in store.findings_by_product(connection, run_id).values()
        for row in rows
        if row.field == "refrigeration"
    )
    store.record_decision(
        connection, proposed_change_id=finding.id, action="accept", decided_by="ben"
    )
    queue = store.list_change_queue(connection, run_id)
    store.record_decision(
        connection,
        proposed_change_id=next(e.change.id for e in queue if e.change.field == "rrp_pounds"),
        action="accept",
        decided_by="ben",
    )

    [motorhome] = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[]
    )

    assert motorhome.rrp_pounds == 93920
    assert motorhome.refrigeration is None


def test_a_new_products_unanswered_habitation_columns_are_blank_not_no(
    connection: sqlite3.Connection, run_id: int, tmp_path: Path
) -> None:
    """The Dethleffs Globebus Active I1, whose price list publishes a fridge freezer.

    The requester, 9 September 2026: *"the output contains no values for bed types or
    bathroom layout, and also states no for fridge or fridge/freezer […] the site has a
    spec/price list download showing that a fridge/freezer. This is more worrying in some
    ways."* It is: a group nobody answered wrote `No` to every member, which reads as a
    decision that the vehicle has no fridge.

    Since the habitation fields became findings nothing in the review answers them, so
    they reach the CSV empty for a person to fill in — see `product_model.findings`.
    """
    store.persist_diff(
        connection,
        run_id=run_id,
        manufacturer_id=3,
        diffs=diff_products([make_extracted(rrp_pounds=93920)], []),
    )
    for entry in store.list_change_queue(connection, run_id):
        if entry.change.new_value is not None:
            store.record_decision(
                connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
            )

    motorhomes = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[]
    )
    destination = tmp_path / "upload.csv"
    write_csv(motorhomes, destination)
    with destination.open(encoding="utf-8-sig", newline="") as handle:
        [row] = list(csv.DictReader(handle))

    for column in ("fridge", "fridge_freezer", "fixed_bed", "drop_down_bed",
                   "side_shower_toilet", "no_toilet", "blown_air_heating",
                   "separate_shower_toilet", "microwave", "rear_kitchen"):
        assert row[column] == "", column
    # And a column outside the habitation group still asserts its answer.
    assert row["rear_garage"] == "No"
    assert row["rrp_pounds"] == "93920"


def test_an_existing_products_habitation_columns_are_never_blanked(
    connection: sqlite3.Connection, run_id: int, tmp_path: Path
) -> None:
    """A matched row is a copy of FMLV's own, so a `No` there is the NCC's, not a gap."""
    from src.product_model.enums import Refrigeration

    baseline = make_baseline(refrigeration=Refrigeration.FRIDGE_FREEZER)
    store.persist_diff(
        connection,
        run_id=run_id,
        manufacturer_id=3,
        diffs=diff_products([make_extracted(rrp_pounds=93920)], [baseline]),
    )
    entry = next(
        e for e in store.list_change_queue(connection, run_id) if e.change.field == "rrp_pounds"
    )
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    motorhomes = build_upload_motorhomes(
        connection, run_id=run_id, manufacturer=make_manufacturer(), baseline=[baseline]
    )
    destination = tmp_path / "upload.csv"
    write_csv(motorhomes, destination)
    with destination.open(encoding="utf-8-sig", newline="") as handle:
        [row] = list(csv.DictReader(handle))

    assert row["fridge_freezer"] == "Yes"
    assert row["fridge"] == "No"


# --- The automatic-gearbox column's three states ----------------------------------------


def test_an_accepted_automatic_available_reaches_the_upload() -> None:
    """Run 237 crashed here: `apply_field` knew nothing of the field and raised.

    `automatic_available` was added to the model, the schema and the diff but never to
    the upload profile, so every decision on it was fine until the moment a reviewer
    pressed Generate upload CSV — which raised `ValueError` inside the route, returned a
    500 whose body is not JSON, and reached the reviewer as "Could not reach the server".
    """
    from src.output.build import apply_field

    pilote = Motorhome(manufacturer="Pilote", model="CV507SC")

    assert apply_field(pilote, "automatic_available", "True").automatic_available is True
    assert apply_field(pilote, "automatic_available", "False").automatic_available is False


@pytest.mark.parametrize("raw", [None, ""])
def test_blanking_automatic_available_is_not_a_no(raw: str | None) -> None:
    """The third state has to survive, or silence becomes a denial.

    A reviewer withdrawing a `Yes` means "nobody has established this", not "there is no
    automatic". The plain bool branch maps an absent value to `False`, which is right for
    `rear_garage` — FMLV's column there holds two states — and wrong here, where the
    column is written empty for `None`.
    """
    from src.output.build import apply_field
    from src.product_model.io import motorhome_to_row

    offered = Motorhome(manufacturer="Pilote", model="CV507SC", automatic_available=True)
    blanked = apply_field(offered, "automatic_available", raw)

    assert blanked.automatic_available is None
    assert motorhome_to_row(blanked)["automatic_available"] == ""
    assert motorhome_to_row(offered)["automatic_available"] == "Yes"


def test_every_proposable_model_field_can_be_applied() -> None:
    """The guard that would have caught this before a reviewer did.

    A proposal names a `Motorhome` field, so any field an adapter can record provenance
    for has to be a field `apply_field` can write. The two drifted apart once, silently,
    when `automatic_available` was added to the model and the diff but not to the upload
    profile; the only symptom was a failed upload a run and a half later.

    Deliberately **not** keyed on `schema.IN_SCOPE`, which is 13 fields and governs the
    separate "missing field" flag, nor on `schema.COLUMNS`, most of which are the
    expanded yes/no columns an enum group writes rather than fields anything proposes.
    """
    from src.output.build import MOTORHOME_UPLOAD
    from src.product_model.model import Motorhome

    #: Fields no proposal ever names, each for a reason that is not "we forgot".
    never_proposed = {
        # FMLV's own, carried through untouched.
        "product_id",
        "latest_model_id",
        "images",
        "archived",
        "active",
        "manufacturing_release_date",
        # Set at upload by hand, never collected.
        "dealer_specials_range",
        "dealer",
        "dealer_model_variant",
        # Written by the upload builder itself, not decided on.
        "extra_column_flags",
        "unanswered_columns",
        # The nested variant, reached by its dotted paths in `automatic_fields`.
        "automatic",
    }
    known = (
        MOTORHOME_UPLOAD.int_fields
        | MOTORHOME_UPLOAD.str_fields
        | MOTORHOME_UPLOAD.bool_fields
        | MOTORHOME_UPLOAD.tristate_bool_fields
        | frozenset(MOTORHOME_UPLOAD.enum_fields)
        | frozenset(MOTORHOME_UPLOAD.multi_enum_fields)
        | frozenset(MOTORHOME_UPLOAD.automatic_fields)
    )

    unappliable = set(Motorhome.model_fields) - known - never_proposed
    assert not unappliable, (
        f"these fields can be proposed but not written to an upload row, so accepting "
        f"one and generating the CSV raises: {sorted(unappliable)}"
    )


def test_a_whole_run_carrying_a_gearbox_decision_generates_its_csv(
    connection: sqlite3.Connection, run_id: int, tmp_path: Path
) -> None:
    """The end-to-end shape of run 237: propose, accept, generate.

    `apply_field` is where it broke, but the failure a reviewer met was the whole
    pipeline refusing to produce a file, so the test that matters goes the whole way.
    """
    extracted = make_extracted(rrp_pounds=93950, automatic_available=True)
    extracted.provenance["automatic_available"] = Provenance(
        source_url="https://www.adria.co.uk/motorhomes/matrix",
        snippet="'9-speed automatic transmission' is listed as an option",
    )
    baseline = make_baseline()
    store.persist_diff(
        connection,
        run_id=run_id,
        manufacturer_id=3,
        diffs=diff_products([extracted], [baseline]),
    )
    entry = next(
        e
        for e in store.list_change_queue(connection, run_id)
        if e.change.field == "automatic_available"
    )
    store.record_decision(
        connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
    )

    result = generate_upload(
        connection,
        run_id=run_id,
        manufacturer=make_manufacturer(),
        baseline=[baseline],
        path=tmp_path / "upload.csv",
    )

    [product] = result.motorhomes
    assert product.automatic_available is True
    # Written into the upload itself since Steadfast released column BN on 30 November
    # 2026 — see `schema.NOT_YET_IN_UPLOAD_TEMPLATE`. While it was held back, the only
    # proof the decision had been applied was the readable copy plus the model.
    header, *body = result.path.read_text(encoding="utf-8-sig").splitlines()[2:]
    assert header.split(",").index("automatic_available") == 65, "column BN, 1-indexed"
    assert body[0].split(",")[65] == "Yes"


# --- The maximum nose weight, for TowCheck ----------------------------------------------


def _caravan_run_with_a_nose_weight(
    connection: sqlite3.Connection, *, nose: int | None, baseline_nose: int | None = None
):
    """One caravan run carrying a price change, and optionally a nose weight finding."""
    from src.adapters.base import ExtractedCaravan
    from src.product_model.caravan import Caravan
    from src.vehicle_class import VehicleClass

    run = store.start_run(
        connection,
        manufacturer_id=196,
        fmlv_manufacturer="Eriba",
        trigger="manual",
        vehicle_class=VehicleClass.CARAVAN,
    )
    baseline = Caravan(
        product_id=9001,
        manufacturer="Eriba",
        manufacturer_display_name="Eriba",
        manufacturer_range="Touring",
        model="430",
        rrp_pounds=25_170,
        mtplm_kilograms=1100,
        mro_kilograms=889,
        max_nose_weight_kilograms=baseline_nose,
    )
    caravan = Caravan(
        manufacturer="Eriba",
        manufacturer_display_name="Eriba",
        manufacturer_range="Touring",
        model="430",
        rrp_pounds=26_000,
        mtplm_kilograms=1100,
        mro_kilograms=889,
        max_nose_weight_kilograms=nose,
    )
    provenance = {
        "rrp_pounds": Provenance(source_url="https://eriba.com/price", snippet="£26,000")
    }
    if nose is not None:
        provenance["max_nose_weight_kilograms"] = Provenance(
            source_url="https://eriba.com/price",
            snippet=f"Maximum nose weight (kg): {nose}kg",
        )
    store.persist_diff(
        connection,
        run_id=run.id,
        manufacturer_id=196,
        diffs=diff_products(
            [ExtractedCaravan(caravan=caravan, provenance=provenance)],
            [baseline],
        ),
        vehicle_class=VehicleClass.CARAVAN,
    )
    for entry in store.list_change_queue(connection, run.id):
        store.record_decision(
            connection, proposed_change_id=entry.change.id, action="accept", decided_by="ben"
        )
    return run, baseline


def test_a_new_product_does_not_propose_its_nose_weight_either(
    connection: sqlite3.Connection,
) -> None:
    """The same rule on the other branch, which did not follow it.

    `store.changes` skipped `FINDING_FIELDS` when proposing a new product's fields, where
    the matched path skips the wider `NOT_PROPOSED` — so a *new* caravan from a maker who
    publishes a nose weight got a decision row for a column FMLV does not have, and
    `apply_field` raises on it once accepted. It took Adria's run #262 on 17 November 2026
    to surface: before that, no adapter reading a nose weight had ever found a new product.
    """
    from src.adapters.base import ExtractedCaravan
    from src.product_model.caravan import Caravan
    from src.vehicle_class import VehicleClass

    run = store.start_run(
        connection,
        manufacturer_id=3,
        fmlv_manufacturer="Adria Mobil",
        trigger="manual",
        vehicle_class=VehicleClass.CARAVAN,
    )
    caravan = Caravan(
        manufacturer="Adria Mobil",
        manufacturer_display_name="Adria",
        manufacturer_range="Alpina",
        model="623 UC MISSISSIPPI",
        rrp_pounds=40_000,
        max_nose_weight_kilograms=100,
    )
    extracted = ExtractedCaravan(
        caravan=caravan,
        provenance={
            "rrp_pounds": Provenance(source_url="https://adria.com", snippet="£40,000"),
            "max_nose_weight_kilograms": Provenance(
                source_url="https://adria.com", snippet="Max nose weight: 100"
            ),
        },
    )
    store.persist_diff(
        connection,
        run_id=run.id,
        manufacturer_id=3,
        diffs=diff_products([extracted], []),
        vehicle_class=VehicleClass.CARAVAN,
    )

    decided = [e.change.field for e in store.list_change_queue(connection, run.id)]
    findings = [
        f.field
        for product_findings in store.findings_by_product(connection, run.id).values()
        for f in product_findings
    ]

    assert "rrp_pounds" in decided, "the sanity check: this really is a new product"
    assert "max_nose_weight_kilograms" not in decided
    assert "max_nose_weight_kilograms" in findings


def test_a_nose_weight_is_never_proposed_only_reported(
    connection: sqlite3.Connection,
) -> None:
    """Nothing accepts or rejects one: the adapter either read it or it did not.

    If it reached `list_change_queue` a reviewer would be asked to arbitrate a figure
    FMLV has no column for, and `apply_field` would raise on the accepted decision.
    """
    run, _baseline = _caravan_run_with_a_nose_weight(connection, nose=100)

    decided = [e.change.field for e in store.list_change_queue(connection, run.id)]
    findings = [
        f.field
        for findings in store.findings_by_product(connection, run.id).values()
        for f in findings
    ]

    assert "max_nose_weight_kilograms" not in decided
    assert "max_nose_weight_kilograms" in findings


def test_the_nose_weight_reaches_both_files_in_column_bm(
    connection: sqlite3.Connection, tmp_path: Path
) -> None:
    """The whole point of the column: usable by us, past the end of FMLV's template.

    Requested 17 November 2026 — the nose weight was already in the readable copy at BK,
    and had to be transposed to BM by hand. It is now written to BM in both files, with
    FMLV's own 62 columns untouched through BJ and two blank columns between.
    """
    from src.product_model import caravan_schema
    from src.vehicle_class import VehicleClass

    run, baseline = _caravan_run_with_a_nose_weight(connection, nose=100)

    result = generate_upload(
        connection,
        run_id=run.id,
        manufacturer=make_manufacturer(manufacturer_id=196, fmlv_manufacturer="Eriba"),
        baseline=[baseline],
        path=tmp_path / "upload.csv",
        vehicle_class=VehicleClass.CARAVAN,
    )

    [product] = result.motorhomes
    assert product.max_nose_weight_kilograms == 100

    # Row 3, because the upload carries two leading `-` rows for the FMLV site.
    upload_lines = result.path.read_text(encoding="utf-8-sig").splitlines()
    upload_header = next(csv.reader([upload_lines[2]]))
    with result.readable_path.open(encoding="utf-8-sig", newline="") as handle:
        [row] = list(csv.DictReader(handle))

    # FMLV's template, untouched, then two blanks, then ours.
    assert upload_header[:62] == list(caravan_schema.UPLOAD_COLUMNS)
    assert upload_header[62:] == ["", "", "max_nose_weight_kilograms"]
    assert upload_header == list(caravan_schema.GENERATED_COLUMNS)
    assert row["max_nose_weight_kilograms"] == "100"

    # Column BM on the data rows too, not just the header, and the spacers really are
    # empty rather than carrying a repeated value.
    upload_row = next(csv.reader([upload_lines[3]]))
    assert upload_row[62:] == ["", "", "100"]


def test_a_nose_weight_is_not_carried_over_when_a_run_does_not_find_one(
    connection: sqlite3.Connection, tmp_path: Path
) -> None:
    """The requester's rule, 9 November 2026: *"either it is current and factual, off the
    website, or we couldn't find it and it's blank"*.

    The one field here that is **not** preserved when a run comes back without it. The
    figure feeds advice about whether a tow is safe and legal, so a stale one is worse than
    none — which is the opposite of the rule every other mass follows.
    """
    from src.vehicle_class import VehicleClass

    run, baseline = _caravan_run_with_a_nose_weight(
        connection, nose=None, baseline_nose=100
    )

    result = generate_upload(
        connection,
        run_id=run.id,
        manufacturer=make_manufacturer(manufacturer_id=196, fmlv_manufacturer="Eriba"),
        baseline=[baseline],
        path=tmp_path / "upload.csv",
        vehicle_class=VehicleClass.CARAVAN,
    )

    [product] = result.motorhomes
    assert product.max_nose_weight_kilograms is None

    with result.readable_path.open(encoding="utf-8-sig", newline="") as handle:
        [row] = list(csv.DictReader(handle))
    assert row["max_nose_weight_kilograms"] == ""
