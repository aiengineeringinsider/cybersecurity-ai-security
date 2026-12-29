from beacon import find_beacons, sample
def test_finds_beacon(): assert any(r[2] == "203.0.113.9" for r in find_beacons(sample()))
def test_ignores_person(): assert not any(r[2] == "198.51.100.7" for r in find_beacons(sample()))
def test_time_service_is_a_false_positive(): assert any(r[2] == "10.10.20.10" for r in find_beacons(sample()))
