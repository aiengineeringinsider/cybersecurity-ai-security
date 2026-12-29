from subnets import path
def test_direct(): assert path("10.10.20.21/24", "10.10.20.10").startswith("direct")
def test_routed(): assert path("10.10.20.21/24", "10.10.30.10").startswith("through")
def test_bad_prefix(): assert path("10.10.20.21/16", "10.10.30.10").startswith("direct")
