"""Whether a model is offered with an automatic gearbox, read from a maker's own spec prose.

`automatic_available` joined the FMLV upload template on 3 November 2026 — column BN,
inserted ahead of `latest_model_id`. The requester's brief, the same day:

    simply if an automatic version is cited in the source website, or the PDF, that we
    enter the value yes, and if it isn't, or it's specifically isn't, then we enter the
    value no […] where you can't tell, you would leave it blank.

So this returns **three states**, and the blank one carries the weight. `True` where an
automatic is cited, `False` where the source rules one out, and `None` — no return at all
— where the page never raises the subject. Most manufacturers' pages never do.

This lives beside `habitation` rather than inside it because a gearbox is not a
habitation feature: it belongs to the base vehicle, and the vocabulary is the chassis
makers' own. Everything else about the two modules is the same, including the two rules
that matter most:

* **Only ever assert from positive evidence.** Silence is not a negative, exactly as in
  `habitation` and in `docs/adapters/README.md` on unfound figures. Writing `No` wherever
  a site says nothing would put a negative on roughly sixty brands on the strength of
  nobody having looked — and FMLV's own data argues against it: Rimor's first export under
  the new template carries `Yes` on all 39 rows and `No` on none.

* **An option still counts.** This is where it parts company with `habitation`, and the
  difference is not a detail. Every other field that module reads is wrong if it reports a
  paid extra as fitted, so `_OPTION` filters those lines out before anything sees them.
  Here the paid extra *is* the answer: an automatic is a factory option on almost every
  Ducato ever bodied, and the question asked is whether one can be had, not what is fitted
  to the base price. Lines this module reads are therefore deliberately **unfiltered**.

**`automatic` on its own is worthless** and the regexes never use it. A motorhome
specification is full of the word: automatic energy selection on a Dometic fridge,
automatic ignition on a hob, automatic gas changeover, automatic levelling jacks, an
automatic satellite dish, automatic headlights, automatic air conditioning. Every pattern
below therefore demands either a gearbox word beside it or a chassis maker's trade name
for one, which is the whole reason this is a vocabulary and not a keyword search.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

#: A chassis maker's own name for its automatic. These need no gearbox word beside them —
#: the name *is* the claim — and a brochure very often prints nothing else.
#:
#: Collected from the base vehicles this project actually meets: Fiat's `Comfort-Matic`
#: and the ZF nine-speed that replaced it, IVECO's `Hi-Matic`, Mercedes' `7G-Tronic` and
#: `9G-Tronic`, Ford's `PowerShift` and `SelectShift`, VW's `DSG`, and Peugeot/Citroën's
#: `EAT8`.
#:
#: **`EAT8` is matched without a space on purpose.** Allowing one would make `eat 6` a
#: match, and "a dinette to eat 6" is ordinary copy on a floorplan page.
_TRADE_NAME = (
    r"\bcomfort\s?-?\s?matic\b|\bhi\s?-?\s?matic\b"
    r"|\b[79]\s?g\s?-?\s?tronic\b|\bpowershift\b|\bselect\s?shift\b"
    r"|\beat[68]\b|\btiptronic\b|\bdsg\b"
)

#: The gearbox itself, named as automatic. Each alternative pins the word `automatic` to a
#: transmission word or a speed count, so the fridge and the hob cannot reach it.
_AUTOMATIC_BOX = (
    r"\bautomatic\s+(?:gear\s?box|transmission|gears)\b"
    r"|\b(?:gear\s?box|transmission)\s*[:\-]?\s*automatic\b"
    r"|\bauto(?:matic)?\s+gear\s?box\b"
    r"|\b\d+\s?-?\s?speed\s+automatic\b"
    r"|\bautomatic\s+\d+\s?-?\s?speed\b"
    r"|\bautomated\s+manual\b|\btorque\s+converter\b"
)

#: The same claim in the languages this project's sources are actually written in — Pilote,
#: Rapido, Fleurette, Joa and Globe-Traveller all publish in French, and the German and
#: Italian makers' English pages sometimes leave the term untranslated.
_AUTOMATIC_FOREIGN = (
    r"\bbo[iî]te\s+automatique\b|\btransmission\s+automatique\b"
    r"|\bautomatikgetriebe\b|\bcambio\s+automatico\b"
)

#: How a price list's base-vehicle column states the gearbox:
#:
#:     Delaware   Fiat Ducato 180bhp (automatic)   4,500kg   8.07m (26'4")
#:
#: This is the **strongest** form of the claim in the whole vocabulary — a parenthesised
#: gearbox beside the engine is what the vehicle is built with, not what can be ordered —
#: and until 16 December 2026 it was the one form that read as silence. Auto-Trail print
#: their Frontier and Grande Frontier exactly like this, and nothing on that page says
#: `gearbox` at all.
#:
#: **Anchored to the power figure on purpose.** A bare `(automatic)` turns up beside
#: fridges, awnings and satellite dishes in the same documents; `180bhp (automatic)`
#: cannot be any of them. A trim or capacity word may sit in between
#: (`2.2 180bhp (8-speed automatic)`), so the bracket is read to its close — but the gap
#: may not cross an opening bracket, which keeps `140bhp (manual) ... (20'9")` from
#: reaching past the gearbox it actually names.
_AUTOMATIC_ENGINE_COLUMN = r"\b\d{2,4}\s?(?:bhp|hp|ps|kw)\b[^(\n]{0,24}\([^)\n]*\bautomatic\b"

#: An engine variant named as automatic, with **no gearbox word anywhere on the line**:
#:
#:     Standard engine 140BHP
#:     140 manual    - Max. Torque 350Nm   Included
#:     140 automatic - Max. Torque 380Nm   Cost option
#:     180 automatic - Max. Torque 450Nm   Cost option
#:
#: That is Auto-Trail's Peugeot technical specification, and it is why the Adventure
#: reached review on 16 December 2026 with the field blank while the other six Auto-Trail
#: ranges carried `Yes`. Their Fiat documents write `Fiat 8 speed automatic gearbox`,
#: which this vocabulary has always read. Nothing was wrong with the adapter and nothing
#: was missing from the source: two chassis makers' documents say the same thing, and we
#: knew only one of the two house styles.
#:
#: **A bare number beside `automatic` is not enough** — `3,650kg automatic` appears four
#: lines further down the same table, on the axle loadings. So the power figure has to
#: prove itself, in one of the two ways these documents offer:
#:
#: * a unit on the number — `140bhp automatic`; or
#: * a torque figure on the same line — `140 automatic - Max. Torque 380Nm`. Nothing but
#:   an engine is quoted in Nm, which makes it as good as the unit.
#:
#: The axle line satisfies neither: `kg` breaks the first, and it quotes no torque.
_AUTOMATIC_ENGINE_VARIANT = (
    r"\b\d{2,4}\s?(?:bhp|hp|ps|kw)\s*[\W]{0,3}\s*automatic\b"
    r"|\b\d{2,4}\s+automatic\b[^\n]{0,60}?\b\d{2,4}\s?Nm\b"
)

_AUTOMATIC = re.compile(
    f"{_AUTOMATIC_BOX}|{_AUTOMATIC_FOREIGN}|{_TRADE_NAME}"
    f"|{_AUTOMATIC_ENGINE_COLUMN}|{_AUTOMATIC_ENGINE_VARIANT}",
    re.I,
)

#: A source settling the question the other way. Rare — most pages simply say nothing, and
#: that is `None`, not this — so every alternative here is an explicit denial rather than
#: an inference.
#:
#: **"6-speed manual" is deliberately not here.** Naming the standard gearbox says nothing
#: about what the options list offers, and almost every chassis in FMLV is a manual as
#: standard with an automatic available. Reading it as a denial would turn the commonest
#: sentence in the industry into a wrong `No`.
_NO_AUTOMATIC = re.compile(
    r"\bno\s+automatic\s+(?:gear\s?box|transmission|option|version)?\b"
    r"|\bautomatic\s*(?:gear\s?box|transmission)?\s*(?:is\s+)?(?:not\s+available|unavailable)\b"
    r"|\bnot\s+available\s+(?:as|with|in|on)\s+(?:an?\s+)?automatic\b"
    r"|\bmanual\s+(?:gear\s?box|transmission)\s+only\b"
    r"|\bmanual\s+only\b"
    r"|\bonly\s+available\s+(?:as|with)\s+(?:a\s+)?manual\b",
    re.I,
)

#: The `Tags` and `Categories` metadata lines, which repeat words out of context. Same
#: exclusion `habitation` makes, for the same reason.
_METADATA = re.compile(r"^\s*(tags|categories)\b", re.I)

#: A line that asserts an automatic **and** carries a qualifier. It is still a `Yes` — the
#: gearbox is named, so one exists — but it is the worst line in the document to quote at
#: a reviewer, and until 16 December 2026 it was the line they got.
#:
#: Auto-Trail's Adventure page is the case that found this. Its footnote,
#: `*Adventure 64 is not available with a 180bhp 8-speed automatic gearbox`, sits above
#: the options table that prices the 140bhp automatic the 64 *can* have. Both lines
#: assert, and the footnote comes first, so the reviewer was shown "An automatic version
#: is offered: ... is not available with ...". That reads as a contradiction and invites
#: the rejection of a correct value.
#:
#: This never changes a verdict. A whole-line denial is still matched first and across
#: every line by `_NO_AUTOMATIC`; this only chooses between lines that already agree.
_HEDGED = re.compile(r"\bnot\b|\bunavailable\b|\bexcept\b|\bunless\b", re.I)


def _candidates(lines: Iterable[str]) -> list[str]:
    """Every line worth reading — collapsed whitespace, metadata dropped, options kept."""
    cleaned = (" ".join(str(line).split()) for line in lines)
    return [line for line in cleaned if line and not _METADATA.match(line)]


def automatic_available_from(lines: Iterable[str]) -> tuple[bool, str] | None:
    """`(available, the line that said so)`, or `None` where the source never says.

    A denial is looked for **first and across every line**, so that "automatic gearbox not
    available on this layout" is read as the `No` it is rather than matched as a `Yes` by
    the words it contains.

    Where several lines assert, the one quoted back is the plainest of them — see
    `_HEDGED`. The verdict never depends on that choice; only what a reviewer reads does.
    """
    candidates = _candidates(lines)
    for line in candidates:
        if _NO_AUTOMATIC.search(line):
            return False, line
    asserting = [line for line in candidates if _AUTOMATIC.search(line)]
    if not asserting:
        return None
    # The verdict is settled by here; this only picks which line goes in front of a
    # reviewer. A plain statement is worth more than a footnote qualifying another
    # model — see `_HEDGED`.
    for line in asserting:
        if not _HEDGED.search(line):
            return True, line
    return True, asserting[0]


#: Everything that is not prose: scripts, styles, and the no-script fallback.
_NOT_PROSE = re.compile(r"(?is)<(script|style|noscript)\b.*?</\1>")

#: The tags that end a line of displayed text. Splitting on these keeps a gearbox out of
#: the sentence that follows it in the markup.
_LINE_BREAK = re.compile(r"(?is)<br\s*/?>|</(?:p|div|li|tr|h[1-6]|td|th|ul|ol|span)>")

_TAG = re.compile(r"<[^>]+>")


def lines_from_page(page: str) -> list[str]:
    """Every line of displayed text on an HTML page, for the gearbox vocabulary to read.

    **Deliberately the whole page, not the habitation lines.** The two live in different
    places and assuming otherwise gets nothing: Globe-Traveller print `Automatic gearbox`
    twelve times on a model page and not once in the specification table that
    `habitation_lines` reads, because the gearbox belongs to the base vehicle and the
    table describes the conversion. Across the 551 snapshots this vocabulary was built
    against, the wording turned up in an options list, a chassis paragraph, a marketing
    sentence and a technical table in roughly equal measure.

    Reading the whole page is only safe because the vocabulary is narrow — see this
    module's docstring on why `automatic` alone is never matched. A page-wide search for
    that word would be useless; a page-wide search for `8-speed automatic` is not.
    """
    text = _NOT_PROSE.sub(" ", page)
    return _candidates(_TAG.sub(" ", chunk) for chunk in _LINE_BREAK.split(text))


def provenance_note(found: tuple[bool, str]) -> str:
    """The sentence a reviewer reads beside the field, with the maker's line quoted.

    One wording for every adapter, so a reviewer who has accepted this field on one brand
    recognises it on the next and does not have to work out whether a differently-phrased
    note means something different.
    """
    available, line = found
    lead = (
        "An automatic version is offered"
        if available
        else "An automatic version is ruled out"
    )
    return f"{lead}: {line}"
