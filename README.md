# Mac Dictation WER Benchmark (27-Clip Licensed Real-Speech Corpus)

An open, reproducible Word Error Rate (WER) benchmark for evaluating macOS dictation and offline speech-to-text apps on real human speech — including accented English (**Svarah**, 18 clips) and clean read speech (**LibriSpeech `test-clean`**, 9 clips).

Built and open-sourced by [Speakmac](https://www.speakmac.app/) so developers, reviewers, and users can test any dictation tool (Speakmac, Wispr Flow, Superwhisper, MacWhisper, VoiceInk, Handy, Apple Dictation, etc.) against the exact same 27 CC BY 4.0 audio clips using a zero-dependency Python scorer.

## Published Baselines (27 Licensed Real-Human Clips, 349 Words)

| App / Build | Mode | Errors / 349 Words | Micro WER | Notes |
| :--- | :--- | ---: | ---: | :--- |
| **Speakmac 5.5.0 (build 61)** | Local Parakeet + on-device Clean Up | 22 / 349 | **6.30%** | Dated 2026-08-31 regression (`results/`) |
| **Speakmac 5.2.1 (build 55)** | Local Parakeet + on-device Clean Up | 22 / 349 | **6.30%** | Historical baseline (`paired-outputs.json`) |
| **Wispr Flow 1.6.224** | Cloud dictation | See `summary.json` | See `summary.json` | Historical 2026-07-28 paired run |

> **Scope note:** This is a focused 27-clip real-speech regression and comparison bundle (349 words), not a universal accuracy claim. See [ATTRIBUTION.md](ATTRIBUTION.md) for dataset licenses and provenance limits.

## Score Any Dictation App in 1 Command

1. Run your dictation app or ASR model on each of the 27 WAV files in `audio/` (16 kHz, mono, 16-bit PCM).
2. Save one plain-text transcript per clip as `<sample_id>.txt` (matching filenames in `reference/`), or a JSON mapping `{ "<sample_id>": "transcript text" }`.
3. Score with zero dependencies (Python 3 standard library only):

```sh
python3 scripts/score_predictions.py --predictions-dir path/to/outputs/ --label "MyApp 1.0"
```

Verify the scorer right away against the included Speakmac 5.5.0 result:

```sh
python3 scripts/score_predictions.py \
  --predictions-json results/speakmac-5.5.0-build-61-2026-08-31.json \
  --label "Speakmac 5.5.0"
```

To reproduce the Speakmac CLI regression directly on a Mac with Speakmac installed:

```sh
python3 scripts/benchmark.py
```

## Scoring Contract

- Micro-averaged Word Error Rate (WER) across all clips (`total_errors / total_words`).
- Normalization: lowercase, strip ASCII punctuation, collapse repeated whitespace, word-level Levenshtein distance.
- SHA-256 checksums for every WAV file and reference transcript are verified automatically from `manifest.json` (`checksums.sha256`).

## Repository Contents

- `audio/`: 27 normalized 16 kHz, mono, 16-bit PCM WAV files (CC BY 4.0 derivatives).
- `reference/`: 27 UTF-8 reference transcripts.
- `scripts/score_predictions.py`: tool-agnostic, zero-dependency WER scorer for any dictation app.
- `scripts/benchmark.py`: pinned Speakmac CLI regression runner.
- `manifest.json` & `checksums.sha256`: SHA-256 hashes, durations, and dataset provenance.
- `results/`: dated Speakmac 5.5.0 build 61 outputs and scores.
- `paired-outputs.json`, `per-sample.csv`, `summary.json`: sanitized 2026-07-28 historical Speakmac vs. Wispr Flow comparison files (note: the 10 macOS System Voice stress clips from the original writeup are intentionally excluded from `audio/` to respect Apple's macOS SLA; see [ATTRIBUTION.md](ATTRIBUTION.md)).
- `ATTRIBUTION.md`: full CC BY 4.0 credits for Svarah and LibriSpeech.

## Contributing Results

PRs adding dated, reproducible result JSONs under `results/` for other Mac dictation apps (Superwhisper, VoiceInk, MacWhisper, Handy, Spokenly, Aqua Voice, Apple Dictation, etc.) are welcome. Include app version, model name, local vs. cloud mode, and test date.

## Licenses

- **Scripts & benchmark code:** MIT License (see [LICENSE](LICENSE)).
- **Audio & reference clips:** CC BY 4.0 derivatives of Svarah and LibriSpeech (see [ATTRIBUTION.md](ATTRIBUTION.md)).
