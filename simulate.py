"""Compare three task routers on seeded synthetic procurement workloads."""
import argparse
import random
from statistics import fmean


def run(seed=42, tasks=2000, noise=0.20, quote_cost=0.25):
    rng = random.Random(seed)
    totals = {name: [0, 0.0, 0.0] for name in ("fixed", "by_type", "auction", "full_information")}
    for _ in range(tasks):
        kind = rng.randrange(3)
        value = rng.uniform(12, 24)
        budget = rng.uniform(6, 14)
        workers = []
        for worker_id in range(3):
            chance = rng.uniform(0.70, 0.95) if worker_id == kind else rng.uniform(0.25, 0.70)
            cost = rng.uniform(4, 9) + (2 if worker_id == kind else 0)
            bid = cost + 1
            estimate = min(1.0, max(0.0, chance + rng.uniform(-noise, noise)))
            outcome = rng.random() < chance
            workers.append((chance, bid, estimate, outcome))
        for name, result in totals.items():
            overhead = len(workers) * quote_cost if name == "auction" else 0
            candidates = {"fixed": workers[:1], "by_type": [workers[kind]]}.get(name, workers)
            probability = 0 if name == "full_information" else 2
            scored = [(row[probability] * value - row[1], row) for row in candidates
                      if row[1] + overhead <= budget]
            if name in {"fixed", "by_type"} and scored:
                scored = [(value - scored[0][1][1], scored[0][1])]
            score, selected = max(scored, key=lambda pair: pair[0], default=(0, None))
            result[2] += overhead
            if selected and score > 0:
                _, bid, _, outcome = selected
                result[0] += outcome
                result[1] += (value if outcome else 0) - bid
    return {name: {"completion": completed / tasks, "net_value": (value - fees) / tasks}
            for name, (completed, value, fees) in totals.items()}


def compare(seeds, tasks, noise, quote_cost):
    results = [run(seed, tasks, noise, quote_cost) for seed in seeds]
    means = {name: {metric: fmean(row[name][metric] for row in results)
                   for metric in results[0][name]} for name in results[0]}
    differences = [row["auction"]["net_value"] - row["by_type"]["net_value"] for row in results]
    return means, (min(differences), max(differences))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--replications", type=int, default=5)
    parser.add_argument("--tasks", type=int, default=2000)
    parser.add_argument("--noise", type=float, default=0.20)
    parser.add_argument("--quote-cost", type=float, default=0.25)
    args = parser.parse_args()
    if (args.tasks < 1 or args.replications < 1 or not 0 <= args.noise <= 1
            or not 0 <= args.quote_cost <= 2):
        parser.error("use positive counts, noise from 0 to 1, and quote cost from 0 to 2")
    means, spread = compare(range(args.seed, args.seed + args.replications),
                            args.tasks, args.noise, args.quote_cost)
    print("Router             Completion    Mean buyer value")
    for name, row in means.items():
        print(f"{name:18} {row['completion']:>10.1%} {row['net_value']:>18.2f}")
    print(f"Auction minus by-type, range across seeds: {spread[0]:+.2f} to {spread[1]:+.2f}")


if __name__ == "__main__":
    main()
