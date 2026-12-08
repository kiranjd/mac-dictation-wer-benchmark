#!/usr/bin/env python3
"""Score any Mac dictation / ASR tool on the 27-clip licensed real-speech corpus.

Zero external dependencies (Python 3 standard library only).

Usage:
  # 1. Score a directory of <sample_id>.txt files (one file per clip in reference/):
  python3 scripts/score_predictions.py --predictions-dir path/to/outputs/ --label "MyApp 1.0"

  # 2. Score a JSON file mapping {sample_id: transcript} or a benchmark results JSON:
  python3 scripts/score_predictions.py --predictions-json results/speakmac-5.5.0-build-61-2026-08-31.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import string
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest.json"
PUNCT_TABLE = str.maketrans("", "", string.punctuation)


def normalize(text: str) -> List[str]:
    cleaned = text.lower().translate(PUNCT_TABLE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned.split(" ") if cleaned else []


def levenshtein(ref: List[str], hyp: List[str]) -> int:
    if not ref:
        return len(hyp)
    if not hyp:
        return len(ref)
    prev = list(range(len(hyp) + 1))
    for i, r_word in enumerate(ref, 1):
        curr = [i] + [0] * len(hyp)
        for j, h_word in enumerate(hyp, 1):
            cost = 0 if r_word == h_word else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def load_predictions(args: argparse.Namespace, sample_ids: List[str]) -> Dict[str, str]:
    if args.predictions_dir:
        pdir = Path(args.predictions_dir)
        out = {}
        for sid in sample_ids:
            f = pdir / f"{sid}.txt"
            if not f.exists():
                raise SystemExit(f"Missing prediction file: {f}")
            out[sid] = f.read_text(encoding="utf-8").strip()
        return out
    raw = json.loads(Path(args.predictions_json).read_text(encoding="utf-8"))
    for list_key in ("results", "samples"):
        if isinstance(raw, dict) and isinstance(raw.get(list_key), list):
            return {row["id"]: (row.get("stdout") or row.get("output") or row.get("text") or "") for row in raw[list_key]}
    if isinstance(raw, dict):
        return {k: str(v) for k, v in raw.items()}
    raise SystemExit("Unsupported JSON shape; expected {id: text} or {samples: [{id, stdout}]}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Score WER on the 27-clip Mac dictation corpus.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--predictions-dir", help="Directory containing <sample_id>.txt files")
    src.add_argument("--predictions-json", help="JSON file mapping {sample_id: text} or results JSON")
    parser.add_argument("--label", default="candidate", help="Label printed in summary output")
    parser.add_argument("--skip-checksums", action="store_true", help="Skip SHA-256 verification of audio/reference")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    samples = manifest["samples"]
    if not args.skip_checksums:
        for s in samples:
            for kind in ("audio", "reference"):
                p = ROOT / s[kind]["path"]
                if sha256_file(p) != s[kind]["sha256"]:
                    raise SystemExit(f"Checksum mismatch for {p}")

    preds = load_predictions(args, [s["id"] for s in samples])

    by_dataset: Dict[str, Tuple[int, int]] = {}
    total_err = 0
    total_words = 0
    for s in samples:
        sid = s["id"]
        ds = s["dataset"]
        ref_text = (ROOT / s["reference"]["path"]).read_text(encoding="utf-8")
        ref_words = normalize(ref_text)
        hyp_words = normalize(preds.get(sid, ""))
        err = levenshtein(ref_words, hyp_words)
        total_err += err
        total_words += len(ref_words)
        de, dw = by_dataset.get(ds, (0, 0))
        by_dataset[ds] = (de + err, dw + len(ref_words))

    summary = {
        "label": args.label,
        "clips": len(samples),
        "total_errors": total_err,
        "total_words": total_words,
        "wer_pct": round(100.0 * total_err / total_words, 2) if total_words else 0.0,
        "by_dataset": {
            ds: {
                "errors": e,
                "words": w,
                "wer_pct": round(100.0 * e / w, 2) if w else 0.0,
            }
            for ds, (e, w) in sorted(by_dataset.items())
        },
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
