"""Score yourself against a job track, and list the next three things to learn."""

TRACKS = {  # skill: the level that a new hire needs, from 0 to 4
    "SOC and response": {"networks": 2, "identity": 2, "siem": 3, "response": 3, "scripting": 2},
    "Cloud security": {"identity": 3, "cloud": 3, "containers": 2, "code": 2, "scripting": 3},
    "AI security": {"identity": 2, "llm": 3, "agents": 3, "code": 3, "threat models": 3},
    "Governance": {"risk": 3, "frameworks": 3, "writing": 3, "identity": 1, "response": 1},
}


def gaps(track, me):
    need = TRACKS[track]
    missing = {skill: level - me.get(skill, 0) for skill, level in need.items()}
    covered = sum(min(me.get(s, 0), n) for s, n in need.items()) / sum(need.values())
    todo = sorted((s for s, g in missing.items() if g > 0), key=lambda s: (-missing[s], s))
    return round(covered, 2), todo[:3]


if __name__ == "__main__":
    me = {"networks": 2, "scripting": 3, "code": 3, "llm": 3, "identity": 1, "writing": 3}
    for track in TRACKS:
        share, todo = gaps(track, me)
        print(f"{track:17} {share:.0%}  next: {', '.join(todo)}")
