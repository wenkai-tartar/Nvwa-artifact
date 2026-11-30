#!/usr/bin/env python3
"""Summarize one experiment invocation, including commands that failed."""

import argparse
import json
import math
from pathlib import Path
import tempfile
import time


def atomic_json(path: Path, payload: dict) -> None:
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
        temporary = Path(handle.name)
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-ns", type=int, required=True)
    parser.add_argument("--results-dir", type=Path, required=True)
    parser.add_argument("--metrics-dir", type=Path, required=True)
    parser.add_argument("--exit-code", type=int, required=True)
    args = parser.parse_args()
    elapsed = (time.monotonic_ns() - args.start_ns) / 1e9
    samples = []
    for path in sorted(args.metrics_dir.glob("command.*")):
        fields = {}
        for line in path.read_text().splitlines():
            key, separator, value = line.partition("=")
            if separator:
                fields[key] = value
        try:
            sample = {
                "file": str(path),
                "elapsed_s": float(fields["elapsed_s"]),
                "max_rss_kib": int(fields["max_rss_kib"]),
                "exit_code": int(fields["exit_code"]),
            }
            if (not math.isfinite(sample["elapsed_s"]) or sample["elapsed_s"] < 0
                    or sample["max_rss_kib"] < 0):
                raise ValueError("Invalid time output")
            samples.append(sample)
        except (KeyError, ValueError):
            # A killed timer may not have written a sample. Never report it as 0.
            samples.append({"file": str(path), "measurement_missing": True})

    peaks = [sample["max_rss_kib"] for sample in samples if "max_rss_kib" in sample]
    complete = bool(samples) and len(peaks) == len(samples)
    peak_kib = max(peaks) if peaks else None
    figures = args.results_dir / "figures"
    payload = {
        "elapsed_s": elapsed,
        "peak_rss_kib": peak_kib,
        "peak_rss_gib": peak_kib / 1024**2 if peak_kib is not None else None,
        "measurement_complete": complete,
        "exit_code": args.exit_code,
        "results_dir": str(args.results_dir),
        "data_files": sorted(str(path) for path in args.results_dir.rglob("*.csv")),
        "figures_dir": str(figures) if figures.is_dir() else None,
        "memory_scope": "Maximum GNU time max RSS across ae_run commands and their waited-for descendants; not a sum or simultaneous process-tree RSS",
        "samples": samples,
    }
    atomic_json(args.metrics_dir / "summary.json", payload)
    summary = args.results_dir / "resource_summary.json"
    atomic_json(summary, payload)
    print(f"resource_elapsed_s={elapsed:.3f}")
    peak_text = f"{payload['peak_rss_gib']:.6f}" if peak_kib is not None else "unavailable"
    print(f"resource_peak_rss_gib={peak_text}")
    print(f"resource_measurement_complete={int(complete)}")
    print(f"resource_exit_code={args.exit_code}")
    print(f"resource_summary={summary}")
    print(f"resource_results={args.results_dir}")
    for path in payload["data_files"]:
        print(f"resource_data={path}")
    if payload["figures_dir"]:
        print(f"resource_figures={figures}")


if __name__ == "__main__":
    main()
