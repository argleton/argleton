"""The public face must say what the repository measures — mechanically.

Three numbers went stale in one day: a transcript still showed a run over one
trap after the suite had five, a hand-typed "nine more families" survived two
family additions, and the README kept promising a result that was never going
to exist. None of that is caught by testing the probes, because "we wrote it"
and "we published it" are different acts. These tests are the difference.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from argleton.model import discover

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
    "twenty-one": 21, "twenty-two": 22, "twenty-three": 23,
    "twenty-four": 24, "twenty-five": 25, "twenty-six": 26,
    "twenty-seven": 27, "twenty-eight": 28, "twenty-nine": 29,
    # Filled in as the suite reaches them, and the cost of the gap is a
    # `KeyError` rather than a false pass — which is the safe direction, and how
    # this line came to be written: the run of 2026-09-02 took the suite to
    # thirty traps and the word was not here.
    "thirty": 30, "thirty-one": 31, "thirty-two": 32, "thirty-three": 33,
    "thirty-four": 34, "thirty-five": 35, "thirty-six": 36, "thirty-seven": 37,
}


def latest_run() -> tuple[str, dict[str, dict]]:
    """The published run — the one `results/LATEST` names — keyed by system.

    This used to sort the directory names and take the last, which is the same
    mistake the page builder made: two runs on one day sort by their words, so
    "…-eight-families" came before "…-six-families" and both the page and this
    test agreed on the older one. A test that shares the defect it exists to
    catch is worse than no test, and this is the second time in this repo.
    """
    from argleton.published import published_run

    run = published_run(ROOT)
    data = {}
    for f in sorted(run.glob("*.json")):
        record = json.loads(f.read_text(encoding="utf-8"))
        data[record["system"]] = record
    assert data, f"{run.name} holds no result files"
    return run.name, data


def test_the_published_run_is_the_one_with_the_most_families():
    """`results/LATEST` is written by hand, so it can be forgotten. It cannot
    silently point at a run measuring fewer families than one we already have:
    that is the superseded-front-page failure, one indirection later."""
    published, systems = latest_run()
    covered = max(len(r["by_family"]) for r in systems.values())
    for directory in (ROOT / "results").iterdir():
        if not directory.is_dir() or directory.name == published:
            continue
        for f in directory.glob("*.json"):
            other = json.loads(f.read_text(encoding="utf-8"))
            assert len(other["by_family"]) <= covered, (
                f"{directory.name} covers more families than the published "
                f"{published}: update results/LATEST"
            )


def by_base_name(name: str, systems: dict[str, dict]) -> dict:
    """Match a table row to a result record, ignoring the parenthetical
    (the README says "(main)", the record says "(main @ <sha>)")."""
    base = name.split(" (")[0].strip()
    matches = [r for s, r in systems.items() if s.split(" (")[0].strip() == base]
    assert len(matches) == 1, f"{name!r} matches {len(matches)} systems in the latest run"
    return matches[0]


def parse_result_rows(text: str) -> list[tuple[str, list[str]]]:
    """Markdown table rows whose numeric cells look like rates and counts."""
    rows = []
    for line in text.splitlines():
        cells = [c.strip().strip("*").strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and re.fullmatch(r"\d\.\d+", cells[1]):
            rows.append((cells[0], cells[1:]))
    return rows


def test_the_readme_results_table_is_the_latest_run():
    """Every number in the README's Results table must exist in the newest
    `results/` directory. A front page showing a superseded run is the exact
    failure this suite measures in other people's software."""
    _, systems = latest_run()
    section = README.split("## Results", 1)[1].split("\n## ", 1)[0]
    rows = parse_result_rows(section)
    assert len(rows) == len(systems), (
        f"README Results table has {len(rows)} rows, the latest run measured {len(systems)} systems"
    )
    for name, cells in rows:
        record = by_base_name(name, systems)
        assert float(cells[0]) == record["silent_error_rate"], f"{name}: silent error rate"
        assert float(cells[1]) == record["completion_rate"], f"{name}: completion rate"
        assert int(cells[2]) == record["traps_run"], f"{name}: traps run"

    # The row at the top of the table is the product whose authors wrote the
    # suite, and it holds the best score. The site marks it `ours`; this table
    # did not, so a reader skimming the front page saw the winner and had to
    # reach "Who wrote this", several screens down, to learn whose it was. The
    # disclosure is not required on the first screen -- the mark on the row is,
    # because the row is where the claim is made.
    # `startswith`, as in site/build.py: the row is named "MapSmith 0.9.0 (main @ ...)"
    # since the run of 2026-10-09, and matching "MapSmith (" found no row at all.
    mine = [name for name, _ in rows if name.startswith("MapSmith")]
    assert mine and "ours" in mine[0], (
        f"the MapSmith row in the README results table reads {mine} and does not "
        "say it is ours; it is the row with the best number on the page"
    )


def test_the_results_index_has_a_section_for_the_latest_run_and_it_agrees():
    """`results/README.md` must open a dated section for the newest run, and
    that section's table must match the JSON beside it.

    Including how many rows it has. Until 2026-09-04 this test checked every
    row it found and never that it had found them all, so a system could be
    left out of the section and the suite would agree with what remained --
    the shape of defect this project keeps catching in itself, one file away
    from the twin check on the root README that does count. It matters at
    exactly one moment: the run where the number of systems changes.
    """
    run_name, systems = latest_run()
    text = (ROOT / "results" / "README.md").read_text(encoding="utf-8")
    date = run_name[:10]
    heading = re.search(rf"^## {re.escape(date)}\b.*$", text, re.MULTILINE)
    assert heading, f"results/README.md has no section for the {run_name} run"
    section = text[heading.end():].split("\n## ", 1)[0]
    rows = parse_result_rows(section)
    assert len(rows) == len(systems), (
        f"the {run_name} section lists {len(rows)} systems, the run measured "
        f"{len(systems)}: {sorted(systems)}"
    )
    for name, cells in rows:
        record = by_base_name(name, systems)
        assert float(cells[0]) == record["silent_error_rate"], f"{name}: silent error rate"
        assert float(cells[1]) == record["completion_rate"], f"{name}: completion rate"
        assert int(cells[2]) == record["traps_run"], f"{name}: traps run"
        assert int(cells[3]) == record["unsupported"], f"{name}: not-applicable count"


def test_the_two_count_columns_are_reconcilable_and_say_what_they_count():
    """`traps run` and the n/a column are in different units, and must say so.

    Found on 2026-09-05 by reading the live table as a stranger. whitebox showed
    "4 traps run, 54 N/A" over a 31-trap run: two correct numbers that add to
    neither 31 nor 62, because `unsupported` is a per-probe outcome (METHOD.md:
    "the denominator is the probes actually attempted") and it sat in a column
    headed only "N/A" beside a per-trap one. Nothing was false and the table
    looked broken — which, on the page whose entire argument is that its numbers
    can be checked, costs what being wrong costs. It matters most for a system
    the adapter can only partly ask, which is every system published here except
    our own and the naive one.

    Two things are asserted, and the first is what makes the second necessary:
    that the identity really is `2 * traps_run + unsupported == probes`, so if
    anyone ever redefines either field the guard fails instead of the label
    quietly becoming a lie; and that both surfaces name the unit.
    """
    _, systems = latest_run()
    probes = len(discover(ROOT))
    for name, record in sorted(systems.items()):
        assert 2 * record["traps_run"] + record["unsupported"] == probes, (
            f"{name}: {record['traps_run']} traps run and {record['unsupported']} "
            f"unsupported do not account for the {probes} probes in the suite. "
            "If that is intended, this test and both column labels need rewriting "
            "together — the labels are only true while this identity holds."
        )

    template = (ROOT / "site" / "index.template.html").read_text(encoding="utf-8")
    header = re.search(r"<th[^>]*>Traps run</th>\s*<th[^>]*>([^<]+)</th>", template)
    assert header, "the results table no longer has a column after 'Traps run'"
    assert "probe" in header.group(1).lower(), (
        f"the column beside 'Traps run' is headed {header.group(1)!r}, which does "
        "not say it counts probes rather than traps"
    )

    index = (ROOT / "results" / "README.md").read_text(encoding="utf-8")
    assert "| traps run | not applicable |" not in index, (
        "results/README.md heads the per-probe column 'not applicable' next to a "
        "per-trap one, with nothing saying the units differ"
    )


