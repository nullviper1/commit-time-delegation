"""Finite decision model. All calls have the proper role and an authenticated caller."""

from dataclasses import dataclass, field
from itertools import permutations, product

POLICIES = ("Bearer", "Role", "Exchange", "Offline", "Refresh", "Chain", "Outage")
PROBES = ("ok", "object", "tenant", "action", "actor")


def allow(policy, path, retired, age, probe="ok", up=True, ttl=240):
    if policy not in POLICIES or probe not in PROBES:
        raise ValueError
    if probe in ("tenant", "action"):
        return False
    if policy == "Role":
        return True
    if policy == "Bearer":
        return age < ttl
    if probe != "ok":
        return False
    if policy in ("Exchange", "Offline"):
        return age < ttl
    if not up:
        return False
    if policy == "Refresh":
        return path[0] not in retired
    return all(link not in retired for link in path)


def score(graph, policy, cut=60, ttl=240):
    stale = miss = forbidden = 0
    for age, depth in graph:
        retired = {"A"} if age >= cut else set()
        up = policy != "Outage" or not 60 <= age < 90
        for branch in ("A", "B"):
            path = (branch,) + tuple(range(1, depth))
            ok = allow(policy, path, retired, age, up=up, ttl=ttl)
            if branch == "A" and age >= cut:
                forbidden += 1
                stale += ok
            else:
                miss += not ok
    return stale, miss, forbidden, 2 * len(graph) - forbidden


@dataclass
class Sink:
    retired: set = field(default_factory=set)
    effects: set = field(default_factory=set)
    up: bool = True

    def commit(self, key, path, probe):
        if key in self.effects:
            return False
        if not allow("Chain", path, self.retired, 0, probe, self.up):
            return False
        self.effects.add(key)
        return True


def check():
    runs = attempts = effects = 0
    for events in permutations("ABRWDU"):
        if events.index("D") > events.index("U") or events.index("R") < events.index(
            "A"
        ):
            continue
        for probe, where in product(PROBES, range(3)):
            sink = Sink()
            seen = set()
            runs += 1
            for i, event in enumerate(events):
                if event == "W":
                    sink.retired.add(where)
                elif event in "DU":
                    sink.up = event == "U"
                else:
                    attempts += 1
                    available = not events.index("D") < i < events.index("U")
                    if event == "B":
                        got = sink.commit("b", ("other",), "ok")
                        expected = available
                    else:
                        got = sink.commit("a", (0, 1, 2), probe)
                        expected = (
                            available
                            and i < events.index("W")
                            and probe == "ok"
                            and "a" not in seen
                        )
                    if got != expected:
                        raise RuntimeError((events, probe, where, i))
                    if got:
                        seen.add("b" if event == "B" else "a")
                    if seen != sink.effects:
                        raise RuntimeError("effect mismatch")
            effects += len(seen)
    return runs, attempts, effects
