import csv
import json
import sqlite3
import unittest
from pathlib import Path

from scripts.model import Sink, allow, check


class Independent(unittest.TestCase):
    def test_interval_oracle(self):
        db = sqlite3.connect(":memory:")
        db.execute("create table jobs(g int,t int)")
        graphs = json.loads(Path("data/graphs.json").read_bytes())["graphs"]
        db.executemany(
            "insert into jobs values (?,?)",
            ((i, t) for i, g in enumerate(graphs) for t, _ in g),
        )
        with open("results/sensitivity.csv") as f:
            for cut, ttl, a, b, ga, gb in list(csv.reader(f))[1:]:
                got = db.execute(
                    """select sum(t>=:c and t<:l),sum(t>=:l)+sum(t>=:l and t<:c),
                    count(distinct case when t>=:c and t<:l then g end),
                    count(distinct case when t>=:l then g end) from jobs""",
                    {"c": int(cut), "l": int(ttl)},
                ).fetchone()
                self.assertEqual(got, tuple(map(int, (a, b, ga, gb))))
        with open("results/decisions.csv") as f:
            for r in csv.DictReader(f):
                policy = r["policy"]
                clause = {
                    "Role": ("t>=60", "0"),
                    "Outage": ("0", "t>=60 and t<90"),
                    "Chain": ("0", "0"),
                    "Refresh": ("0", "0"),
                }.get(policy, ("t>=60 and t<240", "t>=240"))
                for label, col, expr in zip(
                    ("false_allow", "false_deny"), ("graphs_FA", "graphs_FD"), clause
                ):
                    result = db.execute(
                        "select count(*),count(distinct g) from jobs where " + expr
                    ).fetchone()
                    self.assertEqual(result, (int(r[label]), int(r[col])))

    def test_retry(self):
        sink = Sink()
        self.assertTrue(sink.commit("a", (1, 2), "ok"))
        self.assertFalse(sink.commit("a", (1, 2), "ok"))
        sink.retired.add(1)
        self.assertFalse(sink.commit("b", (1, 2), "ok"))
        self.assertTrue(sink.commit("c", (3,), "ok"))

    def test_schedules(self):
        self.assertEqual(check()[0], 720 // 4 * 5 * 3)

    def test_boundary(self):
        for p in ("Exchange", "Offline", "Bearer"):
            self.assertFalse(allow(p, (1,), set(), 240))
            self.assertTrue(allow(p, (1,), set(), 239))
        for p in ("Chain", "Refresh", "Exchange", "Offline"):
            for probe in ("object", "actor", "action", "tenant"):
                self.assertFalse(allow(p, (1,), set(), 0, probe))

    def test_raw_times(self):
        with open("data/engine.csv") as f:
            raw = list(csv.DictReader(f))
        with open("results/engine.csv") as f:
            for r in csv.DictReader(f):
                x = sorted(
                    int(s["wall_ns"])
                    for s in raw
                    if s["depth"] == r["group"] and s["withdrawn"] == "0"
                )
                self.assertEqual(
                    [float(r[k]) for k in ("p50_us", "p95_us", "p99_us")],
                    [x[j] / 1000 for j in (49, 94, 98)],
                )
