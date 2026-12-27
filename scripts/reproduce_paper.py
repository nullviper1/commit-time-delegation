"""Rebuild the paper's numeric inputs offline with CPython 3.12."""

import csv
import json
import math
import random
import statistics
from pathlib import Path

from diagram import draw
from model import POLICIES, PROBES, allow, check, score
from renewal import compare


def quantile(values, q):
    return sorted(values)[math.ceil(len(values) * q) - 1]


def rows(name):
    with Path("data", name + ".csv").open() as fp:
        return list(csv.DictReader(fp))


def cost(sample, n):
    times = [int(r["wall_ns"]) for r in sample]
    cpu = sum(int(r["cpu_ns"]) for r in sample)
    if min(times) <= 0:
        raise ValueError("timing")
    return [
        *(round(quantile(times, q) / n / 1000, 3) for q in (0.5, 0.95, 0.99)),
        round(cpu / len(times) / n / 1000, 3),
        round(max(int(r["rss_bytes"]) for r in sample) / 1048576, 2),
        round(len(times) * n * 1e9 / sum(times), 1),
    ]


def render(name, table):
    out = Path("results")
    with (out / (name + ".csv")).open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(table)
    (out / (name + ".tex")).write_bytes(
        "".join(" & ".join(map(str, row)) + r" \\" + "\n" for row in table[1:]).encode()
    )


def run():
    draw()
    data = json.loads(Path("data/graphs.json").read_bytes())
    graphs = data["graphs"]
    n = len(graphs)
    if n != 2000 or not all(
        g
        and max(d for _, d in g) > 1
        and all(t >= a and d in (b, b + 1) for (a, b), (t, d) in zip([[0, 1]] + g, g))
        for g in graphs
    ):
        raise ValueError("invalid graphs")
    jobs = [j for g in graphs for j in g]
    ages = [t for t, _ in jobs]
    summary = {
        "eligible": data["eligible"],
        "graphs": n,
        "jobs": len(jobs),
        "paired": 2 * len(jobs),
        "ties": sum(t == a for g in graphs for (a, _), (t, _) in zip([[0, 1]] + g, g)),
        "zero": ages.count(0),
        "maxdepth": max(d for _, d in jobs),
        "medianage": statistics.median(ages),
    }
    summary["schedules"], summary["attempts"], summary["effects"] = check()
    table = [
        [
            "policy",
            "false_allow",
            "FA_pct",
            "false_deny",
            "FD_pct",
            "graphs_FA",
            "graphs_FD",
        ]
    ]
    for policy in POLICIES:
        fa, fd, neg, pos = zip(*(score(g, policy) for g in graphs))
        a, b = sum(fa), sum(fd)
        table.append(
            [
                policy,
                a,
                f"{100 * a / sum(neg):.2f}",
                b,
                f"{100 * b / sum(pos):.2f}",
                sum(map(bool, fa)),
                sum(map(bool, fd)),
            ]
        )
        if policy == "Exchange":
            summary.update(
                forbidden=sum(neg),
                valid=sum(pos),
                stale=a,
                denied=b,
                worst=max(fa),
                both=sum(bool(x and y) for x, y in zip(fa, fd)),
                p95blast=quantile(fa, 0.95),
            )
            rng = random.Random(2026122704)  # nosec B311
            samples = [(bool(x), bool(y)) for x, y in zip(fa, fd)]
            boots = [
                tuple(map(sum, zip(*rng.choices(samples, k=n)))) for _ in range(2000)
            ]
            for k, vals in zip(("stale", "denied"), zip(*boots)):
                for tail, q in (("low", 0.025), ("high", 0.975)):
                    summary[k + tail] = 100 * quantile(vals, q) / n
    render("decisions", table)
    sensitivity = [
        ["cut_min", "ttl_min", "false_allow", "false_deny", "graphs_FA", "graphs_FD"]
    ]
    for cut in (15, 60, 240):
        for ttl in (15, 60, 240, 1440):
            a, b, _, _ = zip(*(score(g, "Exchange", cut, ttl) for g in graphs))
            sensitivity.append(
                [cut, ttl, sum(a), sum(b), sum(map(bool, a)), sum(map(bool, b))]
            )
    render("sensitivity", sensitivity)
    render("renewal", compare(graphs))
    render(
        "scope",
        [["policy", *PROBES]]
        + [
            [p, *[int(allow(p, ("A",), set(), 0, s)) for s in PROBES]] for p in POLICIES
        ],
    )
    header = ["group", "p50_us", "p95_us", "p99_us", "cpu_us", "rss_MiB", "per_s"]
    raw = rows("engine")
    model = rows("model")
    if len(raw) != 550 or len(model) != 700:
        raise ValueError("missing data")
    engine = [header]
    for d in range(1, 6):
        successful = [r for r in raw if int(r["depth"]) == d and r["withdrawn"] == "0"]
        controls = [r for r in raw if int(r["depth"]) == d and r["withdrawn"] == "1"]
        if len(successful) != 100 or len(controls) != 10:
            raise ValueError("incorrect depth counts")
        engine.append([d, *cost(successful, 1)])
    render("engine", engine)
    render(
        "model",
        [header]
        + [[p, *cost([r for r in model if r["policy"] == p], 1000)] for p in POLICIES],
    )
    summary.update(
        controls=sum(int(r["withdrawn"]) for r in raw),
        commits=sum(r["withdrawn"] == "0" for r in raw),
    )
    Path("results/summary.json").write_bytes(
        (json.dumps(summary, indent=2, sort_keys=True) + "\n").encode()
    )
    print(summary)
    Path("results/numbers.tex").write_bytes(
        "".join(
            "\\newcommand{\\r" + k.replace("95", "Tail") + "}{" + str(v) + "}\n"
            for k, v in summary.items()
        ).encode()
    )


if __name__ == "__main__":
    run()
