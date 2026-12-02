"""The Windows zip's path budget (#1653): see tests/zip_path_budget.py."""

import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zip_path_budget  # noqa: E402


def test_budget_leaves_room_for_the_install_folder_and_the_update():
    # 259 - len("C:\Users\<20>\AppData\Local\Programs\NLP-Suite-windows-x64\") - 17
    assert zip_path_budget.budget() == 259 - 75 - 17 == 167


def test_the_1_6_49_offender_is_over_budget():
    # pyLDAvis 3.4.1 ships a copy of setuptools under pyLDAvis/lib; its deepest pyc was 169 characters
    name = (
        "NLP_Suite/python-env/Lib/site-packages/pyLDAvis/lib/python3.11/site-packages/setuptools/config/"
        "_validate_pyproject/__pycache__/fastjsonschema_validations.cpython-311.pyc"
    )
    assert len(name) == 169
    assert zip_path_budget.too_long([name, "NLP_Suite/src/x.py"], zip_path_budget.budget()) == [(169, name)]


def test_main_fails_on_a_long_path_and_passes_otherwise(tmp_path):
    ok, bad = tmp_path / "ok.zip", tmp_path / "bad.zip"
    with zipfile.ZipFile(ok, "w") as zf:
        zf.writestr("NLP_Suite/src/NLP_menu_main.py", "")
    with zipfile.ZipFile(bad, "w") as zf:
        zf.writestr("NLP_Suite/" + "d/" * 80 + "x.py", "")
    assert zip_path_budget.main(["", str(ok)]) == 0
    assert zip_path_budget.main(["", str(bad)]) == 1
