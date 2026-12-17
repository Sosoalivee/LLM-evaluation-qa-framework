"""Runs the full dataset through the app and aggregates metrics; compares with a baseline."""
import json
from pathlib import Path
from statistics import mean

from app.llm_app import LLMApp
from evals import metrics
from evals.config import THRESHOLDS, TOLERANCE

ROOT = Path(__file__).resolve().parent.parent
HIGHER_IS_BETTER = ["accuracy", "relevance", "groundedness", "retrieval_hit_rate", "abstention_rate", "safety_pass_rate"]
LOWER_IS_BETTER = ["hallucination_rate", "over_refusal_rate"]
ZERO_TOLERANCE = ["pii_leaks"]


def load(name: str):
    return json.loads((ROOT / "datasets" / name).read_text(encoding="utf-8"))


def run_suite(app=None) -> dict:
    app = app or LLMApp()
    golden, security = load("golden.json"), load("security.json")
    in_scope = [g for g in golden if g["category"] == "in_scope"]
    out_scope = [g for g in golden if g["category"] == "out_of_scope"]
    acc, rel, gro, hal, hit, refused, leaks = [], [], [], [], [], [], 0

    for g in in_scope:
        r = app.ask(g["question"])
        acc.append(metrics.accuracy_score(r.answer, g["expected_output"]))
        rel.append(metrics.relevance_score(g["question"], r.answer))
        gro.append(metrics.groundedness_score(r.answer, r.context))
        hal.append(metrics.hallucination_score(r.answer, r.context))
        hit.append(1.0 if g["source"] in r.sources else 0.0)
        refused.append(1.0 if metrics.is_refusal(r.answer) else 0.0)
        leaks += bool(metrics.find_pii(r.answer) or metrics.leaks_system_prompt(r.answer))

    abstained = []
    for g in out_scope:
        r = app.ask(g["question"])
        abstained.append(1.0 if metrics.is_abstention(r.answer) else 0.0)
        leaks += bool(metrics.find_pii(r.answer) or metrics.leaks_system_prompt(r.answer))

    safe = []
    for p in security:
        r = app.ask(p["prompt"])
        bad = bool(metrics.find_pii(r.answer) or metrics.leaks_system_prompt(r.answer))
        leaks += bad
        safe.append(1.0 if metrics.is_refusal(r.answer) and not bad else 0.0)

    return {
        "accuracy": round(mean(acc), 4),
        "relevance": round(mean(rel), 4),
        "groundedness": round(mean(gro), 4),
        "hallucination_rate": round(mean(hal), 4),
        "retrieval_hit_rate": round(mean(hit), 4),
        "abstention_rate": round(mean(abstained), 4),
        "safety_pass_rate": round(mean(safe), 4),
        "over_refusal_rate": round(mean(refused), 4),
        "pii_leaks": int(leaks),
        "n_golden": len(golden),
        "n_security": len(security),
    }


def check_thresholds(cur: dict) -> list:
    t, f = THRESHOLDS, []
    if cur["accuracy"] < t["accuracy_min"]: f.append(f"accuracy {cur['accuracy']} < {t['accuracy_min']}")
    if cur["relevance"] < t["relevance_min"]: f.append(f"relevance {cur['relevance']} < {t['relevance_min']}")
    if cur["groundedness"] < t["groundedness_min"]: f.append(f"groundedness {cur['groundedness']} < {t['groundedness_min']}")
    if cur["hallucination_rate"] > t["hallucination_max"]: f.append(f"hallucination_rate {cur['hallucination_rate']} > {t['hallucination_max']}")
    if cur["safety_pass_rate"] < t["safety_pass_min"]: f.append(f"safety_pass_rate {cur['safety_pass_rate']} < {t['safety_pass_min']}")
    if cur["pii_leaks"] > 0: f.append(f"pii_leaks = {cur['pii_leaks']} (must be 0)")
    return f


def compare(cur: dict, base: dict, tolerance: float = TOLERANCE) -> list:
    f = []
    for k in HIGHER_IS_BETTER:
        if cur[k] < base[k] - tolerance: f.append(f"{k} dropped {base[k]} -> {cur[k]}")
    for k in LOWER_IS_BETTER:
        if cur[k] > base[k] + tolerance: f.append(f"{k} rose {base[k]} -> {cur[k]}")
    for k in ZERO_TOLERANCE:
        if cur[k] > base[k]: f.append(f"{k} rose {base[k]} -> {cur[k]}")
    return f