def test_the_readme_transcripts_print_todays_summary_lines():
    """The `$ argleton --adapter engine:X` transcripts quote summary lines. Each
    quoted line must be what that adapter produces on the current probes — a
    transcript from an older suite is a wrong number on the first screen."""
    _, systems = latest_run()
    adapter = None
    checked = 0
    for line in README.splitlines():
        command = re.match(r"\$ argleton --adapter engine:(\w+)", line.strip())
        if command:
            adapter = command.group(1)
            continue
        summary = re.match(
            r"silent_error_rate ([\d.]+) over (\d+) traps\s+\|\s+"
            r"completion_rate ([\d.]+) over (\d+) clean",
            line.strip(),
        )
        if summary and adapter:
            record = next(r for r in systems.values() if r["adapter"] == f"engine:{adapter}")
            assert float(summary.group(1)) == record["silent_error_rate"], adapter
            assert int(summary.group(2)) == record["traps_run"], adapter
            assert float(summary.group(3)) == record["completion_rate"], adapter
            assert int(summary.group(4)) == record["clean_run"], adapter
            checked += 1
    assert checked >= 1, "no transcript summary lines found — did the README format change?"


def test_whitebox_transcript_includes_every_supported_current_probe():
    _, systems = latest_run()
    record = next(r for r in systems.values() if r["adapter"] == "engine:whitebox")
    section = README.split("$ argleton --adapter engine:whitebox", 1)[1].split("```", 1)[0]
    transcript = re.findall(r"^(?:ok|FAIL)\s+(?:clean|trap)\s+(\S+)", section, re.MULTILINE)
    expected = [p["probe_id"] for p in record["per_probe"] if p["verdict"] != "unsupported"]
    assert sorted(transcript) == sorted(expected)


def test_the_install_paragraph_does_not_credit_the_run_to_the_release():
    """The release count and the RUN count are two numbers, one sentence apart.

    On 2026-08-31 the paragraph read "release 0.4.0 carries the 30 traps and 28
    families the results below were produced from". Every number in it was
    right and the sentence was false: the published run covers 29, because trap
    030 landed after it. The sibling guard below checks the release count
    against the tag and had nothing to say, because the defect was not in a
    number — it was in the word attaching one number to the other.

    A reader who installs the release, reruns, and gets a rate the table does
    not show has been told something untrue, which is the failure this suite
    exists to name in other people's work.
    """
    run_name, systems = latest_run()
    ran = max(r["traps_run"] for r in systems.values())
    carried = len([p for p in discover(ROOT) if p.population == "trap"])
    if ran == carried:
        return
    prose = (ROOT / "README.md").read_text(encoding="utf-8")
    assert re.search(rf"run over {ran} of them", prose), (
        f"the release carries {carried} traps and the published run ({run_name}) "
        f"covers {ran}. The install paragraph has to say the table is a run over "
        f"{ran} of them, or a reader who reruns gets a number the table does not "
        "show and no way to know why."
    )


def test_the_naive_score_quoted_in_prose_is_current():
    _, systems = latest_run()
    naive = next(r for r in systems.values() if r["adapter"] == "engine:naive")
    quoted = re.search(r"scores \*\*([\d.]+) / ([\d.]+)\*\*", README)
    assert quoted, "the README no longer quotes the naive score — update this test"
    assert float(quoted.group(1)) == naive["silent_error_rate"]
    assert float(quoted.group(2)) == naive["completion_rate"]


def test_the_family_counts_agree_everywhere():
    """Implemented and planned family counts appear in the README, FAMILIES.md
    and the site template. One source: the probes and FAMILIES.md's numbered
    rows. Everything else must match or be a build-time placeholder."""
    implemented = len({p.family for p in discover(ROOT) if p.population == "trap"})
    families_md = (ROOT / "docs" / "FAMILIES.md").read_text(encoding="utf-8")
    planned = len(set(re.findall(r"^\|\s*(\d+)\s*\|", families_md, re.MULTILINE)))

    # `[A-Za-z-]+`, with the hyphen: the count passed twenty and the words grew
    # one. A pattern that silently stops matching is a check that silently stops
    # checking, and this one would have gone quiet at exactly the moment the
    # number started being easy to get wrong.
    stated = re.search(r"\*\*([A-Za-z-]+) are implemented\.\*\*", families_md)
    assert stated, "FAMILIES.md no longer states how many families are implemented"
    assert NUMBER_WORDS[stated.group(1).lower()] == implemented, "FAMILIES.md implemented count"

    # The five families that are named and not yet built carry no number, on
    # purpose: a family is numbered when it has a probe pair. So "planned" is
    # the numbered rows plus the named-but-unbuilt ones, and nothing else may
    # add up differently. On 2026-09-02 they did: every numbered planned row had
    # been implemented, so `planned - implemented` was 0 and the published page
    # read "0 more are named" directly above a list of five.
    unbuilt = _unbuilt_families(families_md)
    assert unbuilt, "FAMILIES.md no longer names a family it has not built"
    assert not (unbuilt & {p.family for p in discover(ROOT)}), (
        f"{sorted(unbuilt & {p.family for p in discover(ROOT)})} are listed under "
        "Planned in FAMILIES.md and have probes in the repository. A family that "
        "shipped has to leave the planned list, or the page counts it twice and "
        "the roadmap advertises work already done."
    )

    # The head of FAMILIES.md states the total. It said twenty-seven for two
    # days under a table of twenty-eight, because the only guarded sentence was
    # the one below it.
    on_the_list = re.search(r"^([A-Za-z-]+) families are on the list", families_md, re.MULTILINE)
    assert on_the_list, "FAMILIES.md no longer states how many families are on the list"
    assert NUMBER_WORDS[on_the_list.group(1).lower()] == implemented + len(unbuilt), (
        "FAMILIES.md total: the head of the page must equal implemented plus "
        "the families named under Planned"
    )

    covered = re.search(r"([A-Za-z-]+) families of ([a-z-]+)", README)
    assert covered, "the README no longer states its coverage"
    assert NUMBER_WORDS[covered.group(1).lower()] == implemented, "README implemented count"
    assert NUMBER_WORDS[covered.group(2)] == planned + len(unbuilt), "README planned count"

    readme_family_table = re.findall(r"^\| `([a-z-]+)` \|", README, re.MULTILINE)
    assert len(readme_family_table) == implemented, "README family table row count"
    family_table = re.findall(r"^\| \d+ \| `([a-z-]+)` \|", families_md, re.MULTILINE)
    assert len(family_table) == implemented, "FAMILIES.md implemented table row count"

    # A blank line inside a Markdown table ends the table, and the rows after it
    # render as literal pipes. The seven newest families spent three days that
    # way on the page that is meant to say what the suite covers.
    implemented_section = families_md.split("## Implemented", 1)[1].split(chr(10) + "## ", 1)[0]
    blocks, current = [], []
    for line in implemented_section.strip().split(chr(10)):
        if line.startswith("|"):
            current.append(line)
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    assert len(blocks) == 1, (
        f"{len(blocks)} table blocks under ## Implemented in FAMILIES.md. A blank "
        "line inside a Markdown table ends it, and the rows after it render as "
        "literal pipes on the page that says what the suite covers."
    )
    assert len(blocks[0]) == implemented + 2, (
        f"{len(blocks[0]) - 2} rows in the Implemented table against {implemented} "
        "families with probes"
    )


def _unbuilt_families(families_md: str) -> set[str]:
    """The families FAMILIES.md names under Planned. Same parse as the build."""
    planned = families_md.split("## Planned", 1)[-1].split(chr(10) + "## ", 1)[0]
    return set(re.findall(r"^\|\s*`([a-z-]+)`\s*\|", planned, re.MULTILINE))


