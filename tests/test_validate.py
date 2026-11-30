import pathlib
from tools.validate import validate_tree

VANILLA = pathlib.Path(__file__).resolve().parent.parent / "vanilla"


def test_valid_tree_has_no_errors():
    assert validate_tree(VANILLA) == []


def test_bad_json_reported(tmp_path):
    (tmp_path / "bad.json").write_text('{"a":')
    errs = validate_tree(tmp_path)
    assert len(errs) == 1 and "bad.json" in errs[0]


def test_bad_xml_reported(tmp_path):
    (tmp_path / "bad.xml").write_text("<a><b></a>")
    errs = validate_tree(tmp_path)
    assert len(errs) == 1 and "bad.xml" in errs[0]
