"""Word sense induction's model step: each occurrence of a keyword as a vector, k-means over a keyword's vectors
(its senses), and each occurrence matched to its nearest sense.

An occurrence's vector is the last four hidden layers of the model, concatenated, averaged over the word's pieces
(sub-word tokens). Pieces are matched to words by the tokenizer's character offsets
(bert_context_embeddings_util.piece_words), so any Hugging Face model with a fast tokenizer works: BERT's ##
pieces, RoBERTa's and Qwen's byte pairs. Until 1.6.57 the pieces were glued back by their "##" marks, which only
BERT WordPiece models have, so WSI was fixed to bert-base-uncased. With bert-base-uncased (still the default) the
vectors and senses are the same as before.

Tested in tests/test_WSI_classes.py (grouping, k, matching; the model run is checked by the tool sweep).
"""

from collections import defaultdict
import random

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_similarity

import bert_context_embeddings_util

SEED = 0
BATCH_SIZE = 32
CHUNK_WORDS = 200  # a longer sentence is cut into pieces of this many words; 200 words stay under 512 pieces
MAX_PIECES = 512


def sentence_chunks(sentences, chunk_words=CHUNK_WORDS):
    """[(user, words)]: each sentence (index, text, document) as its words, cut into chunks of chunk_words.
    user is "index<sep>document", the ID the senses file carries for an occurrence."""
    out = []
    for sentence in sentences:
        words = sentence[1].split()
        user = "<sep>".join([str(sentence[0]), sentence[-1]])
        for i in range(0, len(words), chunk_words):
            out.append((user, words[i : i + chunk_words]))
    return out


def length_order(lengths):
    """The chunks shortest first, the order (np.argsort) the model has always seen them in. k-means starts from
    the vectors in this order, so keeping it keeps bert-base-uncased's senses as they were."""
    return [int(i) for i in np.argsort(np.array(lengths))]


def word_vectors(words, piece_word, piece_vectors, keep):
    """[(word, vector)] for each word in keep: the mean of its pieces' vectors, in word order."""
    rows = defaultdict(list)
    for i, w in enumerate(piece_word):
        if w is not None and words[w] in keep:
            rows[w].append(i)
    return [(words[w], np.asarray(piece_vectors)[rows[w]].mean(axis=0)) for w in sorted(rows)]


def occurrence_vectors(tokenizer, model, sentences, keep, batch_size=BATCH_SIZE):
    """[(user, word, vector)] for every occurrence of a word in keep, in the chunks' length order."""
    import torch

    chunks = [(u, ws) for u, ws in sentence_chunks(sentences) if keep.intersection(ws)]
    joined = [bert_context_embeddings_util.join_words(ws) for _u, ws in chunks]
    lengths = [len(tokenizer(text, truncation=True, max_length=MAX_PIECES)["input_ids"]) for text, _ in joined]
    order = length_order(lengths)
    device = next(model.parameters()).device
    out = []
    for b in range(0, len(order), batch_size):
        idx = order[b : b + batch_size]
        enc = tokenizer(
            [joined[i][0] for i in idx],
            return_offsets_mapping=True,
            return_special_tokens_mask=True,
            truncation=True,
            max_length=MAX_PIECES,
            padding=True,
            return_tensors="pt",
        )
        offsets = enc.pop("offset_mapping").tolist()
        special = enc.pop("special_tokens_mask").tolist()
        with torch.no_grad():
            layers = model(**enc.to(device), output_hidden_states=True).hidden_states
        # the last four layers side by side: last, second to last, third, fourth to last
        stacked = torch.cat([layers[-1], layers[-2], layers[-3], layers[-4]], dim=-1).cpu().numpy()
        for k, i in enumerate(idx):
            user, words = chunks[i]
            spans = joined[i][1]
            pieces = bert_context_embeddings_util.piece_words(offsets[k], spans, [bool(s) for s in special[k]])
            out.extend((user, w, v) for w, v in word_vectors(words, pieces, stacked[k], keep))
    return out


def load_model(model_id):
    """(tokenizer, model) on the GPU when there is one."""
    import torch
    from transformers import AutoModel, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModel.from_pretrained(model_id)
    model.eval()
    model.to(torch.device("cuda" if torch.cuda.is_available() else "cpu"))
    return tokenizer, model


def seeded_shuffle(data, seed=SEED):
    """The vectors in an order k-means does not depend on the corpus' order for, but the same order on every
    RUN: k-means is seeded, and an unseeded shuffle made it start from different points each time."""
    random.Random(seed).shuffle(data)
    return data


def candidate_ks(k_range, n_samples):
    """The numbers of senses to try: k_range is (min, max), both INCLUSIVE, as the GUI sliders read.

    The silhouette score needs 2 <= k <= n_samples - 1, so values outside that are dropped.
    """
    return [k for k in range(max(2, k_range[0]), k_range[1] + 1) if k <= n_samples - 1]


def best_k(scores):
    """The k with the highest silhouette score, from a {k: score} dict; the smaller k on ties."""
    return max(sorted(scores), key=lambda k: scores[k])


class TooFewOccurrences(ValueError):
    """A keyword with fewer occurrences than the smallest number of sense clusters; WSI_util.get_centroids
    skips it and names it in one warning."""

    def __init__(self, word, occurrences, needed):
        super().__init__(f'Too few occurrences of "{word}" for word sense induction.')
        self.word, self.occurrences, self.needed = word, occurrences, needed


def cluster_embeddings(data, k_range, w, rs=SEED):
    """The centroids of the k (in k_range) with the best silhouette score."""
    ks = candidate_ks(k_range, len(data))
    if not ks:
        raise TooFewOccurrences(w, len(data), max(2, k_range[0]))
    centroids = {}
    scores = {}
    for k in ks:
        km = KMeans(k, random_state=rs)
        scores[k] = silhouette_score(data, km.fit_predict(data))
        centroids[k] = km.cluster_centers_
    return centroids[best_k(scores)]


def match(occurrences, centroids_d):
    """[(user, word, sense)] for each occurrence: the nearest centroid of its word (cosine)."""
    by_word = defaultdict(list)
    for n, (user, word, vector) in enumerate(occurrences):
        if word in centroids_d:
            by_word[word].append((n, user, vector))
    out = []
    for word, rows in by_word.items():
        sims = cosine_similarity(np.array([v for _n, _u, v in rows]), centroids_d[word])
        out.extend(
            (n, user, word, int(label)) for (n, user, _v), label in zip(rows, np.argmax(sims, axis=1), strict=True)
        )
    return [(user, word, label) for _n, user, word, label in sorted(out)]