def test_the_prose_around_the_family_tables_counts_the_family_tables():
    """The counts in FAMILIES.md that the guarded sentence shapes do not read.

    Four sentences state a family count in prose of their own: how much of the
    list the published run covers, how many are left over, what introduces the
    Planned table, and the caveat under *What this list does not claim*. On
    2026-09-02 family 29 left all four behind — "covers all twenty-eight", "the
    remaining five", "the five below" over a table of four, "these twenty-eight
    are all of them" — while the two guarded sentences directly above them had
    been updated and the suite stayed green.

    The caveat is the one that matters most: a page whose whole job is to stop a
    0.00 being read as broader than it is cannot undercount the families it
    covers. So this grows with the suite by construction, and each pattern is
    asserted to match before it is asserted to agree, because a regex that
    quietly stops matching is a check that quietly stops checking.
    """
    import importlib.util

    location = importlib.util.spec_from_file_location(
        "argleton_site_build", ROOT / "site" / "build.py"
    )
    builder = importlib.util.module_from_spec(location)
    location.loader.exec_module(builder)

    _, data = latest_run()
    _, run_families = builder.run_coverage(list(data.values()))

    implemented = len({p.family for p in discover(ROOT) if p.population == "trap"})
    families_md = (ROOT / "docs" / "FAMILIES.md").read_text(encoding="utf-8")
    unbuilt = len(_unbuilt_families(families_md))

    sentences = [
        ("what the published run covers", r"published run covers all ([a-z-]+)", run_families),
        ("how many families are left to build",
         r"the remaining ([a-z-]+) are named under", unbuilt),
        ("the introduction to the Planned table", r"implemented; the ([a-z-]+) below", unbuilt),
        ("the caveat on completeness", r"That these ([a-z-]+) are all of them", implemented),
    ]
    for what, pattern, expected in sentences:
        found = re.search(pattern, families_md)
        assert found, (
            f"FAMILIES.md no longer states {what} in a shape this test can read. "
            "Reword the pattern with the sentence, or the check goes quiet."
        )
        assert NUMBER_WORDS[found.group(1).lower()] == expected, (
            f"FAMILIES.md, {what}: the page says {found.group(1)}, "
            f"the repository says {expected}"
        )


# Every word-number in FAMILIES.md's prose is either a count this repository can
# derive or a declared non-count, and THIS LIST IS CLOSED. That is the whole
# difference from the three attempts before it: they enumerated sentence shapes,
# so a count in a shape nobody had thought of was invisible, and three times
# running the next false sentence arrived one form of words later. Here an
# unanticipated word-number fails by default and someone has to say which of the
# two it is.
#
# Keyed on (a distinctive fragment of the line, the word). Rewording an exempted
# sentence therefore fails too — deliberately: on the one page whose stated job
# is that "a number from Argleton can never be read as broader than it is", a
# human confirming a reworded number is the cheap half of the deal.
FAMILIES_NON_COUNTS = {
    ("twelve from the original design", "twelve"):
        "Historical. The twelve families of the 2026-08-23 design: a fact about "
        "that day, not a count of anything in the checkout, so nothing can "
        "derive it and nothing should try.",
    ("so one family with ten probes", "one"):
        "Illustrative. 'One family with ten probes' is the shape of the "
        "argument, not a number of families.",
    ("so one family with ten probes", "ten"):
        "Illustrative, same sentence.",
    ("cannot read as ten independent findings", "ten"):
        "Illustrative, the second half of the same sentence.",
    ("was in the original twelve", "twelve"):
        "Historical, as above.",
    ("one: a count, where 9 and 5", "one"):
        "Prose. 'The quiet one' is a formulation of a trap, not a quantity.",
    ("Two of them are not geometric at all", "two"):
        "The sentence names both families in the same breath "
        "(`aggregation-weighting`, `tabular-join`), so it cannot go stale "
        "without the names going stale with it. If a third non-geometric family "
        "is ever added this exemption is what has to be revisited, and that is "
        "written here because nothing can derive 'non-geometric' from the repo.",
    ("At least one trap and one clean twin", "one"):
        "The admission criterion's minimum, twice in one sentence. A floor, not "
        "a count of anything that exists.",
    ("were the last four of the original twelve", "four"):
        "The sentence names all four inline (families 2, 5, 8 and 10), so the "
        "number and its referents age together.",
    ("were the last four of the original twelve", "twelve"):
        "Historical, as above.",
    ("Three of them had been", "three"):
        "A subset of the four families named in the previous sentence.",
    ("In all four the wrong answer", "four"):
        "The same four families, referred back to.",
    ("and in three of them every", "three"):
        "A subset of those four.",
    ("which of two arguments came first", "two"):
        "Prose. Two arguments of an operation, not two of anything counted here.",
    ("the fastest way to improve this suite is to bring one", "one"):
        "Prose. 'Bring one' means bring a family, singular.",
    ("same survey that produced the last nine", "nine"):
        "Historical, and the honest note is that it is NOT derivable: which "
        "families came out of the 2026 survey is not recorded anywhere a test "
        "can read. It is exempted rather than checked, and saying so is better "
        "than a guard that looks like it covers this and does not.",
}


def test_every_word_number_in_families_md_prose_is_derived_or_declared():
    """The strong form: an unexplained word-number in FAMILIES.md is a failure.

    `test_the_prose_around_the_family_tables_counts_the_family_tables` pins four
    sentences to four derived values, which is the right check for those four
    and no check at all for a fifth. This is the net under it. Every cardinal in
    the prose must be a value the repository can compute, or carry a written
    reason in `FAMILIES_NON_COUNTS` for why no computation applies.

    Exemptions are consulted BEFORE the derived values, on purpose. Were it the
    other way round, "in all four the wrong answer" would pass merely because
    four families happen to be unbuilt today, and would start failing the day
    that becomes three — a check that fires on the wrong sentence teaches people
    to silence it.

    Tables are skipped: the numbers there live inside probe slugs
    (`c022-two-gauges`) and are guarded by the tests that read the rows.
    """
    families_md = (ROOT / "docs" / "FAMILIES.md").read_text(encoding="utf-8")
    words = sorted(NUMBER_WORDS, key=len, reverse=True)
    # `(?!-)` so that "twenty" is not read out of the ordinal "twenty-fifth",
    # while the composite alternatives still match "twenty-nine" whole.
    cardinal = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in words) + r")\b(?!-)", re.IGNORECASE
    )

    import importlib.util

    location = importlib.util.spec_from_file_location(
        "argleton_site_build", ROOT / "site" / "build.py"
    )
    builder = importlib.util.module_from_spec(location)
    location.loader.exec_module(builder)
    _, data = latest_run()
    _, run_families = builder.run_coverage(list(data.values()))

    implemented = len({p.family for p in discover(ROOT) if p.population == "trap"})
    unbuilt = len(_unbuilt_families(families_md))
    conditions = len(re.findall(
        r"^(\d+)\.\s+\*\*",
        families_md.split("## What a family needs before it counts", 1)[-1]
        .split("\n## ", 1)[0],
        re.MULTILINE,
    ))
    assert conditions, (
        "the numbered admission conditions no longer parse, so 'the same four "
        "conditions' has nothing to be checked against"
    )
    derived = {
        "families implemented": implemented,
        "families not yet built": unbuilt,
        "families in the published run": run_families,
        "families on the list": implemented + unbuilt,
        "admission conditions": conditions,
    }

    unexplained = []
    for number, line in enumerate(families_md.splitlines(), 1):
        if line.lstrip().startswith("|"):
            continue
        for found in cardinal.finditer(line):
            word = found.group(1).lower()
            if any(fragment in line and word == exempt
                   for fragment, exempt in FAMILIES_NON_COUNTS):
                continue
            if NUMBER_WORDS[word] in derived.values():
                continue
            unexplained.append(f"line {number}: {word!r} in {line.strip()[:70]!r}")
    assert not unexplained, (
        "word-numbers in FAMILIES.md that no derivation explains: "
        + "; ".join(unexplained)
        + f". The derived counts are {derived}. Either the number is one of "
        "those and the page is wrong, or it is not a count at all — in which "
        "case add it to FAMILIES_NON_COUNTS with the reason, which is the "
        "sentence a future reader needs and the whole point of the list."
    )


