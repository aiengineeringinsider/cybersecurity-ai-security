from loss_model import simulate, summary

A = simulate(0.3, 50_000, 900_000, years=20_000)
B = simulate(0.08, 50_000, 900_000, years=20_000)


def test_quiet_years():
    assert abs(sum(t == 0 for t in A) / len(A) - 0.741) < 0.02  # exp(-0.3)


def test_control_helps():
    assert summary(B, 250_000)["mean"] < summary(A, 250_000)["mean"]


def test_repeatable():
    assert simulate(0.3, 1, 2, years=50) == simulate(0.3, 1, 2, years=50)
