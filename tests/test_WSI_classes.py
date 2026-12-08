"""Tests for src/WSI_classes.py.

Split from test_WSI.py (23 Nov 2026), whose docstring was:

Word sense induction (WSI_classes / WSI_util): the helpers that pick WHICH vector and WHICH k. Since 1.6.57 the
vectors come from any model: word pieces are matched to words by character offsets, not BERT's "##" marks.

The keyword's vector used to be read one position too early: the model input starts with [CLS], the
wordpiece list does not, so position token_i held the PREVIOUS wordpiece. Senses were induced from the
word before the keyword. The k-means range also dropped its maximum, and a single keyword missing
from the corpus aborted the run.
"""

import sys
from unittest.mock import MagicMock

for _mod in (
    "sklearn",
    "sklearn.metrics",
    "sklearn.cluster",
    "sklearn.metrics.pairwise",
    "torch",
    "torch.nn",
    "transformers",
    "tqdm",
):
    sys.modules.setdefault(_mod, MagicMock())


import os  # noqa: E402

import _real_pandas  # noqa: E402
import pytest  # noqa: E402

import WSI_classes  # noqa: E402


@pytest.fixture
def real():
    """WSI_classes and bert_context_embeddings_util loaded fresh on real numpy; yields (module, numpy)."""
    try:
        _pd, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real numpy not available: {exc}")
    import importlib.util

    import numpy

    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")

    def load(name):
        spec = importlib.util.spec_from_file_location(name, os.path.join(src, name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    # scikit-learn stays stubbed: importing the real one (and SciPy) here, mid-run, made a later test segfault
    sk = ("sklearn", "sklearn.cluster", "sklearn.metrics", "sklearn.metrics.pairwise")
    old_sk = {k: sys.modules.get(k) for k in sk}
    sys.modules.update({k: MagicMock() for k in sk})
    old_bce = sys.modules.get("bert_context_embeddings_util")
    sys.modules["bert_context_embeddings_util"] = load("bert_context_embeddings_util")
    try:
        yield load("WSI_classes"), numpy
    finally:
        for k, v in old_sk.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
        if old_bce is None:
            sys.modules.pop("bert_context_embeddings_util", None)
        else:
            sys.modules["bert_context_embeddings_util"] = old_bce
        _real_pandas.swap_out(saved)


class TestSentenceChunks:
    def test_user_is_index_and_document(self):
        assert WSI_classes.sentence_chunks([(3, "the bank of the river", "a.txt")]) == [
            ("3<sep>a.txt", ["the", "bank", "of", "the", "river"])
        ]

    def test_long_sentence_is_cut_into_chunks(self):
        words = " ".join(f"w{i}" for i in range(5))
        got = WSI_classes.sentence_chunks([(0, words, "a.txt")], chunk_words=2)
        assert [ws for _u, ws in got] == [["w0", "w1"], ["w2", "w3"], ["w4"]]
        assert {u for u, _ws in got} == {"0<sep>a.txt"}


class TestLengthOrder:
    def test_shortest_first(self, real):
        WSI, np = real
        assert WSI.length_order([5, 3, 9]) == [1, 0, 2]


class TestWordVectors:
    def test_pieces_of_a_word_are_averaged(self, real):
        WSI, np = real
        # "mclendon" in three pieces (mc ##len ##don), as bert-base-uncased splits it; specials are None
        words = ["mclendon", "said"]
        piece_word = [None, 0, 0, 0, 1, None]
        vectors = [[0, 0], [1, 1], [2, 2], [3, 6], [9, 9], [0, 0]]
        got = WSI.word_vectors(words, piece_word, vectors, {"mclendon"})
        assert [w for w, _v in got] == ["mclendon"]
        assert got[0][1].tolist() == [2, 3]

    def test_each_occurrence_in_word_order(self, real):
        WSI, np = real
        words = ["bank", "and", "bank"]
        got = WSI.word_vectors(words, [None, 0, 1, 2, None], [[0], [1], [2], [3], [0]], {"bank"})
        assert [(w, v.tolist()) for w, v in got] == [("bank", [1]), ("bank", [3])]

    def test_byte_pair_pieces_work_too(self, real):
        WSI, np = real
        # RoBERTa-style: the pieces come from character offsets, so no "##" marks are needed
        bce = sys.modules["bert_context_embeddings_util"]

        text, spans = bce.join_words(["the", "riverbank"])
        offsets = [(0, 0), (0, 3), (3, 9), (9, 13), (0, 0)]  # <s> the " river" bank </s>
        pieces = bce.piece_words(offsets, spans, [True, False, False, False, True])
        got = WSI.word_vectors(["the", "riverbank"], pieces, [[0], [1], [4], [6], [0]], {"riverbank"})
        assert got[0][1].tolist() == [5]


class TestMatch:
    def test_nearest_centroid_in_occurrence_order(self, real, monkeypatch):
        WSI, np = real

        def cos(a, b):
            a = np.asarray(a, float)
            b = np.asarray(b, float)
            return (a / np.linalg.norm(a, axis=1, keepdims=True)) @ (b / np.linalg.norm(b, axis=1, keepdims=True)).T

        monkeypatch.setattr(WSI, "cosine_similarity", cos)
        centroids = {"bank": np.array([[1.0, 0.0], [0.0, 1.0]]), "time": np.array([[1.0, 1.0], [-1.0, 1.0]])}
        occurrences = [
            ("0<sep>a", "bank", np.array([0.1, 2.0])),
            ("1<sep>a", "time", np.array([-2.0, 1.0])),
            ("2<sep>a", "bank", np.array([3.0, 0.2])),
            ("3<sep>a", "gone", np.array([1.0, 1.0])),  # no centroids: left out
        ]
        assert WSI.match(occurrences, centroids) == [
            ("0<sep>a", "bank", 1),
            ("1<sep>a", "time", 1),
            ("2<sep>a", "bank", 0),
        ]


class TestCandidateKs:
    def test_maximum_is_included(self):
        # GUI sliders read MIN 4, MAX 6: all three are tried (it used to be 4 and 5)
        assert WSI_classes.candidate_ks((4, 6), n_samples=100) == [4, 5, 6]

    def test_capped_by_occurrences(self):
        # silhouette needs k <= n_samples - 1
        assert WSI_classes.candidate_ks((2, 6), n_samples=4) == [2, 3]

    def test_never_below_two(self):
        assert WSI_classes.candidate_ks((1, 3), n_samples=100) == [2, 3]

    def test_too_few_occurrences_gives_nothing(self):
        assert WSI_classes.candidate_ks((4, 6), n_samples=3) == []


class TestBestK:
    def test_highest_score(self):
        assert WSI_classes.best_k({2: 0.1, 3: 0.4, 4: 0.2}) == 3

    def test_negative_scores(self):
        assert WSI_classes.best_k({2: -0.3, 3: -0.1}) == 3

    def test_tie_goes_to_fewer_senses(self):
        assert WSI_classes.best_k({4: 0.5, 2: 0.5}) == 2