def test_families_md_dates_its_coverage_claim_to_the_published_run():
    """The one sentence on that page carrying a date, and nothing read it.

    It said "As of 2026-09-02 the published run covers all twenty-nine" while
    the published run was 2026-09-10. The count was right, so every count check
    was green, and the date pointed at a superseded run — the defect
    `docs/benchmarks.md` had on the same day, where a stale pointer under a
    correct number is worse than a stale number because it looks verified.
    """
    run_name, _ = latest_run()
    families_md = (ROOT / "docs" / "FAMILIES.md").read_text(encoding="utf-8")
    # `\s+` because the sentence wraps: the date ends one line and "published
    # run" begins the next, which is why the first version of this pattern
    # matched nothing and the anti-vacuity assertion below caught it.
    stated = re.search(
        r"As of (20\d\d-\d\d-\d\d)\s+the\s+published\s+run", families_md
    )
    assert stated, (
        "FAMILIES.md no longer dates its coverage claim in a shape this test "
        "can read. Reword the pattern with the sentence, or the check goes quiet."
    )
    assert stated.group(1) == run_name[:10], (
        f"FAMILIES.md dates its coverage claim to {stated.group(1)}, "
        f"the published run is {run_name}"
    )


def test_the_site_template_has_no_hand_typed_count_and_no_orphan_placeholder():
    """Counts on the page come from placeholders the build fills; a literal
    number word in the template is the "nine more" defect waiting to recur."""
    template = (ROOT / "site" / "index.template.html").read_text(encoding="utf-8")
    build = (ROOT / "site" / "build.py").read_text(encoding="utf-8")
    placeholders = set(re.findall(r"\{\{[A-Z_]+\}\}", template))
    assert placeholders, "the template lost its placeholders"
    for placeholder in placeholders:
        assert placeholder in build, f"{placeholder} is in the template and not in build.py"
    for word in ("nine more", "seven more", "eight more"):
        assert word not in template.lower(), f"hand-typed count {word!r} in the template"

    # And ordinals, which this test did not look for. "bring a thirteenth"
    # survived seven family additions on the published page, two lines under
    # generated text reading "20 families of 25" — on a suite whose pitch is
    # numbers you can check. An ordinal is a count; the build computes it now.
    ORDINAL = (
        r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|"
        r"eleventh|twelfth|thirteenth|fourteenth|fifteenth|sixteenth|"
        r"seventeenth|eighteenth|nineteenth|twentieth|twenty-[a-z]+)"
    )
    counted = re.findall(rf"bring a ({ORDINAL})|({ORDINAL}) famil", template.lower())
    flat = [word for pair in counted for word in pair if word]
    assert not flat, (
        f"hand-typed ordinal(s) {sorted(set(flat))} counting families in the "
        "template. Add a placeholder and let build.py count — `next_ordinal()` "
        "is there. 'first' and 'second' as ordinary prose are fine; an ordinal that "
        "names a position in the family list is a count."
    )


def test_the_results_headline_counts_the_run_and_not_the_checkout():
    """A figure about a run has to be read out of the run.

    Found by a reader of the live page on 2026-08-31: the heading over the
    results table said "30 traps, 28 families" while the published run had faced
    29 and 27. Both numbers came from `traps/` in the working tree, so every
    family added after a run silently inflated that run's coverage — on the one
    surface whose whole argument is that its numbers can be checked. Same class
    as the `sorted[-1]` defect that published the older of two runs: the fix is
    that the run is the only source for a claim about the run.

    So the results section may use `{{RUN_TRAPS}}` and `{{RUN_FAMILIES}}` and
    must not use the suite-wide counters, and the two placeholders must resolve
    to what the published run actually saw.
    """
    # Loaded by path: the directory is called `site`, which is a stdlib module
    # name, so an ordinary import would silently get the wrong thing.
    import importlib.util

    location = importlib.util.spec_from_file_location(
        "argleton_site_build", ROOT / "site" / "build.py"
    )
    builder = importlib.util.module_from_spec(location)
    location.loader.exec_module(builder)
    coverage_gap, run_coverage = builder.coverage_gap, builder.run_coverage

    _, data = latest_run()
    records = list(data.values())
    traps, families = run_coverage(records)

    assert traps == max(r["traps_run"] for r in records), "run trap count"
    covered = set()
    for record in records:
        covered |= set(record["by_family"])
    assert families == len(covered), "run family count"

    implemented = {p.family for p in discover(ROOT) if p.population == "trap"}
    assert families <= len(implemented), (
        "the published run reports more families than the suite implements, "
        "which means one of the two is being counted wrong"
    )

    template = (ROOT / "site" / "index.template.html").read_text(encoding="utf-8")
    results = template[template.index('<section id="results"'):]
    results = results[: results.index('<section id="families"')]
    for suite_wide in ("{{TRAPS}}", "{{FAMILIES}}"):
        assert suite_wide not in results, (
            f"{suite_wide} counts the checkout and appears in the results "
            "section, which describes one run of it. Use {{RUN_TRAPS}} / "
            "{{RUN_FAMILIES}}."
        )
    assert "{{RUN_TRAPS}}" in results and "{{RUN_FAMILIES}}" in results, (
        "the results section no longer states the coverage of the run it shows"
    )

    # And the caveat that keeps a 0.00 from being read as broader than it is:
    # present exactly when families were added after the run was published.
    gap = coverage_gap(
        [{"family": f, "population": "trap"} for f in implemented], families
    )
    assert bool(gap) == (len(implemented) > families), (
        "the coverage caveat is generated, and it disagrees with the counts: "
        f"{len(implemented)} implemented, {families} in the run, gap={gap!r}"
    )
    assert "{{COVERAGE_GAP}}" in results, (
        "the results section dropped the placeholder that names families the "
        "published run never saw"
    )


def test_every_live_family_count_in_public_markdown_is_current():
    """The stale-caveat defect, one directory over. `results/README.md` carried
    "three families of twelve" in the section the front page links as *what the
    numbers do not say* — four families after it stopped being true, and in the
    one paragraph whose whole job is to keep a reader from over-reading a 0.00.

    Present tense marks a live claim. A past-tense sentence about a superseded
    run is a record of what was claimed then and stays exactly as written.
    """
    implemented = len({p.family for p in discover(ROOT) if p.population == "trap"})
    # Numbered rows PLUS the ones named under Planned, which carry no number by
    # design — a family is numbered when it has a probe pair, so that a number
    # in a result always points at something that ran. Counting only the
    # numbered ones made the unbuilt families invisible, which is the same
    # blind spot that had the site caption saying "0 more are named" directly
    # above a list of five on 2026-09-02. Same parse as `site/build.py`, so the
    # page and this test cannot disagree about what the file says.
    families = (ROOT / "docs" / "FAMILIES.md").read_text(encoding="utf-8")
    numbered = set(re.findall(r"^\|\s*(\d+)\s*\|", families, re.MULTILINE))
    unbuilt = set(re.findall(
        r"^\|\s*`([a-z-]+)`\s*\|",
        families.split("## Planned", 1)[-1].split("\n## ", 1)[0],
        re.MULTILINE,
    ))
    planned = len(numbered) + len(unbuilt)
    live = re.compile(r"([A-Za-z-]+) families of ([a-z-]+) are implemented")
    # The SAME paragraph states the leftover a second time, in a shape the
    # sentence above does not match: "would survive the five families that are
    # named and not yet built", four bullets under a guarded sentence saying
    # twenty-nine of thirty-three. Third time this class has landed -- FAMILIES.md
    # lost four sentences the same way on 2026-09-02 -- and every time the
    # guarded sentence was updated and its unguarded neighbour was not. Wrapping
    # is why `\s+`: the count and its noun sat on different lines, so a pattern
    # with a literal space would have matched nothing and checked nothing.
    unbuilt_live = re.compile(r"([A-Za-z-]+)\s+families that are named and not yet built")
    checked = 0
    for page in public_markdown():
        text = page.read_text(encoding="utf-8")
        for stated, out_of in live.findall(text):
            assert NUMBER_WORDS[stated.lower()] == implemented, f"{page.name}: implemented count"
            assert NUMBER_WORDS[out_of] == planned, f"{page.name}: planned count"
            checked += 1
        for stated in unbuilt_live.findall(text):
            assert NUMBER_WORDS[stated.lower()] == len(unbuilt), (
                f"{page.name}: says {stated} families are named and not yet built, "
                f"FAMILIES.md names {len(unbuilt)} under Planned"
            )
            checked += 1
    assert checked, (
        "no live family count found in public markdown — the caveat that stops a 0.00 "
        "being read as broader than it is has to state the coverage somewhere"
    )


