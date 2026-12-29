from evaluate import monthly_cost, real_share, scores
def test_scores(): assert scores([1, 1, 0, 0], [1, 0, 1, 0]) == {"precision": .5, "recall": .5, "missed": 1}
def test_none_raised(): assert scores([1], [0])["precision"] == 0
def test_base_rate(): assert real_share(.001, .9, .067) < .02 < real_share(.1, .9, .067)
def test_cost(): assert monthly_cost(60, 1, 1, 70, 0) == 70
