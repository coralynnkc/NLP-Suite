"""Narrative analysis (ALL): which tools RUN opens for the ticks (SCRIPTS, scripts_to_open), read from the source since
the GUI builds a Tk window at import."""

import ast
import pathlib

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
GUI = SRC / "narrative_analysis_ALL_main.py"


def _namespace():
    source = GUI.read_text(encoding="utf-8")
    tree = ast.parse(source)
    ns: dict = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") in ("SCRIPTS", "SECTIONS") for t in node.targets):
            exec(ast.get_source_segment(source, node), ns)
        if isinstance(node, ast.FunctionDef) and node.name == "scripts_to_open":
            exec(ast.get_source_segment(source, node), ns)
    return ns


def test_every_tick_names_a_tool_that_exists():
    ns = _namespace()
    names = [name for _key, _title, ticks in ns["SECTIONS"] for _label, name in ticks]
    assert len(names) == len(set(names))
    for name in names:
        assert (SRC / ns["SCRIPTS"][name]).is_file(), name


def test_characters_via_DBpedia_opens_the_knowledge_graphs_only():
    # it opened the gender annotator too (the gender condition named it by mistake)
    assert _namespace()["scripts_to_open"]({"characters_DBpedia_YAGO_var"}) == ["knowledge_graphs_main.py"]


def test_a_tool_named_by_several_ticks_opens_once_in_order():
    scripts = _namespace()["scripts_to_open"]({"space_GIS_var", "time_NER_var", "space_NER_var", "SVO_var"})
    assert scripts == ["NER_main.py", "GIS_main.py", "SVO_main.py"]