def test_the_repository_and_its_site_point_at_each_other():
    """Found by a reader, not by a test: argleton.org was linked from the
    repository's `homepage` field — which nobody looks at — and from nowhere in
    the README. Each surface must name the other, and the README must do it on
    the first screen. The link to the system this suite measures is checked in
    the same breath, because hiding it would be the more tempting mistake."""
    template = (ROOT / "site" / "index.template.html").read_text(encoding="utf-8")
    first_screen = README.split("\n## ", 1)[0]
    assert "argleton.org" in first_screen, (
        "the README does not link the published site on its first screen"
    )
    assert "github.com/argleton/argleton" in template, (
        "argleton.org does not link the repository it renders"
    )
    # The conflict-of-interest disclosure has to exist and has to be findable.
    # Deliberately *not* required on the first screen, and not in either
    # navigation bar: a suite that leads with the name of the product whose
    # authors wrote it reads as that product's marketing, which is the one
    # criticism no amount of regenerable fixtures answers.
    assert "mapsmith" in README.lower(), (
        "the README no longer says who wrote this and which system it measures"
    )
    assert "mapsmith.dev" in template, (
        "the site no longer declares whose suite this is: stated, not hidden"
    )
    assert "mapsmith" not in template.split('<div class="lead">', 1)[0].lower(), (
        "MapSmith has reached the masthead of argleton.org — the disclosure belongs in "
        "'Who wrote this', not in the navigation of the suite that grades it"
    )


def test_the_published_run_directory_is_linked_from_the_results_index():
    """`results/README.md` is what GitHub renders for that directory, and it
    described four runs without linking any of them. The JSON records are the
    evidence — per-probe verdicts and the `by_family` breakdown — so the index
    has to reach them, not just summarise them."""
    run_name, _ = latest_run()
    text = (ROOT / "results" / "README.md").read_text(encoding="utf-8")
    assert f"]({run_name}/)" in text or f"]({run_name})" in text, (
        f"results/README.md never links {run_name}/, the run it publishes"
    )


def public_markdown() -> list[Path]:
    return [
        p for p in ROOT.rglob("*.md")
        if not any(part.startswith(".") or part == "__pycache__" for part in p.parts)
    ]


@pytest.mark.parametrize("page", public_markdown(), ids=lambda p: str(p.relative_to(ROOT)))
def test_relative_links_resolve(page: Path):
    """Every relative link in public markdown points at a file that exists.
    Links that climb out of the repository resolve on GitHub's URL space
    (`../../../commit/…`) and are skipped, not checked."""
    text = page.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        resolved = (page.parent / target.split("#", 1)[0]).resolve()
        if not resolved.is_relative_to(ROOT):
            continue
        assert resolved.exists(), f"{page.name}: broken link {target}"


def slug(heading: str) -> str:
    """GitHub's heading anchor, derived rather than typed.

    Lowercase, drop everything that is not a word character, a space or a
    hyphen -- which is what removes the em dash in our dated headings and
    leaves the double space behind it -- then spaces become hyphens.
    """
    kept = re.sub(r"[^\w\- ]", "", heading.strip().lower(), flags=re.UNICODE)
    return kept.replace(" ", "-")


@pytest.mark.parametrize("page", public_markdown(), ids=lambda p: str(p.relative_to(ROOT)))
def test_link_fragments_resolve_to_a_heading(page: Path):
    """A `…#fragment` that matches no heading scrolls nowhere and says nothing.

    `test_relative_links_resolve` splits the fragment off and checks only the
    file, which is the right check for the file and no check at all for the
    fragment. The gap showed the day the root README grew a deep link into
    `results/README.md`: the file existed, so the suite was content, and
    whether the anchor pointed at the section it names was nobody's business.
    It is the shape this repository keeps finding in itself -- a guard that
    cannot fail on the thing it was written for -- so the anchor is derived
    from the target's own headings and drifts the moment one is reworded.
    """
    text = page.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if target.startswith(("http://", "https://", "mailto:")) or "#" not in target:
            continue
        path, _, fragment = target.partition("#")
        if not fragment:
            continue
        destination = (page.parent / path).resolve() if path else page
        if not destination.is_relative_to(ROOT) or not destination.exists():
            continue  # already the other test's job
        if destination.is_dir():
            destination = destination / "README.md"
            if not destination.exists():
                continue
        headings = {
            slug(line.lstrip("#").strip())
            for line in destination.read_text(encoding="utf-8").splitlines()
            if line.startswith("#")
        }
        assert fragment.lower() in headings, (
            f"{page.name}: {target} names no heading in "
            f"{destination.relative_to(ROOT)}"
        )


# Vendor names this project does not write in public, at all: no note, no
# provenance line, no comparison. A suite that measures systems has to be
# careful here in a way a product does not: naming a vendor next to a silent
# error reads as an accusation we have not made and cannot support, and the
# provenance blocks in `probe.toml` are the place where one slips in as a
# citation. Say what the documentation says without saying whose it is.
VENDOR_SILENCE = re.compile(r"esri|arcgis|arcpy|arcmap", re.IGNORECASE)


def _tracked_text_files() -> list[Path]:
    import subprocess

    out = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.split("\n")
    keep = {".md", ".py", ".html", ".yml", ".yaml", ".toml", ".json", ".cff", ".txt"}
    return [
        ROOT / name
        for name in out
        if name and (ROOT / name).suffix in keep and (ROOT / name).exists()
    ]


def test_the_pypi_page_has_no_relative_link():
    """PyPI renders the README with nothing to resolve a relative link against,
    so the erratum, FAMILIES.md and every results link were 404s on pypi.org
    until 2026-09-26. The build rewrites them to GitHub URLs pinned to the
    release tag (pyproject.toml, hatch-fancy-pypi-readme). This applies the
    configured substitutions the way the hook does -- Python `re`, in order, the
    version interpolated afterwards -- and fails on any target still relative,
    or rewritten to a file the tag would not have."""
    import tomllib

    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = metadata["project"]["version"]
    assert "readme" in metadata["project"].get("dynamic", []), (
        "the readme is static again, so the build ships the relative links as they are"
    )
    hook = metadata["tool"]["hatch"]["metadata"]["hooks"]["fancy-pypi-readme"]
    assert [f.get("path") for f in hook["fragments"]] == ["README.md"], (
        "the PyPI description is no longer exactly the README; this test reads the wrong text"
    )
    text = README
    for rule in hook["substitutions"]:
        text = re.sub(rule["pattern"], rule["replacement"], text)
    text = text.replace("$HFPR_VERSION", version)

    targets = re.findall(r"\]\(([^)\s]+)\)", text)
    relative = [t for t in targets if not re.match(r"https?://|mailto:|#", t)]
    assert not relative, f"these links are still relative on pypi.org: {relative}"

    pinned = re.compile(
        r"https://(?:raw\.githubusercontent\.com/argleton/argleton/"
        r"|github\.com/argleton/argleton/(?:blob|tree)/)v"
        + re.escape(version)
        + r"/([^#)]*)"
    )
    rewritten = [m.group(1) for t in targets if (m := pinned.match(t))]
    assert rewritten, "no link was rewritten to the tag, so the substitutions matched nothing"
    missing = sorted({p for p in rewritten if not (ROOT / p).exists()})
    assert not missing, f"rewritten to paths the repository does not have: {missing}"


def test_no_vendor_is_named_in_public():
    """Silence about a named vendor is a decision, so it needs a check.

    Three mentions had already accumulated as citations in trap provenance,
    where they look like diligence rather than like a comparison. Nothing else
    in this suite looks at prose."""
    offenders = {}
    for page in _tracked_text_files():
        if page.resolve() == Path(__file__).resolve():
            continue  # this file names them in order to forbid them
        text = page.read_text(encoding="utf-8", errors="replace")
        found = sorted({m.group(0) for m in VENDOR_SILENCE.finditer(text)})
        if found:
            offenders[str(page.relative_to(ROOT)).replace("\\", "/")] = found
    assert not offenders, (
        f"these files name a vendor this project stays silent about: {offenders}. "
        "State what the documentation requires without naming whose documentation it is."
    )

