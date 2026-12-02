"""Code that behaves the same on pandas 2 and pandas 3 (docs/future-work.md §3.2).

pandas 3 removed DataFrame.applymap and to_datetime(infer_datetime_format=...), stores text in a str dtype
(dtype == "object" is False), and parses dates as datetime64[us], not [ns]. Each test runs on whichever
pandas is installed, so it passes on both: run it with the pandas 3 environment too.
"""

import importlib.util
import os
import sys
from unittest import mock

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def real_pandas():
    try:
        pandas, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    yield pandas
    _real_pandas.swap_out(saved)


def _load(name, pandas, monkeypatch):
    spec = importlib.util.spec_from_file_location(name + "_real", os.path.join(_SRC, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    # the helpers tested here need no scipy; the real scipy does not import next to conftest's other stubs
    with mock.patch.dict(sys.modules, {"scipy": mock.MagicMock(), "scipy.stats": mock.MagicMock()}):
        spec.loader.exec_module(module)
    monkeypatch.setattr(module, "pd", pandas, raising=False)
    return module


def test_text_columns_are_found_on_either_pandas(real_pandas, monkeypatch):
    stats = _load("statistics_statistical_tests_util", real_pandas, monkeypatch)
    df = real_pandas.DataFrame({"Gender": ["F", "M", "F"], "Count": [1, 2, 3]})
    assert stats._is_text_column(df["Gender"])
    assert not stats._is_text_column(df["Count"])
    assert stats._get_categorical_group_col(df) == "Gender"


def test_date_columns_are_found_on_either_pandas(real_pandas, monkeypatch):
    stats = _load("statistics_statistical_tests_util", real_pandas, monkeypatch)
    parsed = real_pandas.to_datetime(real_pandas.Series(["2020-01-01", "2021-06-30"], name="x"))
    assert stats._is_date_column(parsed)  # datetime64[ns] on pandas 2, [us] on pandas 3
    assert stats._is_date_column(real_pandas.Series(["2020-01-01", "2021-06-30"], name="Date"))
    assert not stats._is_date_column(real_pandas.Series(["a", "b"], name="Date"))


def test_save_without_headers_uses_dataframe_map(real_pandas, monkeypatch, tmp_path):
    io_csv = _load("IO_csv_util", real_pandas, monkeypatch)
    out = tmp_path / "out.csv"
    df = real_pandas.DataFrame([["café", 1], ["b", 2]])
    io_csv.df_to_csv(None, df, str(out), headers=None, index=False)
    assert out.read_text(encoding="utf-8").splitlines() == ["café,1", "b,2"]


def test_location_heads_skip_blank_expressions_on_either_pandas(real_pandas, monkeypatch, tmp_path):
    # NER_main reports the number of locations from this count; pandas 3 counted a blank expression as a head
    ner = _load("NER_location_tracking_util", real_pandas, monkeypatch)
    csv = tmp_path / "NLP_NER.csv"
    csv.write_text("NER,Multi-Word Expression\nGPE,New York\nB-GPE,\nLOCATION,O\nPERSON,Harry\n", encoding="utf-8")
    assert ner.count_location_entities(str(csv)) == 1


def test_profiler_words_skip_missing_values_on_either_pandas(real_pandas, monkeypatch):
    # pandas 3: a missing lemma came through astype(str) as a float, and any(ch.isalpha() for ch in w) failed
    profiler = _load("corpus_profiler_util", real_pandas, monkeypatch)
    lemmas = real_pandas.Series(["Run", None, " ", "42", "nan", "go"])
    assert profiler._alpha_words(lemmas) == {"run", "go"}


def test_csv_statistics_skip_text_columns_on_either_pandas(real_pandas, monkeypatch):
    # pandas 3: the 'object' check let text columns through to mean(), which raised TypeError
    stats = _load("statistics_csv_util", real_pandas, monkeypatch)
    df = real_pandas.DataFrame({"Word": ["a", "b"], "Score": [1.0, 2.0]})
    assert stats.is_text_column(df["Word"])
    assert not stats.is_text_column(df["Score"])


@pytest.mark.parametrize(
    "module, lookup",
    [
        ("style_analysis_abstract_concreteness_analysis_util", "_conc"),
        ("style_analysis_iconicity_analysis_util", "_icon"),
    ],
)
def test_rating_lists_keep_the_word_null_on_either_pandas(real_pandas, monkeypatch, module, lookup):
    # pandas reads the rated word "null" as a missing value: pandas 3 then emptied the whole lookup, pandas 2 rated "nan"
    lib = os.path.join(os.path.dirname(_SRC), "lib")
    gui_io = mock.MagicMock(
        concreteness_libPath=os.path.join(lib, "concretenessLib"), iconicity_libPath=os.path.join(lib, "iconicityLib")
    )
    monkeypatch.setitem(sys.modules, "GUI_IO_util", gui_io)
    ratings = getattr(_load(module, real_pandas, monkeypatch), lookup)
    assert len(ratings) > 10000
    assert "null" in ratings and "nan" not in ratings


def test_group_stats_use_the_sample_standard_deviation_on_either_pandas(real_pandas, monkeypatch):
    # pandas 3 calls np.std as numpy's population std (ddof=0); pandas 2 swapped it for the sample std
    stats = _load("statistics_csv_util", real_pandas, monkeypatch)
    named = [f for f in stats.group_stat_functions() if isinstance(f, str)]
    assert named == ["sum", "mean", "median", "std", "min", "max"]
    df = real_pandas.DataFrame({"g": ["a", "a", "a", "b"], "x": [1.0, 2.0, 3.0, 5.0]})
    out = df.groupby("g")["x"].agg(named)
    assert out.loc["a", "std"] == 1.0  # sample std of 1, 2, 3 (the population std would be 0.816)
    assert real_pandas.isna(out.loc["b", "std"])  # one value: no sample std, written as a blank
