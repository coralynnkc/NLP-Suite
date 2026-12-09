"""The vendored Maverick (src/maverick_vendored.py): its pure-Python parts, the restricted checkpoint reader, and the
chunking of long documents (coreference_neural_util.chunk_spans).

The model's own computation is the original's: on three sample stories it gave the same tokens, clusters and
character spans as maverick-coref 1.0.7 (9 Dec 2026), and the sweep recipe coreference_Maverick compares its
clusters with the last release.
"""

import ast
import importlib.util
import io
import os
import pathlib
import pickle

import _real_pandas
import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def mv():
    """The module, loaded with the real numpy (conftest stubs it); torch is needed only to load the model."""
    try:
        _, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real numpy not available: {exc}")
    spec = importlib.util.spec_from_file_location("maverick_vendored_real", os.path.join(_SRC, "maverick_vendored.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    _real_pandas.swap_out(saved)


def test_eos_mask_links_each_subtoken_to_the_later_ones_of_its_sentence(mv):
    # two sentences ending at sub-tokens 2 and 4; as the original's cell-by-cell loop, a sentence's last sub-token
    # also starts the next block
    mask = mv.eos_mask(5, [2, 4])
    assert mask.tolist() == [
        [1, 1, 1, 0, 0],
        [0, 1, 1, 0, 0],
        [0, 0, 1, 1, 1],
        [0, 0, 0, 1, 1],
        [0, 0, 0, 0, 1],
    ]


def test_char_offsets_follow_the_text_across_line_breaks_and_double_spaces(mv):
    text = "Ann left.\n\nShe  came back."
    offsets = mv._char_offsets(text, [["Ann", "left", "."], ["She", "came", "back", "."]])
    assert [text[s : e + 1] for s, e in offsets] == ["Ann", "left", ".", "She", "came", "back", "."]
    assert offsets[3] == (11, 13)  # the original counted one space between sentences: (10, 12), "\nSh"


def test_clusters_join_chains_of_antecedents(mv):
    m2a = [[(5, 5), (1, 2)], [(9, 9), (5, 5)], [(20, 21), (15, 15)]]
    assert mv.create_clusters(m2a, []) == [((1, 2), (5, 5), (9, 9)), ((15, 15), (20, 21))]


def test_singletons_are_placed_in_text_order(mv):
    assert mv.create_clusters([[(9, 9), (5, 5)]], [(1, 1), (30, 30)]) == [((1, 1),), ((5, 5), (9, 9)), ((30, 30),)]


def test_pronoun_groups_and_mention_categories(mv):
    assert mv.get_pronoun_id({"she"}) == mv.get_pronoun_id({"her"}) == 3
    assert mv.get_pronoun_id({"the", "lady"}) == -1
    she, her, he = ({"she"}, 3), ({"her"}, 3), ({"he"}, 2)
    lady, old_lady = ({"lady"}, -1), ({"old", "lady"}, -1)
    assert mv.get_category_id(she, her) == mv.CATEGORIES["pron-pron-comp"]
    assert mv.get_category_id(she, he) == mv.CATEGORIES["pron-pron-no-comp"]
    assert mv.get_category_id(she, lady) == mv.CATEGORIES["pron-ent"]
    assert mv.get_category_id(lady, lady) == mv.CATEGORIES["match"]
    assert mv.get_category_id(old_lady, lady) == mv.CATEGORIES["contain"]


def test_token_offsets_skip_speaker_tokens(mv):
    # sub-tokens: <s> [SPEAKER_START] - [SPEAKER_END] Ann she </s> -> words 0..5, of which 0..2 are the speaker's
    subtoken_map = [None, 0, 1, 2, 3, 4, None]
    new_token_map = [None, None, None, 0, 1]
    assert mv.original_token_offsets([[(4, 4), (5, 5)]], subtoken_map, new_token_map) == [((0, 0), (1, 1))]


def test_checkpoint_config_is_read_as_plain_dicts(mv):
    # what omegaconf pickles: a DictConfig whose _content holds AnyNodes with a _val
    node = mv._ConfigObject()
    node.state = {"_metadata": None, "_val": "microsoft/deberta-v3-large"}
    config = mv._ConfigObject()
    config.state = {"_metadata": None, "_parent": None, "_content": {"huggingface_model_name": node}}
    assert mv._plain({"model": config}) == {"model": {"huggingface_model_name": "microsoft/deberta-v3-large"}}


def test_checkpoint_reader_refuses_anything_that_could_run_code(mv):
    class Evil:
        def __reduce__(self):
            return (os.system, ("echo pwned",))

    with pytest.raises(pickle.UnpicklingError, match="posix.system|nt.system|os.system"):
        mv._RestrictedUnpickler(io.BytesIO(pickle.dumps(Evil()))).load()


def test_omegaconf_objects_are_read_without_omegaconf(mv):
    # a DictConfig as omegaconf pickles it (protocol 2): its class by name, then its state {"_content": {"a": 1}}
    data = b"\x80\x02comegaconf.dictconfig\nDictConfig\n)\x81}(X\x08\x00\x00\x00_content}(X\x01\x00\x00\x00aK\x01uub."
    loaded = mv._RestrictedUnpickler(io.BytesIO(data)).load()
    assert type(loaded).__name__ == "DictConfig"
    assert mv._plain(loaded) == {"a": 1}


def test_long_documents_are_cut_between_sentences():
    import coreference_neural_util

    text = "One two three. Four five. Six seven eight nine. Ten."
    spans = [(0, 14), (15, 25), (26, 47), (48, 52)]
    chunks = coreference_neural_util.chunk_spans(spans, text, max_words=5)
    assert [text[s:e] for s, e in chunks] == ["One two three. Four five.", "Six seven eight nine. Ten."]
    # a sentence longer than the limit is a chunk of its own
    assert coreference_neural_util.chunk_spans([(0, 14)], text, max_words=2) == [(0, 14)]
    assert coreference_neural_util.chunk_spans([], "", max_words=5) == []


def test_nothing_imports_the_maverick_package_hydra_or_lightning():
    found = []
    for path in sorted(pathlib.Path(_SRC).glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            banned = ("maverick", "hydra", "pytorch_lightning", "lightning", "omegaconf")
            found += [f"{path.name}:{node.lineno} {n}" for n in names if n.split(".")[0] in banned]
    assert found == []