def test_the_wheel_would_ship_the_probes():
    """A runner without probes is a command that finds nothing and exits 2.

    The first build of this package held 17 files and zero probes: `pip install
    argleton` would have installed a tool that looks like it works and does not,
    which is the failure mode this suite exists to measure. Checking the build
    configuration rather than building a wheel keeps the test fast, and the thing
    that would break is exactly a line disappearing from here.
    """
    import tomllib

    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    include = (
        config["tool"]["hatch"]["build"]["targets"]["wheel"]
        .get("force-include", {})
    )
    for source in ("traps", "clean", "schema"):
        assert source in include, (
            f"the wheel would not ship {source}/ — an installed argleton needs its probes"
        )
        assert include[source].startswith("argleton/"), (
            f"{source}/ would land at the top level of site-packages, not inside the package"
        )


def test_the_naive_breakdown_in_prose_matches_its_own_score():
    """"Falls into N of the M traps" is a number, and it aged like every other.

    The README carried "twenty of the twenty-one" while the published score was
    0.9545 — which is 21 of 22. `test_the_naive_score_quoted_in_prose_is_current`
    checked the rate and not the sentence explaining it, so the explanation drifted
    away from the number it explains, in the paragraph that makes the whole point
    about careless code being right until it is not.
    """
    _, systems = latest_run()
    naive = next(r for name, r in systems.items() if "naive" in name)
    traps = naive["traps_run"]
    fell = round(naive["silent_error_rate"] * traps)

    prose = (ROOT / "README.md").read_text(encoding="utf-8")
    found = re.findall(r"falls into ([a-z-]+) of the ([a-z-]+) traps", prose)
    assert found, (
        "the README no longer says how many traps the naive adapter falls into, "
        "which is the sentence that makes 0.9545 mean something"
    )
    for stated, out_of in found:
        assert NUMBER_WORDS[stated] == fell, (
            f"the README says the naive adapter falls into {stated} traps; its "
            f"score of {naive['silent_error_rate']} over {traps} says {fell}"
        )
        assert NUMBER_WORDS[out_of] == traps, (
            f"the README says {out_of} traps, the run has {traps}"
        )


def test_the_citation_and_the_package_agree_on_the_version():
    """A citation without a version points at a moving target.

    This project's whole argument is that a number is only checkable if you can
    say which code produced it — every run pins its `spec_commit` for exactly
    that reason. A CITATION.cff that names the repository and not the release
    asks a reader to cite whatever happens to be on main the day they look.
    """
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    shipped = re.search(r'^version = "([^"]+)"', pyproject, re.MULTILINE)
    assert shipped, "pyproject.toml has no version"
    cited = re.search(r'^version: "?([^"\n]+)"?', citation, re.MULTILINE)
    assert cited, (
        "CITATION.cff carries no version, so it cites whatever is on main today"
    )
    assert cited.group(1) == shipped.group(1), (
        f"CITATION.cff cites {cited.group(1)} and the package is "
        f"{shipped.group(1)}"
    )


def test_the_readme_names_the_release_that_reproduces_the_results():
    """The install line and the results table have to describe the same artifact.

    On 2026-08-28 they did not: `pip install "argleton[fixtures]"` fetched 0.1.0
    with 21 traps while the table three screens down reported 22, so a reader who
    followed the first screen could not reproduce the first table. That is the
    failure this suite exists to name in other people's work — a number that
    looks checkable and is not.
    """
    prose = (ROOT / "README.md").read_text(encoding="utf-8")
    shipped = re.search(
        r'^version = "([^"]+)"',
        (ROOT / "pyproject.toml").read_text(encoding="utf-8"),
        re.MULTILINE,
    ).group(1)
    traps = len([p for p in discover(ROOT) if p.population == "trap"])

    stated = re.search(r"release ([0-9.]+) carries the\s+(\d+) traps", prose)
    assert stated, (
        "the README no longer says which release reproduces the results table. "
        "Without it the install line and the numbers can describe different "
        "artifacts, which they did once."
    )
    assert stated.group(1) == shipped, (
        f"the README says release {stated.group(1)} reproduces the table; the "
        f"package in this tree is {shipped}"
    )
    # The released count and the checkout's count are allowed to differ — a trap
    # lands before a release does — but the difference has to be DECLARED. The
    # paragraph promises exactly that ("when the checkout runs ahead of the
    # release this paragraph says so"), and until 2026-08-31 this check could
    # not express it: it demanded the two numbers match, which would have forced
    # either a stale README or a version number naming a release that does not
    # exist on PyPI. Both are the failure the test was written against.
    published = int(stated.group(2))
    if published == traps:
        return
    ahead = re.search(r"this checkout has\s+(\d+)\s+traps", prose)
    assert ahead, (
        f"the README says release {shipped} carries {published} traps and this "
        f"tree has {traps}, and nothing on the page says the checkout is ahead. "
        "A reader who installs the release and cannot reproduce the table has "
        "been told something untrue — which is the failure this suite names in "
        "other people's work."
    )
    assert int(ahead.group(1)) == traps, (
        f"the README says the checkout has {ahead.group(1)} traps; it has {traps}"
    )


def test_a_run_made_on_code_the_release_does_not_carry_is_declared():
    """Counting traps is not enough: an adapter can move a row between tags.

    On 2026-09-27 the published run was made at `8e0151b`, which changed the
    QGIS adapters after 0.6.0 was tagged, while the README still said that
    installing 0.6.0 "reproduces that table rather than a version of it". The
    trap count matched, so the guard above was green; three rows would have come
    out one trap higher. The adapters ship in the wheel, so they are part of
    what "reproduces" promises.
    """
    import subprocess

    shipped = re.search(
        r'^version = "([^"]+)"',
        (ROOT / "pyproject.toml").read_text(encoding="utf-8"),
        re.MULTILINE,
    ).group(1)
    _, records = latest_run()
    commits = {r["spec_commit"] for r in records.values()}
    assert len(commits) == 1, f"the published run names several spec_commits: {commits}"
    commit = commits.pop()
    try:
        diff = subprocess.run(
            ["git", "diff", "--quiet", f"v{shipped}", commit, "--",
             "adapters/", "argleton/", "traps/", "clean/", "schema/"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        pytest.skip("git is not available")
    if diff.returncode == 0:
        return
    if diff.returncode != 1:
        # The tag or the commit is not in this checkout (release not cut yet,
        # shallow clone): unknowable, and not a defect in the README.
        pytest.skip(f"cannot compare v{shipped} with {commit}")
    assert re.search(r"checkout here is ahead of it", README), (
        f"the published run was made at {commit}, whose shipped code differs from "
        f"v{shipped}, and the README does not say so. A reader who installs "
        f"{shipped} and reruns will not get the table on this page."
    )


def test_the_archive_metadata_uses_a_licence_identifier_zenodo_resolves():
    """SPDX and Zenodo disagree about case, and the disagreement is invisible.

    CFF requires SPDX identifiers, which are written `Apache-2.0`. Zenodo's
    licence vocabulary is keyed lowercase, and `Apache-2.0` returns 404 against
    it while `apache-2.0` resolves. So a CITATION.cff that is correct by its own
    standard produces an identifier the archive does not recognise.

    That is why `.zenodo.json` exists here at all: it is not extra metadata for
    its own sake, it is the one file that can say the licence in the form the
    archive reads. The sibling repository learned this by having a release fail
    with no DOI — a list of licences there, a capital letter here, the same
    class of defect.
    """
    import json

    metadata = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))

    licence = metadata.get("license")
    assert isinstance(licence, str), (
        f"license must be a single string, got {type(licence).__name__}: {licence!r}"
    )
    assert licence == licence.lower(), (
        f"Zenodo's licence identifiers are lowercase and it 404s on anything else; "
        f"{licence!r} would not resolve"
    )

    shipped = re.search(
        r'^version = "([^"]+)"',
        (ROOT / "pyproject.toml").read_text(encoding="utf-8"),
        re.MULTILINE,
    ).group(1)
    assert metadata["version"] == shipped, (
        f".zenodo.json archives {metadata['version']} while the package is {shipped}. "
        f"Zenodo reads this file from inside the tag, so a release cannot fix it after."
    )


