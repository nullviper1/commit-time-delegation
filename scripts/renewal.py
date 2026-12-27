"""Exploratory reissue at each group transition, before the next batch."""


def compare(graphs):
    table = [
        [
            "clock",
            "false_allow",
            "false_deny",
            "both_graphs",
            "stale_graphs",
            "denied_graphs",
        ]
    ]
    for mode in ("Batch", "Transfer", "Update"):
        results = []
        for graph in graphs:
            previous = issued = 0
            last = 1
            stale = held = 0
            for t, depth in graph:
                if mode == "Update":
                    issued = previous
                if mode == "Transfer" and depth != last:
                    issued = t
                if issued < 60 <= t < issued + 240:
                    stale += 1
                if t - issued >= 240:
                    held += 1 + int(t < 60)
                previous, last = t, depth
            results.append((stale, held))
        table.append(
            [
                mode,
                sum(a for a, b in results),
                sum(b for a, b in results),
                sum(bool(a and b) for a, b in results),
                sum(bool(a) for a, b in results),
                sum(bool(b) for a, b in results),
            ]
        )
    return table
