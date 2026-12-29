from readiness import TRACKS, gaps
def test_complete(): assert gaps("Governance", TRACKS["Governance"]) == (1.0, [])
def test_extra_skill_does_not_hide_a_gap(): assert gaps("Governance", {"risk": 9})[0] < 0.3