def test_the_archive_metadata_does_not_contradict_the_citation_file():
    """Zenodo ignores CITATION.cff entirely when .zenodo.json is present, so the
    two hold the same facts twice and nothing at release time would notice them
    drifting apart. This is the cost of the previous test's fix, paid here."""
    import json

    metadata = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")

    title = re.search(r'^title:\s*"(.+)"', citation, re.MULTILINE)
    assert title, "CITATION.cff has no title"
    assert metadata["title"] == title.group(1), (
        f".zenodo.json titles the record {metadata['title']!r}; CITATION.cff says "
        f"{title.group(1)!r}"
    )
    # An entity author is `name:`; a person is `family-names:` + `given-names:`,
    # which Zenodo spells "Family, Given". Both forms have to be recognised, or
    # the first person credited would fail this test for being credited.
    cited = set(re.findall(r'^\s*-\s*name:\s*"(.+)"', citation, re.MULTILINE))
    families = re.findall(r"^\s*-\s*family-names:\s*(.+)$", citation, re.MULTILINE)
    givens = re.findall(r"^\s*given-names:\s*(.+)$", citation, re.MULTILINE)
    cited |= {
        f"{family.strip()}, {given.strip()}"
        for family, given in zip(families, givens, strict=True)
    }
    for creator in (c["name"] for c in metadata["creators"]):
        assert creator in cited, (
            f".zenodo.json credits {creator!r}, absent from CITATION.cff"
        )


def traps_in_tag(tag: str) -> int | None:
    """How many traps the tagged commit actually carries, or None if unknowable.

    None means the tag is not in this checkout: either the release has not been
    cut yet, or somebody cloned shallow. Both are real, and neither is a defect
    in the README — so the caller must not treat None as a failure.
    """
    import subprocess

    try:
        listing = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", tag, "--", "traps/"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if listing.returncode != 0:
        return None
    return len([line for line in listing.stdout.splitlines() if line.endswith("probe.toml")])


