"""Check the machine: draw rows of a tool's csv output to check by hand, then score the checked sheet.

Every homework of the course hand-checks 20 outputs of one tool (20 NER tags, 20 sentiment scores, 20 SVOs,
20 geocoded places) and reports how many were right. Drawing the rows at random, rather than reading the top
20, is what makes the share right an estimate of the tool's accuracy on the corpus; the 95% interval says how
far 20 rows can be trusted.

Standard library only (csv, random, math): no pandas, so the tests run on CI's bare Python too.
"""

import csv
import math
import random
import zlib
from dataclasses import dataclass

ROW_COLUMN = "Row"
RIGHT_COLUMN = "Right (1 = right, 0 = wrong)"
NOTE_COLUMN = "Note"

# what a student may type in the Right column; anything else is named back to them
_RIGHT = {"1", "y", "yes", "right", "r", "true", "t", "correct", "x"}
_WRONG = {"0", "n", "no", "wrong", "w", "false", "f", "incorrect"}


def _read(path):
    """The csv's header and rows. utf-8-sig reads files with and without a BOM; latin-1 is the fallback for a
    csv saved by Excel on Windows."""
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            with open(path, newline="", encoding=encoding) as f:
                rows = list(csv.reader(f))
            break
        except UnicodeDecodeError:
            continue
    if not rows:
        raise ValueError("The csv file is empty.")
    return rows[0], rows[1:]


def _write(path, header, rows):
    # utf-8-sig: the sheet is filled in Excel, which reads a csv without a BOM as the system's code page
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def draw_sample(csv_path, out_path, n=20, seed=None):
    """Write n rows of csv_path, drawn at random without repeats, to out_path, in the csv's own order.

    The sheet adds a Row column first (the row's line in the tool's csv, the header being line 1, so a student
    can find it and read the rows around it) and, last, an empty Right column to mark and a Note column.
    Blank rows are never drawn. A file with n rows or fewer gives every row. Without a seed the draw is seeded by
    the file's contents, so the same file always gives the same rows: a teaching assistant can redraw a student's
    sample, and a student cannot redraw until the rows look good. Returns out_path; raises ValueError with a
    message for the user."""
    if n < 1:
        raise ValueError("The sample must have at least 1 row.")
    header, rows = _read(csv_path)
    if RIGHT_COLUMN in header:
        raise ValueError(
            "This csv file is already a sample to hand-check. To score it, choose Score a hand-checked sample."
        )
    # line numbers as a spreadsheet shows them: the header is line 1
    candidates = [(i + 2, row) for i, row in enumerate(rows) if any(cell.strip() for cell in row)]
    if not candidates:
        raise ValueError("The csv file has no rows to draw from.")
    if seed is None:
        with open(csv_path, "rb") as f:
            seed = zlib.crc32(f.read())
    chosen = candidates if len(candidates) <= n else random.Random(seed).sample(candidates, n)
    chosen.sort(key=lambda pair: pair[0])
    width = len(header)
    sample = [[line, *(row + [""] * width)[:width], "", ""] for line, row in chosen]
    return _write(out_path, [ROW_COLUMN, *header, RIGHT_COLUMN, NOTE_COLUMN], sample)


def wilson_interval(right, checked, z=1.96):
    """The Wilson score interval for a share right (95% with z = 1.96): unlike p ± 1.96·SE, it stays within 0 and
    1 and is sound for the small samples a hand check uses."""
    if checked <= 0:
        raise ValueError("No rows checked.")
    p = right / checked
    denominator = 1 + z * z / checked
    centre = (p + z * z / (2 * checked)) / denominator
    half = z * math.sqrt(p * (1 - p) / checked + z * z / (4 * checked * checked)) / denominator
    return max(0.0, centre - half), min(1.0, centre + half)


@dataclass
class Score:
    checked: int
    right: int
    unchecked: int
    low: float
    high: float
    source: str = ""

    @property
    def share(self):
        return self.right / self.checked

    def sentence(self):
        """The result as a student would report it."""
        text = (
            f"{self.right} of {self.checked} right ({self.share:.0%}; "
            f"95% interval {self.low:.0%} to {self.high:.0%})."
        )
        if self.unchecked:
            text += f" {self.unchecked} row{'s' if self.unchecked > 1 else ''} not marked, left out."
        return text


def score_sample(sample_path):
    """Count the rows marked right in a sample drawn by draw_sample and filled in by hand.

    1, y, yes, right count as right; 0, n, no, wrong as wrong (any case, spaces ignored); a blank row is left out.
    Raises ValueError naming the rows whose mark it cannot read, so nothing is guessed."""
    header, rows = _read(sample_path)
    if RIGHT_COLUMN not in header:
        raise ValueError(
            "This csv file has no column '" + RIGHT_COLUMN + "'. Choose Draw rows to hand-check on a tool's csv "
            "output first, mark each row in that column, save the file as csv, and score that file."
        )
    column = header.index(RIGHT_COLUMN)
    line_column = header.index(ROW_COLUMN) if ROW_COLUMN in header else None
    right = wrong = unchecked = 0
    unreadable = []
    for i, row in enumerate(rows):
        if not any(cell.strip() for cell in row):
            continue  # a blank line at the end of a sheet saved by Excel
        mark = row[column].strip().lower() if column < len(row) else ""
        if mark == "":
            unchecked += 1
        elif mark in _RIGHT:
            right += 1
        elif mark in _WRONG:
            wrong += 1
        else:
            where = row[line_column] if line_column is not None and line_column < len(row) else str(i + 2)
            unreadable.append(f"row {where}: '{row[column].strip()}'")
    if unreadable:
        raise ValueError(
            "Some marks are neither 1 (right) nor 0 (wrong):\n" + "\n".join(unreadable[:10]) + "\n\nCorrect them "
            "and score again."
        )
    checked = right + wrong
    if checked == 0:
        raise ValueError(
            "No row is marked yet. Type 1 (right) or 0 (wrong) in the column '" + RIGHT_COLUMN + "' of each row."
        )
    low, high = wilson_interval(right, checked)
    return Score(checked, right, unchecked, low, high, sample_path)


def write_score(score, out_path):
    """The score as a two-column csv (Measure, Value), for a homework's table."""
    rows = [
        ["Checked", score.checked],
        ["Right", score.right],
        ["Wrong", score.checked - score.right],
        ["Not marked", score.unchecked],
        ["Share right", round(score.share, 4)],
        ["95% interval, low (Wilson)", round(score.low, 4)],
        ["95% interval, high (Wilson)", round(score.high, 4)],
        ["Sample", score.source],
    ]
    return _write(out_path, ["Measure", "Value"], rows)
