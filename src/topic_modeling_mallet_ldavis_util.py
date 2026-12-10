"""MALLET's topic model in the pyLDAvis view - the page the Gensim topic modeling tool writes.

MALLET's train-topics writes, with --output-state, every token of the corpus with the topic it was assigned to (a
gzipped file: "#doc source pos typeindex type topic", then "#alpha : ...", "#beta : ...", then one line a token).
That is everything pyLDAvis needs: the topic-term and document-topic distributions (the counts smoothed by MALLET's own
beta and alpha), the document lengths, the vocabulary and the term frequencies. Gensim 4 dropped its MALLET wrapper
(LdaMallet), so this reads MALLET's own output instead of converting a model.

    html = mallet_to_ldavis(state_file, html_file)        # '' when pyLDAvis cannot draw it
"""

import collections
import gzip
import inspect
import os
import re
from typing import Any


def read_state(path):
    """(alpha [one a topic], beta, [(document, word, topic)]) from MALLET's --output-state file.

    THE DOCUMENT IS THE ONE ITS SOURCE NAMES when the source ends in a number ("...\\doc00042.txt" is 42) - MALLET's own
    document count follows the order the folder was listed in - and MALLET's count otherwise."""
    alpha, beta, rows = [], 0.01, []
    opener = gzip.open if path.lower().endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("#alpha"):
                alpha = [float(x) for x in line.split(":", 1)[1].split()]
            elif line.startswith("#beta"):
                beta = float(line.split(":", 1)[1])
            elif not line.startswith("#"):
                # "doc source pos typeindex type topic" - THE SOURCE IS A FILE PATH AND CAN HOLD SPACES ("Thread_Anne
                # ... .txt"): the document is read from the left, the word and its topic from the right
                parts = line.split()
                if len(parts) >= 6:
                    rows.append((int(parts[0]), parts[-2], int(parts[-1])))
    return alpha, beta, rows


def ldavis_inputs(alpha, beta, rows, n_docs=None, k=None):
    """(topic_term, doc_topic, doc_lengths, vocab, term_frequency) - the five arguments of pyLDAvis.prepare."""
    n_docs = n_docs if n_docs is not None else (max(d for d, _w, _t in rows) + 1 if rows else 0)
    k = k if k is not None else (len(alpha) or (max(t for _d, _w, t in rows) + 1 if rows else 0))
    vocab = sorted({w for _d, w, _t in rows})
    index = {w: i for i, w in enumerate(vocab)}
    tt = [[0.0] * len(vocab) for _ in range(k)]
    dt = [[0.0] * k for _ in range(n_docs)]
    tf = collections.Counter()
    for d, w, t in rows:
        tt[t][index[w]] += 1
        dt[d][t] += 1
        tf[w] += 1
    alpha = alpha or [0.1] * k
    topic_term = [[(c + beta) / (sum(r) + beta * len(vocab)) for c in r] for r in tt]
    doc_topic = [[(c + alpha[t]) / (sum(r) + sum(alpha)) for t, c in enumerate(r)] for r in dt]
    lengths = [int(sum(r)) for r in dt]
    return topic_term, doc_topic, lengths, vocab, [tf[w] for w in vocab]


def mallet_to_ldavis(state_file, html_file):
    """Write the pyLDAvis page of a MALLET run; the page's path, or '' when it cannot be drawn (no pyLDAvis, or no
    token in the state file)."""
    try:
        import pyLDAvis
    except ImportError:
        return ""
    alpha, beta, rows = read_state(state_file)
    if not rows:
        return ""
    tt, dt, lengths, vocab, tf = ldavis_inputs(alpha, beta, rows)
    keep = [i for i, n in enumerate(lengths) if n > 0]  # a document every word of which was a stopword
    vis = pyLDAvis.prepare(
        tt, [dt[i] for i in keep], [lengths[i] for i in keep], vocab, tf, mds=js_mmds, sort_topics=False
    )
    os.makedirs(os.path.dirname(os.path.abspath(html_file)), exist_ok=True)
    pyLDAvis.save_html(vis, html_file)
    return html_file


def mds_precomputed_kwargs(mds_class) -> dict[str, Any]:
    """The arguments of sklearn.manifold.MDS for a precomputed distance matrix, on old scikit-learn and new.

    pyLDAvis's own mds="mmds" passes dissimilarity="precomputed", which scikit-learn deprecated in 1.8 (in favour of
    metric="precomputed") and has since dropped: on the zip's newer scikit-learn, Gensim topic modeling failed
    with "MDS.__init__() got an unexpected keyword argument 'dissimilarity'" and MALLET lost its pyLDAvis page.
    n_init=4 and a random start were the defaults before 1.8, so the map is drawn as before."""
    params = inspect.signature(mds_class.__init__).parameters
    kw: dict[str, Any] = {"n_components": 2, "random_state": 0, "n_init": 4}
    if "metric_mds" in params:
        kw.update(metric_mds=True, metric="precomputed", init="random")
    else:
        kw["dissimilarity"] = "precomputed"
    return kw


def js_mmds(distributions):
    """pyLDAvis's mmds (metric multidimensional scaling of the topics' Jensen-Shannon distances), passed to
    pyLDAvis as a function so that pyLDAvis does not build the MDS itself (see mds_precomputed_kwargs)."""
    import numpy as np
    from scipy.spatial.distance import pdist, squareform
    from scipy.stats import entropy
    from sklearn.manifold import MDS

    def jensen_shannon(p, q):
        m = 0.5 * (p + q)
        return 0.5 * (entropy(p, m) + entropy(q, m))

    dist = squareform(pdist(np.asarray(distributions, dtype=float), metric=jensen_shannon))
    return MDS(**mds_precomputed_kwargs(MDS)).fit_transform(dist)


def document_number(source):
    """The number at the end of a document's file name ("C:/x/doc00042.txt" -> 42), or None."""
    m = re.search(r"(\d+)\.\w+$", str(source))
    return int(m.group(1)) if m else None
