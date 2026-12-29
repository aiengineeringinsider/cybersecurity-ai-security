from check_breach import find_gaps
OK = dict(time="1", action="login", technique="T1078", source="p2", prevent="MFA", detect="login log")
def test_ok(): assert find_gaps([OK]) == []
def test_sub(): assert find_gaps([{**OK, "technique": "T1021.001"}]) == []
def test_gap(): assert len(find_gaps([{**OK, "source": "", "technique": "TX"}])) == 2
