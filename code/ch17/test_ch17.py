from pathlib import Path
from check_workflow import check
H = Path(__file__).parent
def test_risky(): assert len(check((H / "risky.yml").read_text())) == 4
def test_safe(): assert check((H / "safe.yml").read_text()) == []
