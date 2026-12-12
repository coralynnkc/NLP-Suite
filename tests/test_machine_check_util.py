"""Check the machine (1.6.59): draw rows of a tool's csv output to check by hand, then score the checked sheet.

Every homework of the course asks students to hand-check 20 outputs of one tool and say how many were right."""

import csv

import pytest

try:
    import machine_check_util as mc
except (ImportError, SystemExit):  # pragma: no cover - defensive
    pytest.skip("machine_check_util dependencies not available", allow_module_level=True)


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return str(path)


def read_csv(path):
    # utf-8-sig: the sheet is written with a BOM, so that Excel, where it is filled in, shows accented words right
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.reader(f))


def ner_output(tmp_path, n=50):
    rows = [[f"Word{i}", "PERSON" if i % 2 else "LOCATION", i // 10 + 1, f"doc{i // 10 + 1}.txt"] for i in range(n)]
    return write_csv(tmp_path / "NLP_NER.csv", ["Word", "NER", "Sentence ID", "Document"], rows)


def test_draws_the_rows_asked_for_with_a_column_to_mark(tmp_path):
    out = mc.draw_sample(ner_output(tmp_path), str(tmp_path / "sample.csv"), n=20, seed=7)
    rows = read_csv(out)
    assert rows[0] == ["Row", "Word", "NER", "Sentence ID", "Document", mc.RIGHT_COLUMN, mc.NOTE_COLUMN]
    assert len(rows) == 21
    # Row is the row's line in the tool's csv (the header is line 1), so a student can find it there
    for row in rows[1:]:
        assert row[1] == f"Word{int(row[0]) - 2}"
        assert row[5] == "" and row[6] == ""
    # no row drawn twice, and in the csv's order
    lines = [int(r[0]) for r in rows[1:]]
    assert lines == sorted(set(lines))


def test_the_same_seed_draws_the_same_rows_and_another_seed_others(tmp_path):
    src = ner_output(tmp_path)
    a = read_csv(mc.draw_sample(src, str(tmp_path / "a.csv"), n=20, seed=1))
    b = read_csv(mc.draw_sample(src, str(tmp_path / "b.csv"), n=20, seed=1))
    c = read_csv(mc.draw_sample(src, str(tmp_path / "c.csv"), n=20, seed=2))
    assert a == b
    assert a != c


def test_without_a_seed_the_same_file_draws_the_same_rows(tmp_path):
    src = ner_output(tmp_path)
    a = read_csv(mc.draw_sample(src, str(tmp_path / "a.csv"), n=20))
    b = read_csv(mc.draw_sample(src, str(tmp_path / "b.csv"), n=20))
    assert a == b


def test_a_file_shorter_than_the_sample_gives_every_row(tmp_path):
    rows = read_csv(mc.draw_sample(ner_output(tmp_path, n=5), str(tmp_path / "s.csv"), n=20, seed=3))
    assert [r[0] for r in rows[1:]] == ["2", "3", "4", "5", "6"]


def test_blank_rows_are_not_drawn(tmp_path):
    src = write_csv(tmp_path / "t.csv", ["Word", "NER"], [["Rome", "CITY"], ["", ""], ["Ada", "PERSON"]])
    rows = read_csv(mc.draw_sample(src, str(tmp_path / "s.csv"), n=20, seed=3))
    assert [r[:3] for r in rows[1:]] == [["2", "Rome", "CITY"], ["4", "Ada", "PERSON"]]


def test_an_empty_csv_or_a_sample_of_none_is_refused(tmp_path):
    src = write_csv(tmp_path / "e.csv", ["Word", "NER"], [])
    with pytest.raises(ValueError, match="no rows"):
        mc.draw_sample(src, str(tmp_path / "s.csv"), n=20)
    with pytest.raises(ValueError, match="at least 1"):
        mc.draw_sample(ner_output(tmp_path), str(tmp_path / "s.csv"), n=0)


def test_a_sample_is_not_drawn_from_a_sample(tmp_path):
    sample = mc.draw_sample(ner_output(tmp_path), str(tmp_path / "s.csv"), n=5, seed=1)
    with pytest.raises(ValueError, match="already a sample"):
        mc.draw_sample(sample, str(tmp_path / "s2.csv"), n=5)


def fill(sample_path, marks):
    rows = read_csv(sample_path)
    right = rows[0].index(mc.RIGHT_COLUMN)
    for row, mark in zip(rows[1:], marks, strict=False):
        row[right] = mark
    with open(sample_path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def test_score_counts_the_rows_marked_right(tmp_path):
    sample = mc.draw_sample(ner_output(tmp_path), str(tmp_path / "s.csv"), n=20, seed=5)
    fill(sample, ["1"] * 17 + ["0"] * 3)
    s = mc.score_sample(sample)
    assert (s.checked, s.right, s.unchecked) == (20, 17, 0)
    # plain comparisons: pytest.approx calls numpy, which conftest stubs
    assert abs(s.share - 0.85) < 1e-9
    # Wilson 95% interval for 17 of 20
    assert abs(s.low - 0.6396) < 1e-3
    assert abs(s.high - 0.9476) < 1e-3
    assert "17 of 20 right (85%" in s.sentence()


def test_score_reads_yes_no_and_leaves_blank_rows_out(tmp_path):
    sample = mc.draw_sample(ner_output(tmp_path), str(tmp_path / "s.csv"), n=6, seed=5)
    fill(sample, ["y", "Yes", "n", "No", "", " right "])
    s = mc.score_sample(sample)
    assert (s.checked, s.right, s.unchecked) == (5, 3, 1)
    assert "1 row not marked" in s.sentence()


def test_score_names_the_rows_it_cannot_read(tmp_path):
    sample = mc.draw_sample(ner_output(tmp_path), str(tmp_path / "s.csv"), n=3, seed=5)
    fill(sample, ["1", "maybe", "0"])
    with pytest.raises(ValueError, match="maybe"):
        mc.score_sample(sample)


def test_score_of_a_csv_without_the_column_says_what_to_do(tmp_path):
    with pytest.raises(ValueError, match="Draw rows to hand-check"):
        mc.score_sample(ner_output(tmp_path))


def test_score_of_a_sheet_with_nothing_marked_is_refused(tmp_path):
    sample = mc.draw_sample(ner_output(tmp_path), str(tmp_path / "s.csv"), n=3, seed=5)
    with pytest.raises(ValueError, match="No row is marked"):
        mc.score_sample(sample)


def test_the_score_file_holds_the_counts(tmp_path):
    sample = mc.draw_sample(ner_output(tmp_path), str(tmp_path / "s.csv"), n=4, seed=5)
    fill(sample, ["1", "1", "1", "0"])
    out = mc.write_score(mc.score_sample(sample), str(tmp_path / "score.csv"))
    rows = dict(read_csv(out)[1:])
    assert rows["Checked"] == "4" and rows["Right"] == "3" and rows["Share right"] == "0.75"


def test_wilson_interval_edges():
    assert mc.wilson_interval(0, 10)[0] == 0.0
    assert abs(mc.wilson_interval(10, 10)[1] - 1.0) < 1e-9
    with pytest.raises(ValueError):
        mc.wilson_interval(1, 0)
