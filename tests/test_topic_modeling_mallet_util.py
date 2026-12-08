"""MALLET topic modeling: the command lines, and when a run counts as failed.

--optimize-interval used to receive the NUMBER OF TOPICS (so 5 topics re-optimized every 5 iterations and
50 topics every 50); it is an iteration count, fixed here at 20. The failure check fired only when BOTH
output files were missing, so a half-finished run went on to the csv conversion.
"""

import os
import sys
from unittest.mock import MagicMock, patch

with patch.dict(sys.modules, {m: MagicMock() for m in ("file_converter_util",) if m not in sys.modules}):
    import topic_modeling_mallet_util as mallet


def _commands(optimize, num_topics=50):
    return mallet.mallet_commands(
        ["java", "-cp", "x"], "in dir", "f.mallet", num_topics, optimize, "s.gz", "k.tsv", "c"
    )


def test_import_command():
    import_cmd, _ = _commands(optimize=True)
    assert import_cmd == [
        "java",
        "-cp",
        "x",
        "cc.mallet.classify.tui.Text2Vectors",
        "--input",
        "in dir",
        "--output",
        "f.mallet",
        "--keep-sequence",
        "--remove-stopwords",
    ]


def test_optimize_interval_is_not_the_number_of_topics():
    _, train_cmd = _commands(optimize=True, num_topics=50)
    i = train_cmd.index("--optimize-interval")
    assert train_cmd[i + 1] == str(mallet.OPTIMIZE_INTERVAL) == "20"
    assert train_cmd[train_cmd.index("--num-topics") + 1] == "50"


def test_no_optimize_flag_when_off():
    _, train_cmd = _commands(optimize=False)
    assert "--optimize-interval" not in train_cmd


def test_train_command_outputs():
    _, train_cmd = _commands(optimize=False)
    assert train_cmd[-6:] == ["--output-state", "s.gz", "--output-topic-keys", "k.tsv", "--output-doc-topics", "c"]


def test_either_missing_output_is_a_failure(tmp_path):
    keys, comp = tmp_path / "keys.tsv", tmp_path / "comp"
    keys.write_text("0\t1.0\tword\n")
    assert mallet.mallet_outputs_missing(str(keys), str(comp)) == [str(comp)]
    comp.write_text("0\tdoc\t1.0\n")
    assert mallet.mallet_outputs_missing(str(keys), str(comp)) == []
    os.remove(keys)
    assert mallet.mallet_outputs_missing(str(keys), str(comp)) == [str(keys)]


def test_shares_gensim_corpus_size_advice():
    # an error only for 0 or 1 documents; advice, not a default-No dialog, under 50
    assert mallet.corpus_size_advice(1)[0] == "error"
    assert mallet.corpus_size_advice(20)[0] == "advice"
    assert mallet.corpus_size_advice(872)[0] == ""


# MALLET runs through Java directly (1.6.57): bin/mallet broke on paths with spaces and ran whatever `java` was on
# the PATH. The command is bin/mallet's own, with the jars of either layout on the class path.


def test_java_command_puts_either_layout_on_the_class_path():
    folder = os.path.join("Users", "Jane Doe", "mallet")  # a space is fine: one argument
    new = mallet.java_command("jre/bin/java", folder, "2.1")
    assert new[0] == "jre/bin/java"
    assert "-Dfile.encoding=UTF-8" in new and "-Djava.awt.headless=true" in new
    assert new[-2:] == ["-classpath", os.path.join(folder, "lib", "*")]
    old = mallet.java_command("java", folder, "2.0.8")
    assert old[-1].split(os.pathsep) == [os.path.join(folder, "class"), os.path.join(folder, "lib", "mallet-deps.jar")]


def test_train_command_runs_the_topic_trainer():
    _, train_cmd = _commands(optimize=False)
    assert train_cmd[:5] == ["java", "-cp", "x", "cc.mallet.topics.tui.TopicTrainer", "--input"]


def test_setup_mallet_comes_before_the_bundled_one(tmp_path, monkeypatch):
    def folder(name, sub):
        d = tmp_path / name
        (d / "bin").mkdir(parents=True)
        (d / sub).mkdir()
        return str(d)

    import types

    monkeypatch.setattr(mallet, "IO_libraries_util", types.SimpleNamespace(MALLET_version_of_folder=_version_of_folder))
    mine, bundled, wrong = folder("mine", "class"), folder("bundled", "lib"), folder("wrong", "docs")
    assert mallet.choose_MALLET_dir(mine, bundled) == mine
    assert mallet.choose_MALLET_dir("", bundled) == bundled
    assert mallet.choose_MALLET_dir(wrong, bundled) == bundled  # a folder that is not MALLET is passed over
    assert mallet.choose_MALLET_dir(str(tmp_path / "gone"), None) is None


def _version_of_folder(names):  # IO_libraries_util is stubbed here; its own test covers the real one
    names = set(names)
    if "bin" in names and "lib" in names:
        return "2.1"
    if "bin" in names and "class" in names:
        return "2.0.8"
    return None


# MALLET 2.1 needs jdk.jshell; on a Java without it every command stopped with NoClassDefFoundError, and the user
# saw only that the outputs were missing. Now the run stops first and says why (1.6.57).


def test_jshell_is_found_in_list_modules_output():
    assert mallet.java_has_jshell("java.base@17.0.21\njdk.jshell@17.0.21\njdk.zipfs@17.0.21\n")
    assert not mallet.java_has_jshell("java.base@17.0.21\njdk.jshell.extra@1\n")
    assert not mallet.java_has_jshell("")


def test_only_mallet_2_1_on_a_java_without_jshell_is_stopped(tmp_path, monkeypatch):
    import subprocess
    import types

    layouts = {"old": "2.0.8", "new": "2.1"}
    for name in layouts:
        (tmp_path / name).mkdir()
    runs = []

    def fake_run(cmd, **kw):
        runs.append(cmd)
        return types.SimpleNamespace(returncode=0, stdout=fake_run.stdout)

    monkeypatch.setattr(mallet.subprocess, "run", fake_run)
    for name, version in layouts.items():
        monkeypatch.setattr(mallet.IO_libraries_util, "MALLET_version_of_folder", lambda names, v=version: v)
        fake_run.stdout = "java.base@17\n"
        assert mallet.jshell_missing(str(tmp_path / name), "java") is (version == "2.1")
        fake_run.stdout = "java.base@17\njdk.jshell@17\n"
        assert mallet.jshell_missing(str(tmp_path / name), "java") is False
    assert len(runs) == 2  # Java is asked only for the 2.1 folder

    def broken(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, 60)

    monkeypatch.setattr(mallet.subprocess, "run", broken)
    assert mallet.jshell_missing(str(tmp_path / "new"), "java") is False  # cannot tell: let MALLET run
