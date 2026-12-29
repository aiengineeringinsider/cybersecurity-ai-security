"""Compare an alert triage assistant with a simple rule, on labelled alerts."""


def scores(labels, guesses):
    pairs = list(zip(labels, guesses))
    hit = sum(y and g for y, g in pairs)
    false_alarm = sum(g and not y for y, g in pairs)
    missed = sum(y and not g for y, g in pairs)
    return {
        "precision": hit / (hit + false_alarm) if hit + false_alarm else 0.0,
        "recall": hit / (hit + missed) if hit + missed else 0.0,
        "missed": missed,
    }


def real_share(base_rate, recall, false_rate):
    """Of the alerts that are raised, which share is real? (Bayes' rule)"""
    real = base_rate * recall
    return real / (real + (1 - base_rate) * false_rate)


def monthly_cost(alerts, minutes_person, share_checked, person_hour, per_alert):
    hours = alerts * share_checked * minutes_person / 60
    return round(hours * person_hour + alerts * per_alert)


if __name__ == "__main__":
    truth = [1] * 10 + [0] * 90
    rule = [1] * 7 + [0] * 3 + [1] * 20 + [0] * 70
    assistant = [1] * 9 + [0] * 1 + [1] * 6 + [0] * 84
    for name, guess in (("simple rule", rule), ("assistant", assistant)):
        s = scores(truth, guess)
        print(
            f"{name:12} precision {s['precision']:.0%}  recall {s['recall']:.0%}  missed {s['missed']}"
        )
    for base in (0.10, 0.001):
        print(
            f"base rate {base:.1%}: {real_share(base, 0.90, 0.067):.1%} of raised alerts are real"
        )
    print("all by hand:", monthly_cost(3000, 12, 1.0, 70, 0))
    print("assistant first:", monthly_cost(3000, 12, 0.25, 70, 0.04))