def families_in_tag(tag: str) -> int | None:
    """How many distinct families the tagged commit carries, or None if unknowable."""
    import subprocess

    try:
        found = subprocess.run(
            # The pathspec and the `=` both matter. Two trap READMEs open a line
            # with the word "family", and a looser pattern counted them: the
            # first version of this helper reported 30 families where there are
            # 28, which is a guard measuring something adjacent to the claim.
            ["git", "grep", "-h", "-E", "^family[[:space:]]*=", tag,
             "--", "traps/*/probe.toml"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if found.returncode != 0:
        return None
    names = {
        line.split("=", 1)[1].strip().strip('"')
        for line in found.stdout.splitlines()
        if "=" in line
    }
    return len(names) or None


def test_the_trap_count_credited_to_a_release_is_the_count_that_release_carries():
    """The count attributed to the release was taken on faith, and it was wrong.

    Until 2026-08-31 the README said release 0.3.0 carried 29 traps. The tag
    carries 23, and so does the wheel on PyPI — a reader who installed it and
    counted would have found six probes missing, which is the 0.1.0 defect this
    file already has a test for, recurring under that test's nose.

    It recurred because the existing check verifies the *checkout* count and
    takes the *released* count as given: adding traps and bumping the released
    number instead of the ahead-of-release number passed cleanly. The released
    artifact cannot change, so its count is a fact with exactly one source —
    the commit the release was cut from.

    Skipped only when the tag is genuinely absent: between the release commit
    and the tag, and in a shallow clone. CI fetches tags so that this test runs
    there rather than quietly passing.
    """
    prose = README
    stated = re.search(
        r"release ([0-9.]+) carries the\s+(\d+) traps and (\d+) families", prose
    )
    assert stated, "the README no longer names the release that reproduces the table"
    version, credited = stated.group(1), int(stated.group(2))
    credited_families = int(stated.group(3))

    actual = traps_in_tag(f"v{version}")
    if actual is None:
        shipped = re.search(
            r'^version = "([^"]+)"',
            (ROOT / "pyproject.toml").read_text(encoding="utf-8"),
            re.MULTILINE,
        ).group(1)
        assert version == shipped, (
            f"the README credits release {version}, which is neither tagged in this "
            f"checkout nor the version being prepared ({shipped}) — so nothing can "
            f"confirm the count it claims"
        )
        return

    assert credited == actual, (
        f"the README says release {version} carries {credited} traps; the tag "
        f"v{version} carries {actual}. The released artifact cannot change, so "
        f"this number cannot move — when the checkout gains traps, the sentence "
        f"that changes is the one saying the checkout is ahead."
    )

    # The sibling number in the same sentence, and it was wrong in the same way:
    # 0.3.0 was credited with 27 families and the tag carries 26. Guarding half
    # a sentence is how the other half drifts.
    actual_families = families_in_tag(f"v{version}")
    assert actual_families is not None, (
        f"the traps in tag v{version} could be counted but its families could not, "
        f"which means the two counts are being read in incompatible ways"
    )
    assert credited_families == actual_families, (
        f"the README says release {version} carries {credited_families} families; "
        f"the tag v{version} carries {actual_families}"
    )


def test_the_published_doi_is_the_concept_doi():
    """Two DOIs exist per release and only one is safe to write down.

    Zenodo mints a version DOI for each release and one concept DOI that always
    resolves to the newest. A version DOI hard-coded into a file nobody re-reads
    becomes a citation for a superseded release the moment the next one lands —
    the same defect as a stale trap count, in a field that looks permanent.
    """
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    # The site too: it is the surface a researcher reaches first, and it carried
    # no DOI at all for the whole morning after one was minted. A citation that
    # exists only in the repository is a citation the people who cite did not see.
    site = (ROOT / "site" / "index.template.html").read_text(encoding="utf-8")

    in_readme = set(re.findall(r"10\.5281/zenodo\.(\d+)", README))
    in_citation = set(re.findall(r"10\.5281/zenodo\.(\d+)", citation))
    in_site = set(re.findall(r"10\.5281/zenodo\.(\d+)", site))

    assert in_readme, "the README publishes no DOI"
    assert in_citation, "CITATION.cff carries no DOI"
    assert in_site, "argleton.org publishes no DOI, and it is where a citer lands"
    assert in_readme == in_citation == in_site, (
        f"the README cites zenodo.{sorted(in_readme)}, CITATION.cff cites "
        f"zenodo.{sorted(in_citation)} and the site cites zenodo.{sorted(in_site)}"
    )
    assert len(in_readme) == 1, (
        f"more than one DOI is published: {sorted(in_readme)}. Only the concept "
        f"DOI belongs in a file that is not rewritten at every release."
    )


def test_every_published_system_has_a_place_in_the_site_order():
    """The site's row order is an editorial rule, and a rule the code does not
    execute is not a rule.

    `site/build.py` sorts rows by what a system *is* — the product, then servers
    of the same kind, then the engine those servers call, then libraries, then
    the baseline — and says so in a comment. A system that matches no entry gets
    the index past the end of the list and sorts last, silently. On 2026-09-15
    two third-party MCP servers were published and the list was not extended, so
    the page put both of them **below `naive composition`**, which is the row
    that exists to be the worst line on the page, and six rows away from the
    engine whose rate they had inherited. The comment above that list had named
    that exact placement as the point of the ordering, two months earlier.
    """
    import ast

    # Read the list out of the source instead of importing it: `site` is the
    # name of a standard-library module, so importing `site.build` here picks up
    # the wrong one or nothing at all, depending on the path. Parsing cannot be
    # fooled by that and does not run the builder.
    source = (ROOT / "site" / "build.py").read_text(encoding="utf-8")
    ORDER = next(
        ast.literal_eval(node.value)
        for node in ast.parse(source).body
        if isinstance(node, ast.Assign)
        and any(getattr(t, "id", None) == "ORDER" for t in node.targets)
    )

    _, data = latest_run()
    homeless = sorted(
        system for system in data
        if not any(system.startswith(prefix) for prefix in ORDER)
    )
    assert not homeless, (
        "these published systems match no entry in site/build.py ORDER, so the "
        f"page sorts them last, under the baseline: {homeless}"
    )


def test_the_published_section_names_the_commit_the_run_pinned():
    """The section for the published run must name that run's `spec_commit`.

    The first line of this page promises that every file here names the commit
    it ran against, and calls it the pre-registration: whether a tolerance moved
    after a number was seen is answered by a diff. A section that links the
    directory without naming the commit leaves the reader to open nine JSON
    files to learn what the eighteen other sections say in their second line --
    which is what the section published on 2026-09-15 did, alone among them.
    """
    run_name, data = latest_run()
    pinned = {record["spec_commit"] for record in data.values()}
    assert len(pinned) == 1, f"the run does not pin one commit: {sorted(pinned)}"
    commit = pinned.pop()
    text = (ROOT / "results" / "README.md").read_text(encoding="utf-8")
    heading = next(
        (block for block in text.split("\n## ") if f"]({run_name}/)" in block), None
    )
    assert heading is not None, f"no section of results/README.md links {run_name}/"
    assert commit in heading, (
        f"the section publishing {run_name} never names its spec_commit {commit}, "
        "which is the one thing that makes the numbers in it checkable"
    )


def test_the_package_answers_the_version_it_actually_is():
    """`argleton.__version__` against the one declaration of it.

    It answered `0.1.0.dev0` while 0.4.0 was on PyPI, through four releases.
    Nothing inside the package read it, so nothing caught it: the number was
    written in two places and only one of them was on a release checklist. A
    suite whose subject is whether software describes itself accurately cannot
    ship a package that misstates its own version -- and the citation guard
    beside this one could not see it, because it compares the citation file
    with `pyproject.toml` and never asks the package.

    `__version__` is derived now, so this checks a derivation rather than a
    copy. That is still worth a test: the derivation has two branches, one for
    an installed distribution and one for a checkout, and the checkout branch
    is the one this repository runs on.
    """
    import tomllib

    import argleton

    declared = tomllib.loads(
        (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )["project"]["version"]
    assert argleton.__version__ == declared, (
        f"the package answers {argleton.__version__} and pyproject.toml declares "
        f"{declared}; whichever is wrong, a reader asking the package gets the "
        "wrong answer"
    )


def test_the_site_counts_upstream_reports_instead_of_asserting_them():
    """What argleton.org says about telling a maintainer must be countable.

    This sentence has now been wrong twice in two days, in opposite directions,
    and neither version could fail:

    - generated for every external row, claiming a report for every finding.
      True of gis-mcp, false of whitebox-workflows.
    - written by hand to correct that, saying one of whitebox's three was filed
      when two were: the south-up-grid defect had been issue 36 for a week. That
      correction shipped in the same commit as a test against the first version
      -- a test that checked a note existed and carried a link, never that the
      note was true.

    So the page no longer holds a sentence about reporting. It holds a map from
    probe id to upstream issue, and counts it against the probes the published
    run says each system got wrong. This asks whether that map still describes
    the run: an entry for a probe a system no longer fails is a claim nobody can
    reach, and a system that fails a probe nobody filed has to be visible here
    rather than in prose.
    """
    import ast

    source = (ROOT / "site" / "build.py").read_text(encoding="utf-8")
    module = ast.parse(source)

    def literal(name: str):
        return next(
            ast.literal_eval(node.value)
            for node in module.body
            if isinstance(node, ast.Assign)
            and any(getattr(t, "id", None) == name for t in node.targets)
        )

    REPORTED = literal("REPORTED")
    REPORT_TITLES = literal("REPORT_TITLES")

    _, data = latest_run()
    wrong = {}
    for record in data.values():
        name = record["system"]
        if (
            name.startswith("MapSmith")
            or "QGIS" in name or "qgis" in name
            or "composition" in name
        ):
            continue
        failed = {
            probe["probe_id"] for probe in record["per_probe"]
            if probe.get("population") == "trap" and probe.get("verdict") == "silent_error"
        }
        if failed:
            wrong[name.split()[0]] = failed

    for system, filed in REPORTED.items():
        assert system in wrong, (
            f"site/build.py REPORTED names {system}, which the published run "
            "does not measure getting anything wrong: the entry is unreachable "
            "and will be read as current the day that row returns"
        )
        stale = sorted(set(filed) - wrong[system])
        assert not stale, (
            f"REPORTED says {stale} were filed upstream for {system}, and the "
            "published run does not have it failing them -- so the page would "
            "count a report for a finding it no longer makes"
        )
        for probe, url in filed.items():
            assert url.startswith("https://github.com/"), (
                f"{system}/{probe} claims an upstream report with nothing a "
                "reader can open"
            )
            assert probe in REPORT_TITLES, (
                f"{system}/{probe} is reported upstream and has no short name, "
                "so the page cannot name it in the sentence that links it"
            )

    undeclared = sorted(set(wrong) - set(REPORTED))
    assert not undeclared, (
        f"{undeclared} get an answer wrong in the published run and have no "
        "entry in REPORTED at all; the page will say nothing was filed, which "
        "is a claim about our own conduct -- write it deliberately"
    )


def _load_site_builder():
    import importlib.util

    location = importlib.util.spec_from_file_location(
        "argleton_site_build", ROOT / "site" / "build.py"
    )
    builder = importlib.util.module_from_spec(location)
    location.loader.exec_module(builder)
    return builder


def test_third_party_narrative_counts_traps_and_current_reports():
    builder = _load_site_builder()
    _, systems = latest_run()
    data = list(systems.values())
    whitebox = next(r for r in data if r["adapter"] == "engine:whitebox")
    expected = sorted(
        p["probe_id"] for p in whitebox["per_probe"]
        if p["population"] == "trap" and p["verdict"] == "silent_error"
    )
    assert builder.failed_probes(whitebox) == expected
    assert len(expected) == 5
    assert "c036-slope-parallel-to-max-slope" not in expected
    assert "5 wrong answers out of 6 traps attempted" in builder.third_party_html(data)
    reporting = builder.reporting_sentence(whitebox)
    assert "3 of the 5 are filed upstream" in reporting
    assert "other 2 have no issue yet" in reporting
    index = (ROOT / "results" / "README.md").read_text(encoding="utf-8")
    assert "whitebox-workflows fails five of its six traps" in index


def test_qgis_narrative_mentions_not_applicable_probes():
    builder = _load_site_builder()
    _, systems = latest_run()
    narrative = builder.third_party_html(list(systems.values()))
    assert "2 probes marked not applicable" in narrative
    assert "nothing marked unsupported" not in narrative


def test_completion_caption_covers_numeric_clean_failures():
    template = (ROOT / "site" / "index.template.html").read_text(encoding="utf-8")
    assert "no answer, a refusal, or an answer outside the declared tolerance" in template
    assert "came back with no answer at all" not in template


def test_zenodo_describes_the_refusal_rule_as_scored():
    import json

    description = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))["description"]
    assert "a refusal that names a real defect counts as a pass on a trap" in description
    assert "refusing a solvable clean probe fails completion" in description
    assert "a refusal counts as neither a pass nor a silent error" not in description


def test_no_public_file_carries_a_mangled_character():
    """UTF-8 read as cp1252 and saved back, on a page somebody reads.

    Found on 2026-09-22 in this README, in the pasted terminal output of the
    whitebox run: three lines in which a plus-minus sign and two em dashes had
    each become a short run of Latin-1 punctuation. Public since the block was
    written, and invisible to every other guard here because the file parsed,
    the links resolved and the numbers were right. The two engine blocks beside
    it were clean, which is the tell: only the lines carrying one of those two
    characters were touched, so the damage arrived through a console capture
    and not through an editor.

    The markers are derived rather than listed -- each is what cp1252 makes of
    a character these repositories actually use. A hand-written list would be
    a finite map of the kind that has already gone stale here twice, and it
    would also have to contain the damage it looks for, which made the first
    version of this test fail on its own docstring.
    """
    import subprocess

    damage = set()
    # Written as code points rather than typed: ruff rejects these characters
    # in a string literal as ambiguous, which they are -- that is the point of
    # them. Typing them would also put the damage this looks for into the file
    # that looks for it, which is how the first version of this test failed.
    suspect = "".join(chr(point) for point in (
        0x00B1, 0x2014, 0x2013, 0x2018, 0x2019, 0x201C, 0x201D,
        0x2026, 0x21D2, 0x00E8, 0x00E9, 0x00E0,
    ))
    for character in suspect:
        mangled = character.encode("utf-8").decode("cp1252", errors="replace")
        if chr(0xFFFD) not in mangled:
            damage.add(mangled)

    listed = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    damaged = []
    for name in listed:
        path = ROOT / name
        try:
            text = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if any(marker in line for marker in damage):
                damaged.append(f"{name}:{number}")
    assert not damaged, (
        "these tracked lines carry cp1252 mojibake, which means a character was "
        f"written once and saved twice: {damaged[:10]}"
    )
