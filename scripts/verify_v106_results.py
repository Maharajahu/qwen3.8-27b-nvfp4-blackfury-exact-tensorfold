"""Recompute the published v1.0.6 benchmark summaries without a GPU."""
import csv
import json
import math
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parents[1] / "results" / "blackfury-v1.0.6"


def read_json(name):
    return json.loads((DATA / name).read_bytes())


def read_csv(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check(label, observed, expected):
    if not math.isclose(observed, expected, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError(f"{label}: computed {observed}, expected {expected}")


def main():
    summary = read_json("verified-benchmarks.json")
    full = read_json("full-window-comparison.json")
    runtime = read_json("runtime-benchmarks.json")
    for workload, group in full["workloads"].items():
        signatures = []
        for version in ("v1.0.2", "v1.0.6"):
            block = group[version]
            rows = block["runs"]
            check(f"{workload} run count", len(rows), 3 if (workload, version) == ("sqlite", "v1.0.2") else 2)
            check("signature count", len(block["output_signatures"]), len(rows))
            signatures.extend(block["output_signatures"])
            for metric, value in block["median"].items():
                check(f"{version} {workload} {metric}", median(row[metric] for row in rows), value)
            for row in rows:
                check("visible answer rate", row["visible_timed_tokens"] / row["visible_seconds"], row["visible_tps"])
                check("fresh prefill", full["prompt_tokens"] / row["prefill_seconds"], row["prefill"])
        if not group["token_ids_text_reasoning_exact"] or any(s != signatures[0] for s in signatures):
            raise ValueError(f"Output signature mismatch on {workload}")
        for metric, key in (("decode", "decode_all_tps"), ("visible_tps", "visible_tps"), ("prefill", "prefill_tps")):
            check(workload, group["v1.0.6"]["median"][metric], runtime["deterministic_128k"][workload][key]["on"])

    paired = summary["short_prompt_runs"]
    check("short prompt pairs", len(paired), 12)
    check("exact short pairs", sum(row["ids_and_text_exact"] for row in paired), len(paired))
    for workload, versions in summary["short_prompt"].items():
        rows = [row for row in paired if workload == "all" or row["workload"] == workload]
        for version, stats in versions.items():
            check("short decode", sum(r["output"] - 1 for r in rows) / sum(r[version + "_decode_s"] for r in rows), stats["native_decode_tps"])
            check("short prefill", sum(r["input"] for r in rows) / sum(r[version + "_prefill_s"] for r in rows), stats["fresh_prefill_tps"])

    omp = summary["omp64k"]
    requests = read_csv("omp-requests.csv")
    windows = read_csv("omp-windows.csv")
    check("foreground calls", len(requests), omp["foreground_requests"])
    check("context peak", max(int(r["peak_sequence"]) for r in requests), omp["peak_sequence"])
    check("compactions", len(read_csv("omp-compactions.csv")), omp["compactions"])
    check("weighted decode", sum(int(r["output_tokens"]) - 1 for r in requests) / sum(float(r["decode_seconds"]) for r in requests), omp["native_decode_tps"])
    check("weighted prefill", sum(int(r["prompt_tokens"]) - int(r["cached_tokens"]) for r in requests) / sum(float(r["prefill_seconds"]) for r in requests), omp["fresh_prefill_tps"])
    for kind, stats in runtime["streamed_output"].items():
        rates = [float(r["tok_s"]) for r in windows if r["kind"] == kind]
        check(kind + " count", len(rates), stats["samples"])
        check(kind + " rate", median(rates), stats["median_tokens_per_second"])

    bh = read_json("bytehinge-measurements.json")
    table = bh["embedding_table"]
    check("embedding saving", table["original_bytes"] - table["packed_bytes_including_directory"], table["saved_bytes"])
    cap = read_json("native-256k.json")
    check("native window", cap["on"]["usage"]["total_tokens"], cap["context_tokens"])
    if any(a["request_submitted"] for a in cap["off_attempts"]):
        raise ValueError("A ByteHinge-off control unexpectedly admitted a request")
    for identity in (cap["engine_sha256"], bh["engine_sha256"], read_json("runtime-profile.json")["sha256"]):
        if identity != full["executable_sha256"]["v1.0.6"]:
            raise ValueError("Mismatched executable SHA-256")
    print("Verified cold and short-prompt summaries, recorded output signatures, OMP rates and memory evidence.")


if __name__ == "__main__":
    main()
