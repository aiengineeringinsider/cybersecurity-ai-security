import pathlib, yaml
from check_model import review

M = yaml.safe_load(pathlib.Path(__file__).with_name("payment.yaml").read_text())


def test_finds_missing_test():
    assert review(M) == ["T3: no test"]


def test_finds_uncovered_flow():
    m = {
        "flows": M["flows"],
        "threats": [t for t in M["threats"] if t["flow"] != "F4"],
    }
    assert "F4: crosses a boundary, but has no threat" in review(m)
