"""Paired, service-stratified bootstrap for the explanation-plan audit."""

from __future__ import annotations

import csv
import json
import random
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "results" / "restestbench-xai"
REPLICATES = 20_000
SEED = 20261013


def read_csv(name: str) -> list[dict]:
    with (OUTPUT / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def percentile(sorted_values: list[float], probability: float) -> float:
    index = probability * (len(sorted_values) - 1)
    lower = int(index)
    upper = min(lower + 1, len(sorted_values) - 1)
    return sorted_values[lower] + (sorted_values[upper] - sorted_values[lower]) * (index - lower)


def bootstrap(differences: dict[tuple[str, int], float], rng: random.Random) -> dict:
    strata: dict[str, list[float]] = defaultdict(list)
    for (service, _requirement), difference in differences.items():
        strata[service].append(difference)
    n = sum(map(len, strata.values()))
    estimate = 100 * sum(sum(group) for group in strata.values()) / n
    samples = []
    for _ in range(REPLICATES):
        total = 0.0
        for group in strata.values():
            total += sum(rng.choices(group, k=len(group)))
        samples.append(100 * total / n)
    samples.sort()
    return {
        "n_requirement_clusters": n,
        "difference_pp": estimate,
        "ci_low_pp": percentile(samples, 0.025),
        "ci_high_pp": percentile(samples, 0.975),
        "bootstrap_replicates": REPLICATES,
        "seed": SEED,
    }


def main() -> None:
    quote = read_csv("explanation_cases.csv")
    control = read_csv("control_plan_cases.csv")
    key = lambda row: (row["model"], row["variant"], row["service"], int(row["requirement_id"]))
    qmap = {key(row): int(int(row["accepted_count"]) > 0) for row in quote}
    cmap = {key(row): int(row["has_claim"] == "True") for row in control}
    if qmap.keys() != cmap.keys():
        raise ValueError("The paired requirement rosters differ")
    results = {}
    rng = random.Random(SEED)
    for variant in ("precise", "vague"):
        for model in sorted({row["model"] for row in quote}):
            differences = {
                (service, req): qmap[(model, variant, service, req)] - cmap[(model, variant, service, req)]
                for (current_model, current_variant, service, req) in qmap
                if current_model == model and current_variant == variant
            }
            results[f"{model}|{variant}"] = bootstrap(differences, rng)
        model_averaged: dict[tuple[str, int], list[float]] = defaultdict(list)
        for (model, current_variant, service, req), q_available in qmap.items():
            if current_variant == variant:
                model_averaged[(service, req)].append(q_available - cmap[(model, current_variant, service, req)])
        if any(len(group) != 2 for group in model_averaged.values()):
            raise ValueError("Expected two paired model effects per requirement")
        results[f"model-averaged|{variant}"] = bootstrap(
            {key: sum(group) / len(group) for key, group in model_averaged.items()}, rng
        )
    (OUTPUT / "plan_availability_contrasts.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
