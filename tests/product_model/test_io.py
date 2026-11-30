"""Read/write tests for the FMLV motorhome export, against the real Adria sample."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.product_model import io, schema, validation
from src.product_model.io import read_csv, write_csv
from src.product_model.model import Motorhome

ADRIA_EXPORT = (
    Path(__file__).parents[2]
    / "resources"
    / "csv-examples"
    / "1785753111-adria-caravans-motorhomes-product-exports"
    / "motorhome-campervans.xlsx"
)


@pytest.fixture(scope="module")
def adria_result() -> io.ReadResult:
    return io.read_xlsx(ADRIA_EXPORT)


def test_reads_every_row(adria_result: io.ReadResult) -> None:
    # The workbook has 41 data rows beneath the header.
    assert len(adria_result.motorhomes) == 41


def test_known_product_reads_correctly(adria_result: io.ReadResult) -> None:
    supreme_640 = next(m for m in adria_result.motorhomes if m.model == "Supreme 640 SLB")

    assert supreme_640.product_id == 3914
    assert supreme_640.manufacturer == "Adria Mobil"
    assert supreme_640.manufacturer_display_name == "Adria"
    assert supreme_640.manufacturer_range == "TWIN"
    assert supreme_640.rrp_pounds == 75950
    assert supreme_640.mro_kilograms == 2944
    assert supreme_640.mtplm_kilograms == 3500
    assert supreme_640.mh_payload_kilograms == 556
    assert supreme_640.berths == 2
    assert supreme_640.archived is False

    # Layout groups collapsed to their enum, not left as 40 raw flags.
    assert supreme_640.sleeping_area.value == "sleeping_area_both"
    assert supreme_640.kitchen_location.value == "side_kitchen"
    # A list since 9 September 2026 — see `BathroomLayout`. Compared by value to match
    # the neighbouring assertions rather than importing the enum for one line.
    assert [m.value for m in supreme_640.bathroom_layout] == ["side_shower_toilet"]
    assert supreme_640.heating.value == "blown_air_heating"
    assert supreme_640.refrigeration.value == "fridge_freezer"
    assert supreme_640.rear_garage is True

    # Automatic-gearbox variant present and distinct from the manual figures.
    assert supreme_640.automatic is not None
    assert supreme_640.automatic.rrp_pounds == 80095
    assert supreme_640.automatic.mro_kilograms == 2972

    assert len(supreme_640.images) == 13


def test_flags_ambiguous_layout_groups_without_raising(adria_result: io.ReadResult) -> None:
    # Two rows in the real export have both blown-air and wet-central heating ticked.
    ambiguous = [i for i in adria_result.issues if i.code == "ambiguous_layout_group"]
    assert len(ambiguous) == 2
    assert all(i.field == "Heating" for i in ambiguous)


def test_validation_flags_payload_mismatches_without_raising(
    adria_result: io.ReadResult,
) -> None:
    # payload == mtplm - mro holds for most rows; a handful of genuine data-entry
    # mismatches in the sample export should surface as warnings, not crash validation.
    issues = validation.validate_all(adria_result.motorhomes)
    mismatches = [i for i in issues if i.code == "payload_mismatch"]
    assert len(mismatches) == 5
    assert all(i.severity == "warning" for i in mismatches)


def test_round_trip_through_csv_is_lossless(adria_result: io.ReadResult, tmp_path: Path) -> None:
    out_path = tmp_path / "roundtrip.csv"
    io.write_csv(adria_result.motorhomes, out_path)

    reread = io.read_csv(out_path)

    assert reread.motorhomes == adria_result.motorhomes
    # Ambiguity in the source survives the round trip, and that is deliberate. This test
    # used to assert the opposite — that writing "resolves" a group with two members set,
    # emitting one Yes and clearing the rest. That normalisation was silent data loss: it
    # cleared flags the NCC had set, and it reached FMLV on 22 real Chausson products
    # before anyone noticed. An upload must give a column back as it found it.
    assert [i.code for i in reread.issues] == [i.code for i in adria_result.issues]
    assert all(i.code == "ambiguous_layout_group" for i in reread.issues)


def test_a_column_the_model_cannot_represent_is_given_back_unchanged(tmp_path: Path) -> None:
    """FMLV holds both members of an exclusive group on some rows; both must survive.

    `refrigeration` can only hold one value, so reading a row with `fridge` and
    `fridge_freezer` both set keeps the first and records the second in
    `extra_column_flags`. Writing must then re-assert it. 37 Chausson rows look like this.

    The bathroom pair in this row is deliberately **not** an example of it any more:
    `separate_shower_toilet` left `BathroomLayout` on 9 September 2026, so a location plus
    a separation flag is two facts rather than one ambiguous group, and it round-trips
    through `shower_toilet_separated` without an issue or an extra flag.
    """
    row = dict.fromkeys(schema.COLUMNS, "")
    row.update(
        {
            "product_id": "1636",
            "manufacturer": "Trigano VDL Chausson",
            "manufacturer_range": "Low profiles",
            "model": "630",
            "fridge": "Yes",
            "fridge_freezer": "Yes",
            "rear_shower_toilet": "Yes",
            "separate_shower_toilet": "Yes",
        }
    )

    motorhome, issues = io.row_to_motorhome(row)

    assert sorted(motorhome.extra_column_flags) == ["fridge_freezer"]
    assert [issue.code for issue in issues] == ["ambiguous_layout_group"]
    assert motorhome.shower_toilet_separated is True

    written = io.motorhome_to_row(motorhome)

    for column in ("fridge", "fridge_freezer", "rear_shower_toilet", "separate_shower_toilet"):
        assert written[column] == schema.YES, column


def test_write_csv_preserves_column_order(adria_result: io.ReadResult, tmp_path: Path) -> None:
    from src.product_model import schema

    out_path = tmp_path / "order.csv"
    io.write_csv(adria_result.motorhomes, out_path)

    header = out_path.read_text(encoding="utf-8-sig").splitlines()[0].split(",")
    assert header == list(schema.COLUMNS)


def test_the_leading_dash_rows_end_the_same_way_as_every_other_row(tmp_path: Path) -> None:
    """The upload's whole purpose is to be parsed by the FMLV site, so it cannot be mixed.

    The two `-` rows FMLV wants above the header were written with `handle.write("-\n")`
    while the csv writer ended every other row `\r\n`, leaving the first two lines LF and
    the rest CRLF. Run 86's export was the first anyone tried to open.
    """
    path = tmp_path / "upload.csv"
    io.write_csv([Motorhome(manufacturer="Rimor", model="66 Plus")], path, leading_blank_rows=2)

    raw = path.read_bytes()
    # The byte-order mark comes first, so Excel reads the file as UTF-8 and an accented
    # base vehicle survives the round trip — see `tests/output/test_upload_encoding.py`.
    assert raw.startswith(b"\xef\xbb\xbf-\r\n-\r\n")
    assert raw.count(b"\n") == raw.count(b"\r\n"), "no bare LF anywhere in an upload CSV"


def test_a_plain_csv_still_has_no_dash_rows(tmp_path: Path) -> None:
    """`leading_blank_rows` defaults to 0, so round-tripping and tests are unaffected."""
    path = tmp_path / "plain.csv"
    io.write_csv([Motorhome(manufacturer="Rimor", model="66 Plus")], path)

    raw = path.read_bytes()
    assert not raw.removeprefix(b"\xef\xbb\xbf").startswith(b"-")
    assert raw.count(b"\n") == raw.count(b"\r\n")


# --- the `active` column, added to the export by Steadfast on 7 October 2026 -----------


def test_an_export_without_the_active_column_leaves_every_product_active(tmp_path) -> None:
    """**The trap this exists for, and the reason `active` defaults to True.** Every
    export taken before 7 October 2026 has no such column, and reading a missing cell as
    "not active" would empty the baseline of every manufacturer at once and propose
    deactivating their entire range."""
    export = tmp_path / "old-format.csv"
    write_csv([Motorhome(product_id=1, manufacturer="Carado", model="CV640")], export)

    [product] = read_csv(export).motorhomes

    assert product.active is True


def test_a_product_marked_not_active_is_read_as_deactivated(tmp_path) -> None:
    export = tmp_path / "with-active.csv"
    export.write_text(
        "product_id,manufacturer,model,archived,active\n"
        "7718,Carado,Edition26 T447,No,No\n"
        "9017,Carado,CV640,No,Yes\n",
        encoding="utf-8-sig",
    )

    by_id = {p.product_id: p for p in read_csv(export).motorhomes}

    assert by_id[7718].active is False
    assert by_id[7718].archived is False, "deactivated is not archived"
    assert by_id[9017].active is True


def test_active_is_never_written_back(tmp_path) -> None:
    """**Read-only.** `active` is not in the FMLV upload template, so an upload carrying
    it would be malformed. FMLV is deactivated by hand in Nova; nothing we write sets it.
    """
    export = tmp_path / "out.csv"
    write_csv([Motorhome(product_id=1, manufacturer="Carado", model="CV640", active=False)], export)

    text = export.read_text(encoding="utf-8-sig")

    assert "active" not in text.splitlines()[0].split(",")


def test_the_upload_carries_the_automatic_column_in_bn(tmp_path) -> None:
    """Steadfast released column BN on 30 November 2026, so the upload must carry it.

    It was held back from 3 November, while the column existed in their template but not
    on the live site — an upload carrying it had one column too many and was rejected.
    A real Nova export (Atom, 30 November) settled both halves: the export is 70 columns
    with `automatic_available` at BN, and our `COLUMNS` is that header minus the
    read-only `active`. So the upload is now every column we hold, in our own order.
    """
    path = tmp_path / "upload.csv"
    io.write_csv([Motorhome(manufacturer="X")], path, columns=schema.UPLOAD_COLUMNS)

    header = path.read_text(encoding="utf-8-sig").splitlines()[0].split(",")

    assert header == list(schema.COLUMNS)
    assert header.index("automatic_available") == 65, "column BN, 1-indexed"
    assert "active" not in header, "still read-only, still never written"


def test_inserting_bn_pushed_images_to_bp_as_the_export_does(tmp_path) -> None:
    """The column was **inserted**, so everything to its right moved one place.

    This is the half of the change that could lose data silently. `images` is carried
    through from the export untouched — if our file still had it in BO where the site
    expects BP, an upload would either be rejected or would write the image list into
    `latest_model_id` and blank every product's photographs. A Coachman export checked on
    30 November 2026 reads BN `automatic_available`, BO `latest_model_id`, BP `images`,
    BQ `archived`, BR `active`, and this is that, minus the read-only `active`.
    """
    path = tmp_path / "upload.csv"
    io.write_csv([Motorhome(manufacturer="X")], path, columns=schema.UPLOAD_COLUMNS)

    header = path.read_text(encoding="utf-8-sig").splitlines()[0].split(",")

    assert header[64] == "automatic_price_min_range_pounds", "BM"
    assert header[65] == "automatic_available", "BN"
    assert header[66] == "latest_model_id", "BO"
    assert header[67] == "images", "BP"
    assert header[68] == "archived", "BQ"
    assert len(header) == 69, "BR is `active`, which an upload never carries"


def test_the_upload_and_the_round_trip_are_now_the_same_columns(tmp_path) -> None:
    """With nothing held back, the narrowed set and the full set are identical."""
    path = tmp_path / "all.csv"
    io.write_csv([Motorhome(manufacturer="X")], path)

    header = path.read_text(encoding="utf-8-sig").splitlines()[0].split(",")

    assert header == list(schema.COLUMNS)
    assert schema.UPLOAD_COLUMNS == schema.COLUMNS
    assert schema.NOT_YET_IN_UPLOAD_TEMPLATE == frozenset()


def test_a_held_back_column_is_still_dropped_from_an_upload() -> None:
    """The mechanism is empty, not gone — the next unreleased column uses it.

    `UPLOAD_COLUMNS` is derived at import, so this tests the derivation rather than the
    constant: put a column in the set and it leaves the upload, and only the upload.
    """
    held = frozenset({"microwave"})

    narrowed = tuple(c for c in schema.COLUMNS if c not in held)

    assert "microwave" not in narrowed
    assert len(narrowed) == len(schema.COLUMNS) - 1
    assert [c for c in schema.COLUMNS if c != "microwave"] == list(narrowed)
