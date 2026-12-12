"""Shape of stories: a document's sentiment vector (1.6.59 took it off DataFrame.iterrows())."""

import random

import pytest

try:
    import shape_of_stories_vectorizer_util as v
except (ImportError, SystemExit):  # pragma: no cover - defensive
    pytest.skip("shape_of_stories_vectorizer_util dependencies not available", allow_module_level=True)


def old_loop(scores, window_size, vector_size):
    """The loop as it ran until 1.6.58, over row indexes instead of df.iterrows()/df.iloc (same values)."""
    sentimentVector = []
    addIndex = int(len(scores) / vector_size)
    bucket = vector_size
    window = [scores[i] for i in range(len(scores)) if i < window_size]
    mod = None
    for i in range(len(scores)):
        if i >= (window_size - 1):
            if i + 1 < len(scores):
                window.append(scores[i + 1])
                del window[0]
        try:
            mod = i % addIndex
        except Exception:
            pass
        if mod == 0 and bucket > 0:
            bucket -= 1
            sentimentVector.append(sum(window) / len(window))
    return sentimentVector


@pytest.mark.parametrize("n", [10, 11, 37, 100, 1003])
@pytest.mark.parametrize("window_size", [1, 3, 5, 9])
def test_same_vector_as_the_old_loop(n, window_size):
    rng = random.Random(n * 31 + window_size)
    scores = [rng.uniform(-1, 1) for _ in range(n)]
    assert v.sentiment_vector(scores, window_size, 10) == old_loop(scores, window_size, 10)


def test_ten_buckets_on_a_rising_story():
    scores = [float(i) for i in range(100)]
    vec = v.sentiment_vector(scores, 5, 10)
    assert len(vec) == 10
    assert vec == sorted(vec)
